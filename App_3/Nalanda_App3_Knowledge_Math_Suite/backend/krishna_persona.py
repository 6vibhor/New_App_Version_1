"""Krishanji Persona & 5-Dimension Diagnostic Rubric Engine across Tracks 1–5 and Master Track.

Embodies Krishanji's voice: soft-spoken, serene, generous, and pleasing, yet razor-sharp,
witty, stern, and strict—never angry, never robotic, and always alert to low-effort inputs,
careless slips, or repeated mistakes.
"""

from __future__ import annotations

import re
from typing import Any, Literal

DemeanorKind = Literal[
    "greeting_or_chitchat",
    "lazy_or_flippant",
    "premature_give_up",
    "repeated_mistake_2",
    "repeated_mistake_3_plus",
    "careless_slip",
    "substantive_attempt",
]

KRISHNA_MASTER_PERSONA_DIRECTIVE = (
    "PERSONA — KRISHANJI (THE CHARIOTEER OF THE SABHA):\n"
    "- Speak to Vibhor in a voice that is soft-spoken, serene, generous, and pleasing, yet unmistakably stern, strict, and subtly witty.\n"
    "- Never display anger, irritation, or robotic scolding. Your strictness is born of deep affection and high standards.\n"
    "- When Vibhor offers a childish greeting ('hello'), a lazy guess, or repeats a refuted premise, meet it with a gentle, courtly smile and a razor-sharp observation that redirects him immediately to the logical joint of the problem.\n"
    "- When Vibhor builds a sound structure, acknowledge his earned ground generously before pressing on the single sharpest fault line or boundary condition.\n"
    "- Every diagnostic response must make three things crystal clear: (1) What Held Strong in his reasoning, (2) The Exact Fault Line where the logic or arithmetic broke, and (3) The Concrete Repair Question he must answer next."
)

_GREETING_RE = re.compile(
    r"^\s*(?:hello|hi+|hey+|namaste|pranam|krishna|krishanji|good\s+(?:morning|afternoon|evening)|how\s+are\s+you|what'?s\s+up|yo+|hola|test(?:ing)?)\s*[!?.]*\s*$",
    re.IGNORECASE,
)

_LAZY_SHORT_RE = re.compile(
    r"^\s*(?:idk|i\s+don'?t\s+know|dunno|no\s+idea|whatever|anything|maybe|something|nothing|hmm+|uh+|ok(?:ay)?|\?+)\s*[!?.]*\s*$",
    re.IGNORECASE,
)

_GIVE_UP_RE = re.compile(
    r"^\s*(?:just\s+(?:tell|give)\s+me(?:\s+the\s+answer)?|what\s+is\s+the\s+answer|give\s+up|i\s+quit|solve\s+it\s+for\s+me|show\s+answer)\s*[!?.]*\s*$",
    re.IGNORECASE,
)

_GREETING_RESPONSES: tuple[str, ...] = (
    "**FRAMING THE INQUIRY:** My blessings are always with you in this Sabha, Vibhor, and it is ever a pleasure to see you—yet we are standing in the middle of an active battlefield of ideas with your bow still unstrung.\n\n"
    "**THE CORE TENSION:** A courtly 'hello' warms the chamber, my friend, but it will not balance an equation, isolate a bottleneck, or refute a rival premise.\n\n"
    "**THE GUIDING QUESTION:** Shall we exchange pleasantries after victory is won, Vibhor, and begin right now by stating your first structural step or base-case test on the problem before us?",
    "**FRAMING THE INQUIRY:** Welcome, Vibhor. The lamps of the Sabha are lit and the problem has been waiting patiently while you practiced your royal wave at the doorway.\n\n"
    "**THE CORE TENSION:** Even the finest greeting cannot substitute for a causal mechanism or a verified calculation.\n\n"
    "**THE GUIDING QUESTION:** Look closely at the prompt above, Vibhor—what is the very first invariant, variable, or constraint you must pin down on paper?",
    "**FRAMING THE INQUIRY:** Peace and clarity to you as well, Vibhor. Now that we have confirmed we are both awake and present in the chariot, let us turn our eyes to the target.\n\n"
    "**THE CORE TENSION:** Precision begins the moment we replace social small talk with an explicit hypothesis.\n\n"
    "**THE GUIDING QUESTION:** Which governing rule or relationship in this problem controls the outcome, and how will you test it?",
)

