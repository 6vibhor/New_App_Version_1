"""Health, authentication bootstrap, SPA root, auto-start/auto-close lifecycle, and system shutdown routes."""

from __future__ import annotations

import asyncio
import hmac
import json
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
    page: str | None = None
    active_job_running: bool = False


class LifecycleClientClosedRequest(BaseModel):
    client_id: str = "default_tab"
    reason: str = "pagehide"


class LifecycleConfigRequest(BaseModel):
    auto_close_enabled: bool | None = None
    grace_period_sec: float | None = None


async def _parse_optional_json(request: Request) -> dict[str, Any]:
    try:
        raw = await request.body()
        if not raw:
            return {}
        parsed = json.loads(raw.decode("utf-8", errors="ignore"))
        return parsed if isinstance(parsed, dict) else {}
    except Exception:
        return {}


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
    return {"studio": "Nalanda App 2: Conundrum & Viva Voce Studio", "status": "ready"}


@router.get("/api/health")
async def api_health(ctx: StudioContext = Depends(get_ctx)):
    now = time.monotonic()
    cutoff = now - max(ctx.grace_period_sec * 3.0, 36.0)
    for cid in list(ctx.active_clients.keys()):
        if ctx.active_clients[cid] < cutoff:
            ctx.active_clients.pop(cid, None)

    return {
        "status": "ok",
        "app_id": "Nalanda_App2_Conundrum_Viva_Suite",
        "app_title": "Nalanda Conundrum & Viva Voce Studio",
        "studio_port": settings.studio_port,
        "nim_rpm_ceiling": ctx.router.scheduler.configured_max_rpm,
        "nim_circuit": ctx.router.scheduler.circuit_state(),
        "fallback_configured": bool(
            settings.openrouter_api_key.strip() or settings.gemini_api_key.strip()
        ),
        "lancedb_books_rows": ctx.rag.count_books_rows(),
        "lancedb_live_rows": ctx.rag.count_live_rows(),
        "lifecycle": {
            "auto_close_enabled": ctx.auto_close_enabled,
            "grace_period_sec": ctx.grace_period_sec,
            "active_clients": len(ctx.active_clients),
            "bg_tasks_running": len(ctx.bg_tasks),
        },
    }


@router.post("/api/lifecycle/heartbeat")
async def api_lifecycle_heartbeat(
    request: Request,
    ctx: StudioContext = Depends(get_ctx),
):
    data = await _parse_optional_json(request)
    client_id = str(data.get("client_id") or "default_tab").strip() or "default_tab"
    now = time.monotonic()
    ctx.active_clients[client_id] = now
    ctx.last_heartbeat_at = now
    ctx.last_client_closed_at = 0.0

    cutoff = now - max(ctx.grace_period_sec * 3.0, 36.0)
    for cid in list(ctx.active_clients.keys()):
        if ctx.active_clients[cid] < cutoff:
            ctx.active_clients.pop(cid, None)

    return {
        "status": "alive",
        "client_id": client_id,
        "active_clients": len(ctx.active_clients),
        "auto_close_enabled": ctx.auto_close_enabled,
        "grace_period_sec": ctx.grace_period_sec,
        "bg_tasks_running": len(ctx.bg_tasks),
    }


@router.post("/api/lifecycle/client-closed")
async def api_lifecycle_client_closed(
    request: Request,
    ctx: StudioContext = Depends(get_ctx),
):
    data = await _parse_optional_json(request)
    client_id = str(data.get("client_id") or "default_tab").strip() or "default_tab"
    ctx.active_clients.pop(client_id, None)
    ctx.last_client_closed_at = time.monotonic()
    return {
        "status": "client_closed_recorded",
        "client_id": client_id,
        "remaining_clients": len(ctx.active_clients),
        "auto_close_enabled": ctx.auto_close_enabled,
        "grace_period_sec": ctx.grace_period_sec,
    }


@router.get("/api/lifecycle/config")
@router.post("/api/lifecycle/config")
async def api_lifecycle_config(
    request: Request,
    ctx: StudioContext = Depends(get_ctx),
):
    if request.method == "POST":
        data = await _parse_optional_json(request)
        if "auto_close_enabled" in data and data["auto_close_enabled"] is not None:
            ctx.auto_close_enabled = bool(data["auto_close_enabled"])
        if "grace_period_sec" in data and data["grace_period_sec"] is not None:
            try:
                val = float(data["grace_period_sec"])
                ctx.grace_period_sec = max(2.0, min(300.0, val))
            except (TypeError, ValueError):
                pass
    return {
        "status": "ok",
        "auto_close_enabled": ctx.auto_close_enabled,
        "grace_period_sec": ctx.grace_period_sec,
        "active_clients": len(ctx.active_clients),
        "bg_tasks_running": len(ctx.bg_tasks),
    }


@router.post("/api/system/shutdown")
async def api_shutdown(ctx: StudioContext = Depends(get_ctx)):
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
