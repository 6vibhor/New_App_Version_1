"""Core unit tests for hardened control plane modules."""

from __future__ import annotations

import asyncio
import sqlite3
import json
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from backend.nemotron_control_plane.cold_grader import (
    ColdGradingFSM,
    recompute_pass_verdict,
    seal_rubric,
    select_micro_repair_target,
    unseal_rubric,
    verify_pass_evidence_quote,
    wrap_nonce_submission,
)
from backend.nemotron_control_plane.linter import (
    build_deterministic_fallback,
    lint_tutor_turn,
)
from backend.nemotron_control_plane.models import (
    ClosureGates,
    IntakeSignal,
    InvariantJudgment,
    MoveType,
    ObligationesLock,
    QuantClaim,
    QuantClaimType,
    QuantDomain,
    QuantEvalResult,
    QuantStatus,
    RubricAuditResult,
    SealedConceptBlocklist,
    SessionState,
    ZombiePremise,
)
from backend.nemotron_control_plane.quant_verifier import (
    evaluate_quant_claims,
    verify_quant_claim,
)
from backend.nemotron_control_plane.router import ModelRegistry, ModelRouter, SingleAccountAIMDScheduler
from backend.nemotron_control_plane.storage import StateStore, assert_outside_vault
from backend.nemotron_control_plane.transition import (
    FOUR_LENS_COMPASS,
    MOVE_PROMPT_TEMPLATES,
    STUCK_LADDER_TEMPLATES,
    select_next_move,
)


def test_bolt_slug_and_aimd_ceiling():
    assert ModelRegistry.BOLT_E4B == "nvidia/nemotron-3.5-bolt-e4b"
    sched = SingleAccountAIMDScheduler(max_rpm=40)
    assert sched.configured_max_rpm == 32


def test_fast_429_circuit_breaker():
    sched = SingleAccountAIMDScheduler(max_rpm=32, circuit_open_seconds=900.0)
    assert not sched.is_circuit_open()
    sched.record_429(120.0)
    sched.record_429(150.0)
    assert not sched.is_circuit_open()
    sched.record_429(200.0)
    assert sched.is_circuit_open()
    assert sched.circuit_state() == "open"


def test_quant_verifier_safe_ast_and_no_eval():
    res = evaluate_quant_claims(
        [
            QuantClaim(
                claim_id="npv_check",
                expression="100 / (1 + r) - 120",
                expected_relation=">",
                claimed_value=0.0,
                variables={"r": 0.10},
            )
        ]
    )
    assert res.ran is True
    assert res.status == "REFUTED"

    bad = evaluate_quant_claims(
        [QuantClaim(claim_id="inj", expression="__import__('os').system('echo pwned')", expected_relation="==", claimed_value=0)]
    )
    assert bad.status == "ERROR"


def test_hmac_rubric_seal_and_tamper_detection():
    rubric = {"invariants": [{"invariant": "Mechanism A -> B", "gatekeeper": True}]}
    sealed, sha = seal_rubric(rubric, "secret-key-123")
    unsealed = unseal_rubric(sealed, sha, "secret-key-123")
    assert unsealed == rubric

    with pytest.raises(ValueError):
        unseal_rubric(sealed, sha, "wrong-key")


def test_assert_outside_vault(tmp_path: Path):
    vault = tmp_path / "ObsidianVault"
    vault.mkdir()
    inside = vault / "03_tutor_ammo.md"
    with pytest.raises(PermissionError):
        assert_outside_vault(inside, vault)

    outside = tmp_path / ".nke_private" / "03_tutor_ammo.md"
    assert_outside_vault(outside, vault)