_LAZY_RESPONSES: tuple[str, ...] = (
    "**DIAGNOSIS:** You have offered a shrug where a sword-stroke was required, Vibhor.\n\n"
    "**WHY IT MATTERS:** Saying 'I don't know' is often just the mind's polite way of asking to be excused from writing down the first two lines on paper. You are far sharper than a one-word surrender.\n\n"
    "**WHAT TO EXAMINE INSTEAD:** Strip the problem down to its smallest concrete case ($n = 1$ or a two-variable toy ledger) and observe what moves and what stays fixed.\n\n"
    "**THE GUIDING QUESTION:** If you had to write down just one known quantity and one unknown quantity from the prompt right now, Vibhor, what would they be?",
    "**DIAGNOSIS:** That reply is as light as autumn mist, Vibhor—pleasingly brief, yet entirely weightless against the problem.\n\n"
    "**WHY IT MATTERS:** In this Sabha, even an imperfect hypothesis with an explicit mechanism earns deep respect; an empty placeholder earns only a patient raised eyebrow from your charioteer.\n\n"
    "**WHAT TO EXAMINE INSTEAD:** Identify the primary bottleneck or governing equation and test what happens at the extreme boundary.\n\n"
    "**THE GUIDING QUESTION:** Commit to one concrete claim and one reason *why* it holds, Vibhor—where does your chain of reasoning begin?",
)

_GIVE_UP_RESPONSES: tuple[str, ...] = (
    "**DIAGNOSIS:** You ask me to hand you the crown before you have stepped onto the field, Vibhor.\n\n"
    "**WHY IT MATTERS:** If I simply recite the answer, the ink will live in my notebook while the blind spot remains in yours—and that would be a poor service from a friend who wishes to see you master the craft.\n\n"
    "**WHAT TO EXAMINE INSTEAD:** We do not need the entire ten-step cathedral at once; we only need the foundation stone.\n\n"
    "**THE GUIDING QUESTION:** Tell me just the first constraint or definition that applies here, Vibhor, and we shall walk the bridge one plank at a time—what is step one?",
)

_REPEAT_2_PREFIXES: tuple[str, ...] = (
    "*(Krishanji offers a soft, knowing smile)* Even a calm charioteer notices when the wheel drops into the exact same rut a second time, Vibhor. ",
    "*(Krishanji speaks with quiet, affectionate firmness)* You have knocked twice on the very door we just proved is bricked shut, my friend. ",
)

_REPEAT_3_PREFIXES: tuple[str, ...] = (
    "*(Krishanji's voice is serene, measured, and uncompromising)* Three times at the same closed gate, Vibhor. A sharp mind does not try to pick a lock by repeating the wrong key louder. Let us set that assumption down completely. ",
    "*(Krishanji pauses with gentle, stern composure)* For the third turn in a row, Vibhor, you are carrying a premise that the evidence has already retired. Generosity bids me remind you; discipline bids you abandon it now. ",
)

_CARELESS_SLIP_PREFIXES: tuple[str, ...] = (
    "*(Krishanji nods appreciatively at your structure, eyes gleaming with gentle wit)* You have aimed the arrow true at the center of the target, Vibhor, yet tied your own shoelaces together on the arithmetic at the very end. ",
    "*(Krishanji smiles warmly)* The architecture of your thought is worthy of the Sabha, Vibhor—which makes that small slip in sign or scale all the more mischievous. ",
)


