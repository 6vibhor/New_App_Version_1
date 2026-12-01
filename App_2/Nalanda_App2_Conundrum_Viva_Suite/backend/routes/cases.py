"""Track 4 Unconventional Case Engine routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from backend.case_engine import (
    ARENAS as CASE_ARENAS,
    create_case_session,
    sanitize_case_view,
    step_case_session,
)
from backend.routes.deps import StudioContext, get_ctx, sanitized_error

router = APIRouter()


class CaseCreateRequest(BaseModel):
    arena: str | None = None
    tier: int = 1


class CaseStepRequest(BaseModel):
    message: str = ""
    action: str = "message"


@router.get("/api/cases")
async def api_list_cases(ctx: StudioContext = Depends(get_ctx)):
    return {"arenas": list(CASE_ARENAS), "cases": ctx.store.list_case_sessions()}


@router.post("/api/cases")
async def api_create_case(req: CaseCreateRequest, ctx: StudioContext = Depends(get_ctx)):
    return await create_case_session(
        ctx.router,
        ctx.store,
        arena=req.arena,
        tier=req.tier,
    )


@router.get("/api/cases/{case_id}")
async def api_get_case(case_id: str, ctx: StudioContext = Depends(get_ctx)):
    row = ctx.store.get_case_session(case_id)
    if not row:
        return sanitized_error(404, "CASE_NOT_FOUND", "Case session not found.")
    return sanitize_case_view(row)


@router.post("/api/cases/{case_id}/step")
async def api_step_case(
    case_id: str,
    req: CaseStepRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    async with ctx.get_resource_lock(f"case:{case_id}"):
        try:
            return await step_case_session(
                ctx.router,
                ctx.store,
                case_id=case_id,
                message=req.message,
                action=req.action,
            )
        except KeyError as exc:
            return sanitized_error(404, "CASE_NOT_FOUND", str(exc))
        except ValueError as exc:
            return sanitized_error(400, "INVALID_CASE_STEP", str(exc))
