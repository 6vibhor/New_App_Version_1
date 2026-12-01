"""Health, authentication bootstrap, SPA root, auto-close lifecycle heartbeat, and system shutdown routes."""

from __future__ import annotations

import asyncio
import hmac
import os
import signal
import time
from typing import Any

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from pydantic import BaseModel, Field

from backend.config import settings
from backend.routes.deps import StudioContext, get_ctx, sanitized_error

router = APIRouter()


class LifecycleHeartbeatRequest(BaseModel):
    client_id: str = "app3_browser_client"
    active_view: str = "reading_room"
    job_running: bool = False


class LifecycleClientClosedRequest(BaseModel):
    client_id: str = "app3_browser_client"
    reason: str = "pagehide"


class LifecycleConfigRequest(BaseModel):
    auto_close_enabled: bool = True
    grace_period_seconds: float = Field(default=12.0, ge=1.0, le=300.0)


def _ensure_lifecycle_state(ctx: StudioContext) -> dict[str, Any]:
    state = getattr(ctx, "_lifecycle_state", None)
    if state is None:
        state = {
            "auto_close_enabled": True,
            "grace_period_seconds": 12.0,
            "last_heartbeat_mono": time.monotonic(),
            "last_client_closed_mono": 0.0,
            "active_clients": set(),
            "shutdown_task": None,
            "deferred_for_synthesis": False,
        }
        setattr(ctx, "_lifecycle_state", state)
    return state


def _has_active_synthesis_jobs(ctx: StudioContext) -> bool:
    if ctx.bg_tasks:
        return True
    try:
        with ctx.store.read_conn() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS cnt FROM jobs WHERE status IN ('queued', 'running')"
            ).fetchone()
            if row and int(row["cnt"] or 0) > 0:
                return True
    except Exception:
        pass
    return False


async def _execute_graceful_shutdown(ctx: StudioContext) -> None:
    bg = list(ctx.bg_tasks)
    for t in bg:
        t.cancel()
    if bg:
        await asyncio.gather(*bg, return_exceptions=True)
    try:
        await ctx.store.stop()
    finally:
        await ctx.router.proxy.close()
    if not os.environ.get("PYTEST_CURRENT_TEST") and not os.environ.get("NALANDA_TESTING"):
        loop = asyncio.get_running_loop()
        loop.call_later(0.2, lambda: os.kill(os.getpid(), signal.SIGTERM))


async def _grace_period_shutdown_watchdog(ctx: StudioContext, closed_at_mono: float) -> None:
    state = _ensure_lifecycle_state(ctx)
    grace = float(state.get("grace_period_seconds", 12.0))
    await asyncio.sleep(grace)

    # Cancel if auto-close was disabled or a fresh heartbeat arrived after tab close
    if not state.get("auto_close_enabled", True):
        state["shutdown_task"] = None
        state["deferred_for_synthesis"] = False
        return
    if float(state.get("last_heartbeat_mono", 0.0)) > closed_at_mono:
        state["shutdown_task"] = None
        state["deferred_for_synthesis"] = False
        return

    # Defer auto-shutdown while any Knowledge Pack synthesis job is running
    while _has_active_synthesis_jobs(ctx):
        state["deferred_for_synthesis"] = True
        if os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("NALANDA_TESTING"):
            return
        await asyncio.sleep(2.0)
        if not state.get("auto_close_enabled", True):
            state["shutdown_task"] = None
            state["deferred_for_synthesis"] = False
            return
        if float(state.get("last_heartbeat_mono", 0.0)) > closed_at_mono:
            state["shutdown_task"] = None
            state["deferred_for_synthesis"] = False
            return

    state["deferred_for_synthesis"] = False
    state["shutdown_task"] = None
    if not os.environ.get("PYTEST_CURRENT_TEST") and not os.environ.get("NALANDA_TESTING"):
        await _execute_graceful_shutdown(ctx)


@router.get("/auth/bootstrap")
async def auth_bootstrap(
    token: str = "",
    redirect: int = 1,
    ctx: StudioContext = Depends(get_ctx),
):
    if not token or not hmac.compare_digest(token.strip(), ctx.auth_secret):
        return sanitized_error(401, "INVALID_TOKEN", "Invalid bootstrap token.")
    resp: Response = (
        RedirectResponse(url="/", status_code=302)
        if redirect
        else JSONResponse({"status": "authenticated"})
    )
    resp.headers["Cache-Control"] = "no-store"
    resp.set_cookie(
        key="nke_session",
        value=ctx.auth_secret,
        httponly=True,
        samesite="strict",
        path="/",
    )
    return resp


@router.get("/")
async def studio_index(ctx: StudioContext = Depends(get_ctx)):
    index_file = ctx.static_dir / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)
    return {"studio": "Nalanda App 3: Knowledge Pack & Quantitative Math Lab", "status": "ready"}


