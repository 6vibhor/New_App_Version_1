"""Health, authentication bootstrap, SPA root, browser lifecycle heartbeat/auto-close, and system shutdown routes."""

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
    route: str | None = None
    visibility: str | None = "visible"


class LifecycleClientClosedRequest(BaseModel):
    client_id: str = "default_tab"
    reason: str | None = "pagehide"


class LifecycleConfigRequest(BaseModel):
    auto_shutdown_on_close: bool = True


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
    return {"studio": "Nalanda Strategic Crucible (App 1)", "port": settings.studio_port, "status": "ready"}


@router.get("/api/health")
async def api_health(ctx: StudioContext = Depends(get_ctx)):
    now_mono = time.monotonic()
    # Prune stale clients older than 28 seconds
    stale = [cid for cid, ts in ctx.active_browser_clients.items() if (now_mono - ts) > 28.0]
    for cid in stale:
        ctx.active_browser_clients.pop(cid, None)
    return {
        "status": "ok",
        "app_id": "Nalanda_App1_Strategic_Games_Suite",
        "app_title": "Nalanda Strategic Crucible",
        "studio_port": settings.studio_port,
        "nim_rpm_ceiling": ctx.router.scheduler.configured_max_rpm,
        "nim_circuit": ctx.router.scheduler.circuit_state(),
        "fallback_configured": bool(
            settings.openrouter_api_key.strip() or settings.gemini_api_key.strip()
        ),
        "lancedb_books_rows": ctx.rag.count_books_rows(),
        "lancedb_live_rows": ctx.rag.count_live_rows(),
        "lifecycle": {
            "auto_shutdown_on_close": ctx.auto_shutdown_on_close,
            "active_clients": len(ctx.active_browser_clients),
            "ever_had_browser_client": ctx.ever_had_browser_client,
        },
    }


@router.post("/api/lifecycle/heartbeat")
async def api_lifecycle_heartbeat(
    req: LifecycleHeartbeatRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    payload = req or LifecycleHeartbeatRequest()
    cid = (payload.client_id or "default_tab").strip() or "default_tab"
    now_mono = time.monotonic()
    ctx.active_browser_clients[cid] = now_mono
    ctx.ever_had_browser_client = True
    ctx.last_heartbeat_ts = now_mono
    # Prune expired tabs (>28s old)
    for k, ts in list(ctx.active_browser_clients.items()):
        if (now_mono - ts) > 28.0:
            ctx.active_browser_clients.pop(k, None)
    return {
        "status": "ok",
        "client_id": cid,
        "active_clients": len(ctx.active_browser_clients),
        "auto_shutdown_on_close": ctx.auto_shutdown_on_close,
        "last_heartbeat_ts": now_mono,
    }


@router.post("/api/lifecycle/client-closed")
async def api_lifecycle_client_closed(
    request: Request,
    ctx: StudioContext = Depends(get_ctx),
):
    """Receive navigator.sendBeacon or fetch POST when a browser tab/window closes."""
    cid = "default_tab"
    try:
        raw_body = await request.body()
        if raw_body:
            parsed: dict[str, Any] = json.loads(raw_body.decode("utf-8"))
            if isinstance(parsed, dict) and parsed.get("client_id"):
                cid = str(parsed["client_id"]).strip() or "default_tab"
    except Exception:
        pass
    now_mono = time.monotonic()
    ctx.active_browser_clients.pop(cid, None)
    ctx.last_client_closed_ts = now_mono
    return {
        "status": "client_removed",
        "client_id": cid,
        "remaining_clients": len(ctx.active_browser_clients),
        "auto_shutdown_on_close": ctx.auto_shutdown_on_close,
        "grace_period_seconds": 12,
    }


@router.get("/api/lifecycle/config")
async def api_get_lifecycle_config(ctx: StudioContext = Depends(get_ctx)):
    return {
        "status": "ok",
        "auto_shutdown_on_close": ctx.auto_shutdown_on_close,
        "active_clients": len(ctx.active_browser_clients),
        "ever_had_browser_client": ctx.ever_had_browser_client,
    }


@router.post("/api/lifecycle/config")
async def api_set_lifecycle_config(
    req: LifecycleConfigRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    ctx.auto_shutdown_on_close = bool(req.auto_shutdown_on_close)
    return {
        "status": "ok",
        "auto_shutdown_on_close": ctx.auto_shutdown_on_close,
        "active_clients": len(ctx.active_browser_clients),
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