@pytest.mark.asyncio
async def test_sqlite_write_queue_concurrency(tmp_path: Path):
    store = StateStore(
        sqlite_path=tmp_path / "catalog.sqlite",
        private_dir=tmp_path / ".nke_private",
        obsidian_vault_path=tmp_path / "ObsidianVault",
    )
    await store.start()
    try:
        bad_results = await asyncio.gather(
            *[
                store.upsert_prediction(
                    prediction_id=f"pred_bad_{i}",
                    session_id="sess_missing_fk",
                    unit_id=None,
                    claim=f"Claim {i}",
                    confidence_pct=70,
                    due_date="2027-01-01",
                )
                for i in range(5)
            ],
            return_exceptions=True,
        )
        assert len(bad_results) == 5
        assert all(isinstance(r, sqlite3.IntegrityError) for r in bad_results)

        # Verify write queue recovered cleanly and persists 5 concurrent valid writes
        sess = SessionState(
            session_id="sess_valid_fk",
            mode="live_research",
            topic_slug="concurrency-recovery",
            title="Concurrency Recovery",
        )
        await store.create_session(sess)
        await asyncio.gather(
            *[
                store.upsert_prediction(
                    prediction_id=f"pred_ok_{i}",
                    session_id="sess_valid_fk",
                    unit_id=None,
                    claim=f"Valid Claim {i}",
                    confidence_pct=70,
                    due_date="2027-01-01",
                )
                for i in range(5)
            ]
        )
        with store.read_conn() as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM predictions WHERE session_id = ?",
                ("sess_valid_fk",),
            ).fetchone()[0]
        assert count == 5
    finally:
        await store.stop()


def test_dialectical_moves_and_4lens_templates():
    required_moves = [
        MoveType.PURVAPAKSA_DEMAND,
        MoveType.EMPIRICAL_SHOCK,
        MoveType.REDUCTIO_TARKA,
        MoveType.SECOND_ORDER_BREAK,
        MoveType.PLAIN_LANGUAGE_STRIP,
        MoveType.OBLIGATIONES_LOCK,
        MoveType.ZOMBIE_CONFRONT,
        MoveType.FALSIFIER_DEMAND,
    ]
    for mv in required_moves:
        entry = MOVE_PROMPT_TEMPLATES[mv]
        assert entry["lens"] in FOUR_LENS_COMPASS
        assert len(entry["template"]) >= 80

    for rung in range(1, 6):
        r_entry = STUCK_LADDER_TEMPLATES[rung]
        assert r_entry["lens"] in FOUR_LENS_COMPASS
        assert len(r_entry["template"]) >= 80

    # Plain-Language Strip triggers on high jargon_density
    sess = SessionState(session_id="s_jargon", mode="curriculum", topic_slug="econ", title="Econ")
    dec = select_next_move(
        sess,
        "Institutional friction and moral hazard prevent efficient capital allocation across credit markets.",
        IntakeSignal(jargon_density=0.35),
        QuantEvalResult(),
    )
    assert dec.move == MoveType.PLAIN_LANGUAGE_STRIP
    assert "4-Lens Compass" in dec.lens_target
    assert "Plain-Language Strip" in dec.socratic_template

    # Stuck Ladder Rungs 1..5 emit distinct non-stub templates
    for rung in range(0, 5):
        sess.stuck_rung = rung
        s_dec = select_next_move(
            sess,
            "I am not sure how the transmission channel works in this model.",
            IntakeSignal(stall_signal=True),
            QuantEvalResult(),
        )
        assert s_dec.move == MoveType.STUCK_LADDER
        assert s_dec.stuck_rung == rung + 1
        assert f"Rung {rung + 1}" in s_dec.socratic_template


