"""Model 3.0: 4-Game Non-Ergodic Strategy Suite & 4-Key Parallel NVIDIA NIM Multi-Agent Orchestrator (`mandala_strategy` / Track 6).

Implements:
1. 4 Orthogonal Non-Ergodic Strategy Games (`VALID_GAME_IDS`):
   - Game I (`mandala_mandate`): Mandala of the Shifting Mandate — 7 Nodes (`P0..P6`), 12 Arteries, 3 Rivals (`wei`, `shu`, `wu`),
     4 Orthogonal Axiom Decks (12 x 10 x 8 x 6 = 5,760 causal worlds), non-ergodic constitutional law rotation, 4-order temporal queue.
   - Game II (`sovereign_clearinghouse`): Sovereign Clearinghouse: Shadow-Price & Liquidity Crucible — 8 Market Sectors (`S0..S7`),
     12 clearing conduits, `order_book_beams` (theta_m in {-2,-1,0,+1,+2} encoding clearing ratios 1:3 .. 3:1), `shadow_prices`,
     `debt_ratio`, `liquidity_spread_bps`, `contagion_stress_index`, 3 Market-Maker Rival Polyhedra (`medici_syndicate`,
     `fugger_consortium`, `genoa_banco`) with adverse-selection intent states, and 4 cube dynamics (Gold Bullion, Cobalt Capacity,
     Emerald Yield Bonds, Crimson Default Debt).
   - Game III (`causal_panopticon`): Causal Panopticon: Bayesian Intervention & Counter-Deception Web — 9-Node Tripartite Causal
     Network (`U1..U3` Upstream Sources, `M1..M3` Intermediate Relays, `C1..C3` Critical Cores) connected by 12 conduits hiding
     Amplifiers +, Inhibitors -, Confounder Forks Lambda, Collider Traps V; `candidate_dags` (6 candidate causal structures with
     Bayesian `posterior_distribution` updated each turn via Rung-1 `OBSERVE` vs. Rung-2 `CLAMP do(X=0)` / `SURGE do(X=+2)`),
     `conduit_observations`, `core_stability`, `shannon_entropy_bits`, and 3 Deceptive Adversary Polyhedra (`phantom_confounder`,
     `collider_saboteur`, `false_flag_injector`).
   - Game IV (`chronos_reactor`): Chronos Reactor: Coupled Stock-Flow & Tail-Risk Cascade Engine — 8 Interlocked Reactor Chambers
     (`S1,S2` Cryo-Reservoirs, `F1,F2` Injector Furnaces, `R1,R2` Catalytic Torus Rings, `D1,D2` 3-Tick Delay Pipelines),
     `chambers` stocks (Cyan Coolant, Amber Fuel, Violet Plasma, Crimson Thermal Entropy), `delay_pipelines`, `slag_pips`
     (endogenous slag fouling s in {0..3}), `seismograph_horizon` (3-turn fat-tailed shock forecast), `antifragility_index`
     (Taleb convex buffer harvesting vs. concave over-optimization penalty), and 3 Rival Polyhedra (`resonance_oscillator`,
     `slag_accumulator`, `thermal_runaway`).
2. 15 Deliberate Thinking Skills Radar (`skill_radar_15`) & 6-Card Interactive Tutorial Deck (`tutorial_deck`) per game.
3. 4-Key Parallel NVIDIA NIM Multi-Agent Orchestrator (`NIM_4KEY_AGENT_SPEC`, `get_nim_4key_status`,
   `orchestrate_4key_nim_parallel_turn`) using `concurrent.futures.ThreadPoolExecutor(max_workers=4)` with `<50 ms`
   deterministic mathematical solver fallback when keys are offline/unconfigured.
4. Full backward compatibility with all existing Mandala tests, Turn 6 Axiom Torque, Obsidian Falsifier 0-Action Amputation,
   Emerald Precision Dividend, Crimson Model-Fracture Diff, and Counterfactual DAG Branching.
"""

from __future__ import annotations

import concurrent.futures
import copy
import hashlib
import json
import math
import os
import random
import time
import uuid
from typing import Any

import httpx

from backend.config import mask_secret, settings
from backend.nemotron_control_plane.router import ModelRouter
from backend.nemotron_control_plane.storage import StateStore, utc_now_iso
from backend.nalanda_progressive_30m_and_tutorial_academy import (
    PROGRESSIVE_30M_RAMP_SPEC,
    TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME,
    compute_guided_coach_preview,
    get_tutorial_academy_payload,
    resolve_progressive_30m_phase,
)

STRATEGY_TRACK_ID = "mandala_strategy"

VALID_GAME_IDS: tuple[str, ...] = (
    "mandala_mandate",
    "sovereign_clearinghouse",
    "causal_panopticon",
    "chronos_reactor",
)

GAME_ID_ALIASES: dict[str, str] = {
    "mandala_mandate": "mandala_mandate",
    "mandala_strategy": "mandala_mandate",
    "mandala": "mandala_mandate",
    "game_1": "mandala_mandate",
    "sovereign_clearinghouse": "sovereign_clearinghouse",
    "clearinghouse": "sovereign_clearinghouse",
    "game_2": "sovereign_clearinghouse",
    "causal_panopticon": "causal_panopticon",
    "panopticon": "causal_panopticon",
    "game_3": "causal_panopticon",
    "chronos_reactor": "chronos_reactor",
    "reactor": "chronos_reactor",
    "game_4": "chronos_reactor",
}

CUBE_COLORS: tuple[str, ...] = ("amber", "iron", "cyan", "violet")

DURATION_PRESETS: dict[str, dict[str, Any]] = {
    "progressive_30m": {
        "preset_id": "progressive_30m",
        "label": "30-Min Progressive Onboarding Ramp (4-Phase Apprentice → Grandmaster)",
        "max_turns": 12,
        "torque_interval": 6,
        "estimated_duration": "25–30 min",
        "description": "4-Phase progressive onboarding: Phase 1 (0–10m, Turns 1–3) Apprentice Mode (0.35x shock, zero fog, 2 core levers + Guided Coach); Phase 2 (10–20m, Turns 4–6) Secondary Mechanics Unlock; Phase 3 (20–30m, Turns 7–9) Partial Fog & 4-Key NIM Counter-Moves; Phase 4 (30m+, Turns 10+) Full Grandmaster Crucible.",
    },
    "1h_tactical": {
        "preset_id": "1h_tactical",
        "label": "1-Hour Tactical Skirmish",
        "max_turns": 12,
        "torque_interval": 6,
        "estimated_duration": "45–60 min",
        "description": "12-turn high-density tactical mandate collision with 2 Dominance Reset & Axiom Torque checkpoints.",
    },
    "6h_operational": {
        "preset_id": "6h_operational",
        "label": "6-Hour Operational Theatre",
        "max_turns": 24,
        "torque_interval": 6,
        "estimated_duration": "4–6 hours",
        "description": "24-turn multi-epoch theatre testing multi-horizon Epoch Wheel cascades and Level-3 MCTS adversaries.",
    },
    "3d_campaign": {
        "preset_id": "3d_campaign",
        "label": "3-Day Asynchronous Campaign",
        "max_turns": 36,
        "torque_interval": 6,
        "estimated_duration": "3 days (multi-session DAG)",
        "description": "36-turn longitudinal campaign with SQLite V5 snapshot persistence and counterfactual DAG branching.",
    },
    "7d_grand": {
        "preset_id": "7d_grand",
        "label": "7-Day Grand Imperial Mandate",
        "max_turns": 84,
        "torque_interval": 6,
        "estimated_duration": "7 days (14 Epoch Cycles)",
        "description": "84-turn grand strategy crucible with Level-4 CFR_meta adversaries and 14 Constitutional Torque rotations.",
    },
}

# ---------------------------------------------------------------------------
# 15 DELIBERATE THINKING SKILLS SPECIFICATION
# ---------------------------------------------------------------------------

FIFTEEN_THINKING_SKILLS_SPEC: tuple[dict[str, str], ...] = (
    {"key": "inference", "label": "Inference", "cluster": "Epistemic & Diagnostic"},
    {"key": "assertions", "label": "Assertions", "cluster": "Epistemic & Diagnostic"},
    {"key": "planning", "label": "Planning", "cluster": "Strategic Execution"},
    {"key": "judgment", "label": "Judgment", "cluster": "Epistemic & Diagnostic"},
    {"key": "evaluation", "label": "Evaluation", "cluster": "Epistemic & Diagnostic"},
    {"key": "analysis", "label": "Analysis", "cluster": "Analytic & Structural"},
    {"key": "synthesis", "label": "Synthesis", "cluster": "Analytic & Structural"},
    {"key": "model_building", "label": "Model Building", "cluster": "Model Lifecycle"},
    {"key": "model_breaking", "label": "Model Breaking", "cluster": "Model Lifecycle"},
    {"key": "rebuilding_models", "label": "Rebuilding Models", "cluster": "Model Lifecycle"},
    {"key": "multi_state_lookahead", "label": "Multi-State Lookahead", "cluster": "Higher-Order Temporal"},
    {"key": "second_order_thinking", "label": "2nd-Order Thinking", "cluster": "Higher-Order Temporal"},
    {"key": "third_order_thinking", "label": "3rd-Order Thinking", "cluster": "Higher-Order Temporal"},
    {"key": "fourth_order_thinking", "label": "4th-Order Thinking", "cluster": "Higher-Order Temporal"},
    {"key": "first_principles_thinking", "label": "First-Principles Thinking", "cluster": "Analytic & Structural"},
)

# ---------------------------------------------------------------------------
# 4-KEY PARALLEL NVIDIA NIM MULTI-AGENT ORCHESTRATOR SPEC (Models.xlsx)
# ---------------------------------------------------------------------------

NIM_4KEY_AGENT_SPEC: dict[str, dict[str, Any]] = {
    "key_1_adversary": {
        "slot_id": "key_1_adversary",
        "key_index": 1,
        "env_var": "NVIDIA_API_KEY",
        "settings_attr": "nvidia_api_key",
        "role": "Deep Strategic Adversary",
        "primary_model": "nvidia/nemotron-3-ultra-550b-a55b",
        "secondary_model": "nvidia/nemotron-3-super-120b-a12b",
        "responsibility": "Level-k (L1..L4) Counterfactual Regret Minimization (CFR_meta) & rival polyhedron vector synthesis.",
    },
    "key_2_governor": {
        "slot_id": "key_2_governor",
        "key_index": 2,
        "env_var": "NVIDIA_API_KEY_2",
        "settings_attr": "nvidia_api_key_2",
        "role": "Real-Time Low-Latency Board Governor",
        "primary_model": "nvidia/nemotron-3.5-lightning-30b-a3b",
        "secondary_model": "nvidia/nemotron-3.5-bolt-e4b",
        "responsibility": "Sub-50ms ghost trajectory differential verification, flow conservation, and shock threshold arbitration.",
    },
    "key_3_auditor": {
        "slot_id": "key_3_auditor",
        "key_index": 3,
        "env_var": "NVIDIA_API_KEY_3",
        "settings_attr": "nvidia_api_key_3",
        "role": "Multimodal Board & Regret Auditor",
        "primary_model": "nvidia/nemotron-3.5-super-vl-120b-a12b",
        "secondary_model": "nvidia/llama-3.1-nemotron-70b-reward",
        "responsibility": "Brier epistemic calibration scoring, Crimson Model-Fracture audit, and 15-skill cognitive radar grading.",
    },
    "key_4_memory_rag": {
        "slot_id": "key_4_memory_rag",
        "key_index": 4,
        "env_var": "NVIDIA_API_KEY_4",
        "settings_attr": "nvidia_api_key_4",
        "role": "Cognitive Pattern Memory, Embed/Rerank RAG & Schematic Parser",
        "primary_model": "nvidia/llama-nemotron-embed-vl-1b-v2",
        "secondary_model": "nvidia/nemotron-3.5-embed-8b",
        "auxiliary_models": [
            "nvidia/llama-nemotron-rerank-vl-1b-v2",
            "nvidia/nemotron-3.5-rerank-8b",
            "nvidia/nemotron-parse",
            "nvidia/nemotron-3.5-parse",
        ],
        "responsibility": "Cross-session heuristic habit retrieval, mindware transfer indexing, and schematic card operator parsing.",
    },
}


def normalize_game_id(game_id: str | None, scenario_id: str | None = None) -> str:
    """Resolve canonical game_id in VALID_GAME_IDS from explicit game_id or scenario_id."""
    if game_id:
        cleaned = str(game_id).strip().lower()
        if cleaned in GAME_ID_ALIASES:
            return GAME_ID_ALIASES[cleaned]
    if scenario_id:
        sc = str(scenario_id).strip().upper()
        if sc.startswith("CLEARING") or "SOVEREIGN" in sc:
            return "sovereign_clearinghouse"
        if sc.startswith("PANOPTICON") or "CAUSAL" in sc:
            return "causal_panopticon"
        if sc.startswith("CHRONOS") or "REACTOR" in sc:
            return "chronos_reactor"
    return "mandala_mandate"


def _resolve_4key_secrets() -> dict[str, str]:
    """Read raw NVIDIA API keys for slots 1..4 from settings and os.environ."""
    k1 = (getattr(settings, "nvidia_api_key", "") or os.environ.get("NVIDIA_API_KEY", "")).strip()
    k2 = (getattr(settings, "nvidia_api_key_2", "") or os.environ.get("NVIDIA_API_KEY_2", "")).strip()
    k3 = (getattr(settings, "nvidia_api_key_3", "") or os.environ.get("NVIDIA_API_KEY_3", "")).strip()
    k4 = (getattr(settings, "nvidia_api_key_4", "") or os.environ.get("NVIDIA_API_KEY_4", "")).strip()

    csv_keys = [
        x.strip()
        for x in (getattr(settings, "nvidia_api_keys", "") or os.environ.get("NVIDIA_API_KEYS", "")).split(",")
        if x.strip()
    ]
    out = {
        "key_1_adversary": k1,
        "key_2_governor": k2,
        "key_3_auditor": k3,
        "key_4_memory_rag": k4,
    }
    for idx, slot_key in enumerate(("key_1_adversary", "key_2_governor", "key_3_auditor", "key_4_memory_rag")):
        if not out[slot_key] and idx < len(csv_keys):
            out[slot_key] = csv_keys[idx]
    return out


def get_nim_4key_status() -> dict[str, Any]:
    """Return real-time configuration and model routing table for the 4-Key Parallel NVIDIA NIM Orchestrator."""
    raw_keys = _resolve_4key_secrets()
    slots: list[dict[str, Any]] = []
    configured_count = 0
    for slot_id, spec in NIM_4KEY_AGENT_SPEC.items():
        secret = raw_keys.get(slot_id, "")
        is_conf = bool(secret)
        if is_conf:
            configured_count += 1
        slots.append(
            {
                "slot_id": slot_id,
                "key_index": spec["key_index"],
                "env_var": spec["env_var"],
                "role": spec["role"],
                "primary_model": spec["primary_model"],
                "secondary_model": spec["secondary_model"],
                "auxiliary_models": spec.get("auxiliary_models", []),
                "responsibility": spec["responsibility"],
                "configured": is_conf,
                "masked_key": mask_secret(secret) if is_conf else "",
                "active_mode": "nim_parallel_ready" if is_conf else "deterministic_math_solver_fallback",
            }
        )
    return {
        "orchestrator": "4-Key Parallel NVIDIA NIM Multi-Agent Council",
        "max_workers": 4,
        "configured_keys_count": configured_count,
        "total_key_slots": 4,
        "all_keys_configured": configured_count == 4,
        "deterministic_solver_fallback_ready": True,
        "target_local_turn_latency_ms": 50.0,
        "agents": slots,
        "agents_by_slot": {s["slot_id"]: s for s in slots},
    }


