"""FastAPI routes for Model 3.0: 4-Game Strategy Suite & 4-Key Parallel NVIDIA NIM Orchestrator (`mandala_strategy` / Track 6)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from backend.routes.deps import StudioContext, get_ctx, sanitized_error
from backend.strategy_engine import (
    branch_strategy_campaign,
    commit_strategy_turn,
    create_new_strategy_campaign,
    get_nim_4key_status,
    get_strategy_campaign_view,
    get_strategy_catalog,
    get_strategy_rules,
    lock_ex_ante_model,
    orchestrate_4key_nim_parallel_turn,
    simulate_ghost_trajectory,
)

router = APIRouter()

_PRESET_ALIASES = {
    "1h_tactical_blitz": "1h_tactical",
    "1h_tactical": "1h_tactical",
    "1h": "1h_tactical",
    "6h_operational": "6h_operational",
    "6h": "6h_operational",
    "3d_strategic_war": "3d_campaign",
    "3d_campaign": "3d_campaign",
    "3d": "3d_campaign",
    "7d_grand_mandate": "7d_grand",
    "7d_grand": "7d_grand",
    "7d": "7d_grand",
}

_MODE_ALIASES = {
    "A": "MODE_A_TACTICAL_VECTOR",
    "B": "MODE_B_TABLEAU_WELD",
    "C": "MODE_C_POLYHEDRON_PIVOT",
    "mode_a": "MODE_A_TACTICAL_VECTOR",
    "mode_b": "MODE_B_TABLEAU_WELD",
    "mode_c": "MODE_C_POLYHEDRON_PIVOT",
    "MODE_A_TACTICAL_VECTOR": "MODE_A_TACTICAL_VECTOR",
    "MODE_B_TABLEAU_WELD": "MODE_B_TABLEAU_WELD",
    "MODE_C_POLYHEDRON_PIVOT": "MODE_C_POLYHEDRON_PIVOT",
}


class StrategyCreateCampaignRequest(BaseModel):
    game_id: str | None = None
    scenario_id: str | None = None
    title: str | None = None
    duration_preset: str | None = None
    horizon_preset: str | None = None
    horizon_mode: str | None = None
    difficulty_tier: str | None = None
    session_index: int | None = None
    session_number: int | None = None
    rng_seed: int | str | None = None
    seed: int | str | None = None
    prior_dominant_strategy: str | None = None
    anti_heuristic_counter_seed: bool | None = None
    anti_heuristic_counter_seeded: bool | None = None


class StrategySimulateGhostRequest(BaseModel):
    wired_model: dict[str, Any] | None = None
    candidate_card_id: str | None = None
    card_id: str | None = None
    mode: str = "MODE_A_TACTICAL_VECTOR"
    target_node_id: str | None = None
    target_edge_id: str | None = None
    target_faction_id: str | None = None
    tableau_slot: int | None = None
    slot1_d1_axiom_id: str | None = None
    slot2_d2_axiom_id: str | None = None
    slot3_faction_id: str | None = None
    slot3_predicted_level_k: int | None = None
    slot3_predicted_target_node: str | None = None


class StrategyLockModelRequest(BaseModel):
    slot_1_spatial_law_id: str | None = None
    slot1_spatial_law_id: str | None = None
    slot1_d1_axiom_id: str | None = None
    slot_2_thermo_law_id: str | None = None
    slot2_thermo_law_id: str | None = None
    slot2_d2_axiom_id: str | None = None
    slot_3_faction_prediction: dict[str, Any] | None = None
    slot3_faction_prediction: dict[str, Any] | None = None
    slot3_faction_id: str | None = None
    slot3_predicted_level_k: int | None = None
    slot3_predicted_target_node: str | None = None
    white_prediction_cube: dict[str, Any] | None = None
    white_prediction_lock: dict[str, Any] | None = None
    obsidian_falsifier_cube: dict[str, Any] | None = None
    obsidian_falsifier_lock: dict[str, Any] | None = None
    wired_model: dict[str, Any] | None = None
    card_id: str | None = None
    mode: str | None = None
    target_node_id: str | None = None
    target_edge_id: str | None = None


class StrategyCommitTurnRequest(BaseModel):
    card_id: str | None = None
    mode: str = "MODE_A_TACTICAL_VECTOR"
    target_node_id: str | None = None
    target_edge_id: str | None = None
    target_faction_id: str | None = None
    tableau_slot_index: int | None = None
    tableau_slot: int | None = None
    wired_model: dict[str, Any] | None = None
    ex_ante_model: dict[str, Any] | None = None


class StrategyBranchRequest(BaseModel):
    snapshot_id: str | None = None
    to_turn: int | None = None
    new_branch_name: str | None = None
    branch_label: str | None = None


class StrategyNimCouncilRequest(BaseModel):
    live_network: bool = False


def _parse_seed_int(raw_seed: int | str | None) -> int | None:
    if raw_seed is None:
        return None
    if isinstance(raw_seed, int):
        return raw_seed
    s = str(raw_seed).strip()
    if not s:
        return None
    if s.lstrip("-").isdigit():
        return int(s)
    return abs(hash(s)) % 100_000_000


@router.get("/api/strategy/catalog")
async def api_strategy_catalog(ctx: StudioContext = Depends(get_ctx)):
    """Return 4-game catalog, duration presets, 4 Orthogonal Axiom Deck catalogs, 5,760-world stats, scenarios, and saved campaigns."""
    cat = get_strategy_catalog(ctx.store)
    cat["total_causal_worlds"] = cat.get("total_orthogonal_worlds", 5760)
    return cat


@router.get("/api/strategy/rules")
async def api_strategy_rules(
    game_id: str | None = Query(default=None),
):
    """Return rules, 6-card interactive tutorial decks, 15 deliberate thinking skills, and 4-key NIM council specs."""
    return get_strategy_rules(game_id=game_id)


@router.get("/api/strategy/nim-status")
async def api_strategy_nim_status():
    """Return 4-Key Parallel NVIDIA NIM Multi-Agent Orchestrator status and model routing matrix."""
    return get_nim_4key_status()


@router.post("/api/strategy/campaigns")
async def api_strategy_create_campaign(
    req: StrategyCreateCampaignRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    """Create a new campaign across any of the 4 games ('mandala_mandate', 'sovereign_clearinghouse', 'causal_panopticon', 'chronos_reactor')."""
    payload = req or StrategyCreateCampaignRequest()
    raw_preset = payload.duration_preset or payload.horizon_preset or payload.horizon_mode or "1h_tactical"
    norm_preset = _PRESET_ALIASES.get(raw_preset, "1h_tactical")
    sess_idx = payload.session_index or payload.session_number or 1
    counter_seed = (
        payload.anti_heuristic_counter_seed
        if payload.anti_heuristic_counter_seed is not None
        else (payload.anti_heuristic_counter_seeded if payload.anti_heuristic_counter_seeded is not None else True)
    )
    seed_int = _parse_seed_int(payload.rng_seed if payload.rng_seed is not None else payload.seed)
    try:
        return await create_new_strategy_campaign(
            store=ctx.store,
            game_id=payload.game_id,
            scenario_id=payload.scenario_id,
            title=payload.title,
            duration_preset=norm_preset,
            session_index=max(1, int(sess_idx)),
            rng_seed=seed_int,
            difficulty_tier=payload.difficulty_tier,
            prior_dominant_strategy=payload.prior_dominant_strategy,
            anti_heuristic_counter_seed=bool(counter_seed),
        )
    except Exception as exc:
        return sanitized_error(400, "STRATEGY_CREATE_FAILED", str(exc))


async def _handle_get_campaign(campaign_id: str, ctx: StudioContext):
    try:
        return get_strategy_campaign_view(ctx.store, campaign_id)
    except KeyError as exc:
        return sanitized_error(404, "STRATEGY_CAMPAIGN_NOT_FOUND", str(exc))


async def _handle_simulate_ghost(
    campaign_id: str,
    req: StrategySimulateGhostRequest | None,
    ctx: StudioContext,
):
    payload = req or StrategySimulateGhostRequest()
    wired = dict(payload.wired_model or {})
    if payload.slot1_d1_axiom_id:
        wired["slot_1_spatial_law_id"] = payload.slot1_d1_axiom_id
    if payload.slot2_d2_axiom_id:
        wired["slot_2_thermo_law_id"] = payload.slot2_d2_axiom_id
    if payload.slot3_faction_id:
        wired["slot_3_faction_prediction"] = {
            "faction_id": payload.slot3_faction_id,
            "cognitive_level_k": payload.slot3_predicted_level_k or 2,
            "target_node_id": payload.slot3_predicted_target_node or "P2",
        }
    eff_card = payload.candidate_card_id or payload.card_id
    eff_mode = _MODE_ALIASES.get(payload.mode, payload.mode)
    try:
        res = simulate_ghost_trajectory(
            store=ctx.store,
            campaign_id=campaign_id,
            wired_model=wired or None,
            candidate_card_id=eff_card,
            mode=eff_mode,
            target_node_id=payload.target_node_id,
            target_edge_id=payload.target_edge_id,
        )
        res["ghost_overlay"] = dict(res.get("ghost_trajectory") or {})
        return res
    except KeyError as exc:
        return sanitized_error(404, "STRATEGY_CAMPAIGN_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "STRATEGY_GHOST_INVALID", str(exc))


async def _handle_lock_model(
    campaign_id: str,
    req: StrategyLockModelRequest | None,
    ctx: StudioContext,
):
    payload = req or StrategyLockModelRequest()
    merged_model: dict[str, Any] = {}
    if payload.wired_model and isinstance(payload.wired_model, dict):
        merged_model.update(payload.wired_model)
    s1 = payload.slot_1_spatial_law_id or payload.slot1_spatial_law_id or payload.slot1_d1_axiom_id
    if s1:
        merged_model["slot_1_spatial_law_id"] = s1
    s2 = payload.slot_2_thermo_law_id or payload.slot2_thermo_law_id or payload.slot2_d2_axiom_id
    if s2:
        merged_model["slot_2_thermo_law_id"] = s2
    s3 = payload.slot_3_faction_prediction or payload.slot3_faction_prediction
    if s3:
        merged_model["slot_3_faction_prediction"] = s3
    elif payload.slot3_faction_id:
        merged_model["slot_3_faction_prediction"] = {
            "faction_id": payload.slot3_faction_id,
            "cognitive_level_k": payload.slot3_predicted_level_k or 2,
            "target_node_id": payload.slot3_predicted_target_node or "P2",
        }
    w_cube = payload.white_prediction_cube or payload.white_prediction_lock
    if w_cube:
        merged_model["white_prediction_cube"] = {
            "target_node": w_cube.get("target_node") or w_cube.get("target_node_id") or "P2",
            "cube_color": w_cube.get("cube_color") or "amber",
            "predicted_value": w_cube.get("predicted_value")
            if w_cube.get("predicted_value") is not None
            else w_cube.get("predicted_t1_count", w_cube.get("predicted_count", 2)),
            "confidence_pct": w_cube.get("confidence_pct", 80),
        }
    o_cube = payload.obsidian_falsifier_cube or payload.obsidian_falsifier_lock
    if o_cube:
        merged_model["obsidian_falsifier_cube"] = {
            "trigger_node": o_cube.get("trigger_node") or o_cube.get("trigger_node_id") or "P2",
            "cube_color": o_cube.get("cube_color") or "crimson",
            "threshold": o_cube.get("threshold")
            if o_cube.get("threshold") is not None
            else o_cube.get("threshold_ge", 2),
            "comparator": o_cube.get("comparator", ">="),
            "amputate_tableau_slot": o_cube.get("amputate_tableau_slot", 1),
            "armed": o_cube.get("armed", True),
        }
    try:
        return await lock_ex_ante_model(
            store=ctx.store,
            campaign_id=campaign_id,
            wired_model=merged_model,
        )
    except KeyError as exc:
        return sanitized_error(404, "STRATEGY_CAMPAIGN_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "STRATEGY_LOCK_INVALID", str(exc))


async def _handle_commit_turn(
    campaign_id: str,
    req: StrategyCommitTurnRequest | None,
    ctx: StudioContext,
):
    payload = req or StrategyCommitTurnRequest()
    eff_mode = _MODE_ALIASES.get(payload.mode, payload.mode)
    eff_slot = payload.tableau_slot_index or payload.tableau_slot or 1
    eff_wired = payload.wired_model or payload.ex_ante_model
    try:
        return await commit_strategy_turn(
            store=ctx.store,
            router=ctx.router,
            campaign_id=campaign_id,
            card_id=payload.card_id,
            mode=eff_mode,
            target_node_id=payload.target_node_id,
            target_edge_id=payload.target_edge_id,
            target_faction_id=payload.target_faction_id,
            tableau_slot_index=max(1, min(3, int(eff_slot))),
            inline_wired_model=eff_wired,
        )
    except KeyError as exc:
        return sanitized_error(404, "STRATEGY_CAMPAIGN_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "STRATEGY_COMMIT_INVALID", str(exc))


async def _handle_branch(
    campaign_id: str,
    req: StrategyBranchRequest | None,
    ctx: StudioContext,
):
    payload = req or StrategyBranchRequest()
    eff_name = payload.new_branch_name or payload.branch_label
    try:
        return await branch_strategy_campaign(
            store=ctx.store,
            campaign_id=campaign_id,
            snapshot_id=payload.snapshot_id,
            to_turn=payload.to_turn,
            new_branch_name=eff_name,
        )
    except KeyError as exc:
        return sanitized_error(404, "STRATEGY_SNAPSHOT_OR_CAMPAIGN_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "STRATEGY_BRANCH_INVALID", str(exc))


async def _handle_nim_council(
    campaign_id: str,
    req: StrategyNimCouncilRequest | None,
    ctx: StudioContext,
):
    payload = req or StrategyNimCouncilRequest()
    try:
        view = get_strategy_campaign_view(ctx.store, campaign_id)
        return orchestrate_4key_nim_parallel_turn(
            game_id=view.get("game_id", "mandala_mandate"),
            turn_index=int(view.get("current_turn") or 0),
            public_state=view.get("public_state") or {},
            model_tray=view.get("model_tray") or {},
            live_network=bool(payload.live_network),
        )
    except KeyError as exc:
        return sanitized_error(404, "STRATEGY_CAMPAIGN_NOT_FOUND", str(exc))


# ── Canonical `/api/strategy/campaigns/{campaign_id}/*` paths ──────────────

@router.get("/api/strategy/campaigns/{campaign_id}")
async def api_strategy_campaigns_get(campaign_id: str, ctx: StudioContext = Depends(get_ctx)):
    return await _handle_get_campaign(campaign_id, ctx)


@router.post("/api/strategy/campaigns/{campaign_id}/simulate-ghost")
async def api_strategy_campaigns_simulate_ghost(
    campaign_id: str,
    req: StrategySimulateGhostRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return await _handle_simulate_ghost(campaign_id, req, ctx)


@router.post("/api/strategy/campaigns/{campaign_id}/lock-model")
async def api_strategy_campaigns_lock_model(
    campaign_id: str,
    req: StrategyLockModelRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return await _handle_lock_model(campaign_id, req, ctx)


@router.post("/api/strategy/campaigns/{campaign_id}/commit-turn")
async def api_strategy_campaigns_commit_turn(
    campaign_id: str,
    req: StrategyCommitTurnRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return await _handle_commit_turn(campaign_id, req, ctx)


@router.post("/api/strategy/campaigns/{campaign_id}/branch")
async def api_strategy_campaigns_branch(
    campaign_id: str,
    req: StrategyBranchRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return await _handle_branch(campaign_id, req, ctx)


@router.get("/api/strategy/campaigns/{campaign_id}/nim-council")
@router.post("/api/strategy/campaigns/{campaign_id}/nim-council")
async def api_strategy_campaigns_nim_council(
    campaign_id: str,
    req: StrategyNimCouncilRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return await _handle_nim_council(campaign_id, req, ctx)


# ── Legacy & Short `/api/strategy/{campaign_id}/*` paths ───────────────────

@router.get("/api/strategy/{campaign_id}")
async def api_strategy_get_campaign(campaign_id: str, ctx: StudioContext = Depends(get_ctx)):
    return await _handle_get_campaign(campaign_id, ctx)


@router.post("/api/strategy/{campaign_id}/simulate-ghost")
async def api_strategy_simulate_ghost(
    campaign_id: str,
    req: StrategySimulateGhostRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return await _handle_simulate_ghost(campaign_id, req, ctx)


@router.post("/api/strategy/{campaign_id}/lock-model")
async def api_strategy_lock_model(
    campaign_id: str,
    req: StrategyLockModelRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return await _handle_lock_model(campaign_id, req, ctx)


@router.post("/api/strategy/{campaign_id}/commit-turn")
async def api_strategy_commit_turn(
    campaign_id: str,
    req: StrategyCommitTurnRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return await _handle_commit_turn(campaign_id, req, ctx)


@router.post("/api/strategy/{campaign_id}/branch")
async def api_strategy_branch(
    campaign_id: str,
    req: StrategyBranchRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return await _handle_branch(campaign_id, req, ctx)


@router.get("/api/strategy/{campaign_id}/nim-council")
@router.post("/api/strategy/{campaign_id}/nim-council")
async def api_strategy_nim_council(
    campaign_id: str,
    req: StrategyNimCouncilRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    return await _handle_nim_council(campaign_id, req, ctx)