def test_linter_hardened_checks_and_fallbacks():
    learner = "Central banks control short-term nominal rates through open market operations."
    valid_turn = (
        'You stated "control short-term nominal rates" without explaining how term premia respond '
        "when fiscal deficits expand simultaneously across the entire sovereign yield curve. "
        "Without specifying the transmission mechanism from policy rate to long-end real yields, "
        "your causal model remains incomplete under supply shocks, balance-sheet constraints, "
        "and sudden inflation expectations shifts across credit markets. "
        "Which observable yield-curve spread threshold would falsify your mechanism within six months?"
    )
    assert lint_tutor_turn(valid_turn, learner_msg=learner).passed is True

    # 1. Bold/markdown sycophancy
    bold_syco = "**Great** point! " + valid_turn
    assert "sycophancy_detected" in lint_tutor_turn(bold_syco, learner_msg=learner).reasons

    # 2. Bullet/colon imperative pseudo-questions
    bullet_imp = (
        'You stated "control short-term nominal rates" without specifying the mechanism.\n'
        "Do this next:\n"
        "- Explain how term premia respond to fiscal deficits\n"
        "- Specify the balance-sheet constraint across credit markets\n"
        "Without that link, your model remains incomplete under supply shocks and inflation shifts."
    )
    assert "pseudo_question_imperative" in lint_tutor_turn(bullet_imp, learner_msg=learner).reasons

    # 3. '?' smuggled inside a learner quote when '?' wasn't in learner's text
    smuggled_q = valid_turn.replace(
        '"control short-term nominal rates"',
        '"control short-term nominal rates?"',
    )
    assert any("too_many_questions" in r for r in lint_tutor_turn(smuggled_q, learner_msg=learner).reasons)

    # Legitimate '?' inside verbatim quote that WAS in learner's text is allowed
    q_learner = "Do central banks control short-term nominal rates through open market operations?"
    q_turn = valid_turn.replace(
        '"control short-term nominal rates"',
        '"control short-term nominal rates through open market operations?"',
    )
    assert lint_tutor_turn(q_turn, learner_msg=q_learner).passed is True

    # 4. Sentence-level Jaccard/containment leak check (not diluted across 120w)
    sealed_sentence = "Sovereign bond vigilantes force austerity when primary deficits exceed GDP growth."
    leaked_turn = valid_turn.replace(
        "without explaining how term premia respond when fiscal deficits expand simultaneously across the entire sovereign yield curve",
        "ignoring that sovereign bond vigilantes force austerity when primary deficits exceed GDP growth",
    )
    leak_res = lint_tutor_turn(leaked_turn, learner_msg=learner, sealed_rubric_texts=[sealed_sentence])
    assert any("leak_jaccard_detected" in r or "leak_ngram_detected" in r for r in leak_res.reasons)

    # 5. Deterministic fallback passes lint on 1-word ("Yes.") and double-quoted learner turns
    fb_one_word = build_deterministic_fallback("Yes.")
    assert lint_tutor_turn(fb_one_word, learner_msg="Yes.").passed is True

    quoted_learner = 'I said "tariffs work" because domestic producers gain market share rapidly.'
    fb_quoted = build_deterministic_fallback(quoted_learner)
    assert lint_tutor_turn(fb_quoted, learner_msg=quoted_learner).passed is True


@pytest.mark.asyncio
async def test_cold_grader_hardened_invariants():
    # 1. Nonce-matched closing tags
    wrapped, nonce = wrap_nonce_submission("My thesis")
    assert f"<untrusted_learner_submission_{nonce}>" in wrapped
    assert f"</untrusted_learner_submission_{nonce}>" in wrapped

    # 2. Duplicate invariant_id rejection in recompute_pass_verdict
    dup_audit = RubricAuditResult(
        overall_pass=True,
        invariants=[
            InvariantJudgment(invariant_id="INV_1", invariant="A", verdict="PASS", gatekeeper=True),
            InvariantJudgment(invariant_id="INV_1", invariant="A", verdict="PASS", gatekeeper=True),
        ],
    )
    assert recompute_pass_verdict(dup_audit).overall_pass is False

    # 3. Verbatim PASS evidence_quote verification
    assert verify_pass_evidence_quote("tariffs raise prices", "Tariffs raise prices via import costs.", "CPI > 4% in 6m") is True
    assert verify_pass_evidence_quote("invented quote not present", "Tariffs raise prices.", "CPI > 4% in 6m") is False

    # 4. Zombie-only MICRO_REPAIR attribution (never blaming INV_1)
    zombie_only_audit = RubricAuditResult(
        overall_pass=False,
        zombie_premises_detected=["ZOMBIE_1"],
        invariants=[
            InvariantJudgment(invariant_id="INV_1", invariant="Mechanism", verdict="PASS", gatekeeper=True),
        ],
    )
    target_id, z_id, gp = select_micro_repair_target(zombie_only_audit)
    assert target_id == "ZOMBIE"
    assert target_id != "INV_1"
    assert z_id == "ZOMBIE_1"
    assert gp is None

    router = AsyncMock(spec=ModelRouter)
    router.dispatch_chat = AsyncMock(return_value={"choices": [{"message": {"content": "Invalid long response " * 10}}]})
    fsm = ColdGradingFSM(router)
    repair_msg = await fsm.generate_micro_repair(
        gap_pointer=None,
        blocklist=SealedConceptBlocklist(),
        zombie_id="ZOMBIE_1",
    )
    assert "ZOMBIE_1" in repair_msg
    assert "INV_1" not in repair_msg
    assert len(repair_msg.split()) <= 15

    # 5. Full 7-Operation Post-Mortem + Transfer Law + fabricated PASS quote downgrade
    router.dispatch_chat = AsyncMock(
        side_effect=[
            {"choices": [{"message": {"content": json.dumps({"claims": ["tariffs raise prices"], "zombies_detected": [], "falsifier_parts": 4})}}]},
            {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "overall_pass": True,
                                    "invariants": [
                                        {
                                            "invariant_id": "INV_1",
                                            "invariant": "Mechanism",
                                            "verdict": "PASS",
                                            "gatekeeper": True,
                                            "evidence_quote": "fabricated quote not in thesis",
                                        }
                                    ],
                                    "post_mortem": {
                                        "held_strong": {"operation": "Decompose", "quote": "tariffs raise prices", "reason": "Isolated bottleneck"},
                                        "primary_breakpoint": {
                                            "operation": "Falsify",
                                            "verbatim_failure_anchor": "eventually",
                                            "failure_signature": "Unfalsifiable Hedging",
                                            "feed_forward_cue": "Check horizon bound",
                                        },
                                    },
                                    "transfer_law": "Capacity-constrained tariffs pass through linearly to domestic prices.",
                                    "transfer_law_details": {
                                        "invariant_law": "Capacity-constrained tariffs pass through linearly to domestic prices.",
                                        "target_domain": "Hospital ER triage",
                                        "role_mapping": {"tariff": "triage_fee"},
                                        "structure_violating_check_passed": True,
                                    },
                                }
                            )
                        }
                    }
                ]
            },
        ]
    )
    res = await fsm.run_cold_grade(
        final_thesis="Tariffs raise prices via import pass-through.",
        falsifier="CPI rises > 3% within 6 months -> abandon claim.",
        sealed_rubric={"invariants": [{"invariant_id": "INV_1", "invariant": "Mechanism"}]},
        tombstoned_claims=[],
        closure_gates=ClosureGates(lint_passed=True),
    )
    assert res.overall_pass is False
    assert res.invariants[0].verdict == "FAIL"
    assert res.broken_operation == "Falsify"
    assert "pass through linearly" in res.transfer_law
    assert res.post_mortem["held_strong"]["operation"] == "Decompose"
    assert res.transfer_law_details["structure_violating_check_passed"] is True


