"""Health, authentication bootstrap, SPA root, browser-bound lifecycle heartbeat/auto-close, and system shutdown routes."""

from __future__ import annotations

import asyncio
import hmac
import os
import signal
import time
from typing import Any

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from pydantic import BaseModel

from backend.config import settings
from backend.routes.deps import StudioContext, get_ctx, sanitized_error

router = APIRouter()


class LifecycleHeartbeatRequest(BaseModel):
    client_id: str = "default_tab"
    route: str = "/"
    visibility: str = "visible"


class LifecycleClientClosedRequest(BaseModel):
    client_id: str = "default_tab"
    reason: str = "pagehide"


class LifecycleConfigRequest(BaseModel):
    auto_close_enabled: bool | None = None
    grace_period_sec: float | None = None


def _ensure_lifecycle_state(ctx: StudioContext) -> dict[str, Any]:
    state = getattr(ctx, "lifecycle_state", None)
    if state is None:
        state = {
            "auto_close_enabled": True,
            "grace_period_sec": 12.0,
            "active_clients": {},  # client_id -> last_seen_monotonic
            "last_close_signal_at": None,
            "shutdown_timer_task": None,
        }
        setattr(ctx, "lifecycle_state", state)
    return state


async def _grace_period_shutdown_watch(ctx: StudioContext, delay_sec: float) -> None:
    try:
        await asyncio.sleep(max(1.0, delay_sec))
        state = _ensure_lifecycle_state(ctx)
        if not state.get("auto_close_enabled", True):
            return
        now_mono = time.monotonic()
        active_clients: dict[str, float] = state.get("active_clients") or {}
        cutoff = max(15.0, float(state.get("grace_period_sec", 12.0)) * 1.5)
        fresh_clients = {
            cid: ts for cid, ts in active_clients.items() if (now_mono - ts) <= cutoff
        }
        state["active_clients"] = fresh_clients
        if fresh_clients:
            return
        # If background synthesis jobs are actively running, defer shutdown until idle
        if ctx.bg_tasks:
            return
        if not os.environ.get("PYTEST_CURRENT_TEST") and not os.environ.get("NALANDA_TESTING"):
            await api_shutdown(ctx=ctx)
    except asyncio.CancelledError:
        return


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
    return {
        "studio": "Nalanda Arena: Puzzle Armory, Case Engine & Executive Rhetoric Studio",
        "app_id": "Nalanda_App4_Arena_Cases_Rhetoric_Suite",
        "port": settings.studio_port,
        "status": "ready",
    }


@router.get("/api/health")
async def api_health(ctx: StudioContext = Depends(get_ctx)):
    state = _ensure_lifecycle_state(ctx)
    return {
        "status": "ok",
        "app_id": "Nalanda_App4_Arena_Cases_Rhetoric_Suite",
        "app_title": "Nalanda Arena: Puzzle Armory, Case Engine & Executive Rhetoric Studio",
        "studio_port": settings.studio_port,
        "nim_rpm_ceiling": ctx.router.scheduler.configured_max_rpm,
        "nim_circuit": ctx.router.scheduler.circuit_state(),
        "fallback_configured": bool(
            settings.openrouter_api_key.strip() or settings.gemini_api_key.strip()
        ),
        "lancedb_books_rows": ctx.rag.count_books_rows(),
        "lancedb_live_rows": ctx.rag.count_live_rows(),
        "lifecycle": {
            "auto_close_enabled": bool(state.get("auto_close_enabled", True)),
            "grace_period_sec": float(state.get("grace_period_sec", 12.0)),
            "active_client_count": len(state.get("active_clients") or {}),
        },
    }


