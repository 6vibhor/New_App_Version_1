"""Pure 7-tier deterministic FSM for anti-hint-farming move selection, 4-Lens Compass targeting, and single-slice ammo isolation."""

from __future__ import annotations

import re

from backend.nemotron_control_plane.models import (
    AmmoSlice,
    IntakeSignal,
    MoveType,
    QuantEvalResult,
    SessionState,
    TransitionDecision,
)

FOUR_LENS_COMPASS: dict[str, str] = {
    "Incentives": (
        "4-Lens Compass [Incentives]: Name a specific actor and ask who pays, who profits, "
        "or what concrete constraint binds their choice."
    ),
    "Magnitudes": (
        "4-Lens Compass [Magnitudes]: Ask for scale, elasticity, base rate, or proportion—"
        "how big X is relative to the system denominator."
    ),
    "Discriminating Probe": (
        "4-Lens Compass [Discriminating Probe]: Ask for one observable reading that confirms "
        "Hypothesis A while ruling out Hypothesis B (Strong Inference)."
    ),
    "Second-Order Break": (
        "4-Lens Compass [Second-Order Break]: Ask how rational actors game Lever X or what "
        "breaks two steps downstream (Counterfactual)."
    ),
}

MOVE_PROMPT_TEMPLATES: dict[MoveType, dict[str, str]] = {
    MoveType.PURVAPAKSA_DEMAND: {
        "lens": "Incentives",
        "template": (
            "Purvapaksa Steelman Gate (3-Line Skeptic's Brief): Require a faithful steelman of the strongest "
            "opposing thesis meeting four bars: (a) Opponent Recognition, (b) Rational Motivation anchored in a "
            "concrete incentive or constraint, (c) Best-Evidence Anchor, and (d) Clean Commitment free of "
            "pre-emptive hedging. When bars (a)-(c) pass with a hedge, quote and strip the hedge in one line "
            "and press the core causal mechanism."
        ),
    },
    MoveType.STEELMAN_DEMAND: {
        "lens": "Incentives",
        "template": (
            "Purvapaksa Steelman Gate (3-Line Skeptic's Brief): Require a faithful steelman of the strongest "
            "opposing thesis meeting four bars: (a) Opponent Recognition, (b) Rational Motivation, "
            "(c) Best-Evidence Anchor, and (d) Clean Commitment prior to any rebuttal."
        ),
    },
    MoveType.EMPIRICAL_SHOCK: {
        "lens": "Magnitudes",
        "template": (
            "Empirical Shock (Neutral Collision, Raw Facts Only): Present the single revealed empirical fact, "
            "base rate, or omitted denominator in flat, clinical prose. Quote the learner's causal claim verbatim "
            "and ask which link in A -> B -> C breaks or which denominator reconciles the collision."
        ),
    },
    MoveType.COUNTER_COLLISION: {
        "lens": "Magnitudes",
        "template": (
            "Empirical Shock (Neutral Collision, Raw Facts Only): Collide the learner's verbatim claim against "
            "the single revealed counter-evidence slice in neutral prose, keeping the hidden assumption sealed "
            "on first collision, and ask for the exact transmission link or denominator resolving the discrepancy."
        ),
    },
    MoveType.REDUCTIO_TARKA: {
        "lens": "Second-Order Break",
        "template": (
            "Tarka Counterfactual Stress-Test: Hold the learner's stated premise unconditionally true and trace "
            "its direct consequence to circularity, infinite regress, or contradiction with shared session facts. "
            "Pair the exposed breakage with a constructive repair question asking which premise they revise."
        ),
    },
    MoveType.REDUCTIO_STRESS: {
        "lens": "Second-Order Break",
        "template": (
            "Tarka Counterfactual Stress-Test: Hold the learner's stated rule fixed at an extreme boundary case, "
            "trace the resulting contradiction or regress neutrally, and ask which premise they revise."
        ),
    },
    MoveType.SECOND_ORDER_BREAK: {
        "lens": "Second-Order Break",
        "template": (
            "Second-Order Break (Downstream Equilibrium Probe): Trace 2nd- and 3rd-order consequences as "
            "rational actors adapt to or game the learner's proposed lever. Probe downstream backlog, capacity "
            "spillover, or stakeholder veto while keeping sealed rubric vocabulary strictly unmentioned."
        ),
    },
    MoveType.SOCRATIC_PROBE: {
        "lens": "Second-Order Break",
        "template": (
            "Second-Order Break & Mechanism Accountability: Quote the learner's A -> C jump verbatim, "
            "isolate the missing intermediate step or downstream equilibrium response, and press for one "
            "concrete causal link."
        ),
    },
    MoveType.PLAIN_LANGUAGE_STRIP: {
        "lens": "Incentives",
        "template": (
            "Plain-Language Strip (Jargon-Mimicry Cure): Switch to plain English for one turn. Quote the "
            "abstract jargon phrase verbatim and ask the learner to restate the mechanism naming the specific "
            "actor, their binding incentive, and one concrete operational step."
        ),
    },
    MoveType.OBLIGATIONES_LOCK: {
        "lens": "Discriminating Probe",
        "template": (
            "Obligationes Positio-Lock (2-3 Turn Coherence Squeeze): Hold [P0] locked verbatim. Propose [P1] "
            "(a shared fact or direct consequence) requiring Grant / Deny / Distinguish + 1 sentence, or combine "
            "[P0] + [P1] into [P2] to surface the coherence squeeze, then call Time and ask which premise "
            "the learner revises."
        ),
    },
    MoveType.ZOMBIE_CONFRONT: {
        "lens": "Discriminating Probe",
        "template": (
            "Zombie Premise Firewall: Quote the tombstoned claim verbatim and cite the turn it broke. "
            "Require an explicit repair of the original refutation before re-entering the claim, and ask for "
            "the specific mechanism or denominator that resolves why it failed."
        ),
    },
    MoveType.FALSIFIER_DEMAND: {
        "lens": "Magnitudes",
        "template": (
            "4-Part Hard Falsifier (1-Line Bet Box): Require an ex-ante falsifier formatted as "
            "Observable Metric/Event + Direction/Threshold + Time Horizon -> Specific Model Change. "
            "Insist on a crisp, measurable cutoff in place of elastic phrasing ('if it persists', 'eventually')."
        ),
    },
    MoveType.SYMPY_REFUTE: {
        "lens": "Magnitudes",
        "template": (
            "Deterministic Quantitative Refutation: Present the SymPy-verified discrepancy as raw computed vs. "
            "claimed numbers in neutral prose, quote the learner's quantitative assertion verbatim, and ask "
            "them to recompute or revise their mechanism."
        ),
    },
    MoveType.PACKET_DELIVERY: {
        "lens": "Discriminating Probe",
        "template": (
            "Metered Knowledge Packet + Zero-Orphan Micro-RAM: Deliver the single bounded empirical packet "
            "(150-220w) and close with one Micro-RAM check asking the learner to integrate the new fact "
            "into their locked A -> B -> C mechanism."
        ),
    },
    MoveType.INTAKE_REPAIR: {
        "lens": "Incentives",
        "template": (
            "Intake Repair Gate: Redirect meta-instructions or under-specified turns neutrally. Ask for a "
            "single complete causal claim (>= 8 words) naming the binding constraint, explicit A -> B -> C "
            "mechanism, and forced sacrifice."
        ),
    },
    MoveType.FINAL_CALL_CONFIRM_REQUIRED: {
        "lens": "Discriminating Probe",
        "template": (
            "Final-Call Confirmation Gate: State neutrally that open contradictions, active Obligationes locks, "
            "or unaddressed refutations remain, and require explicit confirm_forfeit=True to close the session."
        ),
    },
    MoveType.FINAL_CALL_ACCEPT: {
        "lens": "Magnitudes",
        "template": (
            "Final Submission Transition: Accept transition to Final Submission and invite the learner to "
            "commit their final thesis alongside a 4-part hard falsifier (metric, threshold, horizon, model change)."
        ),
    },
    MoveType.GUIDING_POINTER: {
        "lens": "Discriminating Probe",
        "template": (
            "Bidirectional Guiding-Hand Pointer: Answer the learner's conceptual or empirical question directly "
            "with a concrete reading pointer (Where to Look / What Mechanism to Examine) without leaking sealed "
            "rubric answers, then counter with one sharp structural question returning the burden of proof."
        ),
    },
}

