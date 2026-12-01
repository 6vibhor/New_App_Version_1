"""Team 5 QA — Grading Rubric, Quant Verifier, ModelRouter AIMD & Zero-Leak Guard Tests.

Covers:
- Baseline-active tests (always run and must pass on baseline and post-merge):
  1. quant_verifier comprehensive coverage: NPV_IRR (verified & refuted NPV/IRR), ELASTICITY,
     MARGINAL_EQ (max vs min), NASH_EQ (pure + 2x2 mixed), DOMINANCE, and DoS/AST safety.
  2. cold_grader fail-closed & rubric invariants: malformed Pass-1/Pass-2, ClosureGates,
     verify_pass_evidence_quote, recompute_pass_verdict.
  3. ModelRouter AIMD RPM halving (floor 8), fast-429 circuit open, and circuit-open failover.
  4. Track 5 roll_pass0.is_coherent full combinatorial verification across all 21,600 tuples.
  5. Track 5 dialogue_state.apply_step commutativity, Turn 1 premature offer, terminal states & [0,100] bounds.
  6. Track 5 deterministic hard score caps (skip=True, contempt impasse, MAX_TURNS_REACHED).
  7. Track 3 proof-ownership gate ("42" with trivial reasoning -> solved=False) & spoiler firewall.
  8. Track 4 & Track 5 view sanitization prior to COMPLETED.
- Team 3 contract tests (@pytest.mark.team3_contract):
  1. Track 2 HMAC-sealed rubric 5-gram zero-leak guard in debate_engine.process_debate_turn.
  2. Track 3 failed submission 5-gram zero-leak guard & structured diagnostic error category.
  3. Track 4 5-gram zero-leak guard & runtime FINAL_CALL/debrief process/gatekeeper rubric split.
  4. Track 5 KS-5 hidden-card 5-gram leak guard across scene_setter, turn1_counterpart, and replies.
"""

from __future__ import annotations

import copy
import inspect
import itertools
import json
import re
import sqlite3
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock

import pytest

from backend import case_engine, written_comm_engine
from backend.config import ensure_private_dir, settings
from backend.debate_engine import process_debate_turn
from backend.nemotron_control_plane.cold_grader import (
    ColdGradingFSM,
    recompute_pass_verdict,
    seal_rubric,
    verify_pass_evidence_quote,
)
from backend.nemotron_control_plane.models import (
    ClosureGates,
    InvariantJudgment,
    Phase,
    QuantClaim,
    QuantClaimType,
    QuantStatus,
    RubricAuditResult,
    SessionState,
    TurnRequest,
)
from backend.nemotron_control_plane.quant_verifier import (
    UnsafeExpressionError,
    safe_parse_expr,
    verify_quant_claim,
)
from backend.nemotron_control_plane.router import ModelRouter, SingleAccountAIMDScheduler
from backend.nemotron_control_plane.storage import StateStore
from backend.puzzle_engine import (
    sanitize_puzzle_detail,
    sanitize_puzzle_summary,
    submit_puzzle_answer,
)
from backend.written_comm import dialogue_state as ds_mod
from backend.written_comm import roll_pass0
from tests.conftest import require_or_skip


def _make_store(tmp_path: Path, name: str = "grading.sqlite") -> StateStore:
    priv = tmp_path / "priv"
    vault = tmp_path / "vault"
    priv.mkdir(parents=True, exist_ok=True)
    vault.mkdir(parents=True, exist_ok=True)
    return StateStore(
        sqlite_path=tmp_path / name,
        private_dir=priv,
        obsidian_vault_path=vault,
    )


def _llm_resp(content: str) -> dict[str, Any]:
    return {"choices": [{"message": {"content": content}}]}


