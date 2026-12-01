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
from backend.unconventional_command_cases import UNCONVENTIONAL_COMMAND_CASES

router = APIRouter()


class CaseCreateRequest(BaseModel):
    arena: str | None = None
    tier: int = 1


class CaseStepRequest(BaseModel):
    message: str = ""
    action: str = "message"


def _enrich_case_view_with_crucible_metadata(view: dict) -> dict:
    arena_slug = str(view.get("arena") or "")
    case_spec = UNCONVENTIONAL_COMMAND_CASES.get(arena_slug)
    if case_spec:
        view["ministerial_adversaries"] = case_spec.get("ministerial_adversaries") or []
        quant_spec = case_spec.get("quantitative_constraints_spec") or {}
        view["quantitative_invariants_guide"] = {
            "primary_unit": quant_spec.get("primary_unit") or "units",
            "required_invariant_labels": quant_spec.get("required_invariant_labels") or [],
            "conservation_law": quant_spec.get("conservation_law") or "Verify physical inflow vs. outflow capacity.",
        }
        hazards = case_spec.get("second_order_incentive_hazards") or []
        view["incentive_hazard_radar"] = [
            {
                "hazard_id": h.get("hazard_id"),
                "title": h.get("title") or h.get("hazard_id"),
                "mechanism": h.get("second_order_effect") or h.get("mechanism") or "",
            }
            for h in hazards
        ]
    return view


@router.get("/api/cases")
async def api_list_cases(ctx: StudioContext = Depends(get_ctx)):
    command_catalog = [
        {
            "arena": slug,
            "title": spec.get("title", slug),
            "tier": spec.get("tier", 3),
            "authority_role": (spec.get("command_brief") or {}).get("authority_role", "Incident Commander"),
            "mission_target": (spec.get("command_brief") or {}).get("mission_target", ""),
            "ministerial_adversaries": spec.get("ministerial_adversaries") or [],
        }
        for slug, spec in UNCONVENTIONAL_COMMAND_CASES.items()
    ]
    return {
        "arenas": list(CASE_ARENAS),
        "command_catalog": command_catalog,
        "cases": ctx.store.list_case_sessions(),
    }


@router.post("/api/cases")
async def api_create_case(req: CaseCreateRequest, ctx: StudioContext = Depends(get_ctx)):
    created = await create_case_session(
        ctx.router,
        ctx.store,
        arena=req.arena,
        tier=req.tier,
    )
    return _enrich_case_view_with_crucible_metadata(created)


@router.get("/api/cases/{case_id}")
async def api_get_case(case_id: str, ctx: StudioContext = Depends(get_ctx)):
    row = ctx.store.get_case_session(case_id)
    if not row:
        return sanitized_error(404, "CASE_NOT_FOUND", "Case session not found.")
    return _enrich_case_view_with_crucible_metadata(sanitize_case_view(row))


@router.post("/api/cases/{case_id}/step")
async def api_step_case(
    case_id: str,
    req: CaseStepRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    async with ctx.get_resource_lock(f"case:{case_id}"):
        try:
            updated = await step_case_session(
                ctx.router,
                ctx.store,
                case_id=case_id,
                message=req.message,
                action=req.action,
            )
            return _enrich_case_view_with_crucible_metadata(updated)
        except KeyError as exc:
            return sanitized_error(404, "CASE_NOT_FOUND", str(exc))
        except ValueError as exc:
            return sanitized_error(400, "INVALID_CASE_STEP", str(exc))