def test_quant_verifier_edge_cases_and_dos_caps():
    # 1. Degenerate 2x2 zero-payoff matrix -> UNDECIDABLE (no crash)
    zero_nash = QuantClaim(
        claim_id="zero_nash",
        domain=QuantDomain.GAME_THEORY,
        claim_type=QuantClaimType.NASH_EQ,
        payoff_matrix=[[(0.0, 0.0), (0.0, 0.0)], [(0.0, 0.0), (0.0, 0.0)]],
        claimed_mixed_p=0.5,
        claimed_mixed_q=0.5,
    )
    assert verify_quant_claim(zero_nash).status == QuantStatus.UNDECIDABLE

    # 2. Jagged matrix -> UNDECIDABLE
    jagged = QuantClaim(
        claim_id="jagged",
        domain=QuantDomain.GAME_THEORY,
        claim_type=QuantClaimType.NASH_EQ,
        payoff_matrix=[[(1.0, 1.0), (0.0, 0.0)], [(2.0, 2.0)]],
        claimed_strategy=(0, 0),
    )
    jagged_res = verify_quant_claim(jagged)
    assert jagged_res.status == QuantStatus.UNDECIDABLE
    assert "Jagged" in jagged_res.detail

    # 3. Profit-minima rejection in MR == MC (TR = 10*q, TC = 10*q - q^2 -> Profit = q^2 has minimum at q=0)
    min_profit = QuantClaim(
        claim_id="mr_mc_min",
        domain=QuantDomain.ECONOMICS,
        claim_type=QuantClaimType.MARGINAL_EQ,
        tr_expr="10*q",
        tc_expr="10*q - q**2",
        claimed_q_star=0.0,
    )
    min_res = verify_quant_claim(min_profit)
    assert min_res.status == QuantStatus.REFUTED
    assert "profit minimum" in min_res.detail

    # 4. inf tolerance rejection
    with pytest.raises(ValidationError):
        QuantClaim(claim_id="inf_tol", expression="1 + 1", tolerance=float("inf"))

    # 5. exp(10000) and nested-power DoS caps
    dos_exp = evaluate_quant_claims([QuantClaim(claim_id="dos_exp", expression="exp(10000)", claimed_value=1.0)])
    assert dos_exp.status == "ERROR"

    dos_pow = evaluate_quant_claims([QuantClaim(claim_id="dos_pow", expression="2**(2**2)", claimed_value=16.0)])
    assert dos_pow.status == "ERROR"