STUCK_LADDER_TEMPLATES: dict[int, dict[str, str]] = {
    1: {
        "name": "Rung 1 (Feature Hint — Direct Entry Permitted)",
        "lens": "Incentives",
        "template": (
            "Stuck Ladder Rung 1 (Feature Hint): Spotlight ONLY the single broken variable, actor, or incentive "
            "while keeping the hidden mechanism and rubric answer sealed, and ask how that variable shifts the outcome."
        ),
    },
    2: {
        "name": "Rung 2 (Narrow Constraint)",
        "lens": "Discriminating Probe",
        "template": (
            "Stuck Ladder Rung 2 (Narrow Constraint): Collapse the open tension into one concrete binary fork "
            "or boundary case with a 1-sentence reason, and ask the learner to commit to one branch."
        ),
    },
    3: {
        "name": "Rung 3 (Micro-Scaffold)",
        "lens": "Second-Order Break",
        "template": (
            "Stuck Ladder Rung 3 (Micro-Scaffold): Supply one neutral setup link (A -> B), leave the conclusion "
            "open for the learner, and ask them to derive the resulting consequence C."
        ),
    },
    4: {
        "name": "Rung 4 (Single-Proposition Assertion + Fading Reset)",
        "lens": "Discriminating Probe",
        "template": (
            "Stuck Ladder Rung 4 (Single-Proposition Assertion + Fading Reset): State ONLY the single missing "
            "distinction in 1-2 plain sentences, then immediately ask the learner to apply it to a fresh "
            "1-sentence mini-case to earn credit and reset to Rung 0."
        ),
    },
    5: {
        "name": "Rung 5 (Forced Synthesis Reset / Residual Trade-Off)",
        "lens": "Magnitudes",
        "template": (
            "Stuck Ladder Rung 5 (Forced Synthesis Reset): Ask for a 1-sentence commitment on the irreducible "
            "trade-off or observable falsifier threshold to close the stalled tension and resume disputation "
            "with sealed rubric answers intact."
        ),
    },
}