@router.get("/api/health")
async def api_health(ctx: StudioContext = Depends(get_ctx)):
    state = _ensure_lifecycle_state(ctx)
    return {
        "status": "ok",
        "app_id": "Nalanda_App3_Knowledge_Math_Suite",
        "studio_port": settings.studio_port,
        "nim_rpm_ceiling": ctx.router.scheduler.configured_max_rpm,
        "nim_circuit": ctx.router.scheduler.circuit_state(),
        "fallback_configured": bool(
            settings.openrouter_api_key.strip() or settings.gemini_api_key.strip()
        ),
        "lancedb_books_rows": ctx.rag.count_books_rows(),
        "lancedb_live_rows": ctx.rag.count_live_rows(),
        "auto_close_enabled": bool(state.get("auto_close_enabled", True)),
        "grace_period_seconds": float(state.get("grace_period_seconds", 12.0)),
    }


@router.post("/api/lifecycle/heartbeat")
async def api_lifecycle_heartbeat(
    request: Request,
    ctx: StudioContext = Depends(get_ctx),
):
    state = _ensure_lifecycle_state(ctx)
    payload_data: dict[str, Any] = {}
    try:
        raw = await request.body()
        if raw:
            import json
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                payload_data = parsed
    except Exception:
        payload_data = {}

    req = LifecycleHeartbeatRequest(**payload_data)
    now_mono = time.monotonic()
    state["last_heartbeat_mono"] = now_mono
    state["active_clients"].add(req.client_id)
    state["deferred_for_synthesis"] = False

    existing_task = state.get("shutdown_task")
    if isinstance(existing_task, asyncio.Task) and not existing_task.done():
        existing_task.cancel()
    state["shutdown_task"] = None

    return {
        "status": "alive",
        "client_id": req.client_id,
        "active_view": req.active_view,
        "auto_close_enabled": bool(state.get("auto_close_enabled", True)),
        "grace_period_seconds": float(state.get("grace_period_seconds", 12.0)),
        "active_synthesis_jobs": _has_active_synthesis_jobs(ctx),
        "pending_shutdown": False,
    }


@router.post("/api/lifecycle/client-closed")
async def api_lifecycle_client_closed(
    request: Request,
    ctx: StudioContext = Depends(get_ctx),
):
    state = _ensure_lifecycle_state(ctx)
    payload_data: dict[str, Any] = {}
    try:
        raw = await request.body()
        if raw:
            import json
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                payload_data = parsed
    except Exception:
        payload_data = {}

    req = LifecycleClientClosedRequest(**payload_data)
    now_mono = time.monotonic()
    state["last_client_closed_mono"] = now_mono
    state["active_clients"].discard(req.client_id)

    existing_task = state.get("shutdown_task")
    if isinstance(existing_task, asyncio.Task) and not existing_task.done():
        existing_task.cancel()

    has_jobs = _has_active_synthesis_jobs(ctx)
    state["deferred_for_synthesis"] = has_jobs

    if state.get("auto_close_enabled", True):
        task = asyncio.create_task(_grace_period_shutdown_watchdog(ctx, now_mono))
        state["shutdown_task"] = task

    return {
        "status": "grace_period_started" if state.get("auto_close_enabled", True) else "auto_close_disabled",
        "client_id": req.client_id,
        "reason": req.reason,
        "grace_period_seconds": float(state.get("grace_period_seconds", 12.0)),
        "deferred_for_synthesis": has_jobs,
        "pending_shutdown": bool(state.get("auto_close_enabled", True)),
    }


@router.get("/api/lifecycle/config")
async def api_get_lifecycle_config(ctx: StudioContext = Depends(get_ctx)):
    state = _ensure_lifecycle_state(ctx)
    existing_task = state.get("shutdown_task")
    return {
        "auto_close_enabled": bool(state.get("auto_close_enabled", True)),
        "grace_period_seconds": float(state.get("grace_period_seconds", 12.0)),
        "active_synthesis_jobs": _has_active_synthesis_jobs(ctx),
        "deferred_for_synthesis": bool(state.get("deferred_for_synthesis", False)),
        "pending_shutdown": bool(isinstance(existing_task, asyncio.Task) and not existing_task.done()),
    }


@router.post("/api/lifecycle/config")
async def api_set_lifecycle_config(
    req: LifecycleConfigRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    state = _ensure_lifecycle_state(ctx)
    state["auto_close_enabled"] = bool(req.auto_close_enabled)
    state["grace_period_seconds"] = float(req.grace_period_seconds)
    if not state["auto_close_enabled"]:
        existing_task = state.get("shutdown_task")
        if isinstance(existing_task, asyncio.Task) and not existing_task.done():
            existing_task.cancel()
        state["shutdown_task"] = None
        state["deferred_for_synthesis"] = False
    return {
        "status": "updated",
        "auto_close_enabled": state["auto_close_enabled"],
        "grace_period_seconds": state["grace_period_seconds"],
    }


@router.post("/api/system/shutdown")
async def api_shutdown(ctx: StudioContext = Depends(get_ctx)):
    await _execute_graceful_shutdown(ctx)
    return {"status": "shutting_down"}
