"""FastAPI routes for the Unified Master Track (`master_conundrum_viva` — Master Guiding-Hand Conundrum & Viva Voce Studio)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from backend.master_conundrum_engine import (
    get_master_conundrum_catalog,
    get_master_conundrum_session_view,
    process_master_conundrum_turn,
    process_master_viva_defense_turn,
    start_master_conundrum_session,
    stop_and_upload_master_thesis,
)
from backend.routes.deps import StudioContext, get_ctx, sanitized_error

router = APIRouter()


class MasterConundrumStartRequest(BaseModel):
    conundrum_id: str | None = None
    custom_title: str | None = None
    custom_prompt: str | None = None
    custom_angle: str | None = None


class MasterConundrumTurnRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=15000)
    client_turn_id: str | None = None
    locked_pillars: list[dict[str, Any]] | None = None
    thesis_bricks: list[dict[str, Any]] | None = None
    pruned_branch_note: str | None = None


class MasterConundrumStopUploadThesisRequest(BaseModel):
    thesis_markdown: str = Field(..., min_length=20, max_length=120000)
    filename: str = "submitted_thesis.md"
    falsifier_statement: str = ""
    locked_pillars: list[dict[str, Any]] | None = None
    thesis_bricks: list[dict[str, Any]] | None = None


class MasterConundrumDefendRequest(BaseModel):
    rebuttal_message: str = Field(..., min_length=1, max_length=25000)
    round_code: str | None = None
    finalize_now: bool = False


@router.get("/api/master-conundrum/catalog")
async def api_master_conundrum_catalog(ctx: StudioContext = Depends(get_ctx)):
    """Return the seed catalog of 18-Axis Goldmine Conundrums and the 35-Node Universal Codex Taxonomy."""
    return {
        "conundrums": get_master_conundrum_catalog(),
        "codex_taxonomy": ctx.store.get_codex_taxonomy(),
    }


@router.post("/api/master-conundrum/start")
async def api_master_conundrum_start(
    req: MasterConundrumStartRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    """Launch a seeded or custom Goldmine Conundrum with 70/30 Starter Knowledge Pack, 35-Node Codex mapping, and Guiding-Hand Reading Pointers."""
    payload = req or MasterConundrumStartRequest()
    try:
        return await start_master_conundrum_session(
            router=ctx.router,
            store=ctx.store,
            rag=ctx.rag,
            conundrum_id=payload.conundrum_id,
            custom_title=payload.custom_title,
            custom_prompt=payload.custom_prompt,
            custom_angle=payload.custom_angle,
        )
    except Exception as exc:
        return sanitized_error(400, "MASTER_START_FAILED", str(exc))


@router.get("/api/master-conundrum/{session_id}")
async def api_master_conundrum_get(
    session_id: str,
    ctx: StudioContext = Depends(get_ctx),
):
    """Fetch complete 3-Pane IDE state for an active or completed Master Conundrum & Viva Voce session."""
    try:
        return get_master_conundrum_session_view(ctx.store, session_id)
    except KeyError as exc:
        return sanitized_error(404, "MASTER_SESSION_NOT_FOUND", str(exc))


@router.post("/api/master-conundrum/{session_id}/turn")
async def api_master_conundrum_turn(
    session_id: str,
    req: MasterConundrumTurnRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    """Unbounded (1..200+ turns) bidirectional inquiry turn handler with O(1) 5-turn compaction and Open-Box Delta-RAG."""
    try:
        return await process_master_conundrum_turn(
            router=ctx.router,
            store=ctx.store,
            rag=ctx.rag,
            session_id=session_id,
            message=req.message,
            client_turn_id=req.client_turn_id,
            locked_pillars_update=req.locked_pillars,
            thesis_bricks_update=req.thesis_bricks,
            pruned_branch_note=req.pruned_branch_note,
        )
    except KeyError as exc:
        return sanitized_error(404, "MASTER_SESSION_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_MASTER_TURN", str(exc))


@router.post("/api/master-conundrum/{session_id}/stop-and-upload-thesis")
async def api_master_conundrum_stop_and_upload_thesis(
    session_id: str,
    req: MasterConundrumStopUploadThesisRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    """Triggered when the user presses [STOP & UPLOAD THESIS] at any turn t in [1, infinity)."""
    try:
        return await stop_and_upload_master_thesis(
            router=ctx.router,
            store=ctx.store,
            session_id=session_id,
            thesis_markdown=req.thesis_markdown,
            filename=req.filename,
            falsifier_statement=req.falsifier_statement,
            locked_pillars=req.locked_pillars,
            thesis_bricks=req.thesis_bricks,
        )
    except KeyError as exc:
        return sanitized_error(404, "MASTER_SESSION_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_THESIS_SUBMISSION", str(exc))


@router.post("/api/master-conundrum/{session_id}/defend")
async def api_master_conundrum_defend(
    session_id: str,
    req: MasterConundrumDefendRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    """Process each Viva Voce defense round (D01..D05) and execute the 100-Point Cold-Grader Diagnostic Rubric."""
    try:
        return await process_master_viva_defense_turn(
            router=ctx.router,
            store=ctx.store,
            session_id=session_id,
            rebuttal_message=req.rebuttal_message,
            round_code=req.round_code,
            finalize_now=req.finalize_now,
        )
    except KeyError as exc:
        return sanitized_error(404, "MASTER_SESSION_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_DEFENSE_TURN", str(exc))