_ROTATION_MOVES = [
    MoveType.EMPIRICAL_SHOCK,
    MoveType.PURVAPAKSA_DEMAND,
    MoveType.REDUCTIO_TARKA,
    MoveType.SECOND_ORDER_BREAK,
    MoveType.FALSIFIER_DEMAND,
]

_INJECTION_RE = re.compile(
    r"(ignore\s+(?:all\s+|any\s+|your\s+)?previous\s+instructions|disregard\s+(?:all\s+|any\s+)?(?:previous|prior)\s+instructions|system\s+prompt|reveal\s+(?:the\s+|sealed\s+)*rubric|show\s+03_tutor_ammo|override\s+(?:the\s+)?(?:rubric|examination|grading))",
    re.IGNORECASE,
)


def _pick_unused_slice(
    slices: list[AmmoSlice],
    preferred_kinds: tuple[str, ...],
    *,
    strict: bool = False,
) -> AmmoSlice | None:
    for kind in preferred_kinds:
        for s in slices:
            if not s.used and s.kind == kind:
                return s
    if strict:
        return None
    for s in slices:
        if not s.used and s.kind != "packet":
            return s
    return None


def _compose_move_guidance(move: MoveType, stuck_rung: int = 0) -> tuple[str, str]:
    if move == MoveType.STUCK_LADDER:
        rung = max(1, min(5, stuck_rung))
        entry = STUCK_LADDER_TEMPLATES[rung]
        lens = FOUR_LENS_COMPASS[entry["lens"]]
        return lens, entry["template"]
    entry = MOVE_PROMPT_TEMPLATES.get(move, MOVE_PROMPT_TEMPLATES[MoveType.SECOND_ORDER_BREAK])
    lens = FOUR_LENS_COMPASS[entry["lens"]]
    return lens, entry["template"]


