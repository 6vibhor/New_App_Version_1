"""FastAPI routes for Model 3.0: 4-Game Strategy Suite, 4-Phase Progressive 30-Minute Onboarding, Tutorial Academy & 4-Key Parallel NVIDIA NIM Orchestrator (`mandala_strategy` / Track 6)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from backend.nalanda_progressive_30m_and_tutorial_academy import (
    PROGRESSIVE_30M_RAMP_SPEC,
    TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME,
    compute_guided_coach_preview,
    get_tutorial_academy_payload,
    resolve_progressive_30m_phase,
)
from backend.routes.deps import StudioContext, get_ctx, sanitized_error
from backend.strategy_engine import (
    VALID_GAME_IDS,
    branch_strategy_campaign,
    build_progressive_onboarding_state,
    commit_strategy_turn,
    create_new_strategy_campaign,
    get_nim_4key_status,
    get_strategy_campaign_view,
    get_strategy_catalog,
    get_strategy_rules,
    lock_ex_ante_model,
    normalize_game_id,
    orchestrate_4key_nim_parallel_turn,
    simulate_ghost_trajectory,
)

router = APIRouter()

_PRESET_ALIASES = {
    "progressive_30m": "progressive_30m",
    "30m_progressive": "progressive_30m",
    "30m": "progressive_30m",
    "apprentice": "progressive_30m",
    "apprentice_30m": "progressive_30m",
    "guided_30m": "progressive_30m",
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


class StrategyGuidedPreviewRequest(BaseModel):
    campaign_id: str | None = None
    game_id: str | None = "mandala_mandate"
    turn_index: int = 1
    node_id: str | None = None
    target_node_id: str | None = None
    cube_color: str = "amber"
    q_t: int = 3
    d_t0: int = 2
    d_t1: int = 1
    d_flow: int = 0
    d_thermo_raw: int = 0
    d_fifo: int = 0
    extra_context: dict[str, Any] | None = None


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
    """Return 4-game catalog, duration presets (including progressive_30m), 4 Orthogonal Axiom Deck catalogs, 5,760-world stats, scenarios, and saved campaigns."""
    cat = get_strategy_catalog(ctx.store)
    cat["total_causal_worlds"] = cat.get("total_orthogonal_worlds", 5760)
    return cat


@router.get("/api/strategy/rules")
async def api_strategy_rules(
    game_id: str | None = Query(default=None),
):
    """Return rules, 6-card interactive tutorial decks, 15 deliberate thinking skills, and 4-key NIM council specs."""
    return get_strategy_rules(game_id=game_id)


@router.get("/api/strategy/tutorials")
async def api_strategy_tutorials(
    game_id: str | None = Query(default=None),
):
    """Return the 6-chapter full-page interactive Tutorial Academy data and 4-phase progressive 30-minute ramp specification for all 4 games (or filtered by game_id)."""
    if game_id:
        norm_gid = normalize_game_id(game_id)
        return get_tutorial_academy_payload(norm_gid)
    return get_tutorial_academy_payload()


@router.get("/api/strategy/tutorials/{game_id}")
async def api_strategy_tutorial_by_game(game_id: str):
    """Return the 6-chapter full-page interactive Tutorial Academy and 4-phase progressive 30-minute ramp specification for a specific game."""
    norm_gid = normalize_game_id(game_id)
    if norm_gid not in TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME:
        return sanitized_error(404, "TUTORIAL_GAME_NOT_FOUND", f"Unknown strategy game_id: {game_id}")
    return get_tutorial_academy_payload(norm_gid)


@router.post("/api/strategy/guided-preview")
async def api_strategy_guided_preview(
    req: StrategyGuidedPreviewRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    """Compute exact deterministic Guided Coach inline causal delta preview for Phase 1..4 of progressive_30m onboarding."""
    payload = req or StrategyGuidedPreviewRequest()
    norm_gid = normalize_game_id(payload.game_id)
    default_node = (
        "P2"
        if norm_gid == "mandala_mandate"
        else ("S0" if norm_gid == "sovereign_clearinghouse" else ("U1" if norm_gid == "causal_panopticon" else "F1"))
    )
    eff_node = payload.node_id or payload.target_node_id or default_node
    eff_turn = max(1, int(payload.turn_index or 1))
    eff_q_t = int(payload.q_t)

    if payload.campaign_id:
        try:
            view = get_strategy_campaign_view(ctx.store, payload.campaign_id)
            norm_gid = normalize_game_id(view.get("game_id"))
            eff_turn = max(1, int(view.get("current_turn") or 0) + 1)
            pub_nodes = (view.get("public_state") or {}).get("nodes") or {}
            if eff_node in pub_nodes:
                col_key = "violet" if payload.cube_color == "crimson" else payload.cube_color
                eff_q_t = int((pub_nodes[eff_node].get("cubes") or {}).get(col_key, eff_q_t))
        except Exception:
            pass

    preview = compute_guided_coach_preview(
        game_id=norm_gid,
        turn_index=eff_turn,
        node_id=eff_node,
        cube_color=payload.cube_color,
        q_t=eff_q_t,
        d_t0=payload.d_t0,
        d_t1=payload.d_t1,
        d_flow=payload.d_flow,
        d_thermo_raw=payload.d_thermo_raw,
        d_fifo=payload.d_fifo,
        extra_context=payload.extra_context,
    )
    phase_info = resolve_progressive_30m_phase(eff_turn)
    phase_spec = PROGRESSIVE_30M_RAMP_SPEC[norm_gid]["phases"][phase_info["phase_key"]]
    return {
        **preview,
        "phase_index": phase_spec["phase_index"],
        "phase_title": phase_spec["phase_title"],
        "time_window_minutes": phase_spec["time_window_minutes"],
        "turn_window": phase_spec["turn_window"],
        "fog_of_war_active": phase_spec["phase_index"] >= 3,
        "only_primary_levers_required": phase_spec["phase_index"] == 1,
        "oncoming_mechanic_briefing": (
            phase_spec.get("oncoming_mechanic_briefing_turn_4")
            or phase_spec.get("oncoming_mechanic_briefing_turn_7")
        ),
    }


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
    raw_preset = payload.duration_preset or payload.horizon_preset or payload.horizon_mode or "progressive_30m"
    if payload.difficulty_tier and str(payload.difficulty_tier).lower() in ("progressive_30m", "apprentice", "guided_30m"):
        raw_preset = "progressive_30m"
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
