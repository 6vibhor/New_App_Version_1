"""Track 5 Practicing Written & Spoken Executive Rhetoric Studio routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from backend.routes.deps import StudioContext, get_ctx, sanitized_error
from backend.written_comm_engine import (
    create_written_comm_session,
    get_written_comm_catalog,
    rewind_written_comm_session,
    sanitize_written_comm_view,
    step_written_comm_session,
    submit_written_comm_reflection,
    synthesize_written_comm_tts,
)

router = APIRouter()


class WrittenCommCreateRequest(BaseModel):
    game: str | None = None
    tier: str | None = None
    medium: str | None = None
    topology: str | None = None
    seed: str | None = None
    scenario_key: str | None = None


class WrittenCommStepRequest(BaseModel):
    message: str
    delivery_mode: str = "written"
    audio_duration_sec: float | None = None


class WrittenCommRewindRequest(BaseModel):
    to_turn: int


class WrittenCommReflectRequest(BaseModel):
    counterpart_read: str = ""
    resolution_read: str = ""
    own_intent: str = ""
    skip: bool = False


class WrittenCommTTSRequest(BaseModel):
    turn: int | None = None
    text: str | None = None


@router.get("/api/written-comm/catalog")
async def api_get_written_comm_catalog():
    return get_written_comm_catalog()


@router.get("/api/written-comm/scenarios")
async def api_get_written_comm_scenarios():
    return get_written_comm_catalog()


@router.get("/api/written-comm")
async def api_list_written_comm(ctx: StudioContext = Depends(get_ctx)):
    return {"sessions": ctx.store.list_written_comm_sessions()}


@router.post("/api/written-comm")
async def api_create_written_comm(
    req: WrittenCommCreateRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    try:
        return await create_written_comm_session(
            ctx.router,
            ctx.store,
            game=req.game,
            tier=req.tier,
            medium=req.medium,
            topology=req.topology,
            seed=req.seed,
            scenario_key=req.scenario_key,
        )
    except ValueError as exc:
        return sanitized_error(400, "INVALID_WRITTEN_COMM_AXIS", str(exc))


@router.get("/api/written-comm/{comm_id}")
async def api_get_written_comm(comm_id: str, ctx: StudioContext = Depends(get_ctx)):
    row = ctx.store.get_written_comm_session(comm_id)
    if not row:
        return sanitized_error(404, "WRITTEN_COMM_NOT_FOUND", "Written communication session not found.")
    return sanitize_written_comm_view(row)


@router.post("/api/written-comm/{comm_id}/step")
async def api_step_written_comm(
    comm_id: str,
    req: WrittenCommStepRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    async with ctx.get_resource_lock(f"comm:{comm_id}"):
        try:
            return await step_written_comm_session(
                ctx.router,
                ctx.store,
                comm_id=comm_id,
                message=req.message,
                delivery_mode=req.delivery_mode,
                audio_duration_sec=req.audio_duration_sec,
            )
        except KeyError as exc:
            return sanitized_error(404, "WRITTEN_COMM_NOT_FOUND", str(exc))
        except ValueError as exc:
            return sanitized_error(400, "INVALID_WRITTEN_COMM_STEP", str(exc))


@router.post("/api/written-comm/{comm_id}/tts")
async def api_tts_written_comm(
    comm_id: str,
    req: WrittenCommTTSRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    try:
        return await synthesize_written_comm_tts(
            ctx.store,
            comm_id=comm_id,
            turn=req.turn,
            text=req.text,
        )
    except KeyError as exc:
        return sanitized_error(404, "WRITTEN_COMM_NOT_FOUND", str(exc))


@router.post("/api/written-comm/{comm_id}/rewind")
async def api_rewind_written_comm(
    comm_id: str,
    req: WrittenCommRewindRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    async with ctx.get_resource_lock(f"comm:{comm_id}"):
        try:
            return await rewind_written_comm_session(
                ctx.store,
                comm_id=comm_id,
                to_turn=req.to_turn,
            )
        except KeyError as exc:
            return sanitized_error(404, "WRITTEN_COMM_NOT_FOUND", str(exc))
        except ValueError as exc:
            return sanitized_error(400, "INVALID_REWIND_TURN", str(exc))


@router.post("/api/written-comm/{comm_id}/reflect")
async def api_reflect_written_comm(
    comm_id: str,
    req: WrittenCommReflectRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    async with ctx.get_resource_lock(f"comm:{comm_id}"):
        try:
            return await submit_written_comm_reflection(
                ctx.router,
                ctx.store,
                comm_id=comm_id,
                counterpart_read=req.counterpart_read,
                resolution_read=req.resolution_read,
                own_intent=req.own_intent,
                skip=req.skip,
            )
        except KeyError as exc:
            return sanitized_error(404, "WRITTEN_COMM_NOT_FOUND", str(exc))
        except ValueError as exc:
            return sanitized_error(400, "INVALID_WRITTEN_COMM_REFLECT", str(exc))