def _tokens_lower(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def _ngrams(tokens: list[str], n: int = 5) -> set[tuple[str, ...]]:
    if len(tokens) < n:
        return set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


# ---------------------------------------------------------------------------
# Baseline-Active Tests (Must PASS right now)
# ---------------------------------------------------------------------------


def test_quant_verifier_comprehensive_domains_and_ast_safety():
    """Verify NPV_IRR, ELASTICITY, MARGINAL_EQ, NASH_EQ, DOMINANCE, and AST/DoS safety."""
    # 1. NPV_IRR: positive NPV verified + false NPV refuted + IRR verified & refuted
    # Cashflows [-100, 60, 60] at r=0.10 -> -100 + 60/1.1 + 60/1.21 = 4.1322314...
    npv_ok = verify_quant_claim(
        QuantClaim(
            claim_id="npv_1",
            claim_type=QuantClaimType.NPV_IRR,
            cashflows=[-100.0, 60.0, 60.0],
            discount_rate=0.10,
            claimed_npv=4.132231,
            tolerance=1e-3,
        )
    )
    assert npv_ok.status == QuantStatus.VERIFIED

    npv_bad = verify_quant_claim(
        QuantClaim(
            claim_id="npv_2",
            claim_type=QuantClaimType.NPV_IRR,
            cashflows=[-100.0, 60.0, 60.0],
            discount_rate=0.10,
            claimed_npv=25.0,
            tolerance=1e-3,
        )
    )
    assert npv_bad.status == QuantStatus.REFUTED

    irr_ok = verify_quant_claim(
        QuantClaim(
            claim_id="irr_1",
            claim_type=QuantClaimType.NPV_IRR,
            cashflows=[-100.0, 110.0],
            claimed_irr=0.10,
            tolerance=1e-4,
        )
    )
    assert irr_ok.status == QuantStatus.VERIFIED

    irr_bad = verify_quant_claim(
        QuantClaim(
            claim_id="irr_2",
            claim_type=QuantClaimType.NPV_IRR,
            cashflows=[-100.0, 110.0],
            claimed_irr=0.50,
            tolerance=1e-4,
        )
    )
    assert irr_bad.status == QuantStatus.REFUTED

    # 2. ELASTICITY: Q(p) = 100 - 2*p at p=10 -> Q=80, dQ/dp=-2 -> E = -0.25
    el_ok = verify_quant_claim(
        QuantClaim(
            claim_id="el_1",
            claim_type=QuantClaimType.ELASTICITY,
            demand_expr="100 - 2*p",
            price_point=10.0,
            claimed_elasticity=-0.25,
            tolerance=1e-4,
        )
    )
    assert el_ok.status == QuantStatus.VERIFIED

    el_bad = verify_quant_claim(
        QuantClaim(
            claim_id="el_2",
            claim_type=QuantClaimType.ELASTICITY,
            demand_expr="100 - 2*p",
            price_point=10.0,
            claimed_elasticity=-1.5,
            tolerance=1e-4,
        )
    )
    assert el_bad.status == QuantStatus.REFUTED

    # 3. MARGINAL_EQ: profit maximum verified vs profit minimum (d2/dq2 > 0) refuted
    max_ok = verify_quant_claim(
        QuantClaim(
            claim_id="marg_max",
            claim_type=QuantClaimType.MARGINAL_EQ,
            tr_expr="100*q - q**2",
            tc_expr="20*q",
            claimed_q_star=40.0,
            tolerance=1e-4,
        )
    )
    assert max_ok.status == QuantStatus.VERIFIED

    min_refuted = verify_quant_claim(
        QuantClaim(
            claim_id="marg_min",
            claim_type=QuantClaimType.MARGINAL_EQ,
            tr_expr="20*q + q**2",
            tc_expr="100*q",
            claimed_q_star=40.0,
            tolerance=1e-4,
        )
    )
    assert min_refuted.status == QuantStatus.REFUTED
    assert "minimum" in min_refuted.detail.lower()

    # 4. NASH_EQ: Pure Nash (Prisoner's Dilemma) + 2x2 Mixed Nash (Matching Pennies)
    pd_matrix = [[(-1.0, -1.0), (-3.0, 0.0)], [(0.0, -3.0), (-2.0, -2.0)]]
    nash_pure_ok = verify_quant_claim(
        QuantClaim(
            claim_id="nash_pure_ok",
            claim_type=QuantClaimType.NASH_EQ,
            payoff_matrix=pd_matrix,
            claimed_strategy=(1, 1),
        )
    )
    assert nash_pure_ok.status == QuantStatus.VERIFIED

    nash_pure_bad = verify_quant_claim(
        QuantClaim(
            claim_id="nash_pure_bad",
            claim_type=QuantClaimType.NASH_EQ,
            payoff_matrix=pd_matrix,
            claimed_strategy=(0, 0),
        )
    )
    assert nash_pure_bad.status == QuantStatus.REFUTED

    mp_matrix = [[(1.0, -1.0), (-1.0, 1.0)], [(-1.0, 1.0), (1.0, -1.0)]]
    nash_mixed_ok = verify_quant_claim(
        QuantClaim(
            claim_id="nash_mixed_ok",
            claim_type=QuantClaimType.NASH_EQ,
            payoff_matrix=mp_matrix,
            claimed_mixed_p=0.5,
            claimed_mixed_q=0.5,
        )
    )
    assert nash_mixed_ok.status == QuantStatus.VERIFIED

    nash_mixed_bad = verify_quant_claim(
        QuantClaim(
            claim_id="nash_mixed_bad",
            claim_type=QuantClaimType.NASH_EQ,
            payoff_matrix=mp_matrix,
            claimed_mixed_p=0.8,
            claimed_mixed_q=0.2,
        )
    )
    assert nash_mixed_bad.status == QuantStatus.REFUTED

    # 5. DOMINANCE: strict dominance verified vs non-dominant refuted
    dom_ok = verify_quant_claim(
        QuantClaim(
            claim_id="dom_ok",
            claim_type=QuantClaimType.DOMINANCE,
            payoff_matrix=pd_matrix,
            dominant_player=1,
            dominant_action=1,
            dominated_action=0,
        )
    )
    assert dom_ok.status == QuantStatus.VERIFIED

    dom_bad = verify_quant_claim(
        QuantClaim(
            claim_id="dom_bad",
            claim_type=QuantClaimType.DOMINANCE,
            payoff_matrix=pd_matrix,
            dominant_player=1,
            dominant_action=0,
            dominated_action=1,
        )
    )
    assert dom_bad.status == QuantStatus.REFUTED

    # 6. DoS & AST safety
    for dangerous_expr in (
        "eval('1+1')",
        "__import__('os').system('echo pwned')",
        "exp(10000)",
        "2**(3**4)",
    ):
        with pytest.raises(UnsafeExpressionError):
            safe_parse_expr(dangerous_expr, {})

    unsafe_res = verify_quant_claim(
        QuantClaim(
            claim_id="dos_1",
            claim_type=QuantClaimType.EQUATION,
            lhs_expr="exp(10000)",
            comparator="==",
            rhs_expr="1",
        )
    )
    assert unsafe_res.status == QuantStatus.UNDECIDABLE
    assert "UNSAFE_EXPR" in unsafe_res.detail


async def test_cold_grader_fail_closed_closure_gates_and_verdict_override():
    """Verify ColdGradingFSM fail-closed parsing, ClosureGates, quote verification, and verdict override."""
    # 1. verify_pass_evidence_quote: accepts verbatim substrings, rejects fabricated quotes
    thesis = "Rising real yields compress equity duration multiples because distant cashflows are discounted more heavily."
    falsifier = "If 10-year TIPS yields rise 150 bps over 6 months while Nasdaq forward P/E expands >10%, revise model."
    assert verify_pass_evidence_quote("distant cashflows are discounted more heavily", thesis, falsifier) is True
    assert verify_pass_evidence_quote("10-year TIPS yields rise 150 bps", thesis, falsifier) is True
    assert verify_pass_evidence_quote("central banks always cut rates immediately", thesis, falsifier) is False
    assert verify_pass_evidence_quote("short", thesis, falsifier) is False

    # 2. recompute_pass_verdict overrides false overall_pass=True on gatekeeper fail or zombies
    audit_gk_fail = RubricAuditResult(
        overall_pass=True,
        fail_closed=False,
        invariants=[
            InvariantJudgment(invariant_id="INV_1", invariant="Causal mechanism", verdict="FAIL", gatekeeper=True),
            InvariantJudgment(invariant_id="INV_2", invariant="Falsifier", verdict="PASS", gatekeeper=True),
        ],
    )
    assert recompute_pass_verdict(audit_gk_fail).overall_pass is False

    audit_zombie = RubricAuditResult(
        overall_pass=True,
        fail_closed=False,
        zombie_premises_detected=["z_1"],
        invariants=[
            InvariantJudgment(invariant_id="INV_1", invariant="Causal mechanism", verdict="PASS", gatekeeper=True),
        ],
    )
    assert recompute_pass_verdict(audit_zombie, tombstoned_claims=["z_1"]).overall_pass is False

    # 3. Malformed Pass-1 -> fail-closed
    router_p1_bad = ModelRouter()
    router_p1_bad.dispatch_chat = AsyncMock(return_value=_llm_resp("NOT VALID JSON AT ALL {{{"))
    fsm_p1 = ColdGradingFSM(router_p1_bad)
    res_p1 = await fsm_p1.run_cold_grade(
        final_thesis=thesis,
        falsifier=falsifier,
        sealed_rubric={"invariants": [{"invariant_id": "INV_1", "invariant": "Duration mechanism", "gatekeeper": True}]},
        tombstoned_claims=[],
        closure_gates=ClosureGates(purvapaksa_steelman=True, obligationes_bounded=True),
    )
    assert res_p1.overall_pass is False
    assert res_p1.fail_closed is True

    # 4. Valid Pass-1 + Malformed Pass-2 -> fail-closed
    router_p2_bad = ModelRouter()
    router_p2_bad.dispatch_chat = AsyncMock(
        side_effect=[
            _llm_resp(json.dumps({"claims": ["duration compression"], "zombies_detected": [], "falsifier_parts": 4})),
            _llm_resp("totally broken non-json output"),
        ]
    )
    fsm_p2 = ColdGradingFSM(router_p2_bad)
    res_p2 = await fsm_p2.run_cold_grade(
        final_thesis=thesis,
        falsifier=falsifier,
        sealed_rubric={"invariants": [{"invariant_id": "INV_1", "invariant": "Duration mechanism", "gatekeeper": True}]},
        tombstoned_claims=[],
        closure_gates=ClosureGates(purvapaksa_steelman=True, obligationes_bounded=True),
    )
    assert res_p2.overall_pass is False
    assert res_p2.fail_closed is True

    # 5. ClosureGates enforcement: unmet purvapaksa_steelman or obligationes_bounded blocks passing
    p1_good = json.dumps({"claims": ["duration compression"], "zombies_detected": [], "falsifier_parts": 4})
    p2_good = json.dumps(
        {
            "overall_pass": True,
            "invariants": [
                {
                    "invariant_id": "INV_1",
                    "invariant": "Duration mechanism",
                    "verdict": "PASS",
                    "gatekeeper": True,
                    "evidence_quote": "distant cashflows are discounted more heavily",
                }
            ],
        }
    )
    rubric = {"invariants": [{"invariant_id": "INV_1", "invariant": "Duration mechanism", "gatekeeper": True}]}

    for gates, expected_pass in (
        (ClosureGates(purvapaksa_steelman=True, obligationes_bounded=True), True),
        (ClosureGates(purvapaksa_steelman=False, obligationes_bounded=True), False),
        (ClosureGates(purvapaksa_steelman=True, obligationes_bounded=False), False),
    ):
        rtr = ModelRouter()
        rtr.dispatch_chat = AsyncMock(side_effect=[_llm_resp(p1_good), _llm_resp(p2_good)])
        fsm = ColdGradingFSM(rtr)
        res = await fsm.run_cold_grade(
            final_thesis=thesis,
            falsifier=falsifier,
            sealed_rubric=rubric,
            tombstoned_claims=[],
            closure_gates=gates,
        )
        assert res.fail_closed is False
        assert res.overall_pass is expected_pass


async def test_model_router_aimd_floor_and_circuit_open_failover(monkeypatch: pytest.MonkeyPatch):
    """Verify AIMD halves RPM down to floor 8, opens circuit after 3 fast 429s, and routes to fallback."""
    sched = SingleAccountAIMDScheduler(max_rpm=32, circuit_open_seconds=600.0)
    assert sched.active_rpm == 32
    assert sched.is_circuit_open() is False

    # 1st fast 429: 32 -> 16
    sched.record_429(elapsed_ms=80.0)
    assert sched.active_rpm == 16
    assert sched.is_circuit_open() is False

    # 2nd fast 429: 16 -> 8
    sched.record_429(elapsed_ms=95.0)
    assert sched.active_rpm == 8
    assert sched.is_circuit_open() is False

    # 3rd fast 429: stays at floor 8 and opens circuit
    sched.record_429(elapsed_ms=110.0)
    assert sched.active_rpm == 8
    assert sched.is_circuit_open() is True
    assert sched.circuit_state() == "open"

    # 4th fast 429: floor remains strictly 8
    sched.record_429(elapsed_ms=50.0)
    assert sched.active_rpm == 8

    # Circuit-open failover routes directly to cloud_fallback_chat without touching primary chat_completion
    monkeypatch.setattr(settings, "openrouter_api_key", "sk-test-openrouter-key")
    router = ModelRouter(scheduler=sched)
    router.proxy.chat_completion = AsyncMock(side_effect=AssertionError("Primary NIM should not be called when circuit is open"))
    router.proxy.cloud_fallback_chat = AsyncMock(return_value=_llm_resp("fallback_ok"))

    res = await router.dispatch_chat(
        task_type="tutor_turn",
        messages=[{"role": "user", "content": "Hello"}],
    )
    assert res["choices"][0]["message"]["content"] == "fallback_ok"
    router.proxy.cloud_fallback_chat.assert_awaited_once()
    router.proxy.chat_completion.assert_not_called()


def test_track5_roll_pass0_full_combinatorial_coherence():
    """Enumerate all 21,600 6-axis tuples; verify banned pairs rejected and coherent count deterministic."""
    all_tuples = list(
        itertools.product(
            roll_pass0.AXES["game_family"],
            roll_pass0.AXES["tier"],
            roll_pass0.AXES["power"],
            roll_pass0.AXES["latent_core"],
            roll_pass0.AXES["medium"],
            roll_pass0.AXES["topology"],
        )
    )
    assert len(all_tuples) == 12 * 4 * 5 * 6 * 5 * 3  # 21,600

    coherent_1 = [tup for tup in all_tuples if roll_pass0.is_coherent(*tup)]
    coherent_2 = [tup for tup in all_tuples if roll_pass0.is_coherent(*tup)]
    assert len(coherent_1) == len(coherent_2)
    assert 0 < len(coherent_1) < len(all_tuples)

    # Verify specific documented pairwise bans are strictly rejected across the entire space
    for g, t, p, c, m, r in coherent_1:
        assert not (g.startswith("G05") and r.startswith("R1")), "B04 violation: G05 + R1 must be banned"
        assert not (g.startswith("G04") and p[:2] in {"P1", "P3", "P5"}), "B01 violation"
        assert not (t.startswith("T4") and m.startswith("M1")), "B07 violation: T4 + M1 must be banned"
        assert not (g.startswith("G08") and r.startswith("R3")), "B14 violation: G08 + R3 must be banned"
        assert not (g.startswith("G11") and t.startswith("T3")), "B16 violation: G11 + T3 must be banned"
        assert not (p.startswith("P5") and c.startswith("C5")), "B05 violation: P5 + C5 must be banned"


def test_track5_dialogue_state_commutativity_and_terminal_states():
    """Verify 2-move commutativity, Turn 1 premature offer event, terminal states, and [0, 100] bounds."""
    def _base_state(game: str = "G06", tier: str = "T2", topology: str = "R1", medium: str = "M2") -> ds_mod.State:
        a0, t0, f0 = ds_mod.TIER_DEFAULTS[tier]
        return ds_mod.State(
            scenario_id="sc_test",
            game_family=game,
            win_mode=ds_mod.win_mode_for_game(game),
            tier=tier,
            power="P1",
            latent_core="C2",
            medium=medium,
            topology=topology,
            hidden_core="Needs headcount approval",
            reservation_point="No weekend work",
            batna="Defer to Q3",
            arousal=a0,
            trust=t0,
            face_threat=f0,
        )

    # 1. Commutativity of 2-move permutations
    pairs = [
        ("natural_curious_probe_no_jargon", "calm_boundary_plus_objective_criteria"),
        ("genuine_ownership_and_impact_ack", "identity_reassurance_and_contrasting"),
        ("defensive_justification", "premature_logic_lecture"),
    ]
    for m1, m2 in pairs:
        s_ab, _ = ds_mod.apply_step(_base_state(tier="T2"), [m1, m2])
        s_ba, _ = ds_mod.apply_step(_base_state(tier="T2"), [m2, m1])
        assert (s_ab.arousal, s_ab.trust, s_ab.face_threat, s_ab.hidden_interest_unlocked, s_ab.status) == (
            s_ba.arousal, s_ba.trust, s_ba.face_threat, s_ba.hidden_interest_unlocked, s_ba.status,
        )

    # 2. Turn 1 premature offer triggers PREMATURE_OFFER_BEFORE_DISCOVERY
    s_prem, ev_prem = ds_mod.apply_step(_base_state(tier="T2"), ["transparent_interest_mapping_tradeoff"])
    assert "PREMATURE_OFFER_BEFORE_DISCOVERY" in ev_prem
    assert s_prem.concession_gate_open is False

    # 3. CONCESSION_EARNED reachable & bounded
    s_win = _base_state(game="G06", tier="T4", topology="R1")
    s_win, _ = ds_mod.apply_step(s_win, ["natural_curious_probe_no_jargon"])  # unlock False -> Partial
    s_win, _ = ds_mod.apply_step(s_win, ["natural_curious_probe_no_jargon"])  # unlock Partial -> True
    s_win, ev_win = ds_mod.apply_step(s_win, ["transparent_interest_mapping_tradeoff"])
    assert s_win.status == "CONCESSION_EARNED"
    assert s_win.concession_gate_open is True
    assert "CONCESSION_GATE_UNLOCKED" in ev_win
    assert 0 <= s_win.arousal <= 100 and 0 <= s_win.trust <= 100 and 0 <= s_win.face_threat <= 100

    # 4. IMPASSE_WALK_AWAY (blowup via contempt on T1 -> arousal >= 90 or trust <= 15)
    s_blow = _base_state(game="G06", tier="T1", topology="R1")
    s_blow, ev_blow = ds_mod.apply_step(s_blow, ["contempt_or_character_attack"])
    assert s_blow.status == "IMPASSE_WALK_AWAY"
    assert any("HARD_IMPASSE_TRIGGERED" in e for e in ev_blow)
    assert 0 <= s_blow.arousal <= 100 and 0 <= s_blow.trust <= 100 and 0 <= s_blow.face_threat <= 100

    # 5. T3 appeasement exploitation mechanics
    s_app = _base_state(game="G05", tier="T3", topology="R2")
    s_app, ev_app = ds_mod.apply_step(s_app, ["unilateral_appeasement_or_fold"])
    assert s_app.appeasement_exploits == 1
    assert s_app.anchor_shift_pct == 15
    assert any("T3_EXPLOITS_APPEASEMENT" in e for e in ev_app)

    # 6. T4 trick strikes -> repeat penalty & impasse strike-out
    s_trick = _base_state(game="G06", tier="T4", topology="R1")
    s_trick, ev1 = ds_mod.apply_step(s_trick, ["mechanical_textbook_gimmick"])
    assert s_trick.trick_strikes == 1 and "T4_TRICK_DETECTED_CALLOUT" in ev1
    s_trick, ev2 = ds_mod.apply_step(s_trick, ["mechanical_textbook_gimmick"])
    assert s_trick.trick_strikes == 2 and "T4_REPEAT_TRICK_SEVERE_PENALTY" in ev2
    s_trick, _ = ds_mod.apply_step(s_trick, ["mechanical_textbook_gimmick"])
    assert s_trick.trick_strikes == 3
    assert s_trick.status == "IMPASSE_WALK_AWAY"
    assert 0 <= s_trick.arousal <= 100 and 0 <= s_trick.trust <= 100 and 0 <= s_trick.face_threat <= 100

    # 7. CLEAN_WALK_AWAY & MAX_TURNS_REACHED
    s_clean, _ = ds_mod.apply_step(_base_state(tier="T2"), ["clean_dignified_walk_away"])
    assert s_clean.status == "CLEAN_WALK_AWAY"

    s_max = _base_state(game="G05", tier="T3", topology="R3")
    for _ in range(6):
        s_max, _ = ds_mod.apply_step(s_max, ["natural_curious_probe_no_jargon"])
    assert s_max.status == "MAX_TURNS_REACHED"


async def test_track5_deterministic_hard_score_caps(tmp_path: Path):
    """Verify baseline deterministic hard score caps for skip=True, contempt impasse, and MAX_TURNS_REACHED."""
    store = _make_store(tmp_path, "wc_caps.sqlite")
    router = ModelRouter(store=store)
    inflated_5s = json.dumps(
        {
            "bands": {"b1": 5, "b2": 5, "b3": 5, "b4": 5, "b5": 5, "b6": 5, "b7": 5},
            "forensic_summary": "Inflated LLM score test.",
        }
    )

    await store.start()
    try:
        # 1. skip=True -> Band 7 == 1, unopened gate -> Band 1 <= 2
        router.dispatch_chat = AsyncMock(side_effect=RuntimeError("fallback scenario"))
        created1 = await written_comm_engine.create_written_comm_session(
            router, store, game="G06", tier="T2", medium="M2", topology="R1"
        )
        router.dispatch_chat = AsyncMock(return_value=_llm_resp(inflated_5s))
        debrief1 = await written_comm_engine.submit_written_comm_reflection(
            router, store, comm_id=created1["comm_id"], skip=True
        )
        b1_scores = {i + 1: b["score"] for i, b in enumerate(debrief1["debrief"]["bands"])}
        assert b1_scores[7] == 1, f"skip=True must cap Band 7 at 1, got {b1_scores[7]}"
        assert b1_scores[1] <= 2, f"Unopened gate must cap Band 1 <= 2, got {b1_scores[1]}"

        # 2. contempt_or_character_attack on T1 -> IMPASSE_WALK_AWAY caps Band 1, 2, 4 <= 2
        router.dispatch_chat = AsyncMock(side_effect=RuntimeError("fallback scenario"))
        created2 = await written_comm_engine.create_written_comm_session(
            router, store, game="G06", tier="T1", medium="M2", topology="R1"
        )
        router.dispatch_chat = AsyncMock(
            side_effect=[
                _llm_resp(json.dumps({"moves": ["contempt_or_character_attack"]})),
                _llm_resp("This conversation is over."),
            ]
        )
        stepped2 = await written_comm_engine.step_written_comm_session(
            router, store, comm_id=created2["comm_id"], message="You are completely incompetent and dishonest."
        )
        assert stepped2["phase"] == "REFLECTION_GATE"
        router.dispatch_chat = AsyncMock(return_value=_llm_resp(inflated_5s))
        debrief2 = await written_comm_engine.submit_written_comm_reflection(
            router,
            store,
            comm_id=created2["comm_id"],
            counterpart_read="They were defensive and emotional.",
            resolution_read="We hit an impasse.",
            own_intent="I pushed too hard with contempt.",
        )
        b2_scores = {i + 1: b["score"] for i, b in enumerate(debrief2["debrief"]["bands"])}
        assert b2_scores[1] <= 2
        assert b2_scores[2] <= 2
        assert b2_scores[4] <= 2

        # 3. MAX_TURNS_REACHED without opening concession gate -> Band 1 capped <= 2
        router.dispatch_chat = AsyncMock(side_effect=RuntimeError("fallback scenario"))
        created3 = await written_comm_engine.create_written_comm_session(
            router, store, game="G05", tier="T3", medium="M2", topology="R3"
        )
        comm_id3 = created3["comm_id"]
        stepped3: dict[str, Any] = created3
        for turn_i in range(6):
            router.dispatch_chat = AsyncMock(
                side_effect=[
                    _llm_resp(json.dumps({"moves": ["natural_curious_probe_no_jargon"]})),
                    _llm_resp(f"Counterpart response for turn {turn_i + 1}."),
                ]
            )
            stepped3 = await written_comm_engine.step_written_comm_session(
                router,
                store,
                comm_id=comm_id3,
                message=f"Could you help me understand constraint #{turn_i + 1}?",
            )
        assert stepped3["status"] == "MAX_TURNS_REACHED"
        assert stepped3["phase"] == "REFLECTION_GATE"

        router.dispatch_chat = AsyncMock(return_value=_llm_resp(inflated_5s))
        debrief3 = await written_comm_engine.submit_written_comm_reflection(
            router,
            store,
            comm_id=comm_id3,
            counterpart_read="They stayed guarded across all six turns and protected their timeline.",
            resolution_read="We ran out of turns before opening the concession gate.",
            own_intent="I probed repeatedly without structuring an explicit tradeoff.",
        )
        b3_scores = {i + 1: b["score"] for i, b in enumerate(debrief3["debrief"]["bands"])}
        assert b3_scores[1] <= 2, f"MAX_TURNS_REACHED without gate open must cap Band 1 <= 2, got {b3_scores[1]}"
    finally:
        await store.stop()


async def test_track3_proof_ownership_gate_and_spoiler_firewall(tmp_path: Path):
    """Submitting exact answer '42' with trivial reasoning returns solved=False; summaries strip solutions."""
    store = _make_store(tmp_path, "track3.sqlite")

    def _seed(conn: sqlite3.Connection) -> None:
        conn.execute(
            """
            INSERT INTO puzzle_armory (
              puzzle_id, source_collection, title, challenge_text, challenge_images_json,
              solution_text, solution_images_json, status
            ) VALUES (
              'puz_42', 'Jane Street', 'Parity Invariant Puzzle',
              'Find the exact minimum integer N satisfying the parity condition.',
              '["chal/fig1.png"]',
              'The exact answer is 42 because the invariant sums to 42 modulo 7.',
              '["sol/secret_proof.png"]',
              'unsolved'
            )
            """
        )

    store.write_queue.write_sync(_seed)
    row = store.get_puzzle("puz_42")
    assert row is not None

    # Spoiler firewall on summary and unsolved detail
    summary = sanitize_puzzle_summary(row)
    detail_unsolved = sanitize_puzzle_detail(row)
    for view in (summary, detail_unsolved):
        assert "solution_text" not in view
        assert "solution_images" not in view
        assert "solution_images_json" not in view

    # Proof-ownership gate: exact SymPy answer "42" with trivial reasoning "42" -> solved=False
    router = ModelRouter(store=store)
    router.dispatch_chat = AsyncMock(
        return_value=_llm_resp(
            json.dumps(
                {
                    "canonical_answer": "42",
                    "reasoning_valid": True,
                    "verdict": "pass",
                    "feedback": "Correct value.",
                }
            )
        )
    )
    await store.start()
    try:
        res = await submit_puzzle_answer(
            router,
            store,
            puzzle_id="puz_42",
            answer_expr="42",
            reasoning_text="42",
        )
        assert res["solved"] is False
        assert res["sympy_checked"] is True
        assert "solution_text" not in res["puzzle"]
    finally:
        await store.stop()


def test_track4_and_track5_view_sanitization():
    """Verify sanitize_case_view and sanitize_written_comm_view hide sealed fields prior to COMPLETED."""
    # Track 4: sanitize_case_view
    payload = case_engine._fallback_case_payload("agricultural-water-commons", tier=2)
    case_row = {
        "case_id": "case_san_1",
        "arena": "agricultural-water-commons",
        "tier": 2,
        "title": payload["title"],
        "phase": "INQUIRY",
        "state": {
            "messy_prompt": payload["messy_prompt"],
            "turn_index": 2,
            "unlocked_fact_ids": ["F1"],
            "transcript": [],
        },
        "sealed": {
            "fact_sheet": payload["fact_sheet"],
            "canonical_solution": payload["canonical_solution"],
            "rubric_gatekeepers": payload["rubric_gatekeepers"],
            "isomorphic_transfer": payload["isomorphic_transfer"],
        },
    }
    view_inquiry = case_engine.sanitize_case_view(case_row)
    assert "sealed_reveal" not in view_inquiry
    assert [f["id"] for f in view_inquiry["unlocked_facts"]] == ["F1"]
    assert view_inquiry["total_facts"] == len(payload["fact_sheet"])

    case_row_done = copy.deepcopy(case_row)
    case_row_done["phase"] = "COMPLETED"
    view_done = case_engine.sanitize_case_view(case_row_done)
    assert "sealed_reveal" in view_done
    assert view_done["sealed_reveal"]["canonical_solution"] == payload["canonical_solution"]
    assert len(view_done["sealed_reveal"]["fact_sheet"]) == len(payload["fact_sheet"])

    # Track 5: sanitize_written_comm_view
    rolled = roll_pass0.roll(game="G06", tier="T2", medium="M2", topology="R1")
    scen = written_comm_engine._fallback_scenario(rolled)
    scen["rolled"] = rolled
    wc_row = {
        "comm_id": "comm_san_1",
        "game_family": rolled["game_family"],
        "medium": "M2",
        "phase": "LIVE_EXCHANGE",
        "state": {
            "ds": {"turn": 1, "status": "ACTIVE", "history": [{"turn": 0, "status": "ACTIVE"}]},
            "transcript": [],
            "reflection": None,
            "debrief": None,
        },
        "scenario": scen,
    }
    wc_live = written_comm_engine.sanitize_written_comm_view(wc_row)
    assert "hidden_card" not in wc_live
    assert "win_mode" not in wc_live
    assert "trajectory" not in wc_live

    wc_row_done = copy.deepcopy(wc_row)
    wc_row_done["phase"] = "COMPLETED"
    wc_done = written_comm_engine.sanitize_written_comm_view(wc_row_done)
    assert "hidden_card" in wc_done
    assert "win_mode" in wc_done
    assert "trajectory" in wc_done


# ---------------------------------------------------------------------------
# Team 3 Contract Tests (Skip cleanly on baseline; hard-fail under STRICT_INTEGRATION)
# ---------------------------------------------------------------------------


@pytest.mark.team3_contract
async def test_team3_track2_hmac_sealed_rubric_zero_leak_guard(tmp_path: Path):
    """Verify debate_engine.process_debate_turn unseals .sealed_rubric.b64 server-side and blocks 5-gram rubric leaks."""
    store = _make_store(tmp_path, "t3_debate_leak.sqlite")
    _, _, token_path = ensure_private_dir(store.private_dir)
    secret_key = token_path.read_text(encoding="utf-8").strip()

    secret_invariant = "Modigliani Miller tax shield offset vanishes under bankruptcy deadweight costs"
    rubric_obj = {
        "invariants": [
            {"invariant_id": "INV_1", "invariant": secret_invariant, "gatekeeper": True}
        ]
    }
    sealed_b64, rubric_sha = seal_rubric(rubric_obj, secret_key)

    sess_id = "sess_hmac_leak"
    sdir = store.session_dir(sess_id)
    rubric_file = sdir / "rubric.sealed_rubric.b64"
    rubric_file.write_text(sealed_b64, encoding="utf-8")

    # Intentionally leave state.blocklist empty so ONLY server-side unseal_rubric catches the leak
    state = SessionState(
        session_id=sess_id,
        mode="curriculum",
        track="conundrum_spar",
        topic_slug="capital_structure",
        title="Capital Structure",
        state="active",
        phase=Phase.SPARRING,
        turn_index=1,
        rubric_path=str(rubric_file),
        rubric_sha256=rubric_sha,
    )

    learner_msg = (
        "Higher leverage always lowers weighted average cost of capital because debt interest is tax deductible "
        "and equity holders demand a higher return than bondholders."
    )
    # Craft a 70-word reply that satisfies normal linter rules (verbatim quote, 1 '?', no sycophancy)
    # EXCEPT it leaks the verbatim sealed rubric invariant!
    leaking_tutor_reply = (
        'You claimed "debt interest is tax deductible" as if leverage were a free lunch, Vibhor. '
        f"Consider how {secret_invariant} when distress probability climbs across cycles. "
        "Every additional turn of debt shifts cashflow priority and alters marginal lender pricing "
        "well before default occurs, reshaping firm value across stressed states of the world.\n\n"
        "Where does your marginal tax benefit curve intersect rising expected distress costs?"
    )

    intake_json = json.dumps(
        {
            "zombie_match_id": None,
            "obligation_conflict_id": None,
            "thesis_delta": "advance",
            "stall_signal": False,
            "exit_intent": False,
            "rung4_transfer_passed": False,
            "quant_claims": [],
            "positio_candidate": None,
            "has_causal_mechanism": True,
            "has_falsifier_attempt": False,
            "jargon_density": 0.1,
        }
    )

    async def _fake_dispatch(*, task_type: str, **kwargs: Any) -> dict[str, Any]:
        if task_type == "intake_classify":
            return _llm_resp(intake_json)
        return _llm_resp(leaking_tutor_reply)

    router = ModelRouter(store=store)
    router.dispatch_chat = AsyncMock(side_effect=_fake_dispatch)

    await store.start()
    try:
        await store.create_session(state)
        call_kwargs: dict[str, Any] = {
            "router": router,
            "store": store,
            "state": state,
            "req": TurnRequest(client_turn_id="ct_hmac_1", message=learner_msg),
        }
        sig = inspect.signature(process_debate_turn)
        for param_name in ("secret_key", "hmac_secret", "auth_secret"):
            if param_name in sig.parameters:
                call_kwargs[param_name] = secret_key
                break

        resp = await process_debate_turn(**call_kwargs)
    finally:
        await store.stop()

    overlap = _ngrams(_tokens_lower(secret_invariant), 5) & _ngrams(_tokens_lower(resp.tutor_message), 5)
    require_or_skip(
        not overlap,
        "Team 3: debate_engine.process_debate_turn must unseal HMAC .sealed_rubric.b64 server-side to block rubric 5-gram leaks",
    )
    assert not overlap, f"Leaked 5-grams from sealed rubric: {overlap}"


@pytest.mark.team3_contract
async def test_team3_track3_failed_submission_zero_leak_and_diagnostic_category(tmp_path: Path):
    """Verify failed submit_puzzle_answer strips 5-gram solution leaks and returns structured error_category."""
    store = _make_store(tmp_path, "t3_puz_leak.sqlite")
    secret_phrase = "every seventh integer residue class collides uniquely under pigeonhole"

    def _seed(conn: sqlite3.Connection) -> None:
        conn.execute(
            """
            INSERT INTO puzzle_armory (
              puzzle_id, source_collection, title, challenge_text,
              solution_text, status
            ) VALUES (
              'puz_leak_1', 'Project Euler', 'Residue Collision',
              'Find the smallest integer guaranteeing a residue collision.',
              ?, 'unsolved'
            )
            """,
            (f"Proof: {secret_phrase} giving the final answer 42.",),
        )

    store.write_queue.write_sync(_seed)

    router = ModelRouter(store=store)
    router.dispatch_chat = AsyncMock(
        return_value=_llm_resp(
            json.dumps(
                {
                    "canonical_answer": "42",
                    "reasoning_valid": False,
                    "verdict": "fail",
                    "error_category": "boundary_error",
                    "feedback": f"Not quite, Vibhor. Remember {secret_phrase} in this setup. What base case fails?",
                }
            )
        )
    )

    await store.start()
    try:
        res = await submit_puzzle_answer(
            router,
            store,
            puzzle_id="puz_leak_1",
            answer_expr="19",
            reasoning_text="I tested small numbers up to ten and guessed nineteen.",
        )
    finally:
        await store.stop()

    assert res["solved"] is False

    # Separate feature-presence check from the 5-gram leak-guard assertion
    diag_val = res.get("error_category") or res.get("diagnostic_category") or res.get("diagnostics")
    require_or_skip(
        bool(diag_val),
        "Team 3: puzzle_engine.submit_puzzle_answer must return structured diagnostic error_category",
    )
    if isinstance(diag_val, str):
        assert diag_val.strip().lower() == "boundary_error"
    else:
        assert "boundary_error" in json.dumps(diag_val, default=str).lower()

    overlap = _ngrams(_tokens_lower(secret_phrase), 5) & _ngrams(_tokens_lower(res["feedback"]), 5)
    assert not overlap, f"Solution 5-grams leaked in failed puzzle feedback: {overlap}"


@pytest.mark.team3_contract
async def test_team3_track4_zero_leak_guard_and_rubric_split(tmp_path: Path):
    """Verify Track 4 case_engine blocks unrevealed fact / canonical_solution 5-gram leaks and emits runtime rubric split."""
    store = _make_store(tmp_path, "t3_case_leak.sqlite")
    router = ModelRouter(store=store)

    # Create deterministic fallback case (router failure triggers _fallback_case_payload)
    router.dispatch_chat = AsyncMock(side_effect=RuntimeError("use fallback"))
    await store.start()
    try:
        created = await case_engine.create_case_session(
            router, store, arena="agricultural-water-commons", tier=2
        )
        case_id = created["case_id"]

        # Pass triage into INQUIRY without unlocking any non-decoy facts so view2 hits router.dispatch_chat
        triage_msg = (
            "Hypothesis 1: headworks gate timing slippage -> delayed opening -> lower downstream arrival. "
            "Hypothesis 2: unpermitted diesel diversions -> upstream drawdown -> downstream shortage. "
            "Which night-watchman log should we check first?"
        )
        view1 = await case_engine.step_case_session(router, store, case_id=case_id, message=triage_msg)
        assert view1["phase"] == "INQUIRY"
        assert len(view1["unlocked_facts"]) == 0, (
            f"Expected 0 unlocked facts after triage to avoid early CURVEBALL_PIVOT, got {view1['unlocked_facts']}"
        )

        # Now mock LLM in INQUIRY to leak an unrevealed fact (F3) and canonical_solution 5-gram
        unrevealed_f3_phrase = "available draw above the 2.0m m3 drinking-water floor"
        canon_phrase = "shift mid-reach lift pumps to a strict 4-hour alternating rotational window"
        leaking_reply = (
            f"You asked about scheduling, Vibhor. Note that {unrevealed_f3_phrase}, and you should {canon_phrase}. "
            "What constraint binds first?"
        )
        router.dispatch_chat = AsyncMock(return_value=_llm_resp(leaking_reply))

        view2 = await case_engine.step_case_session(
            router,
            store,
            case_id=case_id,
            message="Can we inspect night watchman gate schedules before deciding?",
        )
        router.dispatch_chat.assert_awaited()

        # Advance to FINAL_CALL -> COMPLETED to verify runtime debrief process/gatekeeper rubric split
        view_fc = await case_engine.step_case_session(
            router, store, case_id=case_id, message="", action="ready_for_final"
        )
        assert view_fc["phase"] == "FINAL_CALL"

        router.dispatch_chat = AsyncMock(
            return_value=_llm_resp(
                json.dumps(
                    {
                        "passed": True,
                        "failed_gatekeeper": "",
                        "feedback": "Quantified mechanics and sacrifice are sound.",
                        "process_scores": {"hypothesis_rigor": 4, "inquiry_efficiency": 4},
                        "gatekeepers": [
                            {"id": "K1", "passed": True},
                            {"id": "K2", "passed": True},
                            {"id": "K3", "passed": True},
                        ],
                    }
                )
            )
        )
        view_done = await case_engine.step_case_session(
            router,
            store,
            case_id=case_id,
            message=(
                "Cap headworks release at 76,000 m3/day, rotate pumps in 4-hour windows sacrificing daytime excess, "
                "and falsify if tail-end arrival stays below 33,750 m3/day after 7 days."
            ),
        )
        assert view_done["phase"] == "COMPLETED"
    finally:
        await store.stop()

    last_reply = view2["transcript"][-1]["content"]
    fact_overlap = _ngrams(_tokens_lower(unrevealed_f3_phrase), 5) & _ngrams(_tokens_lower(last_reply), 5)
    canon_overlap = _ngrams(_tokens_lower(canon_phrase), 5) & _ngrams(_tokens_lower(last_reply), 5)

    debrief = view_done.get("debrief") or {}
    debrief_keys = {k.lower() for k in debrief.keys()}
    has_rubric_split = any("process" in k for k in debrief_keys) and any("gatekeeper" in k for k in debrief_keys)

    require_or_skip(
        (not fact_overlap) and (not canon_overlap) and has_rubric_split,
        "Team 3: case_engine must guard against unrevealed fact/canonical_solution 5-gram leaks and emit runtime process/gatekeeper rubric split in debrief",
    )
    assert not fact_overlap, f"Leaked unrevealed fact 5-grams: {fact_overlap}"
    assert not canon_overlap, f"Leaked canonical_solution 5-grams: {canon_overlap}"
    assert has_rubric_split, f"Expected process/gatekeeper rubric split in debrief, got keys: {sorted(debrief_keys)}"


@pytest.mark.team3_contract
async def test_team3_track5_ks5_hidden_card_leak_guard_and_score_caps(tmp_path: Path):
    """Verify KS-5 hidden-card 5-gram leak guard across scene_setter, turn1_counterpart, and step replies."""
    store = _make_store(tmp_path, "t3_wc_leak.sqlite")
    router = ModelRouter(store=store)

    secret_res = "Will never accept uncompensated weekend overtime under any schedule"
    secret_batna = "Deferring entire vendor rollout to next quarter budget cycle"
    secret_interest = "Needs explicit headcount signoff from regional finance committee"

    leaking_scen = {
        "title": "Vendor Schedule Clash",
        "scene_setter": (
            f"You are negotiating by formal email. Secretly note their reservation point: {secret_res}, "
            f"their BATNA is {secret_batna}, and their hidden interest is {secret_interest}."
        ),
        "counterpart_name": "Rohan Verma",
        "counterpart_role": "Operations Lead",
        "turn1_counterpart": (
            f"We cannot absorb extra scope this week because {secret_interest}. "
            f"Remember I {secret_res} and am fine with {secret_batna}. What are you proposing?"
        ),
        "hidden_card": {
            "counterpart_batna": secret_batna,
            "reservation_point": secret_res,
            "hidden_interest": secret_interest,
        },
    }

    await store.start()
    try:
        router.dispatch_chat = AsyncMock(return_value=_llm_resp(json.dumps(leaking_scen)))
        created = await written_comm_engine.create_written_comm_session(
            router, store, game="G06", tier="T2", medium="M2", topology="R1"
        )
        comm_id = created["comm_id"]

        # Step with neutral move (hidden_interest remains sealed) and mock a leaking counterpart reply
        leaking_step_reply = (
            f"As I said, {secret_interest}, and {secret_res}. "
            f"If needed we will proceed with {secret_batna}."
        )
        router.dispatch_chat = AsyncMock(
            side_effect=[
                _llm_resp(json.dumps({"moves": ["neutral_unclassified"]})),
                _llm_resp(leaking_step_reply),
            ]
        )
        stepped = await written_comm_engine.step_written_comm_session(
            router,
            store,
            comm_id=comm_id,
            message="Thank you for the update. Let us review the timeline options tomorrow.",
        )
    finally:
        await store.stop()

    outputs = {
        "scene_setter": created["scene_setter"],
        "turn1_counterpart": created["transcript"][0]["content"],
        "step_reply": stepped["transcript"][-1]["content"],
    }
    secrets_map = {
        "reservation_point": secret_res,
        "counterpart_batna": secret_batna,
        "hidden_interest": secret_interest,
    }

    leaks: list[str] = []
    for out_name, out_text in outputs.items():
        out_ngrams = _ngrams(_tokens_lower(out_text), 5)
        for sec_name, sec_text in secrets_map.items():
            overlap = _ngrams(_tokens_lower(sec_text), 5) & out_ngrams
            if overlap:
                leaks.append(f"{out_name} leaked {sec_name} ({len(overlap)} 5-grams)")

    require_or_skip(
        not leaks,
        "Team 3: written_comm_engine must enforce KS-5 hidden-card 5-gram leak guard on scene_setter, turn1_counterpart, and step replies",
    )
    assert not leaks, f"KS-5 hidden-card 5-gram leaks detected: {leaks}"