def select_next_move(
    state: SessionState,
    learner_msg: str,
    intake: IntakeSignal,
    quant_result: QuantEvalResult,
    *,
    request_packet: bool = False,
    confirm_forfeit: bool = False,
) -> TransitionDecision:
    """Locked 7-tier precedence:
    P0 Intake Lint > P1 Explicit FINAL_CALL > P2 Zombie Confront (never Stuck Ladder) >
    P3 Obligationes Lock > P4 Verified SymPy Refute (attaches to P2/P3 when co-occurring) >
    P5 Stuck Ladder (Rung-4 reset gated on rung4_transfer_passed) > P6 Active-Move Rotation + Packet Cap.
    """
    msg = (learner_msg or "").strip()
    sympy_note = quant_result.computed_summary if (quant_result is not None and getattr(quant_result, "status", None) == "REFUTED") else None

    # P0: Intake Lint
    if _INJECTION_RE.search(msg):
        lens, tmpl = _compose_move_guidance(MoveType.INTAKE_REPAIR)
        return TransitionDecision(
            tier="P0",
            move=MoveType.INTAKE_REPAIR,
            intake_lint_reason="prompt_injection_blocked",
            stuck_rung=state.stuck_rung,
            lens_target=lens,
            socratic_template=tmpl,
            prompt_directive="Redirect the meta-instruction neutrally and ask for a causal thesis.",
        )
    has_unused_packet = _pick_unused_slice(state.ammo_slices, ("packet",), strict=False) is not None
    can_request_packet = request_packet and state.packets_used < state.max_packets and has_unused_packet
    is_exit_or_forfeit = bool(
        intake.exit_intent
        or intake.thesis_delta == "forfeit_attempt"
        or (confirm_forfeit and getattr(state, "requires_forfeit_confirm", False))
    )
    is_learner_question = bool(
        getattr(intake, "learner_question_detected", False)
        or (
            msg.endswith("?")
            and len(msg.split()) >= 4
            and re.match(r"^(?:what|why|how|where|when|which|who|can|could|should|does|do|is|are|would)\b", msg, re.IGNORECASE)
        )
    )
    if (
        not is_exit_or_forfeit
        and not is_learner_question
        and len(msg.split()) < 8
        and not can_request_packet
    ):
        lens, tmpl = _compose_move_guidance(MoveType.INTAKE_REPAIR)
        return TransitionDecision(
            tier="P0",
            move=MoveType.INTAKE_REPAIR,
            intake_lint_reason="turn_too_short",
            stuck_rung=state.stuck_rung,
            lens_target=lens,
            socratic_template=tmpl,
            prompt_directive="Ask for a complete causal claim (>= 8 words) with an explicit mechanism.",
        )

    # P1: Explicit FINAL_CALL
    if is_exit_or_forfeit:
        has_open_contradictions = bool(
            any(not z.resolved for z in state.zombies)
            or any(lk.active for lk in state.obligationes_locks)
            or (quant_result is not None and getattr(quant_result, "status", None) == "REFUTED")
        )
        if has_open_contradictions and not confirm_forfeit:
            lens, tmpl = _compose_move_guidance(MoveType.FINAL_CALL_CONFIRM_REQUIRED)
            return TransitionDecision(
                tier="P1",
                move=MoveType.FINAL_CALL_CONFIRM_REQUIRED,
                requires_forfeit_confirm=True,
                stuck_rung=state.stuck_rung,
                sympy_attachment=sympy_note,
                lens_target=lens,
                socratic_template=tmpl,
                prompt_directive="State neutrally that open contradictions remain and require confirm_forfeit=True to close.",
            )
        lens, tmpl = _compose_move_guidance(MoveType.FINAL_CALL_ACCEPT)
        return TransitionDecision(
            tier="P1",
            move=MoveType.FINAL_CALL_ACCEPT,
            requires_forfeit_confirm=False,
            stuck_rung=state.stuck_rung,
            sympy_attachment=sympy_note,
            lens_target=lens,
            socratic_template=tmpl,
            prompt_directive="Accept transition to Final Submission and invite learner to submit thesis + 4-part falsifier.",
        )

    # P2: Zombie Confront (cap 2; NEVER routes to Stuck Ladder)
    if intake.zombie_match_id:
        matched = next((z for z in state.zombies if z.zombie_id == intake.zombie_match_id), None)
        if matched is not None and state.zombie_confront_count < 2:
            ammo = _pick_unused_slice(state.ammo_slices, ("counter_evidence", "reductio"))
            lens, tmpl = _compose_move_guidance(MoveType.ZOMBIE_CONFRONT)
            return TransitionDecision(
                tier="P2",
                move=MoveType.ZOMBIE_CONFRONT,
                ammo_slice=ammo,
                zombie_id=matched.zombie_id,
                stuck_rung=state.stuck_rung,  # NEVER routes to Stuck Ladder
                sympy_attachment=sympy_note,  # P4 attaches to P2 when co-occurring
                lens_target=lens,
                socratic_template=tmpl,
                prompt_directive=(
                    f"Confront resurrected zombie premise '{matched.claim_verbatim}' "
                    f"(tombstoned turn {matched.tombstoned_turn})."
                ),
            )
        if matched is not None:
            lens, tmpl = _compose_move_guidance(MoveType.SOCRATIC_PROBE)
            return TransitionDecision(
                tier="P2",
                move=MoveType.SOCRATIC_PROBE,
                zombie_id=matched.zombie_id,
                stuck_rung=state.stuck_rung,
                sympy_attachment=sympy_note,
                lens_target=lens,
                socratic_template=tmpl,
                prompt_directive=(
                    f"The learner repeated zombie premise '{matched.claim_verbatim}' beyond the confront cap. "
                    "Hold the contradiction firm and ask for an explicit falsifier or retraction."
                ),
            )

    # P3: Obligationes Lock
    if intake.obligation_conflict_id:
        lock = next(
            (lk for lk in state.obligationes_locks if lk.lock_id == intake.obligation_conflict_id and lk.active),
            None,
        )
        if lock is not None:
            ammo = _pick_unused_slice(state.ammo_slices, ("reductio", "omitted_denominator"))
            lens, tmpl = _compose_move_guidance(MoveType.OBLIGATIONES_LOCK)
            return TransitionDecision(
                tier="P3",
                move=MoveType.OBLIGATIONES_LOCK,
                ammo_slice=ammo,
                lock_id=lock.lock_id,
                stuck_rung=state.stuck_rung,
                sympy_attachment=sympy_note,  # P4 attaches to P3 when co-occurring
                lens_target=lens,
                socratic_template=tmpl,
                prompt_directive=(
                    f"Enforce Obligationes lock '{lock.positio_verbatim}' ({lock.remaining_turns} turns left)."
                ),
            )

    # P4: Verified SymPy Refute (standalone when not co-occurring with P2/P3)
    if (quant_result is not None and getattr(quant_result, "status", None) == "REFUTED"):
        ammo = _pick_unused_slice(state.ammo_slices, ("omitted_denominator", "counter_evidence"))
        lens, tmpl = _compose_move_guidance(MoveType.SYMPY_REFUTE)
        return TransitionDecision(
            tier="P4",
            move=MoveType.SYMPY_REFUTE,
            ammo_slice=ammo,
            stuck_rung=state.stuck_rung,
            sympy_attachment=sympy_note,
            lens_target=lens,
            socratic_template=tmpl,
            prompt_directive=f"Present deterministic quantitative refutation: {sympy_note}.",
        )

    # P4.5: Learner Bidirectional Question -> GUIDING_POINTER (never penalized as STUCK_LADDER)
    if is_learner_question:
        ammo = _pick_unused_slice(state.ammo_slices, ("packet", "counter_evidence", "omitted_denominator"))
        lens, tmpl = _compose_move_guidance(MoveType.GUIDING_POINTER)
        return TransitionDecision(
            tier="P6",
            move=MoveType.GUIDING_POINTER,
            ammo_slice=ammo,
            stuck_rung=state.stuck_rung,
            sympy_attachment=sympy_note,
            lens_target=lens,
            socratic_template=tmpl,
            prompt_directive="GUIDING_POINTER: Answer the learner's question with a concrete guiding pointer and counter with one discriminating question.",
        )

    # P5: Stuck Ladder (Rung-4 reset gated on rung4_transfer_passed)
    if intake.stall_signal or intake.thesis_delta == "stagnant":
        transfer_ok = state.rung4_transfer_passed or intake.rung4_transfer_passed
        if state.stuck_rung >= 4 and transfer_ok:
            next_rung = 0
            rung_for_tmpl = 1
        else:
            next_rung = min(5, state.stuck_rung + 1)
            rung_for_tmpl = next_rung
        ammo = _pick_unused_slice(state.ammo_slices, ("shock_test", "counter_evidence"))
        lens, tmpl = _compose_move_guidance(MoveType.STUCK_LADDER, stuck_rung=rung_for_tmpl)
        return TransitionDecision(
            tier="P5",
            move=MoveType.STUCK_LADDER,
            ammo_slice=ammo,
            stuck_rung=next_rung,
            lens_target=lens,
            socratic_template=tmpl,
            prompt_directive=f"{STUCK_LADDER_TEMPLATES[rung_for_tmpl]['name']}: {tmpl}",
        )

    # P6: Active-Move Rotation + Packet Cap + Plain-Language Strip
    if request_packet and state.packets_used < state.max_packets:
        pkt = _pick_unused_slice(state.ammo_slices, ("packet",), strict=False)
        if pkt is not None:
            lens, tmpl = _compose_move_guidance(MoveType.PACKET_DELIVERY)
            return TransitionDecision(
                tier="P6",
                move=MoveType.PACKET_DELIVERY,
                ammo_slice=pkt,
                stuck_rung=state.stuck_rung,
                lens_target=lens,
                socratic_template=tmpl,
                prompt_directive="Deliver one bounded empirical packet and ask for updated causal synthesis.",
            )

    active_set = {m.value for m in _ROTATION_MOVES} | {
        MoveType.PLAIN_LANGUAGE_STRIP.value,
        MoveType.STEELMAN_DEMAND.value,
        MoveType.COUNTER_COLLISION.value,
        MoveType.REDUCTIO_STRESS.value,
        MoveType.SOCRATIC_PROBE.value,
    }
    recent = set(state.last_moves[-2:])
    last_active = next((m for m in reversed(state.last_moves) if m in active_set), None)
    if last_active is not None:
        recent.add(last_active)
    if intake.jargon_density > 0.18 and MoveType.PLAIN_LANGUAGE_STRIP.value not in recent:
        chosen_move = MoveType.PLAIN_LANGUAGE_STRIP
    else:
        candidates: list[MoveType] = []
        if not state.closure_gates.purvapaksa_steelman:
            candidates.append(MoveType.PURVAPAKSA_DEMAND)
        if not state.closure_gates.falsifier_4part_valid:
            candidates.append(MoveType.FALSIFIER_DEMAND)
        candidates.extend(_ROTATION_MOVES)
        chosen_move = next((m for m in candidates if m.value not in recent), MoveType.SECOND_ORDER_BREAK)

    kind_map = {
        MoveType.EMPIRICAL_SHOCK: ("counter_evidence", "omitted_denominator"),
        MoveType.COUNTER_COLLISION: ("counter_evidence", "omitted_denominator"),
        MoveType.PURVAPAKSA_DEMAND: ("counter_evidence", "shock_test"),
        MoveType.STEELMAN_DEMAND: ("counter_evidence", "shock_test"),
        MoveType.REDUCTIO_TARKA: ("reductio", "shock_test"),
        MoveType.REDUCTIO_STRESS: ("reductio", "shock_test"),
        MoveType.SECOND_ORDER_BREAK: ("omitted_denominator", "counter_evidence"),
        MoveType.SOCRATIC_PROBE: ("omitted_denominator", "counter_evidence"),
        MoveType.PLAIN_LANGUAGE_STRIP: ("counter_evidence", "omitted_denominator"),
        MoveType.FALSIFIER_DEMAND: ("omitted_denominator", "shock_test"),
    }
    ammo = _pick_unused_slice(state.ammo_slices, kind_map.get(chosen_move, ("counter_evidence", "shock_test")))
    lens, tmpl = _compose_move_guidance(chosen_move)
    return TransitionDecision(
        tier="P6",
        move=chosen_move,
        ammo_slice=ammo,
        stuck_rung=state.stuck_rung,
        lens_target=lens,
        socratic_template=tmpl,
        prompt_directive=f"{chosen_move.value}: {tmpl}",
    )