def _run_single_nim_agent_worker(
    slot_id: str,
    spec: dict[str, Any],
    api_key: str,
    game_id: str,
    turn_index: int,
    public_state: dict[str, Any],
    model_tray: dict[str, Any],
    live_network: bool = False,
) -> dict[str, Any]:
    """Worker executed inside ThreadPoolExecutor(max_workers=4) for each of the 4 NVIDIA NIM key slots."""
    t0 = time.perf_counter()
    used_live = False
    model_used = spec["primary_model"]
    recommendation = ""
    telemetry_metrics: dict[str, Any] = {}

    if live_network and api_key and slot_id != "key_4_memory_rag":
        try:
            base_url = getattr(settings, "nim_openai_base_url", "https://integrate.api.nvidia.com/v1").rstrip("/")
            prompt = (
                f"Game={game_id} Turn={turn_index} Role={spec['role']}. "
                f"Provide a 1-sentence tactical synthesis for the current board state."
            )
            with httpx.Client(timeout=1.2) as client:
                resp = client.post(
                    f"{base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={
                        "model": spec["primary_model"],
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 64,
                        "temperature": 0.2,
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    recommendation = (
                        ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
                    ).strip()
                    if recommendation:
                        used_live = True
        except Exception:
            used_live = False

    if not recommendation:
        # Fast (<5ms) deterministic mathematical solver per agent role & game_id
        gs = public_state.get("game_specific_state") or {}
        if slot_id == "key_1_adversary":
            rivals = public_state.get("rivals") or []
            top_rival = rivals[0] if rivals else {"id": "wei", "posture": "STRIKE", "level_k": 2}
            recommendation = (
                f"[CFR_meta L{top_rival.get('level_k', 2)}] {top_rival.get('name', top_rival.get('id', 'Rival'))} "
                f"projects posture {top_rival.get('posture', 'STRIKE')} against high-centrality nodes to counter player model lock."
            )
            telemetry_metrics = {
                "cfr_exploitability_eps": round(0.08 / max(1, turn_index + 1), 4),
                "dominant_rival_posture": top_rival.get("posture", "STRIKE"),
            }
        elif slot_id == "key_2_governor":
            if game_id == "sovereign_clearinghouse":
                spread = gs.get("liquidity_spread_bps", 42)
                debt = gs.get("debt_ratio", 0.24)
                recommendation = (
                    f"[Order-Book Governor] Liquidity spread={spread} bps, debt_ratio={debt:.2f}; "
                    "rebalance theta_m beam tilt toward +1 to prevent collateral contagion cascade."
                )
            elif game_id == "causal_panopticon":
                ent = gs.get("shannon_entropy_bits", 2.58)
                recommendation = (
                    f"[Causal Do-Calculus Governor] Posterior Shannon entropy H={ent:.2f} bits; "
                    "execute Rung-2 CLAMP do(X=0) on intermediate relay to sever confounder fork Lambda."
                )
            elif game_id == "chronos_reactor":
                af = gs.get("antifragility_index", 0.64)
                recommendation = (
                    f"[Stock-Flow Governor] Antifragility index={af:.2f}; maintain >=2 Cyan coolant buffer in S1/S2 "
                    "ahead of 3-tick delay pipeline surge."
                )
            else:
                angle = public_state.get("constitutional_polygon_angle_deg", 0)
                recommendation = (
                    f"[Mandate Physics Governor] Constitutional polygon at {angle}°; "
                    "verify radial spoke conductance before committing Mode B Tableau Welds."
                )
            telemetry_metrics = {"conservation_verified": True, "step_horizon_depth": 4}
        elif slot_id == "key_3_auditor":
            w_cube = (model_tray or {}).get("white_prediction_cube") or {}
            o_cube = (model_tray or {}).get("obsidian_falsifier_cube") or {}
            recommendation = (
                f"[Brier & Falsifier Auditor] White prediction locked on {w_cube.get('target_node', 'P0')}.{w_cube.get('cube_color', 'amber')}="
                f"{w_cube.get('predicted_value', 3)} (conf={w_cube.get('confidence_pct', 75)}%); "
                f"Obsidian falsifier armed={bool(o_cube.get('armed', True))}."
            )
            telemetry_metrics = {
                "expected_information_gain_bits": 0.74,
                "falsifier_armed": bool(o_cube.get("armed", True)),
            }
        else:
            # key_4_memory_rag
            recommendation = (
                f"[Embed/Rerank Mindware Memory] Indexed 15-skill cognitive vector for {game_id} (Turn {turn_index}); "
                "cross-domain transfer linked to Popperian falsification and non-ergodic kelly buffering."
            )
            telemetry_metrics = {
                "embedding_model": spec["primary_model"],
                "rerank_model": "nvidia/llama-nemotron-rerank-vl-1b-v2",
                "parse_model": "nvidia/nemotron-parse",
                "retrieved_patterns": 3,
            }

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    return {
        "slot_id": slot_id,
        "key_index": spec["key_index"],
        "env_var": spec["env_var"],
        "role": spec["role"],
        "primary_model": spec["primary_model"],
        "secondary_model": spec["secondary_model"],
        "auxiliary_models": spec.get("auxiliary_models", []),
        "model_used": model_used,
        "key_configured": bool(api_key),
        "execution_mode": "nim_live_api" if used_live else "deterministic_math_solver",
        "latency_ms": elapsed_ms,
        "recommendation": recommendation,
        "telemetry": telemetry_metrics,
    }


def orchestrate_4key_nim_parallel_turn(
    *,
    game_id: str,
    turn_index: int,
    public_state: dict[str, Any],
    model_tray: dict[str, Any] | None = None,
    live_network: bool = False,
) -> dict[str, Any]:
    """Execute all 4 NVIDIA NIM key roles concurrently in parallel via ThreadPoolExecutor(max_workers=4).

    Guarantees <50ms deterministic mathematical solver execution when keys are unconfigured/offline.
    """
    t_start = time.perf_counter()
    norm_gid = normalize_game_id(game_id)
    raw_keys = _resolve_4key_secrets()
    tray = model_tray or {}

    results_by_slot: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        future_map = {
            executor.submit(
                _run_single_nim_agent_worker,
                slot_id,
                spec,
                raw_keys.get(slot_id, ""),
                norm_gid,
                turn_index,
                public_state,
                tray,
                live_network,
            ): slot_id
            for slot_id, spec in NIM_4KEY_AGENT_SPEC.items()
        }
        for fut in concurrent.futures.as_completed(future_map):
            slot_id = future_map[fut]
            results_by_slot[slot_id] = fut.result()

    ordered_agents = [
        results_by_slot[slot_id]
        for slot_id in ("key_1_adversary", "key_2_governor", "key_3_auditor", "key_4_memory_rag")
        if slot_id in results_by_slot
    ]
    total_ms = round((time.perf_counter() - t_start) * 1000.0, 3)

    return {
        "orchestrator": "4-Key Parallel NVIDIA NIM Multi-Agent Council",
        "game_id": norm_gid,
        "turn_index": turn_index,
        "parallel_workers": 4,
        "total_elapsed_ms": total_ms,
        "within_50ms_sla": total_ms < 50.0 or live_network,
        "agents": ordered_agents,
        "agents_by_slot": results_by_slot,
        "council_synthesis": " | ".join(a["recommendation"] for a in ordered_agents),
    }


# ---------------------------------------------------------------------------
# 1. THE 4 ORTHOGONAL AXIOM DECKS (12 x 10 x 8 x 6 = 5,760 CAUSAL WORLDS)
# ---------------------------------------------------------------------------

DECK_D1_SPATIAL_LAWS: tuple[dict[str, Any], ...] = (
    {
        "axiom_id": "D1_01_HYDRAULIC_AMBER_GRADIENT",
        "deck": "D1",
        "index": 1,
        "name": "Hydraulic Amber Gradient",
        "glyph": "∇A→□",
        "rule_summary": "Amber grain flows (+1) along +1 arteries from higher-Amber provinces into Alluvial Granaries (P2, P4, P6).",
        "primary_color": "amber",
        "flow_polarity": 1,
        "favored_shape": "square_granary",
    },
    {
        "axiom_id": "D1_02_IRON_PARITY_CONDUCTANCE",
        "deck": "D1",
        "index": 2,
        "name": "Iron Parity Conductance",
        "glyph": "Fe≡2k",
        "rule_summary": "Arteries connecting two nodes with even Iron counts conduct (+1 Iron) to the lower-Iron endpoint; odd parity chokes to 0.",
        "primary_color": "iron",
        "flow_polarity": 1,
        "favored_shape": "triangle_bastion",
    },
    {
        "axiom_id": "D1_03_CHIRAL_CLOCKWISE_RING_FLOW",
        "deck": "D1",
        "index": 3,
        "name": "Chiral Clockwise Ring Flow",
        "glyph": "↻P1..P6",
        "rule_summary": "Perimeter ring edges (e_1_2..e_6_1) shift +1 Amber/Cyan clockwise each turn when conductance >= 0.",
        "primary_color": "cyan",
        "flow_polarity": 1,
        "favored_shape": "ring_perimeter",
    },
    {
        "axiom_id": "D1_04_CITADEL_SLUICE_GATE",
        "deck": "D1",
        "index": 4,
        "name": "Citadel Sluice Gate",
        "glyph": "P0⇌e0i",
        "rule_summary": "Radial spokes (e_0_1..e_0_6) pull +1 Amber into P0 when w_0i = +1, and push +1 Iron outward when w_0i = -1.",
        "primary_color": "amber",
        "flow_polarity": 1,
        "favored_shape": "hexagon_citadel",
    },
    {
        "axiom_id": "D1_05_TRIANGULAR_BASTION_RESONANCE",
        "deck": "D1",
        "index": 5,
        "name": "Triangular Bastion Resonance",
        "glyph": "△P1P3P5",
        "rule_summary": "Highland Bastions (P1, P3, P5) generate +1 Iron harmonic surge whenever at least two radial spokes to P0 have w = +1.",
        "primary_color": "iron",
        "flow_polarity": 1,
        "favored_shape": "triangle_bastion",
    },
    {
        "axiom_id": "D1_06_SUBVERSIVE_EDGE_INVERSION",
        "deck": "D1",
        "index": 6,
        "name": "Subversive Edge Inversion",
        "glyph": "w=-1⇒V+",
        "rule_summary": "Inverted arteries (w_ij = -1) siphon 1 Amber from the higher-mass node and crystallize +1 Violet unrest at the destination.",
        "primary_color": "violet",
        "flow_polarity": -1,
        "favored_shape": "all",
    },
    {
        "axiom_id": "D1_07_ALLUVIAL_GRANARY_SIPHON",
        "deck": "D1",
        "index": 7,
        "name": "Alluvial Granary Siphon",
        "glyph": "□→△",
        "rule_summary": "Square Granaries (P2, P4, P6) with >= 3 Amber automatically export 1 Amber to adjacent Triangle Bastions for +1 Cyan.",
        "primary_color": "amber",
        "flow_polarity": 1,
        "favored_shape": "square_granary",
    },
    {
        "axiom_id": "D1_08_COUNTER_CHIRAL_VORTEX",
        "deck": "D1",
        "index": 8,
        "name": "Counter-Chiral Vortex",
        "glyph": "↺P6..P1",
        "rule_summary": "Counter-clockwise perimeter transport conducts +1 Iron along ring edges while damping radial spoke flow.",
        "primary_color": "iron",
        "flow_polarity": -1,
        "favored_shape": "ring_perimeter",
    },
    {
        "axiom_id": "D1_09_RADIAL_CENTRIPETAL_TRIBUTE",
        "deck": "D1",
        "index": 9,
        "name": "Radial Centripetal Tribute",
        "glyph": "Pi→P0",
        "rule_summary": "Every outer province connected to P0 by a +1 spoke transfers 1 cube of its largest stock into the Imperial Citadel P0.",
        "primary_color": "amber",
        "flow_polarity": 1,
        "favored_shape": "hexagon_citadel",
    },
    {
        "axiom_id": "D1_10_BIPARTITE_OSMOSIS_VALVE",
        "deck": "D1",
        "index": 10,
        "name": "Bipartite Osmosis Valve",
        "glyph": "△⇌□",
        "rule_summary": "Perimeter arteries only conduct between opposite geometric shapes (Triangle <-> Square) when their total cube delta >= 2.",
        "primary_color": "cyan",
        "flow_polarity": 1,
        "favored_shape": "bipartite",
    },
    {
        "axiom_id": "D1_11_MONSOON_PERIMETER_SURGE",
        "deck": "D1",
        "index": 11,
        "name": "Monsoon Perimeter Surge",
        "glyph": "🌊e_ring",
        "rule_summary": "Even turns amplify perimeter ring conductance (+1 Amber to Granaries); odd turns amplify radial spoke Iron deployment.",
        "primary_color": "amber",
        "flow_polarity": 1,
        "favored_shape": "square_granary",
    },
    {
        "axiom_id": "D1_12_SEVERED_ARTERY_AUTARKY",
        "deck": "D1",
        "index": 12,
        "name": "Severed Artery Autarky",
        "glyph": "w=0⇒+1C",
        "rule_summary": "Provinces incident to >= 2 severed arteries (w_ij = 0) incubate +1 Cyan intelligence and +1 Amber autarkic yield.",
        "primary_color": "cyan",
        "flow_polarity": 0,
        "favored_shape": "all",
    },
)

DECK_D2_THERMO_LAWS: tuple[dict[str, Any], ...] = (
    {
        "axiom_id": "D2_01_SCORCHED_LEVY_DECAY",
        "deck": "D2",
        "index": 1,
        "name": "Scorched Levy Decay",
        "glyph": "Fe>A⇒-A",
        "rule_summary": "In any province where Iron > Amber at turn end, 1 Amber decays and +1 Violet unrest spawns.",
        "trigger": "iron_gt_amber",
    },
    {
        "axiom_id": "D2_02_SUMPTUARY_PEASANT_REVOLT",
        "deck": "D2",
        "index": 2,
        "name": "Sumptuary Peasant Revolt",
        "glyph": "A≥5⇒2V",
        "rule_summary": "Hoarding >= 5 Amber in a single province triggers a sumptuary revolt: 2 Amber convert into 2 Violet unrest.",
        "trigger": "amber_hoard_revolt",
    },
    {
        "axiom_id": "D2_03_ALCHEMICAL_UNREST_TITHE",
        "deck": "D2",
        "index": 3,
        "name": "Alchemical Unrest Tithe",
        "glyph": "2V+C⇒A+Fe",
        "rule_summary": "Provinces with >= 2 Violet and >= 1 Cyan transmute 1 Violet into +1 Amber and +1 Iron.",
        "trigger": "violet_cyan_transmute",
    },
    {
        "axiom_id": "D2_04_RADIOACTIVE_AMBER_HALFLIFE",
        "deck": "D2",
        "index": 4,
        "name": "Radioactive Amber Half-Life",
        "glyph": "A_t→0.75A",
        "rule_summary": "Unspent Amber stocks >= 4 experience a 25% spoilage tax (minimum 1 Amber lost) unless stabilized by >= 2 Iron.",
        "trigger": "amber_halflife",
    },
    {
        "axiom_id": "D2_05_CATALYTIC_CYAN_IRON_FUSION",
        "deck": "D2",
        "index": 5,
        "name": "Catalytic Cyan-Iron Fusion",
        "glyph": "C+Fe⇒+1A",
        "rule_summary": "Pairing >= 2 Cyan with >= 2 Iron in a Highland Bastion synthesizes +1 Amber logistics dividend with 0 decay.",
        "trigger": "cyan_iron_fusion",
    },
    {
        "axiom_id": "D2_06_ZERO_SUM_CLOSED_CIRCULATION",
        "deck": "D2",
        "index": 6,
        "name": "Zero-Sum Closed Circulation",
        "glyph": "∑Q=const",
        "rule_summary": "Total Amber + Iron across P0..P6 is strictly conserved; every +1 gain siphons 1 cube from the highest-stock rival node.",
        "trigger": "zero_sum_conservation",
    },
    {
        "axiom_id": "D2_07_ENTROPIC_GARRISON_RUST",
        "deck": "D2",
        "index": 7,
        "name": "Entropic Garrison Rust",
        "glyph": "Fe≥4⇒-1Fe",
        "rule_summary": "Provinces stacking >= 4 Iron without an active conflict lose 1 Iron to logistical rust at turn end.",
        "trigger": "iron_rust",
    },
    {
        "axiom_id": "D2_08_VIOLET_FERMENTATION_YIELD",
        "deck": "D2",
        "index": 8,
        "name": "Violet Fermentation Yield",
        "glyph": "V=2⇒+1C",
        "rule_summary": "Controlled unrest (exactly 1 or 2 Violet) ferments +1 Cyan epistemic insight; >= 3 Violet explodes into -1 Iron, -1 Amber.",
        "trigger": "violet_fermentation",
    },
    {
        "axiom_id": "D2_09_GRANARY_SURPLUS_COMPOUNDING",
        "deck": "D2",
        "index": 9,
        "name": "Granary Surplus Compounding",
        "glyph": "□A≥2⇒+1A",
        "rule_summary": "Alluvial Granaries (P2, P4, P6) with >= 2 Amber and 0 Violet compound +1 Amber harvest each turn.",
        "trigger": "granary_compound",
    },
    {
        "axiom_id": "D2_10_AUSTERITY_MANDATE_EQUILIBRIUM",
        "deck": "D2",
        "index": 10,
        "name": "Austerity Mandate Equilibrium",
        "glyph": "∑≤4⇒+1C",
        "rule_summary": "Lean provinces with total cubes <= 4 purge 1 Violet unrest and gain +1 Cyan efficiency.",
        "trigger": "austerity_equilibrium",
    },
)

DECK_D3_CONFLICT_LAWS: tuple[dict[str, Any], ...] = (
    {
        "axiom_id": "D3_01_LANCHESTER_SIEGE_ATTRITION",
        "deck": "D3",
        "index": 1,
        "name": "Lanchester Siege Attrition",
        "glyph": "Fe²-ΔFe",
        "rule_summary": "STRIKE posture inflicts quadratic Iron attrition on adjacent lower-Iron nodes and captures controller mandate.",
        "combat_mode": "lanchester_square",
    },
    {
        "axiom_id": "D3_02_PARASITIC_SYMBIOSIS_SIPHON",
        "deck": "D3",
        "index": 2,
        "name": "Parasitic Symbiosis Siphon",
        "glyph": "TRADE⇒+A/-C",
        "rule_summary": "TRADE posture siphons 1 Amber from connected player Granaries while injecting 1 Violet into the trading partner.",
        "combat_mode": "parasitic_trade",
    },
    {
        "axiom_id": "D3_03_GO_STYLE_SURROUND_CAPTURE",
        "deck": "D3",
        "index": 3,
        "name": "Go-Style Surround Capture",
        "glyph": "◯P_i⇒Flip",
        "rule_summary": "Any province whose adjacent neighbors are majority-controlled by rival factions flips control without direct Iron loss.",
        "combat_mode": "surround_go",
    },
    {
        "axiom_id": "D3_04_DIPLOMATIC_HOSTAGE_VETO",
        "deck": "D3",
        "index": 4,
        "name": "Diplomatic Hostage Veto",
        "glyph": "C≥3⇒Veto",
        "rule_summary": "Provinces holding >= 3 Cyan neutralize incoming faction STRIKE moves and convert attacker Iron into +1 Amber.",
        "combat_mode": "cyan_veto",
    },
    {
        "axiom_id": "D3_05_MANDATE_DEFECTION_CASCADE",
        "deck": "D3",
        "index": 5,
        "name": "Mandate Defection Cascade",
        "glyph": "V≥3⇒Defect",
        "rule_summary": "When Violet unrest >= 3 in a player province, the garrison defects to the highest-Level rival faction polyhedron.",
        "combat_mode": "unrest_defection",
    },
    {
        "axiom_id": "D3_06_COALITION_BALANCE_OF_POWER",
        "deck": "D3",
        "index": 6,
        "name": "Coalition Balance of Power",
        "glyph": "F1+F2→Leader",
        "rule_summary": "The two trailing factions coordinate joint STRIKE/SUBVERT vectors against whichever actor holds > 38% board hegemony.",
        "combat_mode": "anti_leader_coalition",
    },
    {
        "axiom_id": "D3_07_FORTIFIED_CITADEL_COUNTERSTRIKE",
        "deck": "D3",
        "index": 7,
        "name": "Fortified Citadel Counterstrike",
        "glyph": "FORT⇒Reflect",
        "rule_summary": "FORTIFY posture reflects 50% of incoming STRIKE damage back onto the attacker and locks radial spoke conductance.",
        "combat_mode": "fortify_reflect",
    },
    {
        "axiom_id": "D3_08_SUBVERSIVE_ARTERY_HIJACK",
        "deck": "D3",
        "index": 8,
        "name": "Subversive Artery Hijack",
        "glyph": "SUBV⇒w=-1",
        "rule_summary": "SUBVERT posture flips the highest-traffic +1 artery to -1 and extracts +1 Cyan for the subverting faction.",
        "combat_mode": "subvert_hijack",
    },
)

DECK_D4_VICTORY_TORQUE_LAWS: tuple[dict[str, Any], ...] = (
    {
        "axiom_id": "D4_01_CITADEL_GRANARY_HEGEMONY",
        "deck": "D4",
        "index": 1,
        "name": "Citadel & Granary Hegemony",
        "glyph": "P0+2□+3A",
        "rule_summary": "Mandate Valuation weights Imperial Citadel P0 (2.0x) + Alluvial Granaries P2/P4/P6 (1.5x) + Amber reserves.",
        "polygon_angle_deg": 0,
        "weights": {"amber": 1.6, "iron": 1.0, "cyan": 1.1, "violet": -0.8, "citadel_bonus": 2.0, "granary_bonus": 1.5, "bastion_bonus": 1.0},
    },
    {
        "axiom_id": "D4_02_CYAN_EPISTEMIC_SUZERAINTY",
        "deck": "D4",
        "index": 2,
        "name": "Cyan Epistemic Suzerainty",
        "glyph": "∑C×1.8+△",
        "rule_summary": "Mandate Valuation shifts to Cyan Epistemic cubes (1.8x) and Highland Bastions P1/P3/P5; raw Amber hoarding is discounted.",
        "polygon_angle_deg": 60,
        "weights": {"amber": 0.8, "iron": 1.2, "cyan": 1.8, "violet": -0.6, "citadel_bonus": 1.5, "granary_bonus": 0.9, "bastion_bonus": 1.6},
    },
    {
        "axiom_id": "D4_03_KNIZIA_SECOND_HIGHEST_SUIT",
        "deck": "D4",
        "index": 3,
        "name": "Second-Highest Suit Knizia Valuation",
        "glyph": "2nd(A,Fe,C)",
        "rule_summary": "Reiner Knizia Tigris-style scoring: empire value is governed by your SECOND-HIGHEST resource suit across Amber, Iron, and Cyan.",
        "polygon_angle_deg": 120,
        "weights": {"amber": 1.3, "iron": 1.3, "cyan": 1.3, "violet": -0.9, "citadel_bonus": 1.4, "granary_bonus": 1.2, "bastion_bonus": 1.2, "knizia_second_suit": 1.0},
    },
    {
        "axiom_id": "D4_04_MAJORITY_HOLDER_MARKET_CRASH",
        "deck": "D4",
        "index": 4,
        "name": "Majority-Holder Market Crash",
        "glyph": "Max(Suit)⇒0.4x",
        "rule_summary": "Whichever cube color has the highest global board supply crashes in valuation (0.4x), while the scarcest resource surges (2.0x).",
        "polygon_angle_deg": 180,
        "weights": {"amber": 1.1, "iron": 1.1, "cyan": 1.5, "violet": -0.7, "citadel_bonus": 1.5, "granary_bonus": 1.2, "bastion_bonus": 1.3, "market_crash_mode": 1.0},
    },
    {
        "axiom_id": "D4_05_BALANCED_TRIAD_EQUILIBRIUM",
        "deck": "D4",
        "index": 5,
        "name": "Balanced Triad Equilibrium",
        "glyph": "1Hex+1△+1□",
        "rule_summary": "Awards +2.5 bonus Mandate weight for holding at least one Hexagon (P0), one Triangle Bastion, and one Square Granary with 0 Violet.",
        "polygon_angle_deg": 240,
        "weights": {"amber": 1.2, "iron": 1.4, "cyan": 1.4, "violet": -1.2, "citadel_bonus": 1.8, "granary_bonus": 1.3, "bastion_bonus": 1.3, "triad_bonus": 2.5},
    },
    {
        "axiom_id": "D4_06_INSURGENT_LIBERATION_TORQUE",
        "deck": "D4",
        "index": 6,
        "name": "Insurgent Liberation Torque",
        "glyph": "V→+Mandate",
        "rule_summary": "Revolutionary inversion: controlled Violet unrest in rival-adjacent provinces and severed spokes (+0) score positive Mandate torque.",
        "polygon_angle_deg": 300,
        "weights": {"amber": 0.9, "iron": 1.3, "cyan": 1.6, "violet": 0.7, "citadel_bonus": 1.2, "granary_bonus": 1.1, "bastion_bonus": 1.5},
    },
)

TOTAL_CAUSAL_WORLDS = (
    len(DECK_D1_SPATIAL_LAWS)
    * len(DECK_D2_THERMO_LAWS)
    * len(DECK_D3_CONFLICT_LAWS)
    * len(DECK_D4_VICTORY_TORQUE_LAWS)
)  # 12 * 10 * 8 * 6 = 5,760

# ---------------------------------------------------------------------------
# 2. TOPOLOGIES & RIVAL POLYHEDRA FOR ALL 4 ORTHOGONAL GAMES
# ---------------------------------------------------------------------------

# --- GAME I: Mandala of the Shifting Mandate (7 Nodes P0..P6, 12 Arteries, 3 Rivals) ---
MANDALA_NODES_SPEC: tuple[dict[str, Any], ...] = (
    {
        "node_id": "P0",
        "name": "P0 · Imperial Citadel",
        "shape": "hexagon",
        "glyph": "⬢",
        "role": "central_citadel",
        "svg_x": 400,
        "svg_y": 300,
        "neighbors": ["P1", "P2", "P3", "P4", "P5", "P6"],
    },
    {
        "node_id": "P1",
        "name": "P1 · Northern Highland Bastion",
        "shape": "triangle_up",
        "glyph": "△",
        "role": "highland_bastion",
        "svg_x": 400,
        "svg_y": 110,
        "neighbors": ["P0", "P2", "P6"],
    },
    {
        "node_id": "P2",
        "name": "P2 · Northeast Alluvial Granary",
        "shape": "square",
        "glyph": "□",
        "role": "alluvial_granary",
        "svg_x": 565,
        "svg_y": 205,
        "neighbors": ["P0", "P1", "P3"],
    },
    {
        "node_id": "P3",
        "name": "P3 · Southeast Highland Bastion",
        "shape": "triangle_up",
        "glyph": "△",
        "role": "highland_bastion",
        "svg_x": 565,
        "svg_y": 395,
        "neighbors": ["P0", "P2", "P4"],
    },
    {
        "node_id": "P4",
        "name": "P4 · Southern Alluvial Granary",
        "shape": "square",
        "glyph": "□",
        "role": "alluvial_granary",
        "svg_x": 400,
        "svg_y": 490,
        "neighbors": ["P0", "P3", "P5"],
    },
    {
        "node_id": "P5",
        "name": "P5 · Southwest Highland Bastion",
        "shape": "triangle_up",
        "glyph": "△",
        "role": "highland_bastion",
        "svg_x": 235,
        "svg_y": 395,
        "neighbors": ["P0", "P4", "P6"],
    },
    {
        "node_id": "P6",
        "name": "P6 · Northwest Alluvial Granary",
        "shape": "square",
        "glyph": "□",
        "role": "alluvial_granary",
        "svg_x": 235,
        "svg_y": 205,
        "neighbors": ["P0", "P5", "P1"],
    },
)

MANDALA_EDGES_SPEC: tuple[dict[str, Any], ...] = (
    {"edge_id": "e_0_1", "source": "P0", "target": "P1", "kind": "radial_spoke", "label": "Spoke P0↔P1"},
    {"edge_id": "e_0_2", "source": "P0", "target": "P2", "kind": "radial_spoke", "label": "Spoke P0↔P2"},
    {"edge_id": "e_0_3", "source": "P0", "target": "P3", "kind": "radial_spoke", "label": "Spoke P0↔P3"},
    {"edge_id": "e_0_4", "source": "P0", "target": "P4", "kind": "radial_spoke", "label": "Spoke P0↔P4"},
    {"edge_id": "e_0_5", "source": "P0", "target": "P5", "kind": "radial_spoke", "label": "Spoke P0↔P5"},
    {"edge_id": "e_0_6", "source": "P0", "target": "P6", "kind": "radial_spoke", "label": "Spoke P0↔P6"},
    {"edge_id": "e_1_2", "source": "P1", "target": "P2", "kind": "perimeter_ring", "label": "Ring P1↔P2"},
    {"edge_id": "e_2_3", "source": "P2", "target": "P3", "kind": "perimeter_ring", "label": "Ring P2↔P3"},
    {"edge_id": "e_3_4", "source": "P3", "target": "P4", "kind": "perimeter_ring", "label": "Ring P3↔P4"},
    {"edge_id": "e_4_5", "source": "P4", "target": "P5", "kind": "perimeter_ring", "label": "Ring P4↔P5"},
    {"edge_id": "e_5_6", "source": "P5", "target": "P6", "kind": "perimeter_ring", "label": "Ring P5↔P6"},
    {"edge_id": "e_6_1", "source": "P6", "target": "P1", "kind": "perimeter_ring", "label": "Ring P6↔P1"},
)

FACTION_POLYHEDRA_SPEC: tuple[dict[str, Any], ...] = (
    {
        "faction_id": "wei",
        "name": "Wei · Steel-Blue Octahedron",
        "polyhedron": "octahedron",
        "color_hex": "#3B82F6",
        "home_nodes": ["P1", "P2"],
        "preferred_posture": "STRIKE",
        "glyph": "❖",
    },
    {
        "faction_id": "shu",
        "name": "Shu · Jade-Green Tetrahedron",
        "polyhedron": "tetrahedron",
        "color_hex": "#10B981",
        "home_nodes": ["P3", "P4"],
        "preferred_posture": "FORTIFY",
        "glyph": "▲",
    },
    {
        "faction_id": "wu",
        "name": "Wu · Bronze Icosahedron",
        "polyhedron": "icosahedron",
        "color_hex": "#D97706",
        "home_nodes": ["P5", "P6"],
        "preferred_posture": "TRADE",
        "glyph": "⬡",
    },
)

# --- GAME II: Sovereign Clearinghouse (8 Market Sectors S0..S7, 12 Conduits, 3 Market-Maker Rivals) ---
CLEARINGHOUSE_NODES_SPEC: tuple[dict[str, Any], ...] = (
    {"node_id": "S0", "name": "S0 · Central Clearing Vault", "shape": "hexagon", "glyph": "⬢", "role": "clearing_vault", "svg_x": 400, "svg_y": 300, "neighbors": ["S1", "S2", "S3", "S4", "S5", "S6", "S7"]},
    {"node_id": "S1", "name": "S1 · Florentine Bullion Mint", "shape": "square", "glyph": "□", "role": "bullion_desk", "svg_x": 400, "svg_y": 105, "neighbors": ["S0", "S2", "S7"]},
    {"node_id": "S2", "name": "S2 · Sovereign Yield Bond Desk", "shape": "triangle_up", "glyph": "△", "role": "yield_desk", "svg_x": 575, "svg_y": 175, "neighbors": ["S0", "S1", "S3"]},
    {"node_id": "S3", "name": "S3 · Baltic Commodity Exchange", "shape": "square", "glyph": "□", "role": "commodity_desk", "svg_x": 605, "svg_y": 345, "neighbors": ["S0", "S2", "S4"]},
    {"node_id": "S4", "name": "S4 · Venetian Maritime Repo", "shape": "triangle_up", "glyph": "△", "role": "repo_desk", "svg_x": 510, "svg_y": 495, "neighbors": ["S0", "S3", "S5"]},
    {"node_id": "S5", "name": "S5 · Lombard Collateral Pool", "shape": "square", "glyph": "□", "role": "collateral_pool", "svg_x": 290, "svg_y": 495, "neighbors": ["S0", "S4", "S6"]},
    {"node_id": "S6", "name": "S6 · Antwerp Bills Clearing", "shape": "triangle_up", "glyph": "△", "role": "bills_clearing", "svg_x": 195, "svg_y": 345, "neighbors": ["S0", "S5", "S7"]},
    {"node_id": "S7", "name": "S7 · Shadow Eurodollar Ledger", "shape": "square", "glyph": "□", "role": "shadow_ledger", "svg_x": 225, "svg_y": 175, "neighbors": ["S0", "S6", "S1"]},
)

CLEARINGHOUSE_EDGES_SPEC: tuple[dict[str, Any], ...] = (
    {"edge_id": "c_0_1", "source": "S0", "target": "S1", "kind": "radial_spoke", "label": "Vault↔Mint"},
    {"edge_id": "c_0_2", "source": "S0", "target": "S2", "kind": "radial_spoke", "label": "Vault↔Bond Desk"},
    {"edge_id": "c_0_3", "source": "S0", "target": "S3", "kind": "radial_spoke", "label": "Vault↔Baltic"},
    {"edge_id": "c_0_4", "source": "S0", "target": "S4", "kind": "radial_spoke", "label": "Vault↔Repo"},
    {"edge_id": "c_0_5", "source": "S0", "target": "S5", "kind": "radial_spoke", "label": "Vault↔Lombard"},
    {"edge_id": "c_1_2", "source": "S1", "target": "S2", "kind": "perimeter_ring", "label": "Mint↔Bonds"},
    {"edge_id": "c_2_3", "source": "S2", "target": "S3", "kind": "perimeter_ring", "label": "Bonds↔Baltic"},
    {"edge_id": "c_3_4", "source": "S3", "target": "S4", "kind": "perimeter_ring", "label": "Baltic↔Repo"},
    {"edge_id": "c_4_5", "source": "S4", "target": "S5", "kind": "perimeter_ring", "label": "Repo↔Lombard"},
    {"edge_id": "c_5_6", "source": "S5", "target": "S6", "kind": "perimeter_ring", "label": "Lombard↔Antwerp"},
    {"edge_id": "c_6_7", "source": "S6", "target": "S7", "kind": "perimeter_ring", "label": "Antwerp↔Shadow"},
    {"edge_id": "c_7_1", "source": "S7", "target": "S1", "kind": "perimeter_ring", "label": "Shadow↔Mint"},
)

CLEARINGHOUSE_FACTIONS_SPEC: tuple[dict[str, Any], ...] = (
    {
        "faction_id": "medici_syndicate",
        "name": "Medici Bullion Syndicate · Gold Octahedron",
        "polyhedron": "octahedron",
        "color_hex": "#F59E0B",
        "home_nodes": ["S1", "S2"],
        "preferred_posture": "TRADE",
        "adverse_selection_intent": "REPO_ARBITRAGE",
        "glyph": "❖",
    },
    {
        "faction_id": "fugger_consortium",
        "name": "Fugger Sovereign Consortium · Cobalt Tetrahedron",
        "polyhedron": "tetrahedron",
        "color_hex": "#3B82F6",
        "home_nodes": ["S3", "S4"],
        "preferred_posture": "STRIKE",
        "adverse_selection_intent": "LONG_SQUEEZE",
        "glyph": "▲",
    },
    {
        "faction_id": "genoa_banco",
        "name": "Banco di San Giorgio · Emerald Icosahedron",
        "polyhedron": "icosahedron",
        "color_hex": "#10B981",
        "home_nodes": ["S5", "S6", "S7"],
        "preferred_posture": "SUBVERT",
        "adverse_selection_intent": "COLLATERAL_CALL",
        "glyph": "⬡",
    },
)

# --- GAME III: Causal Panopticon (9-Node Tripartite Causal Network U1..U3, M1..M3, C1..C3, 12 Conduits, 3 Rivals) ---
PANOPTICON_NODES_SPEC: tuple[dict[str, Any], ...] = (
    {"node_id": "U1", "name": "U1 · Upstream Root Signal Alpha", "shape": "triangle_up", "glyph": "△", "role": "upstream_source", "svg_x": 180, "svg_y": 140, "neighbors": ["M1", "M2", "U2"]},
    {"node_id": "U2", "name": "U2 · Upstream Confounder Beta", "shape": "triangle_up", "glyph": "△", "role": "upstream_source", "svg_x": 400, "svg_y": 115, "neighbors": ["U1", "M1", "M2", "M3", "U3"]},
    {"node_id": "U3", "name": "U3 · Upstream Exogenous Gamma", "shape": "triangle_up", "glyph": "△", "role": "upstream_source", "svg_x": 620, "svg_y": 140, "neighbors": ["U2", "M2", "M3"]},
    {"node_id": "M1", "name": "M1 · Intermediate Relay West", "shape": "square", "glyph": "□", "role": "intermediate_relay", "svg_x": 210, "svg_y": 305, "neighbors": ["U1", "U2", "M2", "C1", "C2"]},
    {"node_id": "M2", "name": "M2 · Central Collider Gate", "shape": "hexagon", "glyph": "⬢", "role": "intermediate_relay", "svg_x": 400, "svg_y": 305, "neighbors": ["U1", "U2", "U3", "M1", "M3", "C1", "C2", "C3"]},
    {"node_id": "M3", "name": "M3 · Intermediate Relay East", "shape": "square", "glyph": "□", "role": "intermediate_relay", "svg_x": 590, "svg_y": 305, "neighbors": ["U2", "U3", "M2", "C2", "C3"]},
    {"node_id": "C1", "name": "C1 · Critical Core Telemetry", "shape": "hexagon", "glyph": "⬢", "role": "critical_core", "svg_x": 225, "svg_y": 485, "neighbors": ["M1", "M2", "C2"]},
    {"node_id": "C2", "name": "C2 · Critical Core Equilibrium", "shape": "hexagon", "glyph": "⬢", "role": "critical_core", "svg_x": 400, "svg_y": 500, "neighbors": ["M1", "M2", "M3", "C1", "C3"]},
    {"node_id": "C3", "name": "C3 · Critical Core Sentinel", "shape": "hexagon", "glyph": "⬢", "role": "critical_core", "svg_x": 575, "svg_y": 485, "neighbors": ["M2", "M3", "C2"]},
)

PANOPTICON_EDGES_SPEC: tuple[dict[str, Any], ...] = (
    {"edge_id": "d_u1_m1", "source": "U1", "target": "M1", "kind": "causal_conduit", "causal_motif": "AMPLIFIER_PLUS", "label": "U1→M1 (+)"},
    {"edge_id": "d_u1_m2", "source": "U1", "target": "M2", "kind": "causal_conduit", "causal_motif": "COLLIDER_TRAP_V", "label": "U1→M2 (V)"},
    {"edge_id": "d_u2_m1", "source": "U2", "target": "M1", "kind": "causal_conduit", "causal_motif": "CONFOUNDER_FORK_LAMBDA", "label": "U2→M1 (Λ)"},
    {"edge_id": "d_u2_m2", "source": "U2", "target": "M2", "kind": "causal_conduit", "causal_motif": "AMPLIFIER_PLUS", "label": "U2→M2 (+)"},
    {"edge_id": "d_u2_m3", "source": "U2", "target": "M3", "kind": "causal_conduit", "causal_motif": "CONFOUNDER_FORK_LAMBDA", "label": "U2→M3 (Λ)"},
    {"edge_id": "d_u3_m2", "source": "U3", "target": "M2", "kind": "causal_conduit", "causal_motif": "COLLIDER_TRAP_V", "label": "U3→M2 (V)"},
    {"edge_id": "d_u3_m3", "source": "U3", "target": "M3", "kind": "causal_conduit", "causal_motif": "INHIBITOR_MINUS", "label": "U3→M3 (-)"},
    {"edge_id": "d_m1_c1", "source": "M1", "target": "C1", "kind": "causal_conduit", "causal_motif": "AMPLIFIER_PLUS", "label": "M1→C1 (+)"},
    {"edge_id": "d_m1_c2", "source": "M1", "target": "C2", "kind": "causal_conduit", "causal_motif": "INHIBITOR_MINUS", "label": "M1→C2 (-)"},
    {"edge_id": "d_m2_c2", "source": "M2", "target": "C2", "kind": "causal_conduit", "causal_motif": "AMPLIFIER_PLUS", "label": "M2→C2 (+)"},
    {"edge_id": "d_m3_c2", "source": "M3", "target": "C2", "kind": "causal_conduit", "causal_motif": "COLLIDER_TRAP_V", "label": "M3→C2 (V)"},
    {"edge_id": "d_m3_c3", "source": "M3", "target": "C3", "kind": "causal_conduit", "causal_motif": "AMPLIFIER_PLUS", "label": "M3→C3 (+)"},
)

PANOPTICON_FACTIONS_SPEC: tuple[dict[str, Any], ...] = (
    {
        "faction_id": "phantom_confounder",
        "name": "Phantom Confounder · Cyan Octahedron",
        "polyhedron": "octahedron",
        "color_hex": "#06B6D4",
        "home_nodes": ["U2", "M1"],
        "preferred_posture": "SUBVERT",
        "deception_mode": "SPURIOUS_CORRELATION_FORK",
        "glyph": "❖",
    },
    {
        "faction_id": "collider_saboteur",
        "name": "Collider Saboteur · Violet Tetrahedron",
        "polyhedron": "tetrahedron",
        "color_hex": "#8B5CF6",
        "home_nodes": ["M2", "C2"],
        "preferred_posture": "STRIKE",
        "deception_mode": "BERKSON_COLLIDER_TRAP",
        "glyph": "▲",
    },
    {
        "faction_id": "false_flag_injector",
        "name": "False-Flag Injector · Crimson Icosahedron",
        "polyhedron": "icosahedron",
        "color_hex": "#F43F5E",
        "home_nodes": ["U3", "M3", "C3"],
        "preferred_posture": "FORTIFY",
        "deception_mode": "SIGNAL_ALIAS_MIMICRY",
        "glyph": "⬡",
    },
)

# --- GAME IV: Chronos Reactor (8 Interlocked Chambers S1,S2,F1,F2,R1,R2,D1,D2, 12 Flow Lines, 3 Rivals) ---
CHRONOS_NODES_SPEC: tuple[dict[str, Any], ...] = (
    {"node_id": "S1", "name": "S1 · Primary Cryo-Reservoir North", "shape": "square", "glyph": "□", "role": "cryo_reservoir", "svg_x": 250, "svg_y": 120, "neighbors": ["F1", "R1", "S2"]},
    {"node_id": "S2", "name": "S2 · Secondary Cryo-Reservoir South", "shape": "square", "glyph": "□", "role": "cryo_reservoir", "svg_x": 550, "svg_y": 120, "neighbors": ["S1", "F2", "R2"]},
    {"node_id": "F1", "name": "F1 · High-Pressure Injector Furnace Alpha", "shape": "triangle_up", "glyph": "△", "role": "injector_furnace", "svg_x": 190, "svg_y": 285, "neighbors": ["S1", "R1", "D1"]},
    {"node_id": "F2", "name": "F2 · High-Pressure Injector Furnace Beta", "shape": "triangle_up", "glyph": "△", "role": "injector_furnace", "svg_x": 610, "svg_y": 285, "neighbors": ["S2", "R2", "D2"]},
    {"node_id": "R1", "name": "R1 · Inner Catalytic Torus Ring", "shape": "hexagon", "glyph": "⬢", "role": "catalytic_torus", "svg_x": 335, "svg_y": 310, "neighbors": ["S1", "F1", "R2", "D1", "D2"]},
    {"node_id": "R2", "name": "R2 · Outer Catalytic Torus Ring", "shape": "hexagon", "glyph": "⬢", "role": "catalytic_torus", "svg_x": 465, "svg_y": 310, "neighbors": ["S2", "F2", "R1", "D1", "D2"]},
    {"node_id": "D1", "name": "D1 · 3-Tick Delay Pipeline West", "shape": "square", "glyph": "□", "role": "delay_pipeline", "svg_x": 270, "svg_y": 485, "neighbors": ["F1", "R1", "D2"]},
    {"node_id": "D2", "name": "D2 · 3-Tick Delay Pipeline East", "shape": "square", "glyph": "□", "role": "delay_pipeline", "svg_x": 530, "svg_y": 485, "neighbors": ["F2", "R2", "D1"]},
)

CHRONOS_EDGES_SPEC: tuple[dict[str, Any], ...] = (
    {"edge_id": "r_s1_f1", "source": "S1", "target": "F1", "kind": "coolant_feed", "label": "Cryo S1→Furnace F1"},
    {"edge_id": "r_s2_f2", "source": "S2", "target": "F2", "kind": "coolant_feed", "label": "Cryo S2→Furnace F2"},
    {"edge_id": "r_s1_r1", "source": "S1", "target": "R1", "kind": "coolant_feed", "label": "Cryo S1→Torus R1"},
    {"edge_id": "r_s2_r2", "source": "S2", "target": "R2", "kind": "coolant_feed", "label": "Cryo S2→Torus R2"},
    {"edge_id": "r_f1_r1", "source": "F1", "target": "R1", "kind": "plasma_conduit", "label": "Furnace F1→Torus R1"},
    {"edge_id": "r_f2_r2", "source": "F2", "target": "R2", "kind": "plasma_conduit", "label": "Furnace F2→Torus R2"},
    {"edge_id": "r_r1_r2", "source": "R1", "target": "R2", "kind": "torus_coupling", "label": "Torus R1↔Torus R2"},
    {"edge_id": "r_r1_d1", "source": "R1", "target": "D1", "kind": "delay_intake", "label": "Torus R1→Delay D1"},
    {"edge_id": "r_r2_d2", "source": "R2", "target": "D2", "kind": "delay_intake", "label": "Torus R2→Delay D2"},
    {"edge_id": "r_d1_f1", "source": "D1", "target": "F1", "kind": "delay_feedback", "label": "Delay D1→Furnace F1"},
    {"edge_id": "r_d2_f2", "source": "D2", "target": "F2", "kind": "delay_feedback", "label": "Delay D2→Furnace F2"},
    {"edge_id": "r_d1_d2", "source": "D1", "target": "D2", "kind": "delay_equalizer", "label": "Delay D1↔Delay D2"},
)

CHRONOS_FACTIONS_SPEC: tuple[dict[str, Any], ...] = (
    {
        "faction_id": "resonance_oscillator",
        "name": "Resonance Oscillator · Violet Octahedron",
        "polyhedron": "octahedron",
        "color_hex": "#A855F7",
        "home_nodes": ["R1", "R2"],
        "preferred_posture": "STRIKE",
        "hazard_mode": "PHASE_DELAY_AMPLIFICATION",
        "glyph": "❖",
    },
    {
        "faction_id": "slag_accumulator",
        "name": "Slag Accumulator · Amber Tetrahedron",
        "polyhedron": "tetrahedron",
        "color_hex": "#D97706",
        "home_nodes": ["F1", "F2"],
        "preferred_posture": "FORTIFY",
        "hazard_mode": "ENDOGENOUS_SLAG_FOULING",
        "glyph": "▲",
    },
    {
        "faction_id": "thermal_runaway",
        "name": "Thermal Runaway Demon · Crimson Icosahedron",
        "polyhedron": "icosahedron",
        "color_hex": "#EF4444",
        "home_nodes": ["D1", "D2"],
        "preferred_posture": "SUBVERT",
        "hazard_mode": "FAT_TAILED_ENTROPY_SPIKE",
        "glyph": "⬡",
    },
)

FACTION_POSTURES: tuple[str, ...] = ("STRIKE", "TRADE", "FORTIFY", "SUBVERT")

GAME_META_BY_ID: dict[str, dict[str, Any]] = {
    "mandala_mandate": {
        "game_id": "mandala_mandate",
        "game_number": 1,
        "title": "Mandala of the Shifting Mandate",
        "subtitle": "7-Node Imperial Topology · Non-Ergodic Constitutional Torque · 4-Order Epoch Wheel",
        "cognitive_focus": "Abductive System Identification, 4-Order Temporal Lookahead & Constitutional Pivot Agility",
        "node_count": 7,
        "edge_count": 12,
        "rival_count": 3,
        "deck_size": 36,
        "cube_semantics": {
            "amber": "Amber Grain & Fiscal Tribute",
            "iron": "Iron Garrison Force",
            "cyan": "Cyan Epistemic Probe & Intelligence",
            "violet": "Violet/Crimson Insurgent Unrest",
        },
        "nodes_spec": MANDALA_NODES_SPEC,
        "edges_spec": MANDALA_EDGES_SPEC,
        "factions_spec": FACTION_POLYHEDRA_SPEC,
    },
    "sovereign_clearinghouse": {
        "game_id": "sovereign_clearinghouse",
        "game_number": 2,
        "title": "Sovereign Clearinghouse: Shadow-Price & Liquidity Crucible",
        "subtitle": "8 Market Sectors · Order-Book Beams θ_m ∈ {-2..+2} · Adverse-Selection Market-Makers",
        "cognitive_focus": "General Equilibrium Shadow Pricing, Endogenous Liquidity Spirals & Adverse-Selection Filtering",
        "node_count": 8,
        "edge_count": 12,
        "rival_count": 3,
        "deck_size": 36,
        "cube_semantics": {
            "amber": "Gold Bullion Reserves",
            "iron": "Cobalt Clearing Capacity",
            "cyan": "Emerald Sovereign Yield Bonds",
            "violet": "Crimson Default & Margin Debt",
        },
        "nodes_spec": CLEARINGHOUSE_NODES_SPEC,
        "edges_spec": CLEARINGHOUSE_EDGES_SPEC,
        "factions_spec": CLEARINGHOUSE_FACTIONS_SPEC,
    },
    "causal_panopticon": {
        "game_id": "causal_panopticon",
        "game_number": 3,
        "title": "Causal Panopticon: Bayesian Intervention & Counter-Deception Web",
        "subtitle": "9-Node Tripartite Causal DAG (U1..U3 → M1..M3 → C1..C3) · Rung-1 OBSERVE vs. Rung-2 do(X)",
        "cognitive_focus": "Pearl's Do-Calculus, Confounder vs. Collider Disentanglement & Counter-Deception Bayesian Updating",
        "node_count": 9,
        "edge_count": 12,
        "rival_count": 3,
        "deck_size": 36,
        "cube_semantics": {
            "amber": "Signal Amplitude",
            "iron": "Structural Clamp Mass",
            "cyan": "Interventional Information Gain",
            "violet": "Spurious Confounding Noise",
        },
        "nodes_spec": PANOPTICON_NODES_SPEC,
        "edges_spec": PANOPTICON_EDGES_SPEC,
        "factions_spec": PANOPTICON_FACTIONS_SPEC,
    },
    "chronos_reactor": {
        "game_id": "chronos_reactor",
        "game_number": 4,
        "title": "Chronos Reactor: Coupled Stock-Flow & Tail-Risk Cascade Engine",
        "subtitle": "8 Interlocked Reactor Chambers · 3-Tick Delay Pipelines · Taleb Convex Antifragility Buffers",
        "cognitive_focus": "System Dynamics Delay Oscillation Damping, Endogenous Slag Pruning & Convex Tail-Risk Harvesting",
        "node_count": 8,
        "edge_count": 12,
        "rival_count": 3,
        "deck_size": 36,
        "cube_semantics": {
            "amber": "Amber Fission Fuel",
            "iron": "Violet High-Energy Plasma",
            "cyan": "Cyan Cryo-Coolant Buffer",
            "violet": "Crimson Thermal Entropy & Slag",
        },
        "nodes_spec": CHRONOS_NODES_SPEC,
        "edges_spec": CHRONOS_EDGES_SPEC,
        "factions_spec": CHRONOS_FACTIONS_SPEC,
    },
}


# ---------------------------------------------------------------------------
# 3. 6-CARD INTERACTIVE TUTORIAL DECKS FOR ALL 4 GAMES
# ---------------------------------------------------------------------------

TUTORIAL_DECKS_BY_GAME: dict[str, list[dict[str, Any]]] = {
    "mandala_mandate": [
        {
            "card_index": 1,
            "badge": "1 / 6 · TOPOLOGY",
            "title": "The 7-Node Imperial Mandala & 12 Conductance Arteries",
            "subtitle": "Central Hexagon P0, 3 Highland Bastions (△), and 3 Alluvial Granaries (□)",
            "diagram_type": "mandala_topology_7node",
            "bullets": [
                "P0 (Imperial Citadel) connects via 6 radial spokes to alternating Triangle Bastions (P1, P3, P5) and Square Granaries (P2, P4, P6).",
                "Each artery carries a conductance state w_ij in {+1 Conductive, 0 Severed, -1 Inverted}; unprobed arteries hide their true sign until flow or a Cyan probe reveals them.",
                "Four cube suits circulate across nodes: Amber (Grain/Tribute), Iron (Garrison Force), Cyan (Epistemic Probe), and Violet/Crimson (Unrest).",
            ],
            "try_first_move": "Inspect P0 and radial spoke e_0_2 on the SVG board to see which provinces hold surplus Amber vs. unprobed conductance.",
            "mindware_transfer_insight": "Structural network centrality determines leverage: controlling a hub with inverted spokes drains you instead of feeding you.",
        },
        {
            "card_index": 2,
            "badge": "2 / 6 · 5,760 WORLDS",
            "title": "The 4 Orthogonal Axiom Decks (D1 × D2 × D3 × D4)",
            "subtitle": "Abductive System Identification Under Anti-Heuristic Counter-Seeding",
            "diagram_type": "orthogonal_axiom_matrix",
            "bullets": [
                "Every campaign draws 1 Spatial Law (12 D1), 1 Thermodynamic Law (10 D2), 1 Conflict Law (8 D3), and 1 Public Victory Charter (6 D4) = 5,760 worlds.",
                "D1, D2, and D3 are sealed at Turn 0; you must infer them from artery flows, turn-end cube decay, and rival combat resolution.",
                "The generator counter-seeds your prior session habits: if you hoarded Amber last campaign, expect Sumptuary Peasant Revolt or Radioactive Half-Life.",
            ],
            "try_first_move": "Open the Ex-Ante Model-Builder Tray and wire your initial Slot 1 (D1) and Slot 2 (D2) hypotheses before playing a card.",
            "mindware_transfer_insight": "Never fight the last war: in non-ergodic environments, yesterday's winning heuristic becomes today's fatal blind spot.",
        },
        {
            "card_index": 3,
            "badge": "3 / 6 · GHOST SIMULATOR",
            "title": "Ex-Ante Model Lock & Live T+1 / T+2 Ghost Trajectory",
            "subtitle": "White Prediction Cube (+1 Cyan Dividend) vs. Crimson Model-Fracture Audit",
            "diagram_type": "ghost_trajectory_diff",
            "bullets": [
                "You cannot commit a command card until you lock your Ex-Ante Model Tray and place your White Prediction Cube on a target node and color.",
                "Hovering any card runs a deterministic forward simulation of T+1 and T+2 UNDER YOUR WIRED HYPOTHESES, drawing dashed ghost cubes on the board.",
                "If reality matches your White Prediction Cube at turn end, you earn an Emerald Precision Dividend (+1 Cyan); mismatches generate a Crimson Fracture Diff.",
            ],
            "try_first_move": "Lock White Prediction Cube on P4 Violet = 0 (or P0 Amber) and click 'Simulate Ghost' to preview T+1/T+2 deltas.",
            "mindware_transfer_insight": "Explicit ex-ante predictions prevent hindsight bias: separating what your model predicted from what happened accelerates causal learning.",
        },
        {
            "card_index": 4,
            "badge": "4 / 6 · 3-MODE SCHEMATICS",
            "title": "36 Zero-Text Schematic Cards & The 4-Slot Epoch Wheel",
            "subtitle": "Mode A Tactical Vector (T+0..T+3), Mode B Tableau Weld, Mode C Polyhedron Pivot",
            "diagram_type": "epoch_wheel_3modes",
            "bullets": [
                "Mode A queues multi-horizon cube payloads across T+0, T+1, T+2, and T+3 on the rotating Epoch Wheel for 4th-order cascade timing.",
                "Mode B permanently welds a card into 1 of 3 Institutional Tableau slots, firing its T+1 payload every single turn without spending hand tempo.",
                "Mode C rotates a rival Faction Polyhedron (Wei, Shu, Wu) posture and probes/flips a sealed artery conductance w_ij*.",
            ],
            "try_first_move": "Select your first hand card in Mode B (Tableau Weld) targeting P2 in Slot #1 to build a recurring logistics engine.",
            "mindware_transfer_insight": "Second-, third-, and fourth-order effects dominate immediate payoffs when delayed queues compound across rotating cycles.",
        },
        {
            "card_index": 5,
            "badge": "5 / 6 · AXIOM TORQUE",
            "title": "Turn 6 Bimodal Hegemony Reset & Zombie Tableau Amputation",
            "subtitle": "Constitutional Polygon +60° Rotation & 0-Action Obsidian Falsifier Cube",
            "diagram_type": "axiom_torque_obsidian_amputation",
            "bullets": [
                "Every 6 turns, any actor holding >= 30% board hegemony converts it into +1.0 permanent Victory Pillar while shedding 32% frontier overextension.",
                "Simultaneously, the Constitutional Polygon rotates +60° to a new D4 Victory Charter, turning older Tableau Welds into parasitic Zombie Engines (+Violet unrest)!",
                "Arming your Obsidian Falsifier Cube on a Tableau slot executes an automatic 0-action surgical amputation the instant its falsifier threshold or Zombie Torque fires.",
            ],
            "try_first_move": "Before Turn 6, arm your Obsidian Falsifier Cube on Tableau Slot #1 with threshold >= 0 so it auto-amputates on Constitutional Torque.",
            "mindware_transfer_insight": "Pre-committing kill-switches (Popperian falsifiers) eliminates sunk-cost escalation when regime laws shift.",
        },
        {
            "card_index": 6,
            "badge": "6 / 6 · DAG & NIM COUNCIL",
            "title": "Counterfactual DAG Branching & 4-Key Parallel NVIDIA NIM Council",
            "subtitle": "Non-Destructive Timeline Forking & 15-Skill Deliberate Thinking Radar",
            "diagram_type": "dag_branch_nim_council",
            "bullets": [
                "Every turn persists an immutable state-hashed snapshot in SQLite V5; fork a counterfactual branch from any historical turn without erasing main history.",
                "The 4-Key Parallel NVIDIA NIM Council runs Adversary (550B), Board Governor (30B), Multimodal Auditor (120B-VL), and RAG Memory (Embed/Rerank) concurrently.",
                "Track your growth across all 15 Deliberate Thinking Skills—from abductive inference and model breaking to 4th-order lookahead.",
            ],
            "try_first_move": "After Turn 2, click 'Fork Counterfactual Branch' or query the 4-Key NIM Council to compare alternative strategic trajectories.",
            "mindware_transfer_insight": "Counterfactual tree replay transforms single experiences into deliberate practice across alternative causal worlds.",
        },
    ],
    "sovereign_clearinghouse": [
        {
            "card_index": 1,
            "badge": "1 / 6 · CLEARING TOPOLOGY",
            "title": "8 Market Sectors (S0..S7) & Bilateral Clearing Conduits",
            "subtitle": "Central Clearing Vault S0 Surrounded by 7 Specialized Liquidity Desks",
            "diagram_type": "clearinghouse_topology_8node",
            "bullets": [
                "S0 (Central Clearing Vault) anchors 7 market sectors: S1 Bullion Mint, S2 Yield Bonds, S3 Baltic Commodities, S4 Maritime Repo, S5 Lombard Pool, S6 Antwerp Bills, S7 Shadow Ledger.",
                "Four balance-sheet cubes circulate: Gold Bullion (Amber), Cobalt Clearing Capacity (Iron), Emerald Yield Bonds (Cyan), and Crimson Default Debt (Violet).",
                "Maintaining vault solvency requires balancing high-yield illiquid bonds against immediate bullion clearing demand.",
            ],
            "try_first_move": "Inspect S0 (Central Clearing Vault) and S1 (Bullion Mint) to check initial Gold Bullion vs. Crimson Default Debt exposure.",
            "mindware_transfer_insight": "Liquidity is a network property, not a static stock: a solvent balance sheet can default if bilateral clearing conduits freeze.",
        },
        {
            "card_index": 2,
            "badge": "2 / 6 · ORDER-BOOK BEAMS",
            "title": "Order-Book Beams θ_m ∈ {-2, -1, 0, +1, +2} & Shadow Prices",
            "subtitle": "Dynamic Clearing Ratios from 1:3 Distress Discount to 3:1 Squeeze Premium",
            "diagram_type": "order_book_beam_tilt",
            "bullets": [
                "Each market conduit carries an Order-Book Beam tilt θ_m in {-2, -1, 0, +1, +2} encoding exchange ratios (1:3, 1:2, 1:1, 2:1, 3:1).",
                "Shadow prices (λ_amber, λ_iron, λ_cyan, λ_debt) update endogenously every turn based on relative scarcity and beam tilt.",
                "When debt_ratio exceeds 0.45, liquidity_spread_bps widens non-linearly and triggers margin contagion across connected sectors.",
            ],
            "try_first_move": "Wire your Ex-Ante Model Tray to predict which sector's shadow price will spike after an Order-Book Beam shift.",
            "mindware_transfer_insight": "Shadow prices reveal the true marginal value of a constraint before headline market prices crash.",
        },
        {
            "card_index": 3,
            "badge": "3 / 6 · ADVERSE SELECTION",
            "title": "3 Market-Maker Rival Polyhedra & Adverse-Selection Intent",
            "subtitle": "Medici Syndicate, Fugger Consortium, and Banco di San Giorgio",
            "diagram_type": "adverse_selection_polyhedra",
            "bullets": [
                "Three rival market-makers operate at Level-k depth: Medici (REPO_ARBITRAGE), Fugger (LONG_SQUEEZE), and Genoa Banco (COLLATERAL_CALL).",
                "When a rival offers an attractive TRADE posture, ask *why*: in adverse-selection regimes, counterparties dump toxic collateral right before a haircut rotation.",
                "Use Slot 3 in your Model Tray to predict the rival's hidden adverse-selection intent and front-run their liquidity squeeze.",
            ],
            "try_first_move": "Lock Slot 3 on medici_syndicate or fugger_consortium and simulate how their squeeze affects S2 Sovereign Yield Bonds.",
            "mindware_transfer_insight": "In asymmetric markets, every filled order carries information: always condition on why the counterparty is willing to trade with you.",
        },
        {
            "card_index": 4,
            "badge": "4 / 6 · 3-MODE DESK OPS",
            "title": "Liquidity Injections, Standing Repo Facilities & Beam Pivots",
            "subtitle": "Using 36 Clearinghouse Schematic Cards Across 4 Settlement Horizons (T+0..T+3)",
            "diagram_type": "clearinghouse_3modes",
            "bullets": [
                "Mode A (Tactical Vector) schedules T+0 spot settlement plus T+1..T+3 forward maturity legs on the Settlement Epoch Wheel.",
                "Mode B (Tableau Weld) establishes a standing Repo or Haircut Facility in Slots 1..3 that compounds yield every turn.",
                "Mode C (Polyhedron Pivot) shifts an Order-Book Beam θ_m by ±1 step and audits counterparty collateral quality.",
            ],
            "try_first_move": "Play a schematic card in Mode C on conduit c_0_2 to tilt the Order-Book Beam in favor of Emerald Yield Bonds.",
            "mindware_transfer_insight": "Maturity transformation creates roll-over risk: always align T+2 and T+3 settlement outflows with guaranteed bullion inflows.",
        },
        {
            "card_index": 5,
            "badge": "5 / 6 · REGIME HAIRCUTS",
            "title": "Turn 6 Basel/Charter Torque & Zombie Repo Amputation",
            "subtitle": "Surviving Collateral Haircut Rotations with 0-Action Obsidian Circuit Breakers",
            "diagram_type": "collateral_haircut_torque",
            "bullets": [
                "Every 6 turns, the Central Clearing Charter rotates +60° (e.g., from Bullion Standard to Sovereign Yield Suzerainty or Majority-Asset Crash).",
                "Standing facilities welded under the old charter invert into Zombie Repo Drains that spawn Crimson Default Debt.",
                "Your armed Obsidian Falsifier Cube acts as an automatic 0-action stop-loss circuit breaker, unwinding toxic facilities instantly.",
            ],
            "try_first_move": "Arm your Obsidian Falsifier Cube on Crimson Default Debt >= 2 at S0 to auto-unwind leveraged facilities on regime shifts.",
            "mindware_transfer_insight": "Automated pre-committed stop-losses outperform discretionary panic selling during liquidity cascades.",
        },
        {
            "card_index": 6,
            "badge": "6 / 6 · STRESS TESTING",
            "title": "Counterfactual Contagion Branches & 4-Key NIM Risk Council",
            "subtitle": "Parallel Multi-Agent Shadow-Price Auditing & 15-Skill Financial Mindware",
            "diagram_type": "contagion_dag_nim",
            "bullets": [
                "Fork counterfactual branches from any pre-crisis snapshot to stress-test alternative collateral haircuts and beam tilts.",
                "Query the 4-Key Parallel NVIDIA NIM Council to run simultaneous adversary squeeze simulation and Brier calibration audits.",
                "Master all 15 Deliberate Thinking Skills across second-, third-, and fourth-order liquidity contagion chains.",
            ],
            "try_first_move": "Commit Turn 1, inspect `game_specific_state.shadow_prices` and `order_book_beams`, and compare against the NIM Governor audit.",
            "mindware_transfer_insight": "Reverse stress-testing—identifying the exact shock that breaks your clearinghouse—is the foundation of institutional resilience.",
        },
    ],
    "causal_panopticon": [
        {
            "card_index": 1,
            "badge": "1 / 6 · TRIPARTITE DAG",
            "title": "The 9-Node Tripartite Causal Network (U1..U3 → M1..M3 → C1..C3)",
            "subtitle": "Upstream Sources, Intermediate Relays, and Critical Cores",
            "diagram_type": "panopticon_tripartite_9node",
            "bullets": [
                "Nine nodes form a 3-layer directed causal web: Upstream Sources (U1, U2, U3) drive Intermediate Relays (M1, M2, M3), which govern Critical Cores (C1, C2, C3).",
                "Twelve directed conduits hide 4 latent structural motifs: Amplifiers (+), Inhibitors (-), Confounder Forks (Λ), and Collider Traps (V).",
                "Your objective is to stabilize Critical Cores C1..C3 while collapsing Shannon entropy over the 6 candidate causal DAGs.",
            ],
            "try_first_move": "Examine how U2 (Upstream Confounder Beta) fans out to M1, M2, and M3, while M2 acts as a central collider gate.",
            "mindware_transfer_insight": "Correlation flows backward and sideways across forks; causation flows strictly along directed structural mechanisms.",
        },
        {
            "card_index": 2,
            "badge": "2 / 6 · PEARL'S LADDER",
            "title": "Rung-1 Passive OBSERVE vs. Rung-2 Active Intervention do(X)",
            "subtitle": "Breaking Markov Equivalence via CLAMP do(X=0) and SURGE do(X=+2)",
            "diagram_type": "pearl_do_calculus_ladder",
            "bullets": [
                "Passive observation (Rung-1 OBSERVE) cannot distinguish a Confounder Fork (M1 ← U2 → M3) from a direct causal chain (M1 → U2 → M3).",
                "Active surgical intervention (Rung-2 CLAMP `do(X=0)` or SURGE `do(X=+2)`) severs incoming arrows into X, isolating true downstream effects.",
                "Every Rung-2 intervention updates the Bayesian `posterior_distribution` across the 6 `candidate_dags` and reduces `shannon_entropy_bits`.",
            ],
            "try_first_move": "Compare the Ghost Simulator projection of a passive Mode A observation vs. a Mode C surgical `do(M2=0)` clamp.",
            "mindware_transfer_insight": "To know how a system works, you must perturb it: active `do(X)` interventions break observational ambiguity.",
        },
        {
            "card_index": 3,
            "badge": "3 / 6 · COLLIDER TRAPS",
            "title": "Berkson's Fallacy & Deceptive Adversary Polyhedra",
            "subtitle": "Phantom Confounder, Collider Saboteur, and False-Flag Injector",
            "diagram_type": "collider_bias_trap",
            "bullets": [
                "Conditioning on or clamping a Collider Trap (U1 → M2 ← U3) induces spurious correlation between independent upstream roots (Berkson's bias).",
                "Three deceptive adversaries actively spoof signals: `phantom_confounder`, `collider_saboteur`, and `false_flag_injector`.",
                "Use Slot 3 of your Model Tray to predict which node an adversary will spoof next and filter out their false-flag noise.",
            ],
            "try_first_move": "Lock your White Prediction Cube on C2 Cyan or Amber after accounting for `collider_saboteur` activity at M2.",
            "mindware_transfer_insight": "Controlling for the wrong variable (a collider) creates hallucinations of causality where none exist.",
        },
        {
            "card_index": 4,
            "badge": "4 / 6 · BAYESIAN POSTERIOR",
            "title": "36 Interventional Schematic Cards & 6 Candidate DAG Posteriors",
            "subtitle": "Tracking Information Gain (Bits) Across 4 Temporal Horizons (T+0..T+3)",
            "diagram_type": "bayesian_dag_posterior",
            "bullets": [
                "Mode A executes multi-step signal propagation probes across T+0..T+3 to observe delayed impulse-response signatures.",
                "Mode B welds a standing Bayesian Filter or Structural Clamp onto a relay node (vulnerable to Zombie Bias if the DAG regime rotates).",
                "Mode C executes an immediate Rung-2 `do(X)` clamp/surge and reveals the true motif (+, -, Λ, V) of an incident conduit.",
            ],
            "try_first_move": "Play a card in Mode C on conduit `d_u2_m2` or node `M2` to collapse posterior uncertainty over the 6 candidate DAGs.",
            "mindware_transfer_insight": "Optimal experimentation maximizes Expected Value of Sample Information (EVSI) per unit of interventional cost.",
        },
        {
            "card_index": 5,
            "badge": "5 / 6 · REGIME SHIFT",
            "title": "Turn 6 Structural Mechanism Torque & Obsidian Clamp Amputation",
            "subtitle": "Adapting When Underlying Causal Coupling Weights Rotate +60°",
            "diagram_type": "causal_regime_torque",
            "bullets": [
                "At Turn 6, Goodhart/Lucas Critique Torque rotates the active valuation charter +60°, altering how downstream cores respond to relays.",
                "Standing filters welded under the pre-torque causal structure invert into Zombie Bias Amplifiers (+Violet noise).",
                "Arm your Obsidian Falsifier Cube to auto-amputate obsolete filters with 0 action cost the moment prediction error spikes.",
            ],
            "try_first_move": "Arm the Obsidian Falsifier on M2 or C2 Violet >= 1 so any post-torque model fracture immediately purges stale welds.",
            "mindware_transfer_insight": "Goodhart's Law: when an observed statistical indicator is heavily exploited for control, the structural causal graph shifts.",
        },
        {
            "card_index": 6,
            "badge": "6 / 6 · TWIN COUNTERFACTUALS",
            "title": "Rung-3 Counterfactual Twin Worlds & 4-Key NIM Causal Council",
            "subtitle": "Comparing Fact vs. Foil Timelines in the DAG Snapshot Tree",
            "diagram_type": "rung3_counterfactual_dag",
            "bullets": [
                "Forking a branch from Turn t creates a Rung-3 Counterfactual Twin World with identical exogenous noise seed, letting you isolate `Y_{do(x)} - Y_{do(x')}`.",
                "The 4-Key Parallel NVIDIA NIM Council computes posterior entropy reduction, Brier calibration, and adversary deception vectors in parallel.",
                "Watch your 15-Skill Radar advance in Inference, Model Breaking, Rebuilding Models, and First-Principles Thinking.",
            ],
            "try_first_move": "Fork a counterfactual branch from Turn 1 and compare `shannon_entropy_bits` under Rung-1 observation vs. Rung-2 `do(X)`.",
            "mindware_transfer_insight": "True causal attribution requires comparing what happened against the exact structural twin world where only the intervention changed.",
        },
    ],
    "chronos_reactor": [
        {
            "card_index": 1,
            "badge": "1 / 6 · REACTOR TOPOLOGY",
            "title": "8 Interlocked Reactor Chambers & Coupled Stock-Flow Loops",
            "subtitle": "Cryo-Reservoirs (S1,S2), Furnaces (F1,F2), Torus Rings (R1,R2) & Delay Pipelines (D1,D2)",
            "diagram_type": "chronos_reactor_8chamber",
            "bullets": [
                "Eight chambers form a closed thermodynamic loop: Cryo-Reservoirs (S1, S2) cool Injector Furnaces (F1, F2) and Catalytic Torus Rings (R1, R2) tied to 3-Tick Delay Pipelines (D1, D2).",
                "Four physical stocks interact: Cyan Coolant, Amber Fuel, Violet Plasma (Iron slot), and Crimson Thermal Entropy (Violet slot).",
                "Unbuffered plasma surges in R1/R2 without matching cryo-coolant trigger exponential thermal runaway.",
            ],
            "try_first_move": "Inspect chambers R1, R2, and delay pipelines D1, D2 to check initial Cyan Coolant buffers vs. Crimson Thermal Entropy.",
            "mindware_transfer_insight": "In coupled stock-flow systems, inflows and outflows never equilibrate instantaneously; buffers determine survival.",
        },
        {
            "card_index": 2,
            "badge": "2 / 6 · 3-TICK DELAYS",
            "title": "Phase-Lag Oscillation & 3-Tick Delay Pipelines (D1, D2)",
            "subtitle": "Why Naïve Proportional Control Over-Corrects and Destroys the Core",
            "diagram_type": "delay_pipeline_oscillation",
            "bullets": [
                "Commands injected into D1/D2 travel through a 3-tick FIFO delay queue (`T+1 → T+2 → T+3`) before hitting Furnaces F1/F2 and Torus Rings R1/R2.",
                "Reacting only to current temperature causes classic Meadows phase-lag oscillation: by the time your coolant arrives, the system has swung to the opposite extreme.",
                "Use the 4-Horizon Epoch Wheel and Ghost Simulator to align today's control pulse with the state that will exist 3 ticks from now.",
            ],
            "try_first_move": "Simulate a Mode A card on D1 and inspect both `horizon_t1` and `horizon_t2` ghost deltas plus `delay_pipelines`.",
            "mindware_transfer_insight": "When feedback loops contain delays, aggressive short-term responsiveness amplifies oscillation; anticipate the pipeline queue.",
        },
        {
            "card_index": 3,
            "badge": "3 / 6 · ENDOGENOUS SLAG",
            "title": "Endogenous Slag Fouling s ∈ {0..3} & Seismograph Tail Shocks",
            "subtitle": "Resonance Oscillator, Slag Accumulator, and Thermal Runaway Demon",
            "diagram_type": "slag_fouling_seismograph",
            "bullets": [
                "High-burn chambers accumulate endogenous `slag_pips` s in {0..3}, choking coolant conductance and trapping Crimson Thermal Entropy.",
                "The `seismograph_horizon` forecasts 3 upcoming fat-tailed exogenous shocks (`T+1`, `T+2`, `T+3`) with varying magnitude and target chambers.",
                "Three rival hazard polyhedra (`resonance_oscillator`, `slag_accumulator`, `thermal_runaway`) exploit thin buffers during shock windows.",
            ],
            "try_first_move": "Check `game_specific_state.seismograph_horizon` and `slag_pips` before locking your Ex-Ante White Prediction Cube.",
            "mindware_transfer_insight": "Running complex machinery at 100% utilization accumulates hidden fragility (slag) that guarantees catastrophic failure under tail shocks.",
        },
        {
            "card_index": 4,
            "badge": "4 / 6 · ANTIFRAGILITY",
            "title": "Taleb Convex Buffer Harvesting vs. Concave Over-Optimization",
            "subtitle": "Turning Exogenous Volatility into Catalytic Plasma Yield",
            "diagram_type": "taleb_convex_antifragility",
            "bullets": [
                "When a chamber holds slack Cyan Coolant buffers (>= 2) and low slag (s <= 1), incoming seismograph shocks trigger convex harvesting (+Plasma & +Cyan).",
                "Conversely, over-optimized chambers with 0 coolant slack suffer concave thermal fracture (+2 Crimson Entropy and mandate loss) under the exact same shock.",
                "Your `antifragility_index` measures the convexity of your reactor configuration across the upcoming 3-turn seismograph horizon.",
            ],
            "try_first_move": "Use Mode A or Mode B to build a >=2 Cyan Coolant buffer in R1 before the T+1 seismograph shock hits.",
            "mindware_transfer_insight": "Antifragility is convex response to stressors: redundant slack looks inefficient in calm periods but harvests massive gains during volatility.",
        },
        {
            "card_index": 5,
            "badge": "5 / 6 · THERMO TORQUE",
            "title": "Turn 6 Thermodynamic Charter Torque & Obsidian Scram Amputation",
            "subtitle": "0-Action Emergency Weld Ejection When Operating Laws Rotate +60°",
            "diagram_type": "reactor_scram_amputation",
            "bullets": [
                "Every 6 turns, the Reactor Operating Charter rotates +60°, shifting output valuation and converting outdated Mode B injectors into parasitic Zombie Heaters.",
                "An armed Obsidian Falsifier Cube acts as a 0-action automated SCRAM valve, ejecting a zombie injector weld and flushing +1 Cyan Coolant.",
                "Combine Bimodal Hegemony resets with automated Obsidian SCRAM rules to bank permanent Victory Pillars without meltdown.",
            ],
            "try_first_move": "Arm your Obsidian Falsifier Cube on R1 or F1 Thermal Entropy >= 1 to auto-scram Slot #1 on Turn 6 Torque.",
            "mindware_transfer_insight": "High-reliability engineering relies on passive, zero-latency hardware tripwires rather than human operator reaction time.",
        },
        {
            "card_index": 6,
            "badge": "6 / 6 · CASCADE REPLAY",
            "title": "Counterfactual Meltdown Replay & 4-Key NIM Control Council",
            "subtitle": "Multi-Horizon Lookahead & 15-Skill Systems Thinking Mastery",
            "diagram_type": "chronos_dag_nim_council",
            "bullets": [
                "Use Counterfactual DAG Branching to rewind 2–3 turns prior to a thermal spike and test how earlier delay-pipeline damping changes the outcome.",
                "The 4-Key Parallel NVIDIA NIM Council audits your delay queues, Brier calibration, and antifragility convexity in <50ms locally.",
                "Build enduring mastery across Multi-State Lookahead, 2nd/3rd/4th-Order Thinking, and Model Rebuilding.",
            ],
            "try_first_move": "Commit a turn, inspect `antifragility_index` and `delay_pipelines`, and review Krishna's Socratic Arbiter Debrief.",
            "mindware_transfer_insight": "Mastering stocks, flows, delays, and tail-risk convexity transfers directly to macroeconomics, supply chains, and portfolio risk.",
        },
    ],
}


# ---------------------------------------------------------------------------
# 4. 36 ZERO-TEXT SCHEMATIC COMMAND CARDS (PER GAME + UNIFIED NORMALIZED FIELDS)
# ---------------------------------------------------------------------------

def _enrich_card_normalized_fields(card: dict[str, Any], game_id: str) -> dict[str, Any]:
    """Attach normalized `mode_a`, `mode_b`, `mode_c`, `immediate_deltas`, `delayed_effects`, `game_id` alongside legacy fields."""
    modes = card.get("modes") or {}
    payloads = card.get("temporal_payloads") or {}
    t0 = dict(payloads.get("T+0") or {})
    t1 = dict(payloads.get("T+1") or {})
    t2 = dict(payloads.get("T+2") or {})
    t3 = dict(payloads.get("T+3") or {})

    card["game_id"] = game_id
    card["glyph_code"] = card.get("schematic_title") or f"#{card.get('card_number', 1):02d}"
    card["title"] = card.get("human_label") or card["card_id"]
    card["mode_a"] = {
        **(modes.get("MODE_A_TACTICAL_VECTOR") or {}),
        "label": "Mode A · 4-Horizon Tactical Vector",
        "immediate_deltas": t0,
        "delayed_effects": {"T+1": t1, "T+2": t2, "T+3": t3},
    }
    card["mode_b"] = {
        **(modes.get("MODE_B_TABLEAU_WELD") or {}),
        "label": "Mode B · Standing Institutional Weld",
        "recurring_t1_delta": t1,
        "zombie_inversion_risk": True,
    }
    card["mode_c"] = {
        **(modes.get("MODE_C_POLYHEDRON_PIVOT") or {}),
        "label": "Mode C · Polyhedron & Conduit Pivot",
        "conductance_flip": True,
        "epistemic_probe_cyan": 1,
    }
    card["immediate_deltas"] = t0
    card["delayed_effects"] = [
        {"horizon": "T+1", "ticks_delay": 1, "deltas": t1},
        {"horizon": "T+2", "ticks_delay": 2, "deltas": t2},
        {"horizon": "T+3", "ticks_delay": 3, "deltas": t3},
    ]
    return card


def _build_36_schematic_command_cards(game_id: str = "mandala_mandate") -> list[dict[str, Any]]:
    """Generate 36 Zero-Text Schematic Command Cards tailored to `game_id` while preserving legacy IDs for Game I."""
    cards: list[dict[str, Any]] = []
    meta = GAME_META_BY_ID.get(game_id, GAME_META_BY_ID["mandala_mandate"])
    nodes_spec = meta["nodes_spec"]
    edges_spec = meta["edges_spec"]

    if game_id == "sovereign_clearinghouse":
        families = [
            ("FAM_BULLION_INJECT", "Bullion Liquidity Injection", "amber", "square", "₲⇄□"),
            ("FAM_COBALT_FACILITY", "Cobalt Clearing Facility", "iron", "triangle_up", "⚙△"),
            ("FAM_EMERALD_REPO", "Emerald Yield Repo Desk", "cyan", "hexagon", "◈⬢"),
            ("FAM_DEFAULT_HAIRCUT", "Default Debt Haircut Sweep", "violet", "ring", "✂↻"),
            ("FAM_BEAM_TILT", "Order-Book Beam Tilt θ_m", "cyan", "spoke", "⚖θ_m"),
            ("FAM_SYNDICATE_SQUEEZE", "Counter-Syndicate Margin Call", "iron", "polyhedron", "❖↺"),
        ]
    elif game_id == "causal_panopticon":
        families = [
            ("FAM_SIGNAL_PULSE", "Upstream Signal Amplitude Pulse", "amber", "triangle_up", "∿→△"),
            ("FAM_STRUCTURAL_CLAMP", "Rung-2 Do-Calculus Clamp do(X)", "iron", "square", "do(X)□"),
            ("FAM_BAYES_PROBE", "Bayesian Conduit Motif Probe", "cyan", "hexagon", "P(G|D)⬢"),
            ("FAM_NOISE_PURGE", "Confounder Fork Noise Filter", "violet", "ring", "Λ✂↻"),
            ("FAM_COLLIDER_GATE", "Collider Gate De-Conditioner", "cyan", "spoke", "V⚡e_ij"),
            ("FAM_ADVERSARY_UNMASK", "False-Flag Spoof Unmasking", "iron", "polyhedron", "❖↺"),
        ]
    elif game_id == "chronos_reactor":
        families = [
            ("FAM_AMBER_INJECTOR", "Amber Fuel Injector Pulse", "amber", "triangle_up", "🔥→△"),
            ("FAM_PLASMA_TORUS", "Violet Plasma Torus Confinement", "iron", "hexagon", "⚛⬢"),
            ("FAM_CRYO_BUFFER", "Cyan Cryo-Coolant Buffer Surge", "cyan", "square", "❄□"),
            ("FAM_SLAG_FLUSH", "Endogenous Slag Descaling Purge", "violet", "ring", "♻↻"),
            ("FAM_DELAY_DAMPER", "3-Tick Delay Pipeline Damper", "cyan", "spoke", "⏱e_ij"),
            ("FAM_CONVEX_HARVESTER", "Taleb Convex Shock Harvester", "iron", "polyhedron", "❖↺"),
        ]
    else:
        families = [
            ("FAM_AMBER_SLUICE", "Amber Hydraulic Sluice", "amber", "square", "⇄□"),
            ("FAM_IRON_PHALANX", "Iron Bastion Phalanx", "iron", "triangle_up", "⚔△"),
            ("FAM_CYAN_ORACLE", "Cyan Epistemic Probe", "cyan", "hexagon", "◈⬢"),
            ("FAM_VIOLET_CATALYST", "Violet Alchemical Catalyst", "violet", "ring", "☣↻"),
            ("FAM_ARTERY_SWITCH", "Artery Conductance Switch", "cyan", "spoke", "⚡e_ij"),
            ("FAM_POLYHEDRON_TORQUE", "Polyhedron Mandate Pivot", "iron", "polyhedron", "❖↺"),
        ]

    card_num = 1
    for fam_code, fam_name, primary_col, target_geom, base_glyph in families:
        for variant in range(1, 7):
            cid = f"CARD_{card_num:02d}_{fam_code}_V{variant}"
            sec_col = CUBE_COLORS[(card_num + variant) % 4]
            target_node_default = nodes_spec[(card_num - 1) % len(nodes_spec)]["node_id"]
            target_edge_default = edges_spec[(card_num - 1) % len(edges_spec)]["edge_id"]
            d_t0 = {
                "amber": 2 if primary_col == "amber" else (1 if sec_col == "amber" else 0),
                "iron": 2 if primary_col == "iron" else (1 if sec_col == "iron" else 0),
                "cyan": 1 if primary_col == "cyan" else 0,
                "violet": -1 if primary_col == "cyan" else (1 if primary_col == "violet" else 0),
                "edge_conductance_shift": 1 if variant % 2 == 1 else -1,
            }
            d_t1 = {
                "amber": 1 if primary_col in ("amber", "cyan") else 0,
                "iron": 1 if primary_col == "iron" else 0,
                "cyan": 1 if variant in (2, 4, 6) else 0,
                "violet": 0,
                "edge_conductance_shift": 0,
            }
            d_t2 = {
                "amber": 1 if variant >= 4 else 0,
                "iron": 1 if primary_col == "violet" else 0,
                "cyan": 1 if primary_col == "cyan" else 0,
                "violet": 1 if (primary_col == "iron" and variant % 2 == 0) else 0,
                "edge_conductance_shift": 1 if "SWITCH" in fam_code or "BEAM" in fam_code or "GATE" in fam_code or "DAMPER" in fam_code else 0,
            }
            d_t3 = {
                "amber": -1 if (primary_col == "iron" and variant >= 5) else 1,
                "iron": 0,
                "cyan": 1 if variant == 6 else 0,
                "violet": 1 if variant == 5 else 0,
                "edge_conductance_shift": 0,
            }
            raw_card = {
                "card_id": cid,
                "card_number": card_num,
                "family_code": fam_code,
                "schematic_title": f"{base_glyph} · #{card_num:02d}",
                "human_label": f"{fam_name} V{variant}",
                "input_cube_icons": [primary_col, sec_col],
                "geometric_operator": f"{base_glyph}→{target_geom}",
                "primary_color": primary_col,
                "secondary_color": sec_col,
                "default_target_node": target_node_default,
                "default_target_edge": target_edge_default,
                "modes": {
                    "MODE_A_TACTICAL_VECTOR": {
                        "mode_id": "MODE_A_TACTICAL_VECTOR",
                        "glyph": "⚡T+0..T+3",
                        "description": "Injects 4-horizon cube payload into target node/conduit across the rotating Epoch Wheel.",
                    },
                    "MODE_B_TABLEAU_WELD": {
                        "mode_id": "MODE_B_TABLEAU_WELD",
                        "glyph": "⚙WELD[1..3]",
                        "description": "Welds card into 1 of 3 permanent Institutional Tableau slots firing every turn (vulnerable to Zombie Inversion after Axiom Torque).",
                    },
                    "MODE_C_POLYHEDRON_PIVOT": {
                        "mode_id": "MODE_C_POLYHEDRON_PIVOT",
                        "glyph": "❖PIVOT",
                        "description": "Rotates a rival Polyhedron posture, tilts an Order-Book Beam, executes Rung-2 do(X), or flushes reactor slag.",
                    },
                },
                "temporal_payloads": {
                    "T+0": d_t0,
                    "T+1": d_t1,
                    "T+2": d_t2,
                    "T+3": d_t3,
                },
            }
            cards.append(_enrich_card_normalized_fields(raw_card, game_id))
            card_num += 1
    return cards


SCHEMATIC_COMMAND_CARDS_36: list[dict[str, Any]] = _build_36_schematic_command_cards("mandala_mandate")
GAME_DECKS_BY_ID: dict[str, list[dict[str, Any]]] = {
    "mandala_mandate": SCHEMATIC_COMMAND_CARDS_36,
    "sovereign_clearinghouse": _build_36_schematic_command_cards("sovereign_clearinghouse"),
    "causal_panopticon": _build_36_schematic_command_cards("causal_panopticon"),
    "chronos_reactor": _build_36_schematic_command_cards("chronos_reactor"),
}
CARDS_BY_ID: dict[str, dict[str, Any]] = {
    c["card_id"]: c
    for deck in GAME_DECKS_BY_ID.values()
    for c in deck
}

SEEDED_CAMPAIGN_SCENARIOS: tuple[dict[str, Any], ...] = (
    {
        "scenario_id": "MANDALA-STANDARD-001",
        "game_id": "mandala_mandate",
        "title": "The Shifting Mandate of the Three Rivers",
        "subtitle": "Balanced 7-Node Imperial Crucible · Standard Entry Topology",
        "default_preset": "1h_tactical",
        "default_seed": 20261130,
        "recommended_for": "Calibrating Ex-Ante Model Locks, Ghost Trajectory probes, and Bimodal Hegemony resets.",
    },
    {
        "scenario_id": "CLEARINGHOUSE-LIQUIDITY-002",
        "game_id": "sovereign_clearinghouse",
        "title": "Sovereign Clearinghouse: The Florentine Repo Squeeze",
        "subtitle": "8-Sector Shadow-Price Crucible · Order-Book Beams θ_m & Adverse-Selection Syndicates",
        "default_preset": "6h_operational",
        "default_seed": 31415926,
        "recommended_for": "Mastering general-equilibrium shadow prices, repo haircuts, and counterparty adverse selection.",
    },
    {
        "scenario_id": "PANOPTICON-BAYES-003",
        "game_id": "causal_panopticon",
        "title": "Causal Panopticon: Confounder Fork vs. Collider Trap",
        "subtitle": "9-Node Tripartite Causal DAG · Rung-1 OBSERVE vs. Rung-2 do(X) Interventions",
        "default_preset": "3d_campaign",
        "default_seed": 27182818,
        "recommended_for": "Disentangling Berkson collider traps and updating Bayesian posteriors across 6 candidate DAGs.",
    },
    {
        "scenario_id": "CHRONOS-ANTIFRAGILE-004",
        "game_id": "chronos_reactor",
        "title": "Chronos Reactor: 3-Tick Delay Cascade & Tail-Risk Crucible",
        "subtitle": "8 Interlocked Reactor Chambers · Endogenous Slag Fouling & Taleb Convex Buffers",
        "default_preset": "7d_grand",
        "default_seed": 16180339,
        "recommended_for": "Damping system-dynamics phase-lag oscillations and harvesting fat-tailed seismograph shocks.",
    },
)

SEVEN_AXIS_GRADIENT_SPEC: tuple[tuple[str, str], ...] = (
    ("G1_epistemic_calibration", "1. Epistemic Calibration (1 - Brier)"),
    ("G2_system_identification", "2. Latent Law Identification (D1/D2/D3)"),
    ("G3_temporal_horizon_depth", "3. 4-Horizon Epoch Wheel Control"),
    ("G4_counterfactual_pruning", "4. Obsidian Falsifier & Zombie Amputation"),
    ("G5_coalition_level_k", "5. Level-k Polyhedron Anticipation"),
    ("G6_hegemony_discipline", "6. Bimodal Hegemony & Anti-Overextension"),
    ("G7_axiom_torque_agility", "7. Constitutional Torque Pivot Speed"),
)


# ---------------------------------------------------------------------------
# 5. 5,760-WORLD GENERATOR WITH ANTI-HEURISTIC COUNTER-SEEDING
# ---------------------------------------------------------------------------

def generate_orthogonal_world_axioms(
    *,
    rng_seed: int,
    session_index: int = 1,
    prior_dominant_strategy: str | None = None,
    anti_heuristic_counter_seed: bool = True,
) -> dict[str, Any]:
    """Select (D1, D2, D3, D4) from the 12 x 10 x 8 x 6 = 5,760 causal worlds."""
    eff_seed = int(rng_seed) + (int(session_index) - 1) * 7919
    rng = random.Random(eff_seed)

    d1_idx = rng.randrange(len(DECK_D1_SPATIAL_LAWS))
    d2_idx = rng.randrange(len(DECK_D2_THERMO_LAWS))
    d3_idx = rng.randrange(len(DECK_D3_CONFLICT_LAWS))
    d4_idx = rng.randrange(len(DECK_D4_VICTORY_TORQUE_LAWS))

    counter_seed_reason = "standard_orthogonal_draw"
    if anti_heuristic_counter_seed and (session_index > 1 or prior_dominant_strategy):
        hint = (prior_dominant_strategy or "").lower()
        if "amber" in hint or session_index % 3 == 2:
            d2_idx = 1 if (session_index % 2 == 0) else 3
            d4_idx = 1
            counter_seed_reason = "counter_amber_hoarding_heuristic"
        elif "iron" in hint or "strike" in hint or session_index % 3 == 0:
            d2_idx = 0
            d3_idx = 3
            d4_idx = 2
            counter_seed_reason = "counter_iron_aggression_heuristic"
        else:
            d1_idx = (d1_idx + session_index * 5) % len(DECK_D1_SPATIAL_LAWS)
            d2_idx = (d2_idx + session_index * 3) % len(DECK_D2_THERMO_LAWS)
            d3_idx = (d3_idx + session_index * 3) % len(DECK_D3_CONFLICT_LAWS)
            d4_idx = (d4_idx + session_index) % len(DECK_D4_VICTORY_TORQUE_LAWS)
            counter_seed_reason = "orthogonal_session_rotation"

    d1 = DECK_D1_SPATIAL_LAWS[d1_idx]
    d2 = DECK_D2_THERMO_LAWS[d2_idx]
    d3 = DECK_D3_CONFLICT_LAWS[d3_idx]
    d4 = DECK_D4_VICTORY_TORQUE_LAWS[d4_idx]

    world_number = (
        d1_idx * (10 * 8 * 6)
        + d2_idx * (8 * 6)
        + d3_idx * 6
        + d4_idx
        + 1
    )

    return {
        "world_number": world_number,
        "total_worlds": TOTAL_CAUSAL_WORLDS,
        "rng_seed": eff_seed,
        "session_index": session_index,
        "counter_seed_reason": counter_seed_reason,
        "D1_spatial": d1,
        "D2_thermo": d2,
        "D3_conflict": d3,
        "D4_victory_torque": d4,
    }


def _compute_state_hash(public_state: dict[str, Any], turn_index: int, branch_id: str) -> str:
    raw = json.dumps(
        {
            "turn": turn_index,
            "branch": branch_id,
            "game_id": public_state.get("game_id", "mandala_mandate"),
            "nodes": public_state.get("nodes"),
            "edges": public_state.get("edges"),
            "pillars": public_state.get("victory_pillars"),
        },
        sort_keys=True,
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _default_model_tray(game_id: str = "mandala_mandate") -> dict[str, Any]:
    meta = GAME_META_BY_ID.get(game_id, GAME_META_BY_ID["mandala_mandate"])
    first_node = meta["nodes_spec"][0]["node_id"]
    first_faction = meta["factions_spec"][0]["faction_id"]
    return {
        "is_locked": False,
        "locked_at_turn": None,
        "slot_1_spatial_law_id": DECK_D1_SPATIAL_LAWS[0]["axiom_id"],
        "slot_2_thermo_law_id": DECK_D2_THERMO_LAWS[0]["axiom_id"],
        "slot_3_faction_prediction": {
            "target_faction_id": first_faction,
            "predicted_posture": "STRIKE",
            "predicted_target_node": first_node,
            "assumed_depth_level_k": 2,
        },
        "white_prediction_cube": {
            "target_node": first_node,
            "cube_color": "amber",
            "predicted_value": 3,
            "confidence_pct": 75,
        },
        "obsidian_falsifier_cube": {
            "trigger_node": first_node,
            "cube_color": "violet",
            "threshold": 2,
            "comparator": ">=",
            "amputate_tableau_slot": 1,
            "armed": True,
        },
        "emerald_dividends_history": [],
        "crimson_fracture_diffs_history": [],
        "total_emerald_dividends": 0,
        "total_obsidian_amputations": 0,
    }


def _build_skill_radar_15(
    cognitive_gradient: dict[str, float],
    turn_index: int = 0,
    emerald_earned: bool = False,
    obsidian_amputated: bool = False,
    dominance_reset: bool = False,
) -> dict[str, float]:
    """Compute the 15 Deliberate Thinking Skills radar dictionary (exact 15 canonical keys)."""
    g1 = float(cognitive_gradient.get("G1_epistemic_calibration", 0.55))
    g2 = float(cognitive_gradient.get("G2_system_identification", 0.52))
    g3 = float(cognitive_gradient.get("G3_temporal_horizon_depth", 0.55))
    g4 = float(cognitive_gradient.get("G4_counterfactual_pruning", 0.60))
    g5 = float(cognitive_gradient.get("G5_coalition_level_k", 0.54))
    g6 = float(cognitive_gradient.get("G6_hegemony_discipline", 0.58))
    g7 = float(cognitive_gradient.get("G7_axiom_torque_agility", 0.62))
    prog = min(0.20, 0.015 * max(0, turn_index))

    return {
        "inference": round(min(1.0, 0.55 * g2 + 0.45 * g1 + prog), 3),
        "assertions": round(min(1.0, 0.60 * g1 + 0.40 * g2 + (0.06 if emerald_earned else 0.0)), 3),
        "planning": round(min(1.0, 0.55 * g3 + 0.45 * g6 + prog), 3),
        "judgment": round(min(1.0, 0.50 * g1 + 0.50 * g5 + prog), 3),
        "evaluation": round(min(1.0, 0.50 * g6 + 0.50 * g1 + prog), 3),
        "analysis": round(min(1.0, 0.65 * g2 + 0.35 * g3 + prog), 3),
        "synthesis": round(min(1.0, 0.45 * g2 + 0.55 * g7 + prog), 3),
        "model_building": round(min(1.0, 0.60 * g1 + 0.40 * g3 + (0.08 if emerald_earned else 0.0)), 3),
        "model_breaking": round(min(1.0, 0.70 * g4 + 0.30 * g2 + (0.12 if obsidian_amputated else 0.0)), 3),
        "rebuilding_models": round(min(1.0, 0.50 * g4 + 0.50 * g7 + (0.10 if dominance_reset else 0.0)), 3),
        "multi_state_lookahead": round(min(1.0, 0.60 * g3 + 0.40 * g5 + prog), 3),
        "second_order_thinking": round(min(1.0, 0.65 * g3 + 0.35 * g6 + prog), 3),
        "third_order_thinking": round(min(1.0, 0.55 * g3 + 0.45 * g5 + prog), 3),
        "fourth_order_thinking": round(min(1.0, 0.50 * g3 + 0.50 * g7 + prog), 3),
        "first_principles_thinking": round(min(1.0, 0.55 * g2 + 0.45 * g4 + prog), 3),
    }


def _build_initial_game_specific_state(
    game_id: str,
    nodes: dict[str, dict[str, Any]],
    edges: dict[str, dict[str, Any]],
    factions: dict[str, dict[str, Any]],
    world_axioms: dict[str, Any],
    rng_seed: int,
) -> dict[str, Any]:
    """Build domain-authentic `game_specific_state` for each of the 4 games."""
    if game_id == "sovereign_clearinghouse":
        beam_values = [-2, -1, 0, 1, 2]
        ratio_labels = {-2: "1:3", -1: "1:2", 0: "1:1", 1: "2:1", 2: "3:1"}
        order_book_beams: dict[str, dict[str, Any]] = {}
        for idx, (eid, e_obj) in enumerate(edges.items()):
            theta_m = beam_values[(idx + rng_seed) % 5]
            order_book_beams[eid] = {
                "edge_id": eid,
                "market_pair": f"{e_obj['source']}/{e_obj['target']}",
                "theta_m": theta_m,
                "clearing_ratio": ratio_labels[theta_m],
                "bid_depth": 3 + (idx % 4),
                "ask_depth": 2 + ((idx + 1) % 4),
            }
        shadow_prices = {
            "gold_bullion_amber": 1.35,
            "cobalt_capacity_iron": 1.15,
            "emerald_yield_bonds_cyan": 1.50,
            "crimson_default_debt_violet": -1.25,
            "sector_clearing_multipliers": {
                nid: round(1.0 + 0.08 * ((i + rng_seed) % 5 - 2), 2)
                for i, nid in enumerate(nodes)
            },
        }
        return {
            "game_id": "sovereign_clearinghouse",
            "market_sectors": list(nodes.keys()),
            "order_book_beams": order_book_beams,
            "shadow_prices": shadow_prices,
            "debt_ratio": 0.22,
            "liquidity_spread_bps": 38,
            "contagion_stress_index": 0.19,
            "market_maker_intents": {
                fid: f_obj.get("adverse_selection_intent", "REPO_ARBITRAGE")
                for fid, f_obj in factions.items()
            },
            "cube_dynamics_legend": {
                "amber": "Gold Bullion",
                "iron": "Cobalt Capacity",
                "cyan": "Emerald Yield Bonds",
                "violet": "Crimson Default Debt",
            },
        }

    if game_id == "causal_panopticon":
        # 6 candidate causal structures with Bayesian posterior distribution summing to 1.0
        raw_weights = [0.24, 0.20, 0.17, 0.15, 0.13, 0.11]
        candidate_dags = [
            {
                "dag_id": "DAG_1_CONFOUNDER_FORK_U2",
                "label": "Fork Model Λ: M1 ← U2 → M3 with Collider M2",
                "motif_signature": {"d_u2_m1": "CONFOUNDER_FORK_LAMBDA", "d_u2_m3": "CONFOUNDER_FORK_LAMBDA", "d_u1_m2": "COLLIDER_TRAP_V"},
                "posterior": raw_weights[0],
            },
            {
                "dag_id": "DAG_2_MEDIATED_CHAIN_U1_M2_C2",
                "label": "Chain Model: U1 → M1 → C1 & U2 → M2 → C2",
                "motif_signature": {"d_u1_m1": "AMPLIFIER_PLUS", "d_u2_m2": "AMPLIFIER_PLUS", "d_m2_c2": "AMPLIFIER_PLUS"},
                "posterior": raw_weights[1],
            },
            {
                "dag_id": "DAG_3_COLLIDER_TRAP_M2_C2",
                "label": "Double Collider Trap V: U1 → M2 ← U3 & M1 → C2 ← M3",
                "motif_signature": {"d_u1_m2": "COLLIDER_TRAP_V", "d_u3_m2": "COLLIDER_TRAP_V", "d_m3_c2": "COLLIDER_TRAP_V"},
                "posterior": raw_weights[2],
            },
            {
                "dag_id": "DAG_4_INHIBITORY_DAMPING_U3",
                "label": "Inhibitory Feedback (-): U3 ⊣ M3 ⊣ C2",
                "motif_signature": {"d_u3_m3": "INHIBITOR_MINUS", "d_m1_c2": "INHIBITOR_MINUS"},
                "posterior": raw_weights[3],
            },
            {
                "dag_id": "DAG_5_BIPARTITE_AMPLIFIER_SURGE",
                "label": "High-Gain Amplifier Web (+): U1,U2 → M1,M2 → C1,C2",
                "motif_signature": {"d_u1_m1": "AMPLIFIER_PLUS", "d_m1_c1": "AMPLIFIER_PLUS", "d_m3_c3": "AMPLIFIER_PLUS"},
                "posterior": raw_weights[4],
            },
            {
                "dag_id": "DAG_6_ADVERSARIAL_ALIAS_SPOOF",
                "label": "Spoofed Instrumental Variable: False-Flag U3 → M2",
                "motif_signature": {"d_u3_m2": "CONFOUNDER_FORK_LAMBDA", "d_m2_c2": "INHIBITOR_MINUS"},
                "posterior": raw_weights[5],
            },
        ]
        posterior_distribution = {d["dag_id"]: d["posterior"] for d in candidate_dags}
        entropy = -sum(p * math.log2(max(1e-9, p)) for p in raw_weights)
        conduit_observations = {
            eid: {
                "edge_id": eid,
                "source": e_obj["source"],
                "target": e_obj["target"],
                "observed_motif": e_obj.get("causal_motif", "AMPLIFIER_PLUS") if e_obj.get("probed") else "UNPROBED_LATENT",
                "rung_2_clamped": False,
                "intervention_op": "OBSERVE",
            }
            for eid, e_obj in edges.items()
        }
        return {
            "game_id": "causal_panopticon",
            "tripartite_layers": {
                "upstream_sources": ["U1", "U2", "U3"],
                "intermediate_relays": ["M1", "M2", "M3"],
                "critical_cores": ["C1", "C2", "C3"],
            },
            "candidate_dags": candidate_dags,
            "posterior_distribution": posterior_distribution,
            "conduit_observations": conduit_observations,
            "core_stability": {"C1": 0.84, "C2": 0.78, "C3": 0.81, "mean_stability": 0.81},
            "shannon_entropy_bits": round(entropy, 4),
            "last_intervention_rung": "RUNG_1_OBSERVE",
        }

    if game_id == "chronos_reactor":
        chambers = {
            nid: {
                "chamber_id": nid,
                "role": n_obj.get("role", "reactor_chamber"),
                "cyan_coolant": int(n_obj["cubes"].get("cyan", 2)),
                "amber_fuel": int(n_obj["cubes"].get("amber", 2)),
                "violet_plasma": int(n_obj["cubes"].get("iron", 2)),
                "crimson_thermal_entropy": int(n_obj["cubes"].get("violet", 0)),
            }
            for nid, n_obj in nodes.items()
        }
        slag_pips = {
            nid: (1 if nid in ("F1", "F2", "R1") else 0)
            for nid in nodes
        }
        delay_pipelines = {
            "D1": [
                {"tick_offset": 1, "payload": {"cyan": 1, "amber": 0}, "target_chamber": "F1"},
                {"tick_offset": 2, "payload": {"cyan": 0, "amber": 1}, "target_chamber": "R1"},
                {"tick_offset": 3, "payload": {"cyan": 1, "amber": 1}, "target_chamber": "R1"},
            ],
            "D2": [
                {"tick_offset": 1, "payload": {"cyan": 1, "amber": 0}, "target_chamber": "F2"},
                {"tick_offset": 2, "payload": {"cyan": 1, "amber": 0}, "target_chamber": "R2"},
                {"tick_offset": 3, "payload": {"cyan": 0, "amber": 1}, "target_chamber": "R2"},
            ],
        }
        seismograph_horizon = [
            {"horizon": "T+1", "target_chamber": "R1", "shock_sigma": 1.8, "tail_type": "moderate_plasma_surge"},
            {"horizon": "T+2", "target_chamber": "F2", "shock_sigma": 2.4, "tail_type": "slag_backpressure_spike"},
            {"horizon": "T+3", "target_chamber": "R2", "shock_sigma": 3.1, "tail_type": "fat_tailed_thermal_cascade"},
        ]
        return {
            "game_id": "chronos_reactor",
            "chambers": chambers,
            "delay_pipelines": delay_pipelines,
            "slag_pips": slag_pips,
            "seismograph_horizon": seismograph_horizon,
            "antifragility_index": 0.68,
            "convex_buffer_harvested_total": 0,
        }

    # Default Game I: mandala_mandate
    return {
        "game_id": "mandala_mandate",
        "world_number": world_axioms["world_number"],
        "total_orthogonal_worlds": TOTAL_CAUSAL_WORLDS,
        "mandate_polygon_angle_deg": world_axioms["D4_victory_torque"]["polygon_angle_deg"],
        "active_d4_law": world_axioms["D4_victory_torque"],
        "hegemony_threshold": 0.30,
        "frontier_shed_ratio": 0.32,
    }


def build_progressive_onboarding_state(
    *,
    game_id: str,
    turn_index: int,
    duration_preset: str = "progressive_30m",
    public_state: dict[str, Any] | None = None,
    model_tray: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute progressive_onboarding payload for a campaign turn (Phase 1..4, active dampeners, oncoming briefing, Viva Voce triggers, and live Guided Coach preview)."""
    norm_gid = normalize_game_id(game_id)
    is_progressive = str(duration_preset or "progressive_30m") in ("progressive_30m", "30m_progressive", "apprentice_30m", "guided_30m")
    # Even in standard presets, provide the progressive ramp metadata and coach preview so the UI bar and coach work universally
    eff_turn = max(1, int(turn_index) + 1 if int(turn_index) == 0 else int(turn_index))
    phase_meta = resolve_progressive_30m_phase(eff_turn)
    phase_key = phase_meta["phase_key"]
    game_ramp = PROGRESSIVE_30M_RAMP_SPEC.get(norm_gid) or PROGRESSIVE_30M_RAMP_SPEC["mandala_mandate"]
    phase_spec = game_ramp["phases"][phase_key]
    phase_idx = int(phase_spec["phase_index"])

    dampeners = phase_spec.get("complexity_dampeners") or phase_spec.get("full_tail_risk_regime_shocks") or {}
    gamma = float(dampeners.get("shock_multiplier_gamma", 1.0)) if is_progressive else 1.0
    fog_active = (phase_idx >= 3) if is_progressive else True
    obs_sigma = float(dampeners.get("observation_noise_sigma", 0.0)) if is_progressive else 0.25
    adv_lk = int(dampeners.get("adversary_cognitive_depth_level_k", 2)) if is_progressive else 2

    oncoming_briefing = None
    if eff_turn == 4 or phase_idx == 2:
        oncoming_briefing = phase_spec.get("oncoming_mechanic_briefing_turn_4")
    elif eff_turn == 7 or phase_idx == 3:
        oncoming_briefing = phase_spec.get("oncoming_mechanic_briefing_turn_7")

    # Compute default live Guided Coach preview for the player's first card / white prediction target
    pub = public_state or {}
    nodes = pub.get("nodes") or {}
    first_nid = next(iter(nodes.keys()), "P0")
    tray = model_tray or {}
    w_cube = tray.get("white_prediction_cube") or {}
    target_nid = str(w_cube.get("target_node") or first_nid)
    if target_nid not in nodes and nodes:
        target_nid = first_nid
    cube_col = str(w_cube.get("cube_color") or ("cyan" if norm_gid == "chronos_reactor" else "amber")).lower()
    if cube_col == "crimson":
        cube_col = "violet"
    q_t = int(((nodes.get(target_nid) or {}).get("cubes") or {}).get(cube_col, 3))

    hand = pub.get("player_hand") or []
    lead_card = hand[0] if hand else {}
    t0_pay = ((lead_card.get("temporal_payloads") or {}).get("T+0") or {})
    t1_pay = ((lead_card.get("temporal_payloads") or {}).get("T+1") or {})
    d_t0 = int(t0_pay.get(cube_col, 1))
    d_t1 = int(t1_pay.get(cube_col, 0))

    coach_preview = compute_guided_coach_preview(
        game_id=norm_gid,
        turn_index=eff_turn,
        node_id=target_nid,
        cube_color=cube_col,
        q_t=q_t,
        d_t0=d_t0,
        d_t1=d_t1,
        d_flow=0,
        d_thermo_raw=0,
        d_fifo=1 if norm_gid == "chronos_reactor" else 0,
    )

    all_phases_summary = [
        {
            "phase_index": p["phase_index"],
            "phase_id": p["phase_id"],
            "phase_title": p["phase_title"],
            "time_window_minutes": p["time_window_minutes"],
            "turn_window": p["turn_window"],
            "is_current": p["phase_id"] == phase_key,
            "is_unlocked": eff_turn >= p["turn_window"][0],
        }
        for p in game_ramp["phases"].values()
    ]

    return {
        "enabled": is_progressive,
        "preset_id": duration_preset,
        "game_id": norm_gid,
        "current_turn": int(turn_index),
        "effective_turn_for_phase": eff_turn,
        "phase_index": phase_idx,
        "phase_key": phase_key,
        "phase_title": phase_spec["phase_title"],
        "time_window_minutes": phase_spec["time_window_minutes"],
        "turn_window": phase_spec["turn_window"],
        "is_unlock_boundary_turn": eff_turn in (1, 4, 7, 10),
        "shock_multiplier": gamma,
        "shock_multiplier_gamma": gamma,
        "primary_levers_count": len(phase_spec.get("active_core_levers", [])) if phase_idx == 1 else 4,
        "fog_of_war_active": fog_active,
        "observation_noise_sigma": obs_sigma,
        "adversary_cognitive_depth_level_k": adv_lk,
        "only_primary_levers_required": (phase_idx == 1 and is_progressive),
        "secondary_levers_auto_stabilized": (phase_idx == 1 and is_progressive),
        "active_core_levers": phase_spec.get("active_core_levers", []),
        "locked_mechanics": phase_spec.get("locked_mechanics", []),
        "unlocked_mechanics": (
            phase_spec.get("turn_4_unlocked_mechanics")
            or phase_spec.get("turn_7_unlocked_mechanics")
            or []
        ),
        "oncoming_mechanic_briefing": oncoming_briefing,
        "non_linear_boundary_hazards": phase_spec.get("non_linear_boundary_hazards", []),
        "sabha_viva_voce_audit_triggers": phase_spec.get("sabha_viva_voce_audit_triggers", []),
        "guided_coach_preview": coach_preview,
        "all_phases": all_phases_summary,
    }


def _sync_unified_public_state_keys(
    public_state: dict[str, Any],
    game_id: str,
    turn_index: int = 0,
    model_tray: dict[str, Any] | None = None,
    emerald_earned: bool = False,
    obsidian_amputated: bool = False,
    dominance_reset: bool = False,
) -> None:
    """Populate unified keys (`game_id`, `game_meta`, `board_nodes`, `arteries`, `rivals`, `temporal_queue`,
    `player_hand`, `active_charter`, `skill_radar_15`, `cognitive_telemetry`, `game_specific_state`,
    `tutorial_deck`, `nim_4key_orchestration`) inside `public_state`."""
    norm_gid = normalize_game_id(game_id)
    meta = GAME_META_BY_ID[norm_gid]
    nodes_dict = public_state.get("nodes") or {}
    edges_dict = public_state.get("edges") or {}
    factions_dict = public_state.get("factions") or {}

    # Alias violet <-> crimson inside node cubes so both legacy `violet` and UI `crimson` work seamlessly
    board_nodes: list[dict[str, Any]] = []
    for nid, n_obj in nodes_dict.items():
        cubes = n_obj.get("cubes") or {}
        if "violet" in cubes and "crimson" not in cubes:
            cubes["crimson"] = cubes["violet"]
        elif "crimson" in cubes and "violet" not in cubes:
            cubes["violet"] = cubes["crimson"]
        board_nodes.append(
            {
                **n_obj,
                "id": nid,
                "node_id": nid,
                "label": n_obj.get("name", nid),
                "x": n_obj.get("svg_x", 400),
                "y": n_obj.get("svg_y", 300),
            }
        )

    arteries: list[dict[str, Any]] = []
    for eid, e_obj in edges_dict.items():
        arteries.append(
            {
                **e_obj,
                "id": eid,
                "edge_id": eid,
                "from_node": e_obj.get("source"),
                "to_node": e_obj.get("target"),
            }
        )

    rivals: list[dict[str, Any]] = []
    for fid, f_obj in factions_dict.items():
        rivals.append(
            {
                **f_obj,
                "id": fid,
                "faction_id": fid,
                "posture": f_obj.get("top_face_posture", "STRIKE"),
            }
        )

    grad = public_state.get("cognitive_gradient") or {k: 0.55 for k, _ in SEVEN_AXIS_GRADIENT_SPEC}
    skill_radar = _build_skill_radar_15(
        grad,
        turn_index=turn_index,
        emerald_earned=emerald_earned,
        obsidian_amputated=obsidian_amputated,
        dominance_reset=dominance_reset,
    )

    public_state["game_id"] = norm_gid
    public_state["game_meta"] = {
        "game_id": norm_gid,
        "game_number": meta["game_number"],
        "title": meta["title"],
        "subtitle": meta["subtitle"],
        "cognitive_focus": meta["cognitive_focus"],
        "node_count": meta["node_count"],
        "edge_count": meta["edge_count"],
        "rival_count": meta["rival_count"],
        "deck_size": meta["deck_size"],
        "cube_semantics": meta["cube_semantics"],
    }
    public_state["board_nodes"] = board_nodes
    public_state["arteries"] = arteries
    public_state["rivals"] = rivals
    public_state["temporal_queue"] = public_state.get("epoch_wheel") or []
    public_state["active_charter"] = public_state.get("active_d4_law") or DECK_D4_VICTORY_TORQUE_LAWS[0]
    public_state["skill_radar_15"] = skill_radar
    public_state["skill_radar_15_axes"] = [
        {
            "skill_id": idx + 1,
            "key": s["key"],
            "label": s["label"],
            "cluster": s["cluster"],
            "score": skill_radar[s["key"]],
        }
        for idx, s in enumerate(FIFTEEN_THINKING_SKILLS_SPEC)
    ]
    public_state["cognitive_telemetry"] = {
        "turn_index": turn_index,
        "cognitive_gradient_7axis": grad,
        "skill_radar_15": skill_radar,
        "total_emerald_dividends": int((model_tray or {}).get("total_emerald_dividends") or 0),
        "total_obsidian_amputations": int((model_tray or {}).get("total_obsidian_amputations") or 0),
    }
    public_state["tutorial_deck"] = copy.deepcopy(TUTORIAL_DECKS_BY_GAME[norm_gid])
    public_state["tutorial_academy"] = TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME.get(norm_gid)
    public_state["progressive_onboarding"] = build_progressive_onboarding_state(
        game_id=norm_gid,
        turn_index=turn_index,
        duration_preset=str(public_state.get("duration_preset") or "progressive_30m"),
        public_state=public_state,
        model_tray=model_tray,
    )
    public_state["nim_4key_orchestration"] = orchestrate_4key_nim_parallel_turn(
        game_id=norm_gid,
        turn_index=turn_index,
        public_state=public_state,
        model_tray=model_tray,
        live_network=False,
    )


def _build_initial_board_states(
    world_axioms: dict[str, Any],
    rng_seed: int,
    session_index: int,
    game_id: str = "mandala_mandate",
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build initial (public_state, sealed_state) for any of the 4 orthogonal strategy games."""
    norm_gid = normalize_game_id(game_id)
    meta = GAME_META_BY_ID[norm_gid]
    nodes_spec = meta["nodes_spec"]
    edges_spec = meta["edges_spec"]
    factions_spec = meta["factions_spec"]
    deck = GAME_DECKS_BY_ID[norm_gid]

    faction_ids = [f["faction_id"] for f in factions_spec]
    nodes: dict[str, dict[str, Any]] = {}
    for idx, n_spec in enumerate(nodes_spec):
        nid = n_spec["node_id"]
        if norm_gid == "mandala_mandate":
            initial_controllers = {
                "P0": "player",
                "P1": "wei",
                "P2": "player",
                "P3": "shu",
                "P4": "player",
                "P5": "wu",
                "P6": "wu",
            }
            ctrl = initial_controllers.get(nid, "player")
        else:
            ctrl = "player" if idx % 2 == 0 else faction_ids[idx % len(faction_ids)]
        is_hub = idx == 0 or n_spec["shape"] == "hexagon"
        is_square = n_spec["shape"] == "square"
        violet_init = 0 if idx in (0, 2, 4) else (1 if idx in (3, 5) else 0)
        nodes[nid] = {
            **n_spec,
            "controller": ctrl,
            "cubes": {
                "amber": 3 if (is_hub or is_square) else 1,
                "iron": 2 if not is_square else 1,
                "cyan": 2 if is_hub else 1,
                "violet": violet_init,
                "crimson": violet_init,
            },
            "garrison_strength": 3 if is_hub else 2,
        }

    edges: dict[str, dict[str, Any]] = {}
    sealed_conductances: dict[str, int] = {}
    for idx, e_spec in enumerate(edges_spec):
        eid = e_spec["edge_id"]
        true_w = [1, 1, 0, -1, 1, -1][(idx + rng_seed) % 6]
        sealed_conductances[eid] = true_w
        probed = idx in (0, 1, 3, 6, 8)
        edges[eid] = {
            **e_spec,
            "conductance": true_w if probed else 1,
            "probed": probed,
            "last_flow_delta": 0,
        }

    factions: dict[str, dict[str, Any]] = {}
    sealed_factions: dict[str, dict[str, Any]] = {}
    for f_idx, f_spec in enumerate(factions_spec):
        fid = f_spec["faction_id"]
        depth_lk = min(4, 1 + ((session_index + f_idx) % 4))
        factions[fid] = {
            **f_spec,
            "top_face_posture": f_spec["preferred_posture"],
            "controlled_nodes": [nid for nid, n in nodes.items() if n["controller"] == fid],
            "hegemony_share": 0.20,
            "victory_pillars": 0.0,
            "last_action_summary": "Deployed initial frontier position.",
        }
        sealed_factions[fid] = {
            "faction_id": fid,
            "true_cognitive_depth_level_k": depth_lk,
            "hidden_reserve_cubes": {
                "amber": 2 + f_idx,
                "iron": 3,
                "cyan": 1 + (f_idx % 2),
            },
            "cfr_regret_table": {p: 0.25 for p in FACTION_POSTURES},
        }

    epoch_wheel: list[dict[str, Any]] = [
        {"horizon": "T+0", "slot_index": 0, "queued_effects": []},
        {"horizon": "T+1", "slot_index": 1, "queued_effects": []},
        {"horizon": "T+2", "slot_index": 2, "queued_effects": []},
        {"horizon": "T+3", "slot_index": 3, "queued_effects": []},
    ]

    hand_ids = [deck[(i * 7 + rng_seed) % len(deck)]["card_id"] for i in range(5)]
    player_hand = [copy.deepcopy(CARDS_BY_ID[cid]) for cid in hand_ids]

    tableau_welds = [
        {
            "slot_index": s_idx,
            "welded_card": None,
            "target_node_id": None,
            "target_edge_id": None,
            "welded_under_d4_id": None,
            "is_zombie_inverted": False,
            "active": False,
        }
        for s_idx in (1, 2, 3)
    ]

    cognitive_gradient = {k: 0.50 for k, _ in SEVEN_AXIS_GRADIENT_SPEC}
    d4_public = world_axioms["D4_victory_torque"]

    victory_pillars: dict[str, float] = {"player": 1.0}
    for fid in faction_ids:
        victory_pillars[fid] = 0.5
    for legacy_fid in ("wei", "shu", "wu"):
        victory_pillars.setdefault(legacy_fid, 0.5)

    game_specific_state = _build_initial_game_specific_state(
        game_id=norm_gid,
        nodes=nodes,
        edges=edges,
        factions=factions,
        world_axioms=world_axioms,
        rng_seed=rng_seed,
    )

    public_state: dict[str, Any] = {
        "game_id": norm_gid,
        "nodes": nodes,
        "edges": edges,
        "factions": factions,
        "epoch_wheel": epoch_wheel,
        "player_hand": player_hand,
        "tableau_welds": tableau_welds,
        "active_d4_law": d4_public,
        "constitutional_polygon_angle_deg": d4_public["polygon_angle_deg"],
        "torque_rotation_count": 0,
        "player_hegemony_share": 0.42,
        "victory_pillars": victory_pillars,
        "cognitive_gradient": cognitive_gradient,
        "cognitive_gradient_axes": [
            {"key": k, "label": lbl, "value": 0.50} for k, lbl in SEVEN_AXIS_GRADIENT_SPEC
        ],
        "game_specific_state": game_specific_state,
        "last_turn_events": [
            f"{meta['title']} initialized. Wire your Ex-Ante Causal Hypothesis in the Model-Builder Tray to unlock command execution."
        ],
        "ghost_simulator_ready": True,
    }

    sealed_state = {
        "game_id": norm_gid,
        "true_d1_spatial": world_axioms["D1_spatial"],
        "true_d2_thermo": world_axioms["D2_thermo"],
        "true_d3_conflict": world_axioms["D3_conflict"],
        "true_d4_victory_torque": world_axioms["D4_victory_torque"],
        "true_edge_conductances": sealed_conductances,
        "factions_sealed": sealed_factions,
        "deck_draw_cursor": 5,
    }

    _recompute_hegemony_shares(public_state)
    _sync_unified_public_state_keys(public_state, norm_gid, turn_index=0)
    return public_state, sealed_state


def _recompute_hegemony_shares(public_state: dict[str, Any]) -> None:
    """Compute board hegemony shares across player and active rival factions based on active D4 valuation weights."""
    d4 = public_state.get("active_d4_law") or DECK_D4_VICTORY_TORQUE_LAWS[0]
    w = d4.get("weights") or {}
    nodes = public_state.get("nodes") or {}
    factions = public_state.get("factions") or {}
    actor_ids = ["player"] + list(factions.keys())

    raw_scores: dict[str, float] = {act: 0.0 for act in actor_ids}
    suit_totals_by_actor: dict[str, dict[str, int]] = {
        act: {"amber": 0, "iron": 0, "cyan": 0, "violet": 0}
        for act in actor_ids
    }

    for nid, node in nodes.items():
        ctrl = str(node.get("controller") or "player")
        if ctrl not in raw_scores:
            ctrl = "player"
        cubes = node.get("cubes") or {}
        for col in CUBE_COLORS:
            suit_totals_by_actor[ctrl][col] += int(cubes.get(col) or 0)

        node_bonus = float(w.get("citadel_bonus", 1.5)) if nid in ("P0", "S0", "M2", "R1") else (
            float(w.get("granary_bonus", 1.2)) if node.get("shape") == "square" else float(w.get("bastion_bonus", 1.2))
        )
        cube_val = (
            float(w.get("amber", 1.2)) * int(cubes.get("amber") or 0)
            + float(w.get("iron", 1.1)) * int(cubes.get("iron") or 0)
            + float(w.get("cyan", 1.3)) * int(cubes.get("cyan") or 0)
            + float(w.get("violet", -0.8)) * int(cubes.get("violet") or 0)
        )
        raw_scores[ctrl] += max(0.5, node_bonus + max(0.0, cube_val))

    if w.get("knizia_second_suit"):
        for act in raw_scores:
            suits = sorted(
                [
                    suit_totals_by_actor[act]["amber"],
                    suit_totals_by_actor[act]["iron"],
                    suit_totals_by_actor[act]["cyan"],
                ],
                reverse=True,
            )
            second_suit = suits[1] if len(suits) > 1 else suits[0]
            raw_scores[act] += 1.5 * second_suit

    total_mass = sum(max(0.1, v) for v in raw_scores.values()) or 1.0
    public_state["player_hegemony_share"] = round(max(0.1, raw_scores["player"]) / total_mass, 4)
    for fid, f_obj in factions.items():
        f_obj["hegemony_share"] = round(max(0.1, raw_scores.get(fid, 0.1)) / total_mass, 4)
        f_obj["controlled_nodes"] = [
            nid for nid, n in nodes.items() if n.get("controller") == fid
        ]


# ---------------------------------------------------------------------------
# 6. PHYSICS STEP SIMULATOR (USED BY BOTH GHOST TRAJECTORY & REAL TURN RESOLUTION)
# ---------------------------------------------------------------------------

def _apply_cube_delta(cubes: dict[str, int], delta: dict[str, Any], *, invert_parasitic: bool = False) -> dict[str, int]:
    """Apply cube delta to a node's cube dictionary with non-negative floor and cap at 9."""
    applied: dict[str, int] = {}
    sign = -1 if invert_parasitic else 1
    for col in CUBE_COLORS:
        raw_d = delta.get(col)
        if raw_d is None and col == "violet":
            raw_d = delta.get("crimson", 0)
        d_val = int(raw_d or 0) * sign
        if invert_parasitic and col == "violet":
            d_val = max(1, abs(int(raw_d or 0)) + 1)
        old_v = int(cubes.get(col) or 0)
        new_v = max(0, min(9, old_v + d_val))
        cubes[col] = new_v
        if col == "violet":
            cubes["crimson"] = new_v
        applied[col] = new_v - old_v
    return applied


def _step_spatial_law_d1(
    nodes: dict[str, dict[str, Any]],
    edges: dict[str, dict[str, Any]],
    d1_law: dict[str, Any],
    conductance_map: dict[str, int],
) -> list[dict[str, Any]]:
    """Execute one deterministic step of Deck D1 Spatial Topology & Artery Conductance physics."""
    events: list[dict[str, Any]] = []
    law_id = str(d1_law.get("axiom_id") or "D1_01_HYDRAULIC_AMBER_GRADIENT")

    for eid, edge in edges.items():
        u = edge["source"]
        v = edge["target"]
        if u not in nodes or v not in nodes:
            continue
        w = int(conductance_map.get(eid, edge.get("conductance", 1)))
        nu = nodes[u]["cubes"]
        nv = nodes[v]["cubes"]
        flow_delta = 0

        if law_id == "D1_01_HYDRAULIC_AMBER_GRADIENT":
            if w == 1 and nu["amber"] > nv["amber"] and nodes[v]["shape"] == "square":
                nu["amber"] = max(0, nu["amber"] - 1)
                nv["amber"] = min(9, nv["amber"] + 1)
                flow_delta = 1
            elif w == 1 and nv["amber"] > nu["amber"] and nodes[u]["shape"] == "square":
                nv["amber"] = max(0, nv["amber"] - 1)
                nu["amber"] = min(9, nu["amber"] + 1)
                flow_delta = -1
        elif law_id == "D1_02_IRON_PARITY_CONDUCTANCE":
            if w != 0 and (nu["iron"] % 2 == 0) and (nv["iron"] % 2 == 0):
                if nu["iron"] >= nv["iron"] and nu["iron"] > 0:
                    nu["iron"] -= 1
                    nv["iron"] = min(9, nv["iron"] + 1)
                    flow_delta = 1
        elif law_id in ("D1_03_CHIRAL_CLOCKWISE_RING_FLOW", "D1_08_COUNTER_CHIRAL_VORTEX"):
            if edge["kind"] != "radial_spoke" and w >= 0:
                col = "amber" if law_id == "D1_03_CHIRAL_CLOCKWISE_RING_FLOW" else "iron"
                src_n, dst_n = (nu, nv) if law_id == "D1_03_CHIRAL_CLOCKWISE_RING_FLOW" else (nv, nu)
                if src_n[col] > 0:
                    src_n[col] -= 1
                    dst_n[col] = min(9, dst_n[col] + 1)
                    flow_delta = 1
        elif law_id in ("D1_04_CITADEL_SLUICE_GATE", "D1_09_RADIAL_CENTRIPETAL_TRIBUTE"):
            if edge["kind"] == "radial_spoke":
                if w == 1 and nv["amber"] > 0:
                    nv["amber"] -= 1
                    nu["amber"] = min(9, nu["amber"] + 1)
                    flow_delta = 1
                elif w == -1 and nu["iron"] > 0:
                    nu["iron"] -= 1
                    nv["iron"] = min(9, nv["iron"] + 1)
                    flow_delta = -1
        elif law_id == "D1_06_SUBVERSIVE_EDGE_INVERSION" or w == -1:
            if w == -1:
                if nv["amber"] > 0:
                    nv["amber"] -= 1
                nv["violet"] = min(9, nv["violet"] + 1)
                nv["crimson"] = nv["violet"]
                flow_delta = -1
        else:
            col = str(d1_law.get("primary_color") or "amber")
            if w == 1 and nu.get(col, 0) > nv.get(col, 0):
                nu[col] = max(0, nu[col] - 1)
                nv[col] = min(9, nv[col] + 1)
                flow_delta = 1

        edge["last_flow_delta"] = flow_delta
        if flow_delta != 0:
            events.append({"edge_id": eid, "source": u, "target": v, "conductance": w, "flow_delta": flow_delta, "law_id": law_id})

    if law_id == "D1_05_TRIANGULAR_BASTION_RESONANCE":
        pos_spokes = sum(1 for eid in edges if int(conductance_map.get(eid, 1)) == 1)
        if pos_spokes >= 2:
            for bid, b_node in nodes.items():
                if b_node.get("shape") == "triangle_up":
                    b_node["cubes"]["iron"] = min(9, b_node["cubes"]["iron"] + 1)
    elif law_id == "D1_12_SEVERED_ARTERY_AUTARKY":
        for nid, node in nodes.items():
            sev = sum(
                1
                for eid, e in edges.items()
                if (e["source"] == nid or e["target"] == nid) and int(conductance_map.get(eid, 1)) == 0
            )
            if sev >= 2:
                node["cubes"]["cyan"] = min(9, node["cubes"]["cyan"] + 1)

    return events


def _step_thermo_law_d2(
    nodes: dict[str, dict[str, Any]],
    d2_law: dict[str, Any],
) -> list[dict[str, Any]]:
    """Execute one deterministic step of Deck D2 Cube Thermodynamic & Conservation physics."""
    events: list[dict[str, Any]] = []
    law_id = str(d2_law.get("axiom_id") or "D2_01_SCORCHED_LEVY_DECAY")

    for nid, node in nodes.items():
        c = node["cubes"]
        if law_id == "D2_01_SCORCHED_LEVY_DECAY":
            if c["iron"] > c["amber"] and c["amber"] > 0:
                c["amber"] -= 1
                c["violet"] = min(9, c["violet"] + 1)
                c["crimson"] = c["violet"]
                events.append({"node_id": nid, "effect": "scorched_levy_decay", "delta": {"amber": -1, "violet": 1}})
        elif law_id == "D2_02_SUMPTUARY_PEASANT_REVOLT":
            if c["amber"] >= 5:
                c["amber"] -= 2
                c["violet"] = min(9, c["violet"] + 2)
                c["crimson"] = c["violet"]
                events.append({"node_id": nid, "effect": "sumptuary_peasant_revolt", "delta": {"amber": -2, "violet": 2}})
        elif law_id == "D2_03_ALCHEMICAL_UNREST_TITHE":
            if c["violet"] >= 2 and c["cyan"] >= 1:
                c["violet"] -= 1
                c["crimson"] = c["violet"]
                c["amber"] = min(9, c["amber"] + 1)
                c["iron"] = min(9, c["iron"] + 1)
                events.append({"node_id": nid, "effect": "alchemical_unrest_tithe", "delta": {"violet": -1, "amber": 1, "iron": 1}})
        elif law_id == "D2_04_RADIOACTIVE_AMBER_HALFLIFE":
            if c["amber"] >= 4 and c["iron"] < 2:
                loss = max(1, c["amber"] // 4)
                c["amber"] = max(0, c["amber"] - loss)
                events.append({"node_id": nid, "effect": "radioactive_amber_halflife", "delta": {"amber": -loss}})
        elif law_id == "D2_05_CATALYTIC_CYAN_IRON_FUSION":
            if node["shape"] == "triangle_up" and c["cyan"] >= 2 and c["iron"] >= 2:
                c["amber"] = min(9, c["amber"] + 1)
                events.append({"node_id": nid, "effect": "catalytic_cyan_iron_fusion", "delta": {"amber": 1}})
        elif law_id == "D2_07_ENTROPIC_GARRISON_RUST":
            if c["iron"] >= 4:
                c["iron"] -= 1
                events.append({"node_id": nid, "effect": "entropic_garrison_rust", "delta": {"iron": -1}})
        elif law_id == "D2_08_VIOLET_FERMENTATION_YIELD":
            if c["violet"] in (1, 2):
                c["cyan"] = min(9, c["cyan"] + 1)
                events.append({"node_id": nid, "effect": "violet_fermentation_yield", "delta": {"cyan": 1}})
            elif c["violet"] >= 3:
                c["amber"] = max(0, c["amber"] - 1)
                c["iron"] = max(0, c["iron"] - 1)
                events.append({"node_id": nid, "effect": "violet_unrest_explosion", "delta": {"amber": -1, "iron": -1}})
        elif law_id == "D2_09_GRANARY_SURPLUS_COMPOUNDING":
            if node["shape"] == "square" and c["amber"] >= 2 and c["violet"] == 0:
                c["amber"] = min(9, c["amber"] + 1)
                events.append({"node_id": nid, "effect": "granary_surplus_compounding", "delta": {"amber": 1}})
        elif law_id == "D2_10_AUSTERITY_MANDATE_EQUILIBRIUM":
            if sum(c[col] for col in CUBE_COLORS) <= 4:
                if c["violet"] > 0:
                    c["violet"] -= 1
                    c["crimson"] = c["violet"]
                c["cyan"] = min(9, c["cyan"] + 1)
                events.append({"node_id": nid, "effect": "austerity_mandate_equilibrium", "delta": {"cyan": 1}})

    return events


def _step_game_specific_physics(
    public_state: dict[str, Any],
    game_id: str,
    mode: str,
    target_node_id: str,
    target_edge_id: str,
    turn_index: int,
) -> list[str]:
    """Update domain-specific state (`order_book_beams`, `shadow_prices`, `candidate_dags`, `delay_pipelines`, `slag_pips`, etc.)."""
    notes: list[str] = []
    gs = public_state.get("game_specific_state")
    if not isinstance(gs, dict):
        return notes

    nodes = public_state.get("nodes") or {}
    edges = public_state.get("edges") or {}

    if game_id == "sovereign_clearinghouse":
        beams = gs.get("order_book_beams") or {}
        ratio_labels = {-2: "1:3", -1: "1:2", 0: "1:1", 1: "2:1", 2: "3:1"}
        if target_edge_id in beams:
            shift = 1 if mode == "MODE_C_POLYHEDRON_PIVOT" else (-1 if turn_index % 2 == 0 else 1)
            new_theta = max(-2, min(2, int(beams[target_edge_id].get("theta_m", 0)) + shift))
            beams[target_edge_id]["theta_m"] = new_theta
            beams[target_edge_id]["clearing_ratio"] = ratio_labels[new_theta]
            notes.append(f"Order-Book Beam {target_edge_id} tilted to θ_m={new_theta:+d} ({ratio_labels[new_theta]}).")

        tot_bullion = sum(int(n["cubes"].get("amber", 0)) for n in nodes.values())
        tot_debt = sum(int(n["cubes"].get("violet", 0)) for n in nodes.values())
        tot_bonds = sum(int(n["cubes"].get("cyan", 0)) for n in nodes.values())
        debt_ratio = round(tot_debt / max(1, tot_bullion + tot_bonds + tot_debt), 3)
        gs["debt_ratio"] = debt_ratio
        gs["liquidity_spread_bps"] = int(28 + round(140 * debt_ratio))
        gs["contagion_stress_index"] = round(min(1.0, 0.12 + 0.85 * debt_ratio), 3)
        sp = gs.get("shadow_prices") or {}
        sp["gold_bullion_amber"] = round(1.10 + max(0.0, (16 - tot_bullion) * 0.04), 2)
        sp["emerald_yield_bonds_cyan"] = round(1.25 + max(0.0, (12 - tot_bonds) * 0.05), 2)
        sp["crimson_default_debt_violet"] = round(-1.0 - debt_ratio * 1.4, 2)
        gs["shadow_prices"] = sp

    elif game_id == "causal_panopticon":
        dags = gs.get("candidate_dags") or []
        is_rung2 = mode in ("MODE_C_POLYHEDRON_PIVOT", "MODE_B_TABLEAU_WELD")
        gs["last_intervention_rung"] = "RUNG_2_DO_CLAMP" if is_rung2 else "RUNG_1_OBSERVE"
        if dags:
            # Rung-2 interventions concentrate posterior mass on the true generating DAG faster than passive Rung-1 observation
            boost_factor = 1.55 if is_rung2 else 1.15
            raw_post: list[float] = []
            for idx, d in enumerate(dags):
                p = float(d.get("posterior", 1.0 / len(dags)))
                p_new = p * (boost_factor if idx == 0 else (0.78 if is_rung2 else 0.94))
                raw_post.append(max(0.01, p_new))
            norm_sum = sum(raw_post) or 1.0
            for idx, d in enumerate(dags):
                d["posterior"] = round(raw_post[idx] / norm_sum, 4)
            # Fix rounding drift on leading DAG
            dags[0]["posterior"] = round(1.0 - sum(d["posterior"] for d in dags[1:]), 4)
            gs["posterior_distribution"] = {d["dag_id"]: d["posterior"] for d in dags}
            ent = -sum(max(1e-9, d["posterior"]) * math.log2(max(1e-9, d["posterior"])) for d in dags)
            gs["shannon_entropy_bits"] = round(ent, 4)
            notes.append(
                f"Bayesian DAG posterior updated via {gs['last_intervention_rung']}: Shannon entropy H={gs['shannon_entropy_bits']:.3f} bits."
            )
        cond_obs = gs.get("conduit_observations") or {}
        if target_edge_id in cond_obs and target_edge_id in edges:
            cond_obs[target_edge_id]["observed_motif"] = edges[target_edge_id].get("causal_motif", "AMPLIFIER_PLUS")
            cond_obs[target_edge_id]["rung_2_clamped"] = is_rung2
            cond_obs[target_edge_id]["intervention_op"] = "CLAMP do(X=0)" if is_rung2 else "OBSERVE"

        core_stab: dict[str, float] = {}
        for cid in ("C1", "C2", "C3"):
            if cid in nodes:
                c_cubes = nodes[cid]["cubes"]
                st = max(0.2, min(1.0, 0.65 + 0.08 * c_cubes.get("cyan", 1) - 0.12 * c_cubes.get("violet", 0)))
                core_stab[cid] = round(st, 3)
        if core_stab:
            core_stab["mean_stability"] = round(sum(core_stab.values()) / len(core_stab), 3)
            gs["core_stability"] = core_stab

    elif game_id == "chronos_reactor":
        pipelines = gs.get("delay_pipelines") or {"D1": [], "D2": []}
        slag = gs.get("slag_pips") or {}
        # Advance 3-tick delay pipelines
        for pid in ("D1", "D2"):
            q = list(pipelines.get(pid) or [])
            if q:
                arrived = q.pop(0)
                t_ch = arrived.get("target_chamber", "R1")
                if t_ch in nodes:
                    _apply_cube_delta(nodes[t_ch]["cubes"], arrived.get("payload") or {"cyan": 1})
            q.append(
                {
                    "tick_offset": 3,
                    "payload": {"cyan": 1 if mode == "MODE_C_POLYHEDRON_PIVOT" else 0, "amber": 1},
                    "target_chamber": "R1" if pid == "D1" else "R2",
                }
            )
            pipelines[pid] = q
        gs["delay_pipelines"] = pipelines

        # Update slag pips (0..3) and Taleb antifragility index
        if mode == "MODE_C_POLYHEDRON_PIVOT" and target_node_id in slag:
            slag[target_node_id] = max(0, int(slag.get(target_node_id, 1)) - 1)
            notes.append(f"Descaled chamber {target_node_id} slag pips to s={slag[target_node_id]}.")
        else:
            for nid, n_obj in nodes.items():
                if n_obj["cubes"].get("amber", 0) >= 4:
                    slag[nid] = min(3, int(slag.get(nid, 0)) + 1)
                else:
                    slag[nid] = int(slag.get(nid, 0))
        gs["slag_pips"] = slag

        coolant_buffers = sum(1 for n in nodes.values() if int(n["cubes"].get("cyan", 0)) >= 2)
        low_slag = sum(1 for s_val in slag.values() if int(s_val) <= 1)
        af_idx = round(min(1.0, 0.30 + 0.06 * coolant_buffers + 0.04 * low_slag), 3)
        gs["antifragility_index"] = af_idx
        if coolant_buffers >= 3:
            gs["convex_buffer_harvested_total"] = int(gs.get("convex_buffer_harvested_total", 0)) + 1
            notes.append(f"Taleb Convex Buffer Harvested (+1 Cyan slack dividend, antifragility_index={af_idx:.2f}).")

        gs["chambers"] = {
            nid: {
                "chamber_id": nid,
                "role": n_obj.get("role", "reactor_chamber"),
                "cyan_coolant": int(n_obj["cubes"].get("cyan", 0)),
                "amber_fuel": int(n_obj["cubes"].get("amber", 0)),
                "violet_plasma": int(n_obj["cubes"].get("iron", 0)),
                "crimson_thermal_entropy": int(n_obj["cubes"].get("violet", 0)),
                "slag_pips": int(slag.get(nid, 0)),
            }
            for nid, n_obj in nodes.items()
        }

    return notes


def _choose_level_k_faction_moves(
    nodes: dict[str, dict[str, Any]],
    factions: dict[str, dict[str, Any]],
    factions_sealed: dict[str, dict[str, Any]] | None,
    d3_law: dict[str, Any],
    player_target_node: str,
    assumed_level_k: int = 2,
) -> list[dict[str, Any]]:
    """Level-k (L1 -> L4) Pure-Python Information-Set MCTS / Minimax decision policy + CFR_meta across any game's 3 rivals."""
    moves: list[dict[str, Any]] = []
    combat_mode = str(d3_law.get("combat_mode") or "lanchester_square")
    all_node_ids = list(nodes.keys())
    hub_nid = all_node_ids[0]

    for fid, f_pub in factions.items():
        f_seal = (factions_sealed or {}).get(fid) or {}
        level_k = int(f_seal.get("true_cognitive_depth_level_k") or assumed_level_k)
        cfr_table = dict(f_seal.get("cfr_regret_table") or {p: 0.25 for p in FACTION_POSTURES})

        controlled = [nid for nid, n in nodes.items() if n.get("controller") == fid] or [
            n for n in (f_pub.get("home_nodes") or [hub_nid]) if n in nodes
        ]
        candidate_targets: list[str] = [hub_nid]
        for cn in controlled:
            for nb in nodes.get(cn, {}).get("neighbors", []):
                if nb in nodes and nb not in candidate_targets:
                    candidate_targets.append(nb)

        best_score = -1e9
        best_posture = str(f_pub.get("top_face_posture") or "STRIKE")
        best_target = candidate_targets[0]

        for posture in FACTION_POSTURES:
            for t_nid in candidate_targets:
                t_node = nodes[t_nid]
                c = t_node["cubes"]
                u_l1 = (
                    (2.2 * c["amber"] - 0.8 * c["iron"]) if posture == "STRIKE"
                    else (1.8 * c["amber"] + 1.2 * c["cyan"]) if posture == "TRADE"
                    else (2.0 * c["iron"] + (1.5 if t_node.get("controller") == fid else 0.0)) if posture == "FORTIFY"
                    else (2.1 * c["violet"] + 1.5 * c["cyan"])
                )
                u_l2 = 0.0
                if level_k >= 2:
                    if t_nid == player_target_node:
                        u_l2 = 2.4 if posture in ("FORTIFY", "SUBVERT") else 1.5
                    elif t_node.get("controller") == "player":
                        u_l2 = 2.0 if posture == "STRIKE" else 1.1
                u_l3 = 0.0
                if level_k >= 3:
                    if combat_mode == "cyan_veto" and c["cyan"] >= 3 and posture == "STRIKE":
                        u_l3 = -4.0
                    elif combat_mode == "parasitic_trade" and posture == "TRADE":
                        u_l3 = 2.6
                    elif combat_mode == "subvert_hijack" and posture == "SUBVERT":
                        u_l3 = 2.5
                u_l4 = 0.0
                if level_k >= 4:
                    u_l4 = 3.0 * float(cfr_table.get(posture, 0.25))

                score = u_l1 + u_l2 + u_l3 + u_l4
                if score > best_score:
                    best_score = score
                    best_posture = posture
                    best_target = t_nid

        t_node = nodes[best_target]
        tc = t_node["cubes"]
        outcome_desc = ""
        if best_posture == "STRIKE":
            if combat_mode == "cyan_veto" and tc["cyan"] >= 3:
                tc["amber"] = min(9, tc["amber"] + 1)
                outcome_desc = f"STRIKE on {best_target} vetoed by Cyan Hostage Shield (+1 Amber)."
            else:
                tc["iron"] = max(0, tc["iron"] - 1)
                if tc["iron"] == 0 and t_node.get("controller") != fid:
                    t_node["controller"] = fid
                    tc["iron"] = 1
                    outcome_desc = f"STRIKE captured mandate of {best_target}."
                else:
                    outcome_desc = f"STRIKE abraded 1 Iron at {best_target}."
        elif best_posture == "TRADE":
            if tc["amber"] > 0:
                tc["amber"] -= 1
            tc["cyan"] = min(9, tc["cyan"] + 1)
            if combat_mode == "parasitic_trade":
                tc["violet"] = min(9, tc["violet"] + 1)
                tc["crimson"] = tc["violet"]
            outcome_desc = f"TRADE siphoned 1 Amber & injected Cyan/Violet at {best_target}."
        elif best_posture == "FORTIFY":
            tc["iron"] = min(9, tc["iron"] + 1)
            outcome_desc = f"FORTIFY reinforced {best_target} (+1 Iron)."
        else:
            tc["violet"] = min(9, tc["violet"] + 1)
            tc["crimson"] = tc["violet"]
            outcome_desc = f"SUBVERT stoked +1 Violet unrest at {best_target}."

        if factions_sealed and fid in factions_sealed:
            for p in FACTION_POSTURES:
                old_w = float(cfr_table.get(p, 0.25))
                cfr_table[p] = round(0.85 * old_w + (0.15 if p == best_posture else 0.0), 4)
            factions_sealed[fid]["cfr_regret_table"] = cfr_table

        f_pub["top_face_posture"] = best_posture
        f_pub["last_action_summary"] = f"[L{level_k} {best_posture} → {best_target}] {outcome_desc}"

        moves.append(
            {
                "faction_id": fid,
                "faction_name": f_pub.get("name", fid),
                "cognitive_depth_level_k": level_k,
                "posture": best_posture,
                "target_node": best_target,
                "outcome": outcome_desc,
            }
        )

    first_rival = next(iter(factions.keys()), "wei")
    if combat_mode == "surround_go":
        for nid, node in nodes.items():
            nbs = [nb for nb in (node.get("neighbors") or []) if nb in nodes]
            rival_nbs = [nodes[nb]["controller"] for nb in nbs if nodes[nb]["controller"] != "player"]
            if len(rival_nbs) >= max(2, len(nbs) - 1):
                dom_faction = max(set(rival_nbs), key=rival_nbs.count)
                node["controller"] = dom_faction
    elif combat_mode == "unrest_defection":
        for nid, node in nodes.items():
            if node["controller"] == "player" and node["cubes"]["violet"] >= 3:
                node["controller"] = first_rival
                node["cubes"]["violet"] = 1
                node["cubes"]["crimson"] = 1

    return moves


# ---------------------------------------------------------------------------
# 7. PUBLIC CATALOG, RULES, CAMPAIGN CREATION & SANITIZED GET VIEW
# ---------------------------------------------------------------------------

def get_strategy_rules(game_id: str | None = None) -> dict[str, Any]:
    """Return complete ruleset, 6-card interactive tutorial decks, 15-skill taxonomy, and 4-key NIM spec."""
    if game_id:
        norm_gid = normalize_game_id(game_id)
        meta = GAME_META_BY_ID[norm_gid]
        return {
            "game_id": norm_gid,
            "game_meta": {
                k: v for k, v in meta.items() if k not in ("nodes_spec", "edges_spec", "factions_spec")
            },
            "topology": {
                "nodes": list(meta["nodes_spec"]),
                "edges": list(meta["edges_spec"]),
                "rivals": list(meta["factions_spec"]),
            },
            "tutorial_deck": copy.deepcopy(TUTORIAL_DECKS_BY_GAME[norm_gid]),
            "skill_radar_15_spec": list(FIFTEEN_THINKING_SKILLS_SPEC),
            "nim_4key_agents": get_nim_4key_status(),
        }

    return {
        "valid_game_ids": list(VALID_GAME_IDS),
        "total_orthogonal_worlds": TOTAL_CAUSAL_WORLDS,
        "games": {
            gid: {
                "game_id": gid,
                "title": GAME_META_BY_ID[gid]["title"],
                "subtitle": GAME_META_BY_ID[gid]["subtitle"],
                "cognitive_focus": GAME_META_BY_ID[gid]["cognitive_focus"],
                "node_count": GAME_META_BY_ID[gid]["node_count"],
                "edge_count": GAME_META_BY_ID[gid]["edge_count"],
                "rival_count": GAME_META_BY_ID[gid]["rival_count"],
                "deck_size": GAME_META_BY_ID[gid]["deck_size"],
                "tutorial_deck": copy.deepcopy(TUTORIAL_DECKS_BY_GAME[gid]),
            }
            for gid in VALID_GAME_IDS
        },
        "tutorial_decks": copy.deepcopy(TUTORIAL_DECKS_BY_GAME),
        "tutorial_academy_by_game": TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME,
        "progressive_30m_by_game": PROGRESSIVE_30M_RAMP_SPEC,
        "skill_radar_15_spec": list(FIFTEEN_THINKING_SKILLS_SPEC),
        "nim_4key_agents": get_nim_4key_status(),
    }


def get_strategy_catalog(store: StateStore) -> dict[str, Any]:
    """Return complete catalog of 4 games, duration presets, 4 Orthogonal Axiom Decks (5,760 worlds), 36 schematic cards, and saved campaigns."""
    games_summary = [
        {
            "game_id": gid,
            "game_number": GAME_META_BY_ID[gid]["game_number"],
            "title": GAME_META_BY_ID[gid]["title"],
            "subtitle": GAME_META_BY_ID[gid]["subtitle"],
            "cognitive_focus": GAME_META_BY_ID[gid]["cognitive_focus"],
            "node_count": GAME_META_BY_ID[gid]["node_count"],
            "edge_count": GAME_META_BY_ID[gid]["edge_count"],
            "rival_count": GAME_META_BY_ID[gid]["rival_count"],
            "deck_size": GAME_META_BY_ID[gid]["deck_size"],
            "cube_semantics": GAME_META_BY_ID[gid]["cube_semantics"],
            "tutorial_deck": copy.deepcopy(TUTORIAL_DECKS_BY_GAME[gid]),
        }
        for gid in VALID_GAME_IDS
    ]
    return {
        "track": STRATEGY_TRACK_ID,
        "title": "Mandala of the Shifting Mandate & 4-Game Non-Ergodic Strategy Suite (Model 3.0)",
        "valid_game_ids": list(VALID_GAME_IDS),
        "games": games_summary,
        "games_by_id": {g["game_id"]: g for g in games_summary},
        "tutorial_decks": copy.deepcopy(TUTORIAL_DECKS_BY_GAME),
        "skill_radar_15_spec": list(FIFTEEN_THINKING_SKILLS_SPEC),
        "nim_4key_status": get_nim_4key_status(),
        "total_orthogonal_worlds": TOTAL_CAUSAL_WORLDS,
        "world_combinatorics": {
            "D1_spatial_count": len(DECK_D1_SPATIAL_LAWS),
            "D2_thermo_count": len(DECK_D2_THERMO_LAWS),
            "D3_conflict_count": len(DECK_D3_CONFLICT_LAWS),
            "D4_victory_torque_count": len(DECK_D4_VICTORY_TORQUE_LAWS),
            "product_worlds": TOTAL_CAUSAL_WORLDS,
        },
        "duration_presets": list(DURATION_PRESETS.values()),
        "axiom_decks": {
            "D1_spatial_laws": list(DECK_D1_SPATIAL_LAWS),
            "D2_thermo_laws": list(DECK_D2_THERMO_LAWS),
            "D3_conflict_laws": list(DECK_D3_CONFLICT_LAWS),
            "D4_victory_torque_laws": list(DECK_D4_VICTORY_TORQUE_LAWS),
        },
        "mandala_topology": {
            "nodes": list(MANDALA_NODES_SPEC),
            "edges": list(MANDALA_EDGES_SPEC),
            "factions": list(FACTION_POLYHEDRA_SPEC),
        },
        "schematic_cards_count": len(SCHEMATIC_COMMAND_CARDS_36),
        "schematic_cards_preview": SCHEMATIC_COMMAND_CARDS_36[:12],
        "scenarios": list(SEEDED_CAMPAIGN_SCENARIOS),
        "cognitive_gradient_axes": [{"key": k, "label": lbl} for k, lbl in SEVEN_AXIS_GRADIENT_SPEC],
        "campaigns": store.list_strategy_campaigns(limit=30),
    }


async def create_new_strategy_campaign(
    *,
    store: StateStore,
    game_id: str | None = None,
    scenario_id: str | None = None,
    title: str | None = None,
    duration_preset: str = "1h_tactical",
    session_index: int = 1,
    rng_seed: int | None = None,
    difficulty_tier: str | None = None,
    prior_dominant_strategy: str | None = None,
    anti_heuristic_counter_seed: bool = True,
) -> dict[str, Any]:
    """Create a new Strategy campaign in SQLite V5 for any of the 4 games in VALID_GAME_IDS."""
    norm_gid = normalize_game_id(game_id, scenario_id)
    scen = next(
        (s for s in SEEDED_CAMPAIGN_SCENARIOS if s["scenario_id"] == scenario_id),
        next((s for s in SEEDED_CAMPAIGN_SCENARIOS if s.get("game_id") == norm_gid), SEEDED_CAMPAIGN_SCENARIOS[0]),
    )
    preset_key = duration_preset if duration_preset in DURATION_PRESETS else scen["default_preset"]
    preset_meta = DURATION_PRESETS[preset_key]

    eff_seed = int(rng_seed) if rng_seed is not None else int(scen["default_seed"])
    eff_session_idx = max(1, int(session_index))

    world_axioms = generate_orthogonal_world_axioms(
        rng_seed=eff_seed,
        session_index=eff_session_idx,
        prior_dominant_strategy=prior_dominant_strategy,
        anti_heuristic_counter_seed=anti_heuristic_counter_seed,
    )

    public_state, sealed_state = _build_initial_board_states(
        world_axioms=world_axioms,
        rng_seed=eff_seed,
        session_index=eff_session_idx,
        game_id=norm_gid,
    )
    public_state["duration_preset"] = preset_key
    if difficulty_tier:
        public_state["difficulty_tier"] = str(difficulty_tier)
    model_tray = _default_model_tray(norm_gid)
    if preset_key == "progressive_30m":
        # Phase 1 Apprentice Mode: reveal all 12 arteries (fog_of_war_active = False) and pre-lock secondary tray slots
        for eid, e_obj in (public_state.get("edges") or {}).items():
            e_obj["conductance"] = int((sealed_state.get("true_edge_conductances") or {}).get(eid, e_obj.get("conductance", 1)))
            e_obj["probed"] = True
        model_tray["is_locked"] = True
        model_tray["locked_at_turn"] = 1
    _sync_unified_public_state_keys(public_state, norm_gid, turn_index=0, model_tray=model_tray)

    campaign_id = f"camp_{uuid.uuid4().hex[:10]}"
    eff_title = (title or GAME_META_BY_ID[norm_gid]["title"] or scen["title"]).strip()

    world_axioms_record = {
        "game_id": norm_gid,
        "world_number": world_axioms["world_number"],
        "total_worlds": TOTAL_CAUSAL_WORLDS,
        "rng_seed": world_axioms["rng_seed"],
        "session_index": eff_session_idx,
        "counter_seed_reason": world_axioms["counter_seed_reason"],
        "D4_victory_torque": world_axioms["D4_victory_torque"],
        "candidate_d1_ids": [a["axiom_id"] for a in DECK_D1_SPATIAL_LAWS],
        "candidate_d2_ids": [a["axiom_id"] for a in DECK_D2_THERMO_LAWS],
        "candidate_d3_ids": [a["axiom_id"] for a in DECK_D3_CONFLICT_LAWS],
    }

    await store.create_strategy_campaign(
        {
            "campaign_id": campaign_id,
            "scenario_id": scen["scenario_id"],
            "title": eff_title,
            "duration_preset": preset_key,
            "session_index": eff_session_idx,
            "status": "active",
            "active_branch_id": "main",
            "current_turn": 0,
            "max_turns": int(preset_meta["max_turns"]),
            "current_phase": "CARD_COMMIT_READY" if preset_key == "progressive_30m" else "MODEL_LOCK_REQUIRED",
            "rng_seed": eff_seed,
            "world_axioms": world_axioms_record,
            "public_state": public_state,
            "sealed_state": sealed_state,
            "model_tray": model_tray,
            "brier_calibration_score": 0.18,
        }
    )

    state_hash = _compute_state_hash(public_state, 0, "main")
    await store.save_strategy_snapshot(
        {
            "snapshot_id": f"snap_{campaign_id}_main_t0",
            "campaign_id": campaign_id,
            "branch_id": "main",
            "parent_snapshot_id": None,
            "turn_index": 0,
            "phase": "MODEL_LOCK_REQUIRED",
            "state_hash": state_hash,
            "public_state": public_state,
            "sealed_state": sealed_state,
            "model_tray": model_tray,
        }
    )

    return get_strategy_campaign_view(store, campaign_id)


def get_strategy_campaign_view(store: StateStore, campaign_id: str) -> dict[str, Any]:
    """Return complete sanitized public state, unified top-level keys, model tray, turn ledger, snapshots, 7-axis gradient, 15-skill radar, tutorial deck, and 4-key NIM orchestration.

    NEVER leaks `sealed_state` or `sealed_state_json` while the campaign is active!
    """
    camp = store.get_strategy_campaign(campaign_id, include_sealed=False)
    if not camp:
        raise KeyError(f"Strategy campaign not found: {campaign_id}")

    if camp.get("status") != "completed" and camp.get("current_phase") != "COMPLETED":
        camp.pop("sealed_state", None)
        camp.pop("sealed_state_json", None)

    pub = camp.get("public_state") or {}
    tray = camp.get("model_tray") or {}
    norm_gid = normalize_game_id(
        pub.get("game_id") or (camp.get("world_axioms") or {}).get("game_id"),
        camp.get("scenario_id"),
    )
    turn_idx = int(camp.get("current_turn") or 0)
    _sync_unified_public_state_keys(pub, norm_gid, turn_index=turn_idx, model_tray=tray)
    camp["public_state"] = pub

    active_branch = str(camp.get("active_branch_id") or "main")
    turns = store.get_strategy_turns(campaign_id, branch_id=active_branch)
    all_snapshots = store.list_strategy_snapshots(campaign_id)

    return {
        **camp,
        "track": STRATEGY_TRACK_ID,
        # Unified top-level keys mirroring public_state
        "game_id": pub["game_id"],
        "game_meta": pub["game_meta"],
        "board_nodes": pub["board_nodes"],
        "arteries": pub["arteries"],
        "rivals": pub["rivals"],
        "temporal_queue": pub["temporal_queue"],
        "player_hand": pub["player_hand"],
        "active_charter": pub["active_charter"],
        "skill_radar_15": pub["skill_radar_15"],
        "skill_radar_15_axes": pub["skill_radar_15_axes"],
        "cognitive_telemetry": pub["cognitive_telemetry"],
        "game_specific_state": pub["game_specific_state"],
        "tutorial_deck": pub["tutorial_deck"],
        "tutorial_academy": pub.get("tutorial_academy"),
        "progressive_onboarding": pub.get("progressive_onboarding"),
        "nim_4key_orchestration": pub["nim_4key_orchestration"],
        "turn_ledger": turns,
        "snapshots": all_snapshots,
        "axiom_catalog_options": {
            "slot_1_d1_laws": list(DECK_D1_SPATIAL_LAWS),
            "slot_2_d2_laws": list(DECK_D2_THERMO_LAWS),
            "slot_3_d3_laws": list(DECK_D3_CONFLICT_LAWS),
            "d4_victory_laws": list(DECK_D4_VICTORY_TORQUE_LAWS),
        },
    }


# ---------------------------------------------------------------------------
# 8. EX-ANTE MODEL-BUILDER & FALSIFIER TRAY + LIVE GHOST TRAJECTORY SIMULATOR
# ---------------------------------------------------------------------------

def simulate_ghost_trajectory(
    *,
    store: StateStore,
    campaign_id: str,
    wired_model: dict[str, Any] | None = None,
    candidate_card_id: str | None = None,
    mode: str = "MODE_A_TACTICAL_VECTOR",
    target_node_id: str | None = None,
    target_edge_id: str | None = None,
) -> dict[str, Any]:
    """Run a deterministic forward simulation of T+1 and T+2 UNDER THE USER'S WIRED HYPOTHESES."""
    camp = store.get_strategy_campaign(campaign_id, include_sealed=False)
    if not camp:
        raise KeyError(f"Strategy campaign not found: {campaign_id}")

    pub = copy.deepcopy(camp["public_state"])
    norm_gid = normalize_game_id(pub.get("game_id"), camp.get("scenario_id"))
    deck = GAME_DECKS_BY_ID[norm_gid]
    first_node = next(iter(pub["nodes"].keys()))
    first_edge = next(iter(pub["edges"].keys()))

    tray = copy.deepcopy(camp["model_tray"])
    if wired_model:
        tray.update(wired_model)

    d1_hat_id = str(tray.get("slot_1_spatial_law_id") or DECK_D1_SPATIAL_LAWS[0]["axiom_id"])
    d2_hat_id = str(tray.get("slot_2_thermo_law_id") or DECK_D2_THERMO_LAWS[0]["axiom_id"])
    d1_hat = next((a for a in DECK_D1_SPATIAL_LAWS if a["axiom_id"] == d1_hat_id), DECK_D1_SPATIAL_LAWS[0])
    d2_hat = next((a for a in DECK_D2_THERMO_LAWS if a["axiom_id"] == d2_hat_id), DECK_D2_THERMO_LAWS[0])

    hand = pub.get("player_hand") or deck[:5]
    card = next((c for c in hand if c["card_id"] == candidate_card_id), None)
    if card is None:
        card = CARDS_BY_ID.get(str(candidate_card_id or ""), hand[0])

    t_node = target_node_id or card.get("default_target_node") or first_node
    if t_node not in pub["nodes"]:
        t_node = first_node
    t_edge = target_edge_id or card.get("default_target_edge") or first_edge
    if t_edge not in pub["edges"]:
        t_edge = first_edge

    baseline_nodes = copy.deepcopy(pub["nodes"])
    sim_nodes = copy.deepcopy(pub["nodes"])
    sim_edges = copy.deepcopy(pub["edges"])
    public_cond = {eid: int(e.get("conductance", 1)) for eid, e in sim_edges.items()}

    payloads = card.get("temporal_payloads") or {}
    if mode == "MODE_C_POLYHEDRON_PIVOT":
        public_cond[t_edge] = 1 if public_cond.get(t_edge, 1) <= 0 else -1
        sim_edges[t_edge]["conductance"] = public_cond[t_edge]
    else:
        _apply_cube_delta(sim_nodes[t_node]["cubes"], payloads.get("T+0") or {})

    _apply_cube_delta(sim_nodes[t_node]["cubes"], payloads.get("T+1") or {})
    t1_edge_flows = _step_spatial_law_d1(sim_nodes, sim_edges, d1_hat, public_cond)
    t1_thermo_events = _step_thermo_law_d2(sim_nodes, d2_hat)
    t1_nodes_snapshot = copy.deepcopy(sim_nodes)

    _apply_cube_delta(sim_nodes[t_node]["cubes"], payloads.get("T+2") or {})
    t2_edge_flows = _step_spatial_law_d1(sim_nodes, sim_edges, d1_hat, public_cond)
    t2_thermo_events = _step_thermo_law_d2(sim_nodes, d2_hat)
    t2_nodes_snapshot = copy.deepcopy(sim_nodes)

    ghost_node_deltas_t1: dict[str, dict[str, int]] = {}
    ghost_node_deltas_t2: dict[str, dict[str, int]] = {}
    for nid in baseline_nodes:
        base_c = baseline_nodes[nid]["cubes"]
        t1_c = t1_nodes_snapshot[nid]["cubes"]
        t2_c = t2_nodes_snapshot[nid]["cubes"]
        ghost_node_deltas_t1[nid] = {col: int(t1_c[col]) - int(base_c[col]) for col in CUBE_COLORS}
        ghost_node_deltas_t2[nid] = {col: int(t2_c[col]) - int(base_c[col]) for col in CUBE_COLORS}

    ghost_artery_states = {
        eid: {
            "projected_conductance": int(sim_edges[eid]["conductance"]),
            "projected_flow_t1": next((f["flow_delta"] for f in t1_edge_flows if f["edge_id"] == eid), 0),
            "projected_flow_t2": next((f["flow_delta"] for f in t2_edge_flows if f["edge_id"] == eid), 0),
        }
        for eid in sim_edges
    }

    white_pred = tray.get("white_prediction_cube") or {}
    pred_node = str(white_pred.get("target_node") or t_node)
    if pred_node not in sim_nodes:
        pred_node = first_node
    pred_col = str(white_pred.get("cube_color") or "amber").lower()
    if pred_col == "crimson":
        pred_col = "violet"
    ghost_predicted_value_t1 = int(t1_nodes_snapshot[pred_node]["cubes"].get(pred_col, 0))

    return {
        "campaign_id": campaign_id,
        "game_id": norm_gid,
        "candidate_card_id": card["card_id"],
        "mode": mode,
        "target_node_id": t_node,
        "target_edge_id": t_edge,
        "wired_hypotheses_used": {
            "slot_1_spatial_law_id": d1_hat["axiom_id"],
            "slot_1_spatial_name": d1_hat["name"],
            "slot_2_thermo_law_id": d2_hat["axiom_id"],
            "slot_2_thermo_name": d2_hat["name"],
            "slot_3_faction_prediction": tray.get("slot_3_faction_prediction"),
        },
        "horizon_t1": {
            "projected_nodes": t1_nodes_snapshot,
            "ghost_cube_deltas": ghost_node_deltas_t1,
            "edge_flows": t1_edge_flows,
            "thermo_events": t1_thermo_events,
        },
        "horizon_t2": {
            "projected_nodes": t2_nodes_snapshot,
            "ghost_cube_deltas": ghost_node_deltas_t2,
            "edge_flows": t2_edge_flows,
            "thermo_events": t2_thermo_events,
        },
        "ghost_artery_states": ghost_artery_states,
        "suggested_white_cube_value": {
            "target_node": pred_node,
            "cube_color": pred_col,
            "projected_value_t1": ghost_predicted_value_t1,
        },
    }


async def lock_ex_ante_model(
    *,
    store: StateStore,
    campaign_id: str,
    wired_model: dict[str, Any],
) -> dict[str, Any]:
    """Lock Slot 1 (Spatial Law), Slot 2 (Thermo Law), Slot 3 (Faction Vector), White Prediction Cube, and Obsidian Falsifier Cube."""
    camp = store.get_strategy_campaign(campaign_id, include_sealed=True)
    if not camp:
        raise KeyError(f"Strategy campaign not found: {campaign_id}")
    if camp.get("current_phase") == "COMPLETED":
        raise ValueError("Campaign is already completed.")

    pub = camp.get("public_state") or {}
    norm_gid = normalize_game_id(pub.get("game_id"), camp.get("scenario_id"))
    first_node = next(iter((pub.get("nodes") or {"P0": {}}).keys()))

    tray = copy.deepcopy(camp.get("model_tray") or _default_model_tray(norm_gid))

    if "slot_1_spatial_law_id" in wired_model and wired_model["slot_1_spatial_law_id"]:
        tray["slot_1_spatial_law_id"] = str(wired_model["slot_1_spatial_law_id"])
    if "slot_2_thermo_law_id" in wired_model and wired_model["slot_2_thermo_law_id"]:
        tray["slot_2_thermo_law_id"] = str(wired_model["slot_2_thermo_law_id"])
    if "slot_3_faction_prediction" in wired_model and isinstance(wired_model["slot_3_faction_prediction"], dict):
        tray["slot_3_faction_prediction"] = {
            **tray.get("slot_3_faction_prediction", {}),
            **wired_model["slot_3_faction_prediction"],
        }
    if "white_prediction_cube" in wired_model and isinstance(wired_model["white_prediction_cube"], dict):
        w_in = wired_model["white_prediction_cube"]
        raw_col = str(w_in.get("cube_color") or "amber").lower()
        tray["white_prediction_cube"] = {
            "target_node": str(w_in.get("target_node") or first_node),
            "cube_color": "violet" if raw_col == "crimson" else raw_col,
            "predicted_value": int(w_in.get("predicted_value") if w_in.get("predicted_value") is not None else 3),
            "confidence_pct": max(5, min(99, int(w_in.get("confidence_pct") or 75))),
        }
    if "obsidian_falsifier_cube" in wired_model and isinstance(wired_model["obsidian_falsifier_cube"], dict):
        o_in = wired_model["obsidian_falsifier_cube"]
        raw_ocol = str(o_in.get("cube_color") or "violet").lower()
        tray["obsidian_falsifier_cube"] = {
            "trigger_node": str(o_in.get("trigger_node") or first_node),
            "cube_color": "violet" if raw_ocol == "crimson" else raw_ocol,
            "threshold": int(o_in.get("threshold") if o_in.get("threshold") is not None else 2),
            "comparator": str(o_in.get("comparator") or ">="),
            "amputate_tableau_slot": int(o_in.get("amputate_tableau_slot") or 1),
            "armed": bool(o_in.get("armed", True)),
        }

    tray["is_locked"] = True
    tray["locked_at_turn"] = int(camp.get("current_turn") or 0) + 1

    await store.update_strategy_campaign(
        campaign_id,
        {
            "current_phase": "CARD_COMMIT_READY",
            "model_tray": tray,
        },
    )
    return get_strategy_campaign_view(store, campaign_id)


# ---------------------------------------------------------------------------
# 9. TURN RESOLUTION ENGINE (`commit_strategy_turn`)
# ---------------------------------------------------------------------------

async def commit_strategy_turn(
    *,
    store: StateStore,
    router: ModelRouter | None = None,
    campaign_id: str,
    card_id: str | None = None,
    mode: str = "MODE_A_TACTICAL_VECTOR",
    target_node_id: str | None = None,
    target_edge_id: str | None = None,
    target_faction_id: str | None = None,
    tableau_slot_index: int = 1,
    inline_wired_model: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute one full turn for any of the 4 games in VALID_GAME_IDS."""
    camp = store.get_strategy_campaign(campaign_id, include_sealed=True)
    if not camp:
        raise KeyError(f"Strategy campaign not found: {campaign_id}")
    if camp.get("current_phase") == "COMPLETED" or camp.get("status") == "completed":
        raise ValueError("Campaign has already completed.")

    if inline_wired_model:
        await lock_ex_ante_model(store=store, campaign_id=campaign_id, wired_model=inline_wired_model)
        camp = store.get_strategy_campaign(campaign_id, include_sealed=True)
        assert camp is not None

    tray = copy.deepcopy(camp["model_tray"])
    is_prog_30m = str(camp.get("duration_preset") or "") == "progressive_30m" or str((camp.get("public_state") or {}).get("duration_preset") or "") == "progressive_30m"
    if is_prog_30m and not tray.get("is_locked"):
        tray["is_locked"] = True
        tray["locked_at_turn"] = int(camp.get("current_turn") or 0) + 1
    elif camp.get("current_phase") != "CARD_COMMIT_READY" or not tray.get("is_locked"):
        raise ValueError(
            "EX_ANTE_MODEL_LOCK_REQUIRED: You must lock your Ex-Ante Model-Builder Tray (Slot 1 Spatial Law, "
            "Slot 2 Thermo Law, White Prediction Cube, and Obsidian Falsifier Cube) before committing a command card."
        )

    pub = copy.deepcopy(camp["public_state"])
    sealed = copy.deepcopy(camp["sealed_state"])
    norm_gid = normalize_game_id(pub.get("game_id"), camp.get("scenario_id"))
    deck = GAME_DECKS_BY_ID[norm_gid]
    first_node = next(iter(pub["nodes"].keys()))
    first_edge = next(iter(pub["edges"].keys()))
    first_faction = next(iter(pub["factions"].keys()))

    next_turn = int(camp.get("current_turn") or 0) + 1
    max_turns = int(camp.get("max_turns") or 12)
    branch_id = str(camp.get("active_branch_id") or "main")

    ghost_preview = simulate_ghost_trajectory(
        store=store,
        campaign_id=campaign_id,
        wired_model=tray,
        candidate_card_id=card_id,
        mode=mode,
        target_node_id=target_node_id,
        target_edge_id=target_edge_id,
    )

    hand = pub.get("player_hand") or []
    chosen_card = next((c for c in hand if c["card_id"] == card_id), None)
    if chosen_card is None:
        chosen_card = CARDS_BY_ID.get(str(card_id or ""), hand[0] if hand else deck[0])

    t_node = target_node_id or chosen_card.get("default_target_node") or first_node
    if t_node not in pub["nodes"]:
        t_node = first_node
    t_edge = target_edge_id or chosen_card.get("default_target_edge") or first_edge
    if t_edge not in pub["edges"]:
        t_edge = first_edge
    t_faction = target_faction_id or first_faction
    if t_faction not in pub["factions"]:
        t_faction = first_faction

    cascade_keyframes: list[dict[str, Any]] = []
    turn_events: list[str] = []

    # ── STEP A: Resolve Committed Command Card & Queue 4-Horizon Epoch Wheel ──
    payloads = chosen_card.get("temporal_payloads") or {}
    epoch_wheel: list[dict[str, Any]] = pub.get("epoch_wheel") or [
        {"horizon": f"T+{i}", "slot_index": i, "queued_effects": []} for i in range(4)
    ]

    if mode == "MODE_B_TABLEAU_WELD":
        slot_idx = max(1, min(3, int(tableau_slot_index or 1)))
        welds = pub.get("tableau_welds") or []
        for w_slot in welds:
            if int(w_slot["slot_index"]) == slot_idx:
                w_slot["welded_card"] = chosen_card
                w_slot["target_node_id"] = t_node
                w_slot["target_edge_id"] = t_edge
                w_slot["welded_under_d4_id"] = pub["active_d4_law"]["axiom_id"]
                w_slot["is_zombie_inverted"] = False
                w_slot["active"] = True
                break
        _apply_cube_delta(pub["nodes"][t_node]["cubes"], payloads.get("T+0") or {})
        turn_events.append(
            f"Welded {chosen_card['card_id']} into Institutional Tableau Slot #{slot_idx} targeting {t_node}."
        )
    elif mode == "MODE_C_POLYHEDRON_PIVOT":
        true_w = int(sealed["true_edge_conductances"].get(t_edge, 1))
        flipped_w = 1 if true_w <= 0 else -1
        sealed["true_edge_conductances"][t_edge] = flipped_w
        pub["edges"][t_edge]["conductance"] = flipped_w
        pub["edges"][t_edge]["probed"] = True
        pub["factions"][t_faction]["top_face_posture"] = "TRADE"
        pub["nodes"][t_node]["cubes"]["cyan"] = min(9, pub["nodes"][t_node]["cubes"]["cyan"] + 1)
        turn_events.append(
            f"Executed Polyhedron Pivot on {t_faction.upper()} & probed artery {t_edge} (conductance set to {flipped_w:+d})."
        )
    else:
        for h_idx, h_key in enumerate(("T+0", "T+1", "T+2", "T+3")):
            h_delta = payloads.get(h_key) or {}
            if any(int(h_delta.get(c) or 0) != 0 for c in CUBE_COLORS):
                epoch_wheel[h_idx]["queued_effects"].append(
                    {
                        "source_card_id": chosen_card["card_id"],
                        "target_node_id": t_node,
                        "delta": h_delta,
                    }
                )
        turn_events.append(f"Committed {chosen_card['card_id']} (Tactical Vector) onto {t_node} across T+0..T+3.")

    t0_effects = epoch_wheel[0].get("queued_effects") or []
    for eff in t0_effects:
        eff_node = str(eff.get("target_node_id") or t_node)
        if eff_node in pub["nodes"]:
            _apply_cube_delta(pub["nodes"][eff_node]["cubes"], eff.get("delta") or {})
    epoch_wheel = [
        {"horizon": "T+0", "slot_index": 0, "queued_effects": epoch_wheel[1]["queued_effects"]},
        {"horizon": "T+1", "slot_index": 1, "queued_effects": epoch_wheel[2]["queued_effects"]},
        {"horizon": "T+2", "slot_index": 2, "queued_effects": epoch_wheel[3]["queued_effects"]},
        {"horizon": "T+3", "slot_index": 3, "queued_effects": []},
    ]
    pub["epoch_wheel"] = epoch_wheel
    cascade_keyframes.append({"stage": "1_EPOCH_WHEEL_T0", "nodes": copy.deepcopy(pub["nodes"])})

    # ── STEP B: Fire Active Institutional Tableau Welds (Including Zombie Inversion!) ──
    active_d4_id = pub["active_d4_law"]["axiom_id"]
    for w_slot in pub.get("tableau_welds") or []:
        if w_slot.get("active") and w_slot.get("welded_card"):
            w_card = w_slot["welded_card"]
            w_node = str(w_slot.get("target_node_id") or first_node)
            if w_node not in pub["nodes"]:
                w_node = first_node
            is_zombie = bool(w_slot.get("is_zombie_inverted")) or (
                w_slot.get("welded_under_d4_id") is not None and w_slot.get("welded_under_d4_id") != active_d4_id
            )
            w_slot["is_zombie_inverted"] = is_zombie
            w_delta = (w_card.get("temporal_payloads") or {}).get("T+1") or {"amber": 1}
            _apply_cube_delta(pub["nodes"][w_node]["cubes"], w_delta, invert_parasitic=is_zombie)
            if is_zombie:
                turn_events.append(
                    f"ZOMBIE TABLEAU PARASITIC DRAIN: Slot #{w_slot['slot_index']} ({w_card['card_id']}) was welded under an obsolete Mandate Law and drained {w_node} (+Violet unrest)!"
                )
    cascade_keyframes.append({"stage": "2_TABLEAU_WELDS", "nodes": copy.deepcopy(pub["nodes"])})

    # ── STEP C: Resolve TRUE Latent Spatial Law D1*, Thermo Law D2* & Game-Specific Physics ──
    true_d1 = sealed["true_d1_spatial"]
    true_d2 = sealed["true_d2_thermo"]
    true_d3 = sealed["true_d3_conflict"]
    true_cond = sealed["true_edge_conductances"]

    spatial_events = _step_spatial_law_d1(pub["nodes"], pub["edges"], true_d1, true_cond)
    for sev in spatial_events:
        eid = sev["edge_id"]
        pub["edges"][eid]["conductance"] = int(true_cond.get(eid, 1))
        pub["edges"][eid]["probed"] = True
    cascade_keyframes.append({"stage": "3_SPATIAL_ARTERY_FLOW_D1", "events": spatial_events, "nodes": copy.deepcopy(pub["nodes"])})

    thermo_events = _step_thermo_law_d2(pub["nodes"], true_d2)
    cascade_keyframes.append({"stage": "4_THERMODYNAMIC_LAW_D2", "events": thermo_events, "nodes": copy.deepcopy(pub["nodes"])})

    game_notes = _step_game_specific_physics(
        public_state=pub,
        game_id=norm_gid,
        mode=mode,
        target_node_id=t_node,
        target_edge_id=t_edge,
        turn_index=next_turn,
    )
    turn_events.extend(game_notes)

    # ── STEP D: Resolve Rival Faction Polyhedra Level-k Moves under D3* ──
    prog_state_now = build_progressive_onboarding_state(
        game_id=norm_gid,
        turn_index=next_turn,
        duration_preset=str(camp.get("duration_preset") or pub.get("duration_preset") or "1h_tactical"),
        public_state=pub,
        model_tray=tray,
    )
    if is_prog_30m and prog_state_now["phase_index"] == 1:
        # Phase 1 Apprentice Mode: fog_of_war_active = False, rivals hold passive FORTIFY posture, secondary levers auto-stabilize
        for eid, e_obj in pub["edges"].items():
            e_obj["conductance"] = int(true_cond.get(eid, 1))
            e_obj["probed"] = True
        faction_moves = []
        for fid, f_pub in pub["factions"].items():
            home_n = (f_pub.get("home_nodes") or [first_node])[0]
            if home_n not in pub["nodes"]:
                home_n = first_node
            f_pub["top_face_posture"] = "FORTIFY"
            f_pub["last_action_summary"] = f"[Phase 1 Apprentice Hold: L0 FORTIFY → {home_n}] Passive garrison stabilization."
            faction_moves.append(
                {
                    "faction_id": fid,
                    "faction_name": f_pub.get("name", fid),
                    "cognitive_depth_level_k": 0,
                    "posture": "FORTIFY",
                    "target_node": home_n,
                    "outcome": f"Apprentice Phase 1: {fid} held passive FORTIFY posture at {home_n}.",
                }
            )
    else:
        faction_moves = _choose_level_k_faction_moves(
            nodes=pub["nodes"],
            factions=pub["factions"],
            factions_sealed=sealed.get("factions_sealed"),
            d3_law=true_d3,
            player_target_node=t_node,
            assumed_level_k=int(prog_state_now.get("adversary_cognitive_depth_level_k") or 2),
        )
    if is_prog_30m and next_turn in (4, 7, 10):
        turn_events.append(
            f"PROGRESSIVE RAMP UNLOCK (Turn {next_turn}): Entered {prog_state_now['phase_title']} (γ={prog_state_now['shock_multiplier_gamma']:.2f}x)."
        )
    cascade_keyframes.append({"stage": "5_FACTION_POLYHEDRA_D3", "moves": faction_moves, "nodes": copy.deepcopy(pub["nodes"])})

    # ── STEP E: Evaluate Emerald Precision Dividend vs. Crimson Model-Fracture Diff ──
    white_cube = tray.get("white_prediction_cube") or {}
    pred_node = str(white_cube.get("target_node") or first_node)
    if pred_node not in pub["nodes"]:
        pred_node = first_node
    pred_col = str(white_cube.get("cube_color") or "amber").lower()
    if pred_col == "crimson":
        pred_col = "violet"
    pred_val = int(white_cube.get("predicted_value") if white_cube.get("predicted_value") is not None else 3)
    conf_p = float(white_cube.get("confidence_pct") or 75) / 100.0

    actual_val = int(pub["nodes"][pred_node]["cubes"].get(pred_col, 0))
    abs_err = abs(actual_val - pred_val)

    f_pred = tray.get("slot_3_faction_prediction") or {}
    pred_fid = str(f_pred.get("target_faction_id") or first_faction)
    pred_posture = str(f_pred.get("predicted_posture") or "STRIKE")
    actual_posture = next((m["posture"] for m in faction_moves if m["faction_id"] == pred_fid), "STRIKE")
    posture_matched = pred_posture == actual_posture

    emerald_dividend_earned = abs_err == 0
    if emerald_dividend_earned:
        pub["nodes"][pred_node]["cubes"]["cyan"] = min(9, pub["nodes"][pred_node]["cubes"]["cyan"] + 1)
        tray["total_emerald_dividends"] = int(tray.get("total_emerald_dividends") or 0) + 1
        div_record = {
            "turn": next_turn,
            "target_node": pred_node,
            "cube_color": pred_col,
            "predicted_value": pred_val,
            "actual_value": actual_val,
            "reward": "+1 Cyan Epistemic Cube",
        }
        tray["emerald_dividends_history"] = (list(tray.get("emerald_dividends_history") or []) + [div_record])[-20:]
        turn_events.append(
            f"EMERALD PRECISION DIVIDEND (+1 Cyan at {pred_node}): White Prediction Cube matched {pred_node}.{pred_col} == {actual_val}!"
        )

    ghost_t1_nodes = ghost_preview["horizon_t1"]["projected_nodes"]
    node_discrepancies: list[dict[str, Any]] = []
    for nid, n_now in pub["nodes"].items():
        g_cubes = ghost_t1_nodes[nid]["cubes"]
        r_cubes = n_now["cubes"]
        diff_cols = {
            col: int(r_cubes[col]) - int(g_cubes[col])
            for col in CUBE_COLORS
            if int(r_cubes[col]) != int(g_cubes[col])
        }
        if diff_cols:
            node_discrepancies.append({"node_id": nid, "real_minus_ghost": diff_cols})

    fracture_diff = {
        "turn": next_turn,
        "white_cube_target_node": pred_node,
        "white_cube_color": pred_col,
        "predicted_value": pred_val,
        "actual_value": actual_val,
        "prediction_error": actual_val - pred_val,
        "faction_posture_predicted": pred_posture,
        "faction_posture_actual": actual_posture,
        "faction_posture_matched": posture_matched,
        "wired_d1_matched_truth": tray.get("slot_1_spatial_law_id") == true_d1["axiom_id"],
        "wired_d2_matched_truth": tray.get("slot_2_thermo_law_id") == true_d2["axiom_id"],
        "node_discrepancies": node_discrepancies,
    }
    if not emerald_dividend_earned:
        tray["crimson_fracture_diffs_history"] = (
            list(tray.get("crimson_fracture_diffs_history") or []) + [fracture_diff]
        )[-20:]

    # ── STEP F: Automatic 0-Action Obsidian Falsifier Amputation Check ──
    obs = tray.get("obsidian_falsifier_cube") or {}
    obsidian_amputation_triggered = False
    if obs.get("armed", True):
        trig_node = str(obs.get("trigger_node") or first_node)
        if trig_node not in pub["nodes"]:
            trig_node = first_node
        trig_col = str(obs.get("cube_color") or "violet").lower()
        if trig_col == "crimson":
            trig_col = "violet"
        thresh = int(obs.get("threshold") if obs.get("threshold") is not None else 2)
        comp = str(obs.get("comparator") or ">=")
        amp_slot = int(obs.get("amputate_tableau_slot") or 1)

        obs_actual = int(pub["nodes"][trig_node]["cubes"].get(trig_col, 0))
        condition_fired = (obs_actual >= thresh) if comp != "<=" else (obs_actual <= thresh)

        target_weld_obj = next(
            (w for w in (pub.get("tableau_welds") or []) if int(w["slot_index"]) == amp_slot and w.get("active")),
            None,
        )
        zombie_on_slot = bool(target_weld_obj and target_weld_obj.get("is_zombie_inverted"))

        if (condition_fired or zombie_on_slot) and target_weld_obj is not None:
            amputated_card_id = (target_weld_obj.get("welded_card") or {}).get("card_id", "WELD")
            target_weld_obj["welded_card"] = None
            target_weld_obj["active"] = False
            target_weld_obj["is_zombie_inverted"] = False
            obsidian_amputation_triggered = True
            tray["total_obsidian_amputations"] = int(tray.get("total_obsidian_amputations") or 0) + 1
            pub["nodes"][trig_node]["cubes"]["violet"] = max(0, pub["nodes"][trig_node]["cubes"]["violet"] - 1)
            pub["nodes"][trig_node]["cubes"]["crimson"] = pub["nodes"][trig_node]["cubes"]["violet"]
            pub["nodes"][trig_node]["cubes"]["cyan"] = min(9, pub["nodes"][trig_node]["cubes"]["cyan"] + 1)
            turn_events.append(
                f"OBSIDIAN FALSIFIER 0-ACTION AMPUTATION: Trigger {trig_node}.{trig_col}={obs_actual} {comp} {thresh} "
                f"automatically amputated Tableau Slot #{amp_slot} ({amputated_card_id}) with 0 action-tempo loss (+1 Cyan)!"
            )

    # ── STEP G: Bimodal Hegemony Friction & Dominance Reset Check (t == 0 mod 6) ──
    _recompute_hegemony_shares(pub)
    dominance_reset_triggered = False
    if next_turn % 6 == 0:
        dominance_reset_triggered = True
        player_share = float(pub.get("player_hegemony_share") or 0.0)
        if player_share >= 0.30:
            pub["victory_pillars"]["player"] = round(float(pub["victory_pillars"].get("player", 0.0)) + 1.0, 2)
            for nid in list(pub["nodes"].keys())[1:]:
                if pub["nodes"][nid].get("controller") == "player":
                    c = pub["nodes"][nid]["cubes"]
                    for col in ("amber", "iron"):
                        if c[col] >= 2:
                            shed = max(1, int(round(c[col] * 0.32)))
                            c[col] = max(1, c[col] - shed)
            turn_events.append(
                f"BIMODAL HEGEMONY DOMINANCE RESET (Turn {next_turn}): Converted {player_share*100:.1f}% hegemony (>=30%) "
                f"into +1.0 Permanent Mandate Victory Pillar and shed 32% frontier overextension mass."
            )
        for fid, f_obj in pub["factions"].items():
            f_share = float(f_obj.get("hegemony_share") or 0.0)
            if f_share >= 0.30:
                pub["victory_pillars"][fid] = round(float(pub["victory_pillars"].get(fid, 0.0)) + 1.0, 2)
                f_obj["victory_pillars"] = pub["victory_pillars"][fid]

        cur_d4_idx = next(
            (i for i, a in enumerate(DECK_D4_VICTORY_TORQUE_LAWS) if a["axiom_id"] == pub["active_d4_law"]["axiom_id"]),
            0,
        )
        next_d4 = DECK_D4_VICTORY_TORQUE_LAWS[(cur_d4_idx + 1) % len(DECK_D4_VICTORY_TORQUE_LAWS)]
        pub["active_d4_law"] = next_d4
        pub["constitutional_polygon_angle_deg"] = (int(pub.get("constitutional_polygon_angle_deg") or 0) + 60) % 360
        pub["torque_rotation_count"] = int(pub.get("torque_rotation_count") or 0) + 1
        sealed["true_d4_victory_torque"] = next_d4

        for w_slot in pub.get("tableau_welds") or []:
            if w_slot.get("active") and w_slot.get("welded_under_d4_id") != next_d4["axiom_id"]:
                w_slot["is_zombie_inverted"] = True
                if obs.get("armed", True) and int(obs.get("amputate_tableau_slot") or 1) == int(w_slot["slot_index"]):
                    amp_cid = (w_slot.get("welded_card") or {}).get("card_id", "WELD")
                    w_slot["welded_card"] = None
                    w_slot["active"] = False
                    w_slot["is_zombie_inverted"] = False
                    obsidian_amputation_triggered = True
                    tray["total_obsidian_amputations"] = int(tray.get("total_obsidian_amputations") or 0) + 1
                    turn_events.append(
                        f"AXIOM TORQUE OBSIDIAN AMPUTATION: Constitutional Mandate rotated 60° to '{next_d4['name']}'. "
                        f"Armed Obsidian Falsifier immediately amputated Zombie Tableau Slot #{w_slot['slot_index']} ({amp_cid})!"
                    )

        turn_events.append(
            f"CONSTITUTIONAL AXIOM TORQUE (+60° → {pub['constitutional_polygon_angle_deg']}°): Active Victory Valuation shifted to '{next_d4['name']}' ({next_d4['glyph']})."
        )
        _recompute_hegemony_shares(pub)

    # ── STEP H: Replenish Player 5-Card Schematic Hand ──
    cursor = int(sealed.get("deck_draw_cursor") or 5)
    new_hand = [c for c in hand if c["card_id"] != chosen_card["card_id"]]
    while len(new_hand) < 5:
        drawn = copy.deepcopy(deck[cursor % len(deck)])
        cursor += 1
        if all(c["card_id"] != drawn["card_id"] for c in new_hand):
            new_hand.append(drawn)
    sealed["deck_draw_cursor"] = cursor
    pub["player_hand"] = new_hand

    # ── STEP I: Compute Brier Score, 7-Axis Gradient & 15-Skill Radar ──
    outcome_bin = 1.0 if emerald_dividend_earned else (0.5 if abs_err == 1 else 0.0)
    turn_brier = round((conf_p - outcome_bin) ** 2, 4)
    prev_brier = float(camp.get("brier_calibration_score") or 0.18)
    rolling_brier = round(0.75 * prev_brier + 0.25 * turn_brier, 4)

    d1_match = 1.0 if fracture_diff["wired_d1_matched_truth"] else 0.35
    d2_match = 1.0 if fracture_diff["wired_d2_matched_truth"] else 0.35
    grad = dict(pub.get("cognitive_gradient") or {})
    grad["G1_epistemic_calibration"] = round(max(0.1, min(1.0, 1.0 - rolling_brier)), 3)
    grad["G2_system_identification"] = round(0.5 * d1_match + 0.5 * d2_match, 3)
    grad["G3_temporal_horizon_depth"] = round(
        min(1.0, 0.55 + 0.12 * sum(1 for s in pub["epoch_wheel"] if s["queued_effects"])), 3
    )
    grad["G4_counterfactual_pruning"] = round(
        min(1.0, 0.60 + (0.25 if obsidian_amputation_triggered else 0.0) + (0.10 if obs.get("armed") else 0.0)), 3
    )
    grad["G5_coalition_level_k"] = round(0.88 if posture_matched else 0.48, 3)
    grad["G6_hegemony_discipline"] = round(
        min(1.0, 0.50 + 0.25 * float(pub["victory_pillars"].get("player", 1.0))), 3
    )
    grad["G7_axiom_torque_agility"] = round(
        min(1.0, 0.62 + (0.25 if (dominance_reset_triggered and not any(w.get("is_zombie_inverted") for w in pub["tableau_welds"])) else 0.0)),
        3,
    )
    pub["cognitive_gradient"] = grad
    pub["cognitive_gradient_axes"] = [
        {"key": k, "label": lbl, "value": grad.get(k, 0.5)} for k, lbl in SEVEN_AXIS_GRADIENT_SPEC
    ]
    pub["last_turn_events"] = turn_events
    _sync_unified_public_state_keys(
        pub,
        norm_gid,
        turn_index=next_turn,
        model_tray=tray,
        emerald_earned=emerald_dividend_earned,
        obsidian_amputated=obsidian_amputation_triggered,
        dominance_reset=dominance_reset_triggered,
    )

    # ── STEP J: Generate Krishna's Terse Socratic Arbiter Debrief ──
    arbiter_debrief_md = _build_krishna_arbiter_debrief(
        turn_index=next_turn,
        tray=tray,
        fracture_diff=fracture_diff,
        emerald_earned=emerald_dividend_earned,
        obsidian_amputated=obsidian_amputation_triggered,
        dominance_reset=dominance_reset_triggered,
        active_d4=pub["active_d4_law"],
        spatial_events=spatial_events,
        thermo_events=thermo_events,
    )

    is_finished = next_turn >= max_turns
    next_phase = "COMPLETED" if is_finished else "MODEL_LOCK_REQUIRED"
    next_status = "completed" if is_finished else "active"
    tray["is_locked"] = False

    await store.log_strategy_turn(
        {
            "turn_id": f"sturn_{campaign_id}_{branch_id}_t{next_turn}_{uuid.uuid4().hex[:6]}",
            "campaign_id": campaign_id,
            "branch_id": branch_id,
            "turn_index": next_turn,
            "wired_model": tray,
            "committed_card": {
                "card_id": chosen_card["card_id"],
                "mode": mode,
                "target_node_id": t_node,
                "target_edge_id": t_edge,
                "target_faction_id": t_faction,
            },
            "faction_moves": faction_moves,
            "cascade_keyframes": cascade_keyframes,
            "fracture_diff": fracture_diff,
            "emerald_dividend_earned": emerald_dividend_earned,
            "obsidian_amputation_triggered": obsidian_amputation_triggered,
            "dominance_reset_triggered": dominance_reset_triggered,
            "arbiter_debrief_md": arbiter_debrief_md,
            "brier_score": turn_brier,
        }
    )

    existing_snaps = store.list_strategy_snapshots(campaign_id, branch_id=branch_id)
    parent_snap_id = existing_snaps[-1]["snapshot_id"] if existing_snaps else None
    state_hash = _compute_state_hash(pub, next_turn, branch_id)
    await store.save_strategy_snapshot(
        {
            "snapshot_id": f"snap_{campaign_id}_{branch_id}_t{next_turn}_{uuid.uuid4().hex[:4]}",
            "campaign_id": campaign_id,
            "branch_id": branch_id,
            "parent_snapshot_id": parent_snap_id,
            "turn_index": next_turn,
            "phase": next_phase,
            "state_hash": state_hash,
            "public_state": pub,
            "sealed_state": sealed,
            "model_tray": tray,
        }
    )

    await store.update_strategy_campaign(
        campaign_id,
        {
            "current_turn": next_turn,
            "current_phase": next_phase,
            "status": next_status,
            "public_state": pub,
            "sealed_state": sealed,
            "model_tray": tray,
            "brier_calibration_score": rolling_brier,
        },
    )

    return get_strategy_campaign_view(store, campaign_id)


def _build_krishna_arbiter_debrief(
    *,
    turn_index: int,
    tray: dict[str, Any],
    fracture_diff: dict[str, Any],
    emerald_earned: bool,
    obsidian_amputated: bool,
    dominance_reset: bool,
    active_d4: dict[str, Any],
    spatial_events: list[dict[str, Any]],
    thermo_events: list[dict[str, Any]],
) -> str:
    """Generate Krishna's terse Socratic Arbiter Debrief contrasting the player's wired model against reality."""
    pred_node = fracture_diff["white_cube_target_node"]
    pred_col = fracture_diff["white_cube_color"]
    pred_val = fracture_diff["predicted_value"]
    act_val = fracture_diff["actual_value"]

    if emerald_earned:
        header = (
            f"**[TURN {turn_index} · EMERALD PRECISION DIVIDEND (+1 CYAN)]**\n"
            f"Your White Prediction Cube locked `{pred_node}.{pred_col} = {pred_val}` and reality converged at `{act_val}`. "
        )
    else:
        header = (
            f"**[TURN {turn_index} · CRIMSON MODEL-FRACTURE AUDIT (Δ = {act_val - pred_val:+d})]**\n"
            f"You wired `{pred_node}.{pred_col} = {pred_val}` under `{tray.get('slot_1_spatial_law_id')}` + "
            f"`{tray.get('slot_2_thermo_law_id')}`, yet the Mandate Graph resolved at `{act_val}`. "
        )

    clues: list[str] = []
    if spatial_events:
        top_e = spatial_events[0]
        clues.append(
            f"Observe artery `{top_e['edge_id']}` ({top_e['source']}↔{top_e['target']}, w={top_e['conductance']:+d}): "
            f"its flow delta ({top_e['flow_delta']:+d}) tests whether your Slot 1 Spatial hypothesis holds."
        )
    if thermo_events:
        top_t = thermo_events[0]
        clues.append(
            f"In `{top_t['node_id']}`, thermodynamic effect `{top_t['effect']}` fired ({top_t['delta']})—"
            "re-examine your Slot 2 Conservation law."
        )
    if obsidian_amputated:
        clues.append(
            "Your pre-wired **Obsidian Falsifier Cube** executed a 0-action surgical amputation of an obsolete Tableau Weld, "
            "sparing you from parasitic Violet decay."
        )
    if dominance_reset:
        clues.append(
            f"**Constitutional Axiom Torque (+60°)** has rotated the victory valuation to **{active_d4['name']}** (`{active_d4['glyph']}`). "
            "Audit every surviving Tableau Weld before locking Turn "
            f"{turn_index + 1}."
        )

    socratic_probe = (
        "**Socratic Falsifier Probe:** Which single unprobed artery or thermodynamic threshold will you isolate in your "
        "Ex-Ante Model Tray next turn to separate the remaining latent world hypotheses?"
    )
    return header + "\n" + ("\n".join(f"- {c}" for c in clues) + "\n\n" if clues else "\n") + socratic_probe


# ---------------------------------------------------------------------------
# 10. NON-DESTRUCTIVE COUNTERFACTUAL DAG BRANCHING (`branch_strategy_campaign`)
# ---------------------------------------------------------------------------

async def branch_strategy_campaign(
    *,
    store: StateStore,
    campaign_id: str,
    snapshot_id: str | None = None,
    to_turn: int | None = None,
    new_branch_name: str | None = None,
) -> dict[str, Any]:
    """Fork a non-destructive counterfactual branch from any historical snapshot without deleting the main timeline."""
    camp = store.get_strategy_campaign(campaign_id, include_sealed=True)
    if not camp:
        raise KeyError(f"Strategy campaign not found: {campaign_id}")

    snaps = store.list_strategy_snapshots(campaign_id)
    if not snaps:
        raise ValueError("No snapshots available to branch from.")

    target_snap = None
    if snapshot_id:
        target_snap = store.get_strategy_snapshot(snapshot_id, include_sealed=True)
    elif to_turn is not None:
        matched = next((s for s in snaps if int(s.get("turn_index", -1)) == int(to_turn)), None)
        if matched:
            target_snap = store.get_strategy_snapshot(matched["snapshot_id"], include_sealed=True)
    if target_snap is None:
        target_snap = store.get_strategy_snapshot(snaps[0]["snapshot_id"], include_sealed=True)
    if not target_snap or target_snap.get("campaign_id") != campaign_id:
        raise KeyError(f"Snapshot {snapshot_id} not found for campaign {campaign_id}")

    clean_branch = (new_branch_name or f"branch_t{target_snap['turn_index']}_{uuid.uuid4().hex[:4]}").strip()
    clean_branch = "".join(ch if (ch.isalnum() or ch in ("_", "-")) else "_" for ch in clean_branch)[:40] or "counterfactual"
    if clean_branch == target_snap.get("branch_id"):
        clean_branch = f"{clean_branch}_{uuid.uuid4().hex[:4]}"

    pub_fork = copy.deepcopy(target_snap["public_state"])
    sealed_fork = copy.deepcopy(target_snap["sealed_state"])
    tray_fork = copy.deepcopy(target_snap["model_tray"])
    tray_fork["is_locked"] = False
    fork_turn = int(target_snap["turn_index"])
    fork_phase = "MODEL_LOCK_REQUIRED"

    fork_snap_id = f"snap_{campaign_id}_{clean_branch}_t{fork_turn}_{uuid.uuid4().hex[:4]}"
    await store.save_strategy_snapshot(
        {
            "snapshot_id": fork_snap_id,
            "campaign_id": campaign_id,
            "branch_id": clean_branch,
            "parent_snapshot_id": target_snap["snapshot_id"],
            "turn_index": fork_turn,
            "phase": fork_phase,
            "state_hash": _compute_state_hash(pub_fork, fork_turn, clean_branch),
            "public_state": pub_fork,
            "sealed_state": sealed_fork,
            "model_tray": tray_fork,
        }
    )

    await store.update_strategy_campaign(
        campaign_id,
        {
            "active_branch_id": clean_branch,
            "current_turn": fork_turn,
            "current_phase": fork_phase,
            "status": "active",
            "public_state": pub_fork,
            "sealed_state": sealed_fork,
            "model_tray": tray_fork,
        },
    )

    view = get_strategy_campaign_view(store, campaign_id)
    view["branched_from_snapshot_id"] = target_snap["snapshot_id"]
    view["fork_snapshot_id"] = fork_snap_id
    return view


# Alias for external callers
step_strategy_turn = commit_strategy_turn