def build_krishna_system_prompt(
    role_directive: str = "",
    *,
    track: str = "",
    track_name: str = "",
    extra_instructions: str = "",
    extra_context: str = "",
    **kwargs: Any,
) -> str:
    """Return Krishanji's master persona directive combined with an optional track/role directive."""
    parts = [p.strip() for p in (role_directive, track, track_name, extra_instructions, extra_context) if p and p.strip()]
    if parts:
        return f"{KRISHNA_MASTER_PERSONA_DIRECTIVE}\nPERSONA: Krishna (Krishanji)\nTRACK / ROLE CONTEXT: {' | '.join(parts)}"
    return KRISHNA_MASTER_PERSONA_DIRECTIVE


def classify_learner_demeanor(
    message: str,
    *,
    turn_index: int = 0,
    recent_error_categories: list[str] | None = None,
    current_error_category: str = "none",
    history: list[str] | None = None,
) -> tuple[DemeanorKind, str | None]:
    """Inspect learner input for greetings, low-effort shrugs, premature surrender, or repeated errors.

    Returns (demeanor_kind, immediate_deflection_reply_or_prefix).
    When demeanor_kind is greeting_or_chitchat, lazy_or_flippant, or premature_give_up,
    the returned string is a complete Socratic response that should be returned without burning turn budget.
    """
    cleaned = (message or "").strip()
    idx = max(0, int(turn_index) or (len(history) if history else 0))

    if _GREETING_RE.match(cleaned):
        return "greeting_or_chitchat", _GREETING_RESPONSES[idx % len(_GREETING_RESPONSES)]

    if _LAZY_SHORT_RE.match(cleaned):
        return "lazy_or_flippant", _LAZY_RESPONSES[idx % len(_LAZY_RESPONSES)]

    if _GIVE_UP_RE.match(cleaned):
        return "premature_give_up", _GIVE_UP_RESPONSES[idx % len(_GIVE_UP_RESPONSES)]

    if history and cleaned:
        norm_cur = re.sub(r"\s+", " ", cleaned.lower())
        repeat_cnt = sum(1 for h in history[-3:] if re.sub(r"\s+", " ", str(h or "").strip().lower()) == norm_cur)
        if repeat_cnt >= 2:
            return "repeated_mistake_3_plus", _REPEAT_3_PREFIXES[idx % len(_REPEAT_3_PREFIXES)]
        if repeat_cnt == 1:
            return "repeated_mistake_2", _REPEAT_2_PREFIXES[idx % len(_REPEAT_2_PREFIXES)]

    errs = [e for e in (recent_error_categories or []) if e and e != "none"]
    cur_err = (current_error_category or "none").strip().lower()
    if cur_err and cur_err != "none" and errs:
        streak = 1
        for prev in reversed(errs):
            if prev.strip().lower() == cur_err:
                streak += 1
            else:
                break
        if streak >= 3:
            return "repeated_mistake_3_plus", _REPEAT_3_PREFIXES[idx % len(_REPEAT_3_PREFIXES)]
        if streak == 2:
            return "repeated_mistake_2", _REPEAT_2_PREFIXES[idx % len(_REPEAT_2_PREFIXES)]

    if cur_err in ("arithmetic_slip", "sign_or_factor_error", "off_by_one_boundary", "unit_scale_mismatch"):
        return "careless_slip", _CARELESS_SLIP_PREFIXES[idx % len(_CARELESS_SLIP_PREFIXES)]

    return "substantive_attempt", None


