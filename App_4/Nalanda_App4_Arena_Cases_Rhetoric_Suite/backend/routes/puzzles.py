"""Track 3 Puzzle Armory routes (strict static-before-param ordering) with progression ramp & dynamic SVG diagram fallback."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel

from backend.puzzle_engine import (
    EPISTEMIC_ERROR_TAXONOMY,
    PROGRESSION_RAMP_TIERS,
    build_fallback_puzzle_diagram_svg,
    compute_non_repeating_progression_ramp,
    converse_on_puzzle,
    generate_socratic_clue,
    get_puzzle_detail_lazy,
    resolve_puzzle_image_path,
    reveal_puzzle_solution,
    sanitize_puzzle_summary,
    submit_puzzle_answer,
)
from backend.routes.deps import StudioContext, get_ctx, sanitized_error

router = APIRouter()


class PuzzleSubmitRequest(BaseModel):
    answer_expr: str = ""
    reasoning_text: str = ""
    handwritten_image_b64: str | None = None


class PuzzleRevealRequest(BaseModel):
    confirm: bool = False


class PuzzleChatRequest(BaseModel):
    message: str
    history: list[dict[str, str]] = []


@router.get("/api/puzzles")
async def api_list_puzzles(
    source_collection: str | None = None,
    status: str | None = None,
    q: str | None = None,
    progression_tier: str | None = None,
    limit: int = 80,
    ctx: StudioContext = Depends(get_ctx),
):
    rows = ctx.store.list_puzzles(
        source_collection=source_collection,
        status=status,
        q=q,
        limit=max(limit, 120),
    )
    summaries = [sanitize_puzzle_summary(r) for r in rows]
    if progression_tier and progression_tier.strip().lower() not in ("all", ""):
        req_tier = progression_tier.strip().lower()
        summaries = [
            p
            for p in summaries
            if str(p.get("progression_tier", "")).lower() == req_tier
            or str(p.get("difficulty_tier", "")).lower() == req_tier
        ]
    ramp = compute_non_repeating_progression_ramp(
        ctx.store,
        requested_tier=progression_tier if (progression_tier and progression_tier != "all") else None,
    )
    return {
        "puzzles": summaries[:limit],
        "progression_ramp": ramp,
        "progression_tiers": [dict(t) for t in PROGRESSION_RAMP_TIERS],
        "epistemic_error_taxonomy": dict(EPISTEMIC_ERROR_TAXONOMY),
    }


@router.get("/api/puzzles/progression-ramp")
async def api_puzzle_progression_ramp(
    requested_tier: str | None = None,
    preferred_domain: str | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return compute_non_repeating_progression_ramp(
        ctx.store,
        requested_tier=requested_tier,
        preferred_domain=preferred_domain,
    )


@router.get("/api/puzzles/match")
async def api_match_puzzles(unit_id: str, ctx: StudioContext = Depends(get_ctx)):
    rows = ctx.store.match_puzzles_for_unit(unit_id, limit=2)
    return {"unit_id": unit_id, "puzzles": [sanitize_puzzle_summary(r) for r in rows]}


@router.get("/api/puzzles/image")
async def api_puzzle_image(file: str, ctx: StudioContext = Depends(get_ctx)):
    try:
        img_path = resolve_puzzle_image_path(ctx.store, file, images_root=ctx.puzzle_images_dir)
        return FileResponse(img_path)
    except PermissionError as exc:
        return sanitized_error(403, "SPOILER_FIREWALL_BLOCKED", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_IMAGE_PATH", str(exc))
    except FileNotFoundError:
        svg_xml = build_fallback_puzzle_diagram_svg(ctx.store, file)
        return Response(content=svg_xml, media_type="image/svg+xml")


@router.get("/api/puzzles/{puzzle_id}")
async def api_get_puzzle(puzzle_id: str, ctx: StudioContext = Depends(get_ctx)):
    try:
        return await get_puzzle_detail_lazy(ctx.router, ctx.store, puzzle_id)
    except KeyError:
        return sanitized_error(404, "PUZZLE_NOT_FOUND", "Puzzle not found.")


@router.post("/api/puzzles/{puzzle_id}/clue")
async def api_puzzle_clue(puzzle_id: str, ctx: StudioContext = Depends(get_ctx)):
    try:
        return await generate_socratic_clue(ctx.router, ctx.store, puzzle_id)
    except KeyError as exc:
        return sanitized_error(404, "PUZZLE_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "CLUE_CAP_REACHED", str(exc))


@router.post("/api/puzzles/{puzzle_id}/submit")
async def api_puzzle_submit(
    puzzle_id: str,
    req: PuzzleSubmitRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    try:
        return await submit_puzzle_answer(
            ctx.router,
            ctx.store,
            puzzle_id=puzzle_id,
            answer_expr=req.answer_expr,
            reasoning_text=req.reasoning_text,
            handwritten_image_b64=req.handwritten_image_b64,
        )
    except KeyError as exc:
        return sanitized_error(404, "PUZZLE_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_PUZZLE_SUBMISSION", str(exc))
    except RuntimeError as exc:
        return sanitized_error(503, "MODEL_UNAVAILABLE", str(exc))


@router.post("/api/puzzles/{puzzle_id}/reveal")
async def api_puzzle_reveal(
    puzzle_id: str,
    req: PuzzleRevealRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    try:
        return await reveal_puzzle_solution(
            ctx.store,
            puzzle_id=puzzle_id,
            confirm=req.confirm,
        )
    except KeyError as exc:
        return sanitized_error(404, "PUZZLE_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "CONFIRMATION_REQUIRED", str(exc))


@router.post("/api/puzzles/{puzzle_id}/chat")
async def api_puzzle_chat(
    puzzle_id: str,
    req: PuzzleChatRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    try:
        return await converse_on_puzzle(
            ctx.router,
            ctx.store,
            puzzle_id=puzzle_id,
            message=req.message,
            history=req.history,
        )
    except KeyError as exc:
        return sanitized_error(404, "PUZZLE_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_PUZZLE_CHAT", str(exc))