@router.post("/api/lifecycle/heartbeat")
async def api_lifecycle_heartbeat(
    request: Request,
    ctx: StudioContext = Depends(get_ctx),
):
    payload: dict[str, Any] = {}
    try:
        raw = await request.body()
        if raw:
            import json
            parsed = json.loads(raw.decode("utf-8"))
            if isinstance(parsed, dict):
                payload = parsed
    except Exception:
        payload = {}

    client_id = str(payload.get("client_id") or "default_tab").strip() or "default_tab"
    state = _ensure_lifecycle_state(ctx)
    now_mono = time.monotonic()
    active_clients: dict[str, float] = state.setdefault("active_clients", {})
    active_clients[client_id] = now_mono

    # Prune stale tabs (>45s without heartbeat)
    stale_keys = [cid for cid, ts in active_clients.items() if (now_mono - ts) > 45.0]
    for cid in stale_keys:
        active_clients.pop(cid, None)

    # Cancel any pending grace-period shutdown timer because a tab is alive
    timer_task: asyncio.Task[Any] | None = state.get("shutdown_timer_task")
    if timer_task is not None and not timer_task.done():
        timer_task.cancel()
    state["shutdown_timer_task"] = None

    return {
        "status": "alive",
        "client_id": client_id,
        "active_clients": len(active_clients),
        "auto_close_enabled": bool(state.get("auto_close_enabled", True)),
        "grace_period_sec": float(state.get("grace_period_sec", 12.0)),
    }


@router.post("/api/lifecycle/client-closed")
async def api_lifecycle_client_closed(
    request: Request,
    ctx: StudioContext = Depends(get_ctx),
):
    payload: dict[str, Any] = {}
    try:
        raw = await request.body()
        if raw:
            import json
            parsed = json.loads(raw.decode("utf-8"))
            if isinstance(parsed, dict):
                payload = parsed
    except Exception:
        payload = {}

    client_id = str(payload.get("client_id") or "default_tab").strip() or "default_tab"
    state = _ensure_lifecycle_state(ctx)
    active_clients: dict[str, float] = state.setdefault("active_clients", {})
    active_clients.pop(client_id, None)
    state["last_close_signal_at"] = time.monotonic()

    grace_sec = float(state.get("grace_period_sec", 12.0))
    auto_close = bool(state.get("auto_close_enabled", True))
    scheduled = False

    if auto_close and len(active_clients) == 0:
        old_task: asyncio.Task[Any] | None = state.get("shutdown_timer_task")
        if old_task is not None and not old_task.done():
            old_task.cancel()
        state["shutdown_timer_task"] = asyncio.create_task(
            _grace_period_shutdown_watch(ctx, grace_sec)
        )
        scheduled = True

    return {
        "status": "closing_scheduled" if scheduled else "client_removed",
        "client_id": client_id,
        "remaining_clients": len(active_clients),
        "grace_period_sec": grace_sec,
        "auto_close_enabled": auto_close,
    }


@router.get("/api/lifecycle/config")
async def api_get_lifecycle_config(ctx: StudioContext = Depends(get_ctx)):
    state = _ensure_lifecycle_state(ctx)
    return {
        "auto_close_enabled": bool(state.get("auto_close_enabled", True)),
        "grace_period_sec": float(state.get("grace_period_sec", 12.0)),
        "active_clients": len(state.get("active_clients") or {}),
    }


@router.post("/api/lifecycle/config")
async def api_set_lifecycle_config(
    req: LifecycleConfigRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    state = _ensure_lifecycle_state(ctx)
    if req.auto_close_enabled is not None:
        state["auto_close_enabled"] = bool(req.auto_close_enabled)
        if not state["auto_close_enabled"]:
            old_task: asyncio.Task[Any] | None = state.get("shutdown_timer_task")
            if old_task is not None and not old_task.done():
                old_task.cancel()
            state["shutdown_timer_task"] = None
    if req.grace_period_sec is not None:
        state["grace_period_sec"] = max(2.0, min(300.0, float(req.grace_period_sec)))

    return {
        "status": "updated",
        "auto_close_enabled": bool(state.get("auto_close_enabled", True)),
        "grace_period_sec": float(state.get("grace_period_sec", 12.0)),
        "active_clients": len(state.get("active_clients") or {}),
    }


@router.post("/api/system/shutdown")
async def api_shutdown(ctx: StudioContext = Depends(get_ctx)):
    state = _ensure_lifecycle_state(ctx)
    timer_task: asyncio.Task[Any] | None = state.get("shutdown_timer_task")
    if timer_task is not None and not timer_task.done():
        timer_task.cancel()
    state["shutdown_timer_task"] = None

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
    return {"status": "shutting_down"}