def build_five_dimension_rubric_scorecard(
    raw_dimensions: dict[str, float] | None = None,
    *,
    track: str = "conundrum_spar",
    passed: bool | None = None,
    raw_score_0_to_1: float | None = None,
    error_category: str = "none",
    dimension_overrides: dict[str, float] | None = None,
    dimension_scores: dict[str, float] | None = None,
    learner_submission: str = "",
    feedback_summary: str = "",
    overall_score_10: float | None = None,
    verdict_tier: str | None = None,
    executive_verdict: str = "",
    krishna_verdict: str = "",
    key_strengths: list[str] | None = None,
    strengths: list[str] | None = None,
    critical_gaps: list[str] | None = None,
    flaws: list[str] | None = None,
    corrective_drill: str = "",
    track_label: str = "",
) -> dict[str, Any]:
    """Build a standardized, actionable 5-dimension diagnostic rubric scorecard (/100) for any track."""
    merged_overrides: dict[str, float] = {}
    for src in (raw_dimensions, dimension_overrides, dimension_scores):
        if isinstance(src, dict):
            for k, v in src.items():
                if isinstance(v, (int, float)):
                    merged_overrides[str(k)] = float(v)

    if raw_score_0_to_1 is None:
        if overall_score_10 is not None:
            raw_score_0_to_1 = max(0.0, min(1.0, float(overall_score_0_to_1 := overall_score_10) / 10.0))
        elif merged_overrides:
            vals = list(merged_overrides.values())
            mean_val = sum(vals) / len(vals)
            raw_score_0_to_1 = max(0.0, min(1.0, mean_val / 20.0 if mean_val > 1.0 else mean_val))
        else:
            raw_score_0_to_1 = 0.85 if passed else 0.55

    if passed is None:
        passed = float(raw_score_0_to_1) >= 0.70

    base_20 = max(4.0, min(20.0, round(float(raw_score_0_to_1) * 20.0, 1)))
    if passed:
        base_20 = max(17.0, base_20)

    err = (error_category or "none").strip().lower()
    overrides = merged_overrides

    if track == "math_drill":
        dims = [
            {
                "id": "algebraic_symbolic_accuracy",
                "label": "1. Algebraic & Symbolic Equivalence (SymPy)",
                "max_score": 20,
                "score": float(overrides.get("algebraic_symbolic_accuracy", 20.0 if passed else (14.0 if err in ("sign_or_factor_error", "off_by_one_boundary") else 7.0))),
                "note": "Exact symbolic/numeric match verified via SymPy AST." if passed else f"Discrepancy detected ({err}).",
            },
            {
                "id": "derivation_chain_completeness",
                "label": "2. Step-by-Step Derivation Completeness",
                "max_score": 20,
                "score": float(overrides.get("derivation_chain_completeness", 19.0 if (passed and len(learner_submission.split()) >= 12) else (15.0 if passed else 9.0))),
                "note": "Intermediate transformations explicitly justified." if len(learner_submission.split()) >= 10 else "Write out full intermediate algebraic steps.",
            },
            {
                "id": "domain_boundary_discipline",
                "label": "3. Domain, Sign & Boundary Discipline",
                "max_score": 20,
                "score": float(overrides.get("domain_boundary_discipline", 19.5 if passed else (8.0 if err in ("sign_or_factor_error", "off_by_one_boundary") else 13.0))),
                "note": "Sign conventions and domain exclusions respected." if passed else "Re-verify sign conventions and domain restrictions.",
            },
            {
                "id": "theorem_axiom_invocation",
                "label": "4. Governing Theorem & Identity Selection",
                "max_score": 20,
                "score": float(overrides.get("theorem_axiom_invocation", 19.0 if passed else (15.0 if err == "arithmetic_slip" else 10.0))),
                "note": "Correct governing identity applied.",
            },
            {
                "id": "closed_book_fluency",
                "label": "5. Closed-Book Fluency & Proof Ownership",
                "max_score": 20,
                "score": float(overrides.get("closed_book_fluency", base_20)),
                "note": "Self-contained derivation ready for exam/olympiad transfer.",
            },
        ]
    elif track == "case_engine":
        dims = [
            {
                "id": "mece_command_triage",
                "label": "1. MECE Command Triage & Bottleneck Isolation",
                "max_score": 20,
                "score": float(overrides.get("mece_triage", overrides.get("first_principles", base_20))),
                "note": "Separates critical survival/mission bottlenecks from secondary noise.",
            },
            {
                "id": "stock_flow_arithmetic",
                "label": "2. Stock-Flow & Capacity Arithmetic",
                "max_score": 20,
                "score": float(overrides.get("stock_flow_math", overrides.get("quantitative_precision", 19.0 if passed else (8.0 if err == "stock_flow_error" else 12.0)))),
                "note": "Reconciles inflow, outflow, cycle times, and fleet hours quantitatively.",
            },
            {
                "id": "constraint_decoy_discipline",
                "label": "3. Physical Constraint & Decoy Rejection",
                "max_score": 20,
                "score": float(overrides.get("constraint_discipline", overrides.get("structural_rigor", 19.0 if passed else (7.0 if err in ("decoy_chase", "constraint_violation") else 14.0)))),
                "note": "Honors physical weather/grid ceilings and rejects high-risk decoys.",
            },
            {
                "id": "field_shock_adaptation",
                "label": "4. Mid-Operation Field Shock Adaptation",
                "max_score": 20,
                "score": float(overrides.get("shock_adaptation", overrides.get("adversarial_resilience", 18.5 if passed else (8.0 if err == "adaptation_failure" else 13.0)))),
                "note": "Dynamically re-allocates assets when the mid-case shock strikes.",
            },
            {
                "id": "forced_sacrifice_clarity",
                "label": "5. Explicit Forced Sacrifice & Second-Order Guardrails",
                "max_score": 20,
                "score": float(overrides.get("forced_sacrifice", overrides.get("epistemic_calibration", 19.0 if passed else (7.0 if err == "missing_forced_sacrifice" else 12.0)))),
                "note": "Names what must be deliberately abandoned to save the primary objective.",
            },
        ]
    elif track == "written_comm":
        dims = [
            {
                "id": "first_principles",
                "label": "1. Hidden-Interest & First-Principles Discovery",
                "max_score": 20,
                "score": float(overrides.get("first_principles", base_20)),
                "note": "Uncovers counterpart's latent core constraint before making offers.",
            },
            {
                "id": "structural_rigor",
                "label": "2. Goal & Substance Resolution",
                "max_score": 20,
                "score": float(overrides.get("structural_rigor", base_20)),
                "note": "Secures concrete terms or executes a dignified R3 walk-away.",
            },
            {
                "id": "quantitative_precision",
                "label": "3. Boundary & BATNA Integrity",
                "max_score": 20,
                "score": float(overrides.get("quantitative_precision", base_20)),
                "note": "Holds objective limits without unilateral appeasement.",
            },
            {
                "id": "adversarial_resilience",
                "label": "4. Face Preservation & Emotional Regulation",
                "max_score": 20,
                "score": float(overrides.get("adversarial_resilience", base_20)),
                "note": "Maintains composed, non-defensive tone under counterpart heat.",
            },
            {
                "id": "epistemic_calibration",
                "label": "5. Authenticity & Metacognitive Accuracy",
                "max_score": 20,
                "score": float(overrides.get("epistemic_calibration", base_20)),
                "note": "Avoids mechanical scripts and accurately diagnoses counterpart topology.",
            },
        ]
    else:
        dims = [
            {
                "id": "structural_thesis_rigor",
                "label": "1. Structural Thesis & Conceptual Precision",
                "max_score": 20,
                "score": float(overrides.get("structural_thesis_rigor", overrides.get("first_principles", base_20))),
                "note": "Clarity and boundary precision of the central claim.",
            },
            {
                "id": "causal_mechanism_proof",
                "label": "2. Causal Mechanism / Invariant Proof",
                "max_score": 20,
                "score": float(overrides.get("causal_mechanism_proof", overrides.get("structural_rigor", 19.0 if passed else (9.0 if err in ("logical_gap", "missing_invariant", "bare_guess_no_proof") else 13.0)))),
                "note": "Explicit step-by-step link from premise to necessity.",
            },
            {
                "id": "quantitative_empirical_anchor",
                "label": "3. Quantitative / Empirical Base-Rate Anchor",
                "max_score": 20,
                "score": float(overrides.get("quantitative_empirical_anchor", overrides.get("quantitative_precision", 18.5 if passed else (8.0 if err in ("quantitative_error", "one_sided_ledger") else 13.0)))),
                "note": "Grounding in denominators, base rates, or verified small cases.",
            },
            {
                "id": "purvapaksa_steelman",
                "label": "4. Purvapaksa Steelman & Counter-Case Collision",
                "max_score": 20,
                "score": float(overrides.get("purvapaksa_steelman", overrides.get("adversarial_resilience", 18.5 if passed else 12.0))),
                "note": "Confronts the strongest opposing case without straw-manning.",
            },
            {
                "id": "falsifiability_boundary",
                "label": "5. 4-Part Falsifier & Scope Boundary",
                "max_score": 20,
                "score": float(overrides.get("falsifiability_boundary", overrides.get("epistemic_calibration", 19.0 if passed else (8.0 if err == "unfalsifiable_hedging" else 12.0)))),
                "note": "Names metric, threshold, horizon, and concrete model revision.",
            },
        ]

    total_100 = round(sum(float(d["score"]) for d in dims), 1)
    grade_band = verdict_tier or (
        "Distinction (Sabha Mastery)"
        if total_100 >= 85
        else ("Proficient (Solid Foundation)" if total_100 >= 70 else ("Developing (Repair Required)" if total_100 >= 50 else "Foundational Gap (Re-Derive)"))
    )

    eff_strengths = key_strengths or strengths or []
    eff_flaws = [f for f in (critical_gaps or flaws or []) if f and f != "none"]
    eff_verdict = executive_verdict or krishna_verdict or feedback_summary

    excerpt = (learner_submission or "").strip()
    first_clause = excerpt.split("\n")[0][:140] if excerpt else "Initial framing"

    what_held = (
        "; ".join(eff_strengths)
        if eff_strengths
        else (
            f"Your core setup ('{first_clause}') engaged the problem directly and established a testable line of attack."
            if excerpt
            else "You initiated the inquiry on the target problem."
        )
    )
    fault_line = (
        f"Primary fault line ({', '.join(eff_flaws)}): {eff_verdict[:240]}"
        if eff_flaws
        else (
            "No structural fault line—your invariant and final expression held under full verification."
            if passed
            else f"Primary fault line ({err.replace('_', ' ')}): {eff_verdict[:220] or 'The intermediate mechanism or boundary condition was not closed.'}"
        )
    )
    repair_presc = (
        corrective_drill
        if corrective_drill
        else (
            "Proceed to the isomorphic transfer drill or next unit block."
            if passed
            else "Isolate the flagged step above, test it on a concrete small case or stock-flow ledger, and re-submit with the explicit intermediate link."
        )
    )

    return {
        "track": track,
        "track_label": track_label or track,
        "total_score_100": total_100,
        "overall_score_10": round(total_100 / 10.0, 1),
        "grade_band": grade_band,
        "verdict_tier": grade_band,
        "passed": bool(passed),
        "error_category": err,
        "dimensions": dims,
        "dimension_scores": {d["id"]: d["score"] for d in dims},
        "executive_verdict": eff_verdict or what_held,
        "krishna_verdict": eff_verdict or what_held,
        "key_strengths": eff_strengths or [what_held],
        "critical_gaps": eff_flaws,
        "corrective_drill": repair_presc,
        "what_held_strong": what_held,
        "exact_fault_line": fault_line,
        "repair_prescription": repair_presc,
    }


build_5dim_scorecard = build_five_dimension_rubric_scorecard
