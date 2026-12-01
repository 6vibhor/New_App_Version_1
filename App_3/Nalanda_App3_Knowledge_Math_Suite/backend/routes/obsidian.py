"""Obsidian vault synchronization route."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.obsidian_sync import pull_back_predictions, update_dashboard_home
from backend.routes.deps import StudioContext, get_ctx, resolve_server_hook

router = APIRouter()


@router.post("/api/obsidian/sync")
async def api_obsidian_sync(ctx: StudioContext = Depends(get_ctx)):
    pull_fn = resolve_server_hook("pull_back_predictions", pull_back_predictions)
    home_fn = resolve_server_hook("update_dashboard_home", update_dashboard_home)
    resolved = await pull_fn(ctx.store.obsidian_vault_path, ctx.store)
    home_p = home_fn(ctx.store.obsidian_vault_path, ctx.store)
    return {"status": "synced", "predictions_resolved": resolved, "home_path": str(home_p)}
