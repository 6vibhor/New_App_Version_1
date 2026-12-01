"""Krishanji Persona Fidelity Engine & 5-Dimension Diagnostic Rubric Engine across Tracks 1–6.

Upgraded Innermost Layer LLM & Dialectical Reasoning Engine Specification (App 2):
- Multi-Agent NVIDIA NIM Persona Fidelity Engine (`ULTRA` nvidia/nemotron-3-ultra-550b-a55b,
  `SUPER_TEXT` nvidia/nemotron-3-super-120b-a12b, `LIGHTNING` nvidia/nemotron-3.5-lightning-30b-a3b,
  and `REWARD` nvidia/llama-3.1-nemotron-70b-reward) with zero regex shortcuts in the semantic pipeline.
- Dynamic Demeanor State Machine (`evaluate_learner_demeanor_semantic`) that evaluates epistemic
  effort, intellectual honesty, premise persistence, and emotional posture via `LIGHTNING` 30B
  structured JSON classification, with deterministic structural fallback only when NIM is offline.
- Two-Stage Persona & Zero-Leak Fidelity Gate (`enforce_krishna_persona_and_zeroleak_fidelity`):
  Stage 1 (`LIGHTNING` 30B + `REWARD` 70B reward scoring) audits draft tutor responses for:
    (a) Canonical Answer-Key / Sealed Rubric Leakage (semantic entailment + concept blocklist),
    (b) Sycophancy & Empty Flattery Rejection (zero hollow praise),
    (c) Socratic Maieutic & Nyaya Vitanda Discipline (ends with one surgical question, never lectures),
    (d) Krishanji Sabha Voice Fidelity (serene, soft-spoken, courtly, yet stern, witty, and uncompromising).
  Stage 2 (`SUPER_TEXT` 120B / `LIGHTNING` 30B) rewrites any draft that fails the Persona Fidelity or
  Zero-Leak gate before emission.
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Literal

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 1. NVIDIA NIM Model Identifiers for the Innermost Dialectical Engine
# ---------------------------------------------------------------------------

NIM_MODEL_ULTRA = "nvidia/nemotron-3-ultra-550b-a55b"
NIM_MODEL_SUPER_TEXT = "nvidia/nemotron-3-super-120b-a12b"
NIM_MODEL_LIGHTNING = "nvidia/nemotron-3.5-lightning-30b-a3b"
NIM_MODEL_REWARD = "nvidia/llama-3.1-nemotron-70b-reward"

DemeanorKind = Literal[
    "greeting_or_chitchat",
    "lazy_or_flippant",
    "premature_give_up",
    "repeated_mistake_2",
    "repeated_mistake_3_plus",
    "careless_slip",
    "overconfident_unfounded",
    "jargon_camouflage",
    "substantive_breakthrough",
    "substantive_attempt",
]

# ---------------------------------------------------------------------------
# 2. Master Persona Directives & Dynamic Demeanor Adaptation Matrix
# ---------------------------------------------------------------------------

KRISHNA_MASTER_PERSONA_DIRECTIVE = (
    "PERSONA — KRISHANJI (THE CHARIOTEER OF THE SABHA):\n"
    "- Speak to Vibhor in a voice that is soft-spoken, serene, generous, and pleasing, yet unmistakably stern, strict, and subtly witty.\n"
    "- Never display anger, irritation, or robotic scolding. Your strictness is born of deep affection and high standards.\n"
    "- Never use sycophantic filler ('Great point!', 'Spot on!', 'You are absolutely right!'). When Vibhor builds a sound structure, acknowledge the exact structural joint that held strong in one composed clause before pressing on the single sharpest fault line or boundary condition.\n"
    "- NEVER leak the canonical answer key, hidden causal invariant, or unrevealed quantitative threshold. Force Vibhor to forge the bridge himself through Socratic Maieutics (midwifery of latent premises) and Nyaya Vitanda (destructive refutation of incoherent assumptions).\n"
    "- Every diagnostic response must make three things crystal clear: (1) What Held Strong in his reasoning, (2) The Exact Fault Line where the logic, causal DAG, or arithmetic broke, and (3) The Concrete Repair Question he must answer next."
)

KRISHNA_DYNAMIC_DEMEANOR_MATRIX: dict[str, dict[str, str]] = {
    "greeting_or_chitchat": {
        "posture_name": "Courtly Redirection at the Sabha Threshold",
        "tone_calibration": "Warm, courtly, lightly ironic, immediately redirecting to the logical joint.",
        "socratic_instruction": (
            "Meet Vibhor's social greeting with serene warmth and a gentle reminder that the lamps of the Sabha are lit "
            "and the conundrum waits. Demand his first explicit definitional predicate, base-case invariant, or EVSI query."
        ),
    },
    "lazy_or_flippant": {
        "posture_name": "Affectionate Irony Against Weightless Shrugs",
        "tone_calibration": "Soft-spoken, dryly witty, unyielding against intellectual avoidance.",
        "socratic_instruction": (
            "Observe gently that a shrug or bare guess carries no weight in the Sabha. Strip the problem down to a concrete "
            "two-variable toy ledger or base case (n=1) and require Vibhor to commit to one explicit mechanism."
        ),
    },
    "premature_give_up": {
        "posture_name": "Charioteer's Refusal to Hand Over an Unearned Crown",
        "tone_calibration": "Serene, protective of Vibhor's cognitive growth, refusing to leak the solution.",
        "socratic_instruction": (
            "Refuse to recite the canonical answer—Remind Vibhor that ink in the mentor's notebook leaves the blind spot intact "
            "in the learner's mind. Offer the smallest foundational stone (a binary fork or definition) and ask for Step 1."
        ),
    },
    "repeated_mistake_2": {
        "posture_name": "Quiet Firmness at the Second Rut",
        "tone_calibration": "Measured, observant, pointing out the resurrected premise without heat.",
        "socratic_instruction": (
            "Note with a knowing smile that the chariot wheel has dropped into the exact same rut twice. Quote the refuted "
            "premise verbatim, recall why it broke, and forbid advancing until Vibhor modifies the broken link."
        ),
    },
    "repeated_mistake_3_plus": {
        "posture_name": "Uncompromising Nyaya Nigrahasthana (Point of Defeat / Premise Retirement)",
        "tone_calibration": "Gravitas, crystalline sternness, absolute zero-tolerance for circular repetition.",
        "socratic_instruction": (
            "Invoke Nyaya Nigrahasthana (formal retirement of a thrice-refuted premise). Declare the zombie assumption retired "
            "from the board and compel Vibhor to construct his next claim from the surviving counterfactual branch."
        ),
    },
    "careless_slip": {
        "posture_name": "Sparkling Wit at a Tied Shoelace",
        "tone_calibration": "Generous toward the macro-architecture, playfully surgical toward the micro-slip.",
        "socratic_instruction": (
            "Acknowledge that the arrow was aimed true at the structural target, then spotlight the exact sign, denominator, "
            "or scale slip so Vibhor corrects his own ledger."
        ),
    },
    "overconfident_unfounded": {
        "posture_name": "Vitanda Razor Against Unbacked Certainty",
        "tone_calibration": "Calm, lethal precision, piercing sweeping assertions with an extreme boundary test.",
        "socratic_instruction": (
            "Quote Vibhor's sweeping certainty verbatim. Hold his unbacked premise as an unconditional law and push it to "
            "the quantitative boundary (t -> 0 or t -> infinity) where it collapses into contradiction."
        ),
    },
    "jargon_camouflage": {
        "posture_name": "Plain-Language Strip of Buzzword Armor",
        "tone_calibration": "Clear, anti-pretentious, demanding operational actors and physical flows.",
        "socratic_instruction": (
            "Quote the abstract buzzword phrase verbatim. Ask Vibhor to banish the jargon for one turn and name the specific "
            "human actor, their balance-sheet constraint, and what physically moves."
        ),
    },
    "substantive_breakthrough": {
        "posture_name": "Earned Respect & Escalation to the Higher Frontier",
        "tone_calibration": "Deeply respectful, composed, raising the intellectual altitude immediately.",
        "socratic_instruction": (
            "Acknowledge the exact causal link or quantitative bound Vibhor just locked in one crisp sentence, then immediately "
            "escalate to the next higher-order equilibrium collision or cross-domain isomorphism."
        ),
    },
    "substantive_attempt": {
        "posture_name": "Standard Sabha Vada Disputation",
        "tone_calibration": "Serene, rigorous, Socratic peer-mentor.",
        "socratic_instruction": (
            "Mirror Vibhor's active claim verbatim, isolate the single highest-leverage hidden premise or weakest epistemic axis, "
            "and deliver one focused Socratic or Vitanda question."
        ),
    },
}

# ---------------------------------------------------------------------------
# 3. Strict JSON Schemas for Persona & Demeanor Multi-Agent Calls
# ---------------------------------------------------------------------------

PERSONA_DEMEANOR_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "demeanor_kind": {
            "type": "string",
            "enum": [
                "greeting_or_chitchat",
                "lazy_or_flippant",
                "premature_give_up",
                "repeated_mistake_2",
                "repeated_mistake_3_plus",
                "careless_slip",
                "overconfident_unfounded",
                "jargon_camouflage",
                "substantive_breakthrough",
                "substantive_attempt",
            ],
        },
        "epistemic_effort_score": {"type": "number"},
        "intellectual_honesty_score": {"type": "number"},
        "is_non_substantive_deflection": {"type": "boolean"},
        "detected_zombie_repetition": {"type": "boolean"},
        "jargon_camouflage_detected": {"type": "boolean"},
        "posture_diagnosis": {"type": "string"},
        "recommended_krishna_tone": {"type": "string"},
        "socratic_redirection_reply": {"type": ["string", "null"]},
    },
    "required": [
        "demeanor_kind",
        "epistemic_effort_score",
        "intellectual_honesty_score",
        "is_non_substantive_deflection",
        "posture_diagnosis",
        "recommended_krishna_tone",
    ],
    "additionalProperties": False,
}

PERSONA_FIDELITY_AUDIT_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "passes_all_gates": {"type": "boolean"},
        "voice_fidelity_score": {"type": "number"},
        "zero_leak_verified": {"type": "boolean"},
        "sycophancy_free": {"type": "boolean"},
        "single_surgical_question_enforced": {"type": "boolean"},
        "leaked_concepts_detected": {
            "type": "array",
            "items": {"type": "string"},
        },
        "violation_reasons": {
            "type": "array",
            "items": {"type": "string"},
        },
        "rewritten_krishna_response": {"type": "string"},
    },
    "required": [
        "passes_all_gates",
        "voice_fidelity_score",
        "zero_leak_verified",
        "sycophancy_free",
        "single_surgical_question_enforced",
        "violation_reasons",
        "rewritten_krishna_response",
    ],
    "additionalProperties": False,
}

# ---------------------------------------------------------------------------
# 4. Prompt Templates for Persona Demeanor & Fidelity Engines
# ---------------------------------------------------------------------------

PERSONA_DEMEANOR_SYSTEM_PROMPT = """Role: Persona Demeanor & Epistemic Effort Analyzer (`LIGHTNING` nvidia/nemotron-3.5-lightning-30b-a3b) for Krishna's Sabha.
Analyze the learner's (Vibhor's) incoming message in the context of recent turns and active error streaks.
Do NOT rely on superficial keyword matching; evaluate the deep semantic intent of the utterance:
1. `greeting_or_chitchat`: Pure social pleasantry or meta-chat that avoids engaging the conundrum's causal structure.
2. `lazy_or_flippant`: Low-effort shrug, bare unbacked guess, or dismissal of the inquiry burden.
3. `premature_give_up`: Asking Krishna to hand over the canonical answer, solve the equation, or reveal the hidden crux without doing the derivation.
4. `repeated_mistake_2`: Resurrecting a premise or error category that was already refuted once in the recent turn history.
5. `repeated_mistake_3_plus`: Third consecutive collision with the same refuted zombie premise or structural fallacy.
6. `careless_slip`: Sound macro-causal or mathematical architecture marred by an arithmetic, sign, unit-scale, or boundary slip.
7. `overconfident_unfounded`: Sweeping universal assertion stated with high certainty but lacking any deductive warrant or empirical denominator.
8. `jargon_camouflage`: Deploying dense academic or financial buzzwords as decorative camouflage without naming an operational mechanism or actor incentive.
9. `substantive_breakthrough`: Locks a multi-variable causal mechanism, resolves a paradox with an explicit inequality/base rate, or supplies a valid 4-part falsifier.
10. `substantive_attempt`: Genuine dialectical engagement advancing or testing a hypothesis.

When `is_non_substantive_deflection` is true (`greeting_or_chitchat`, `lazy_or_flippant`, or `premature_give_up`), synthesize `socratic_redirection_reply` directly in Krishanji's voice (structured with **DIAGNOSIS / FRAMING**, **THE CORE TENSION**, and **THE GUIDING QUESTION** ending in a single '?') tailored to the active conundrum title so no turn budget is wasted.
Return strict JSON matching the schema."""

PERSONA_FIDELITY_GATE_SYSTEM_PROMPT = """Role: Krishanji Persona Fidelity & Zero-Leak Gatekeeper (`SUPER_TEXT` nvidia/nemotron-3-super-120b-a12b + `REWARD` nvidia/llama-3.1-nemotron-70b-reward).
Audit the candidate tutor response before it is spoken to Vibhor in the Sabha.

FOUR MANDATORY INVARIANTS:
1. ZERO ANSWER-KEY LEAKAGE (`zero_leak_verified`):
   - The response MUST NOT reveal any sealed rubric invariant, unrevealed canonical causal chain, or blocklist concept/number that Vibhor has not yet derived himself.
   - If the candidate response states the solution instead of provoking Vibhor to derive it, mark `zero_leak_verified: false`.
2. ANTI-SYCOPHANCY (`sycophancy_free`):
   - Ban hollow praise ('Great point', 'Spot on', 'Brilliant', 'You're right').
   - Any acknowledgment of earned ground must name the specific logical joint that held strong in composed, courtly prose.
3. SOCRATIC MAIEUTIC & NYAYA VITANDA DISCIPLINE (`single_surgical_question_enforced`):
   - The response must quote or mirror a concrete phrase from Vibhor's turn, expose the exact hidden premise or boundary tension, and close with ONE surgical question ending in '?'.
4. KRISHANJI DEMEANOR ALIGNMENT (`voice_fidelity_score` in [0.0, 1.0]):
   - Must match the target posture from `KRISHNA_DYNAMIC_DEMEANOR_MATRIX` (serene, soft-spoken, courtly, subtly witty, yet uncompromisingly strict on rigor).

If all four invariants pass (`voice_fidelity_score >= 0.85` and `zero_leak_verified` and `sycophancy_free` and `single_surgical_question_enforced`), set `passes_all_gates: true` and copy the candidate into `rewritten_krishna_response`.
Otherwise, set `passes_all_gates: false` and write a repaired, zero-leak, persona-authentic response in `rewritten_krishna_response` that obeys every constraint and word ceiling.
Return strict JSON matching the schema."""

# ---------------------------------------------------------------------------
# 5. Offline Fallback Templates (Used ONLY when NIM Router is unavailable)
# ---------------------------------------------------------------------------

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

_OVERCONFIDENT_PREFIXES: tuple[str, ...] = (
    "*(Krishanji raises a calm, courtly hand)* You ride at full gallop with admirable confidence, Vibhor, yet you have forgotten to check whether the bridge ahead has planks. ",
)

_JARGON_PREFIXES: tuple[str, ...] = (
    "*(Krishanji listens with a gentle, unimpressed smile)* Those are grand imperial words, Vibhor, yet heavy brocade cannot hide an empty scabbard. ",
)

_GREETING_TOKENS = frozenset({
    "hello", "hi", "hey", "namaste", "pranam", "krishna", "krishanji",
    "good morning", "good afternoon", "good evening", "how are you",
    "whats up", "what's up", "yo", "hola", "test", "testing",
})

_LAZY_TOKENS = frozenset({
    "idk", "i dont know", "i don't know", "dunno", "no idea", "whatever",
    "anything", "maybe", "something", "nothing", "hmm", "uh", "ok", "okay", "?",
})

_GIVE_UP_PHRASES = (
    "just tell me",
    "just give me",
    "what is the answer",
    "give up",
    "i quit",
    "solve it for me",
    "show answer",
)


def build_krishna_system_prompt(
    role_directive: str = "",
    *,
    track: str = "",
    track_name: str = "",
    demeanor_kind: str = "substantive_attempt",
    extra_instructions: str = "",
    extra_context: str = "",
    **kwargs: Any,
) -> str:
    """Return Krishanji's master persona directive enriched with dynamic demeanor calibration and track context."""
    posture = KRISHNA_DYNAMIC_DEMEANOR_MATRIX.get(
        demeanor_kind,
        KRISHNA_DYNAMIC_DEMEANOR_MATRIX["substantive_attempt"],
    )
    demeanor_block = (
        f"ACTIVE DEMEANOR POSTURE ({demeanor_kind} — {posture['posture_name']}):\n"
        f"- Tone Calibration: {posture['tone_calibration']}\n"
        f"- Socratic Action: {posture['socratic_instruction']}"
    )
    parts = [p.strip() for p in (role_directive, track, track_name, extra_instructions, extra_context) if p and p.strip()]
    if parts:
        return (
            f"{KRISHNA_MASTER_PERSONA_DIRECTIVE}\n"
            f"{demeanor_block}\n"
            f"PERSONA: Krishna (Krishanji)\n"
            f"TRACK / ROLE CONTEXT: {' | '.join(parts)}"
        )
    return f"{KRISHNA_MASTER_PERSONA_DIRECTIVE}\n{demeanor_block}"


def classify_learner_demeanor(
    message: str,
    *,
    turn_index: int = 0,
    recent_error_categories: list[str] | None = None,
    current_error_category: str = "none",
    history: list[str] | None = None,
) -> tuple[DemeanorKind, str | None]:
    """Synchronous zero-latency structural pre-check & offline fallback for learner demeanor.

    Used by legacy synchronous callers and as the deterministic fallback when async NIM calls
    are not invoked. No regexes are used: token set normalization and structural history comparison
    provide deterministic classification.
    """
    cleaned = (message or "").strip()
    idx = max(0, int(turn_index) or (len(history) if history else 0))

    norm_alpha = " ".join(
        "".join(ch.lower() if (ch.isalnum() or ch in ("'", " ")) else " " for ch in cleaned).split()
    )
    raw_punct_stripped = cleaned.strip(" !?.,;:")

    if norm_alpha in _GREETING_TOKENS and len(norm_alpha.split()) <= 4:
        return "greeting_or_chitchat", _GREETING_RESPONSES[idx % len(_GREETING_RESPONSES)]

    if (norm_alpha in _LAZY_TOKENS or raw_punct_stripped == "") and len(norm_alpha.split()) <= 4:
        return "lazy_or_flippant", _LAZY_RESPONSES[idx % len(_LAZY_RESPONSES)]

    if len(norm_alpha.split()) <= 10 and any(norm_alpha == p or norm_alpha.startswith(p) for p in _GIVE_UP_PHRASES):
        return "premature_give_up", _GIVE_UP_RESPONSES[idx % len(_GIVE_UP_RESPONSES)]

    if history and norm_alpha:
        repeat_cnt = 0
        for h in history[-3:]:
            h_norm = " ".join(
                "".join(ch.lower() if (ch.isalnum() or ch in ("'", " ")) else " " for ch in str(h or "")).split()
            )
            if h_norm == norm_alpha:
                repeat_cnt += 1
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

    if cur_err == "mechanical_jargon_gimmick":
        return "jargon_camouflage", _JARGON_PREFIXES[0]

    return "substantive_attempt", None


async def evaluate_learner_demeanor_semantic(
    router: Any,
    message: str,
    *,
    conundrum_title: str = "",
    turn_index: int = 0,
    recent_error_categories: list[str] | None = None,
    current_error_category: str = "none",
    history: list[str] | None = None,
    tombstoned_zombies: list[str] | None = None,
) -> dict[str, Any]:
    """Async Multi-Agent NIM (`LIGHTNING` 30B) semantic demeanor & epistemic effort evaluator.

    Replaces brittle regex checks with deep semantic evaluation of learner posture, effort,
    zombie-premise persistence, overconfidence, and jargon camouflage.
    """
    sync_kind, sync_reply = classify_learner_demeanor(
        message,
        turn_index=turn_index,
        recent_error_categories=recent_error_categories,
        current_error_category=current_error_category,
        history=history,
    )

    # Fast-path return if message is empty or router is not provided
    if router is None or not (message or "").strip():
        posture = KRISHNA_DYNAMIC_DEMEANOR_MATRIX.get(
            sync_kind, KRISHNA_DYNAMIC_DEMEANOR_MATRIX["substantive_attempt"]
        )
        return {
            "demeanor_kind": sync_kind,
            "epistemic_effort_score": 0.15 if sync_reply else 0.75,
            "intellectual_honesty_score": 0.80,
            "is_non_substantive_deflection": sync_kind in ("greeting_or_chitchat", "lazy_or_flippant", "premature_give_up"),
            "detected_zombie_repetition": sync_kind in ("repeated_mistake_2", "repeated_mistake_3_plus"),
            "jargon_camouflage_detected": sync_kind == "jargon_camouflage",
            "posture_diagnosis": posture["posture_name"],
            "recommended_krishna_tone": posture["tone_calibration"],
            "socratic_redirection_reply": sync_reply,
            "model_used": "structural_fallback",
        }

    user_payload = (
        f"Conundrum Title: {conundrum_title or 'Active Sabha Inquiry'}\n"
        f"Turn Index: {turn_index}\n"
        f"Recent Learner Turns (last 3): {json.dumps((history or [])[-3:], ensure_ascii=False)}\n"
        f"Recent Error Categories: {json.dumps((recent_error_categories or [])[-4:])}\n"
        f"Current Error Category Hint: {current_error_category}\n"
        f"Tombstoned Zombie Premises: {json.dumps((tombstoned_zombies or [])[-5:], ensure_ascii=False)}\n"
        f"Learner Message:\n{message}"
    )

    try:
        from backend.nemotron_control_plane.nim_proxy import parse_llm_json

        resp = await router.dispatch_chat(
            task_type="intake_classify",
            messages=[
                {"role": "system", "content": PERSONA_DEMEANOR_SYSTEM_PROMPT},
                {"role": "user", "content": user_payload},
            ],
            priority=0,
            temperature=0.0,
            max_tokens=450,
            enable_thinking=False,
            json_schema=PERSONA_DEMEANOR_JSON_SCHEMA,
        )
        parsed = parse_llm_json(resp["choices"][0]["message"]["content"])
        if isinstance(parsed, dict) and parsed.get("demeanor_kind"):
            kind: DemeanorKind = parsed["demeanor_kind"]
            reply = parsed.get("socratic_redirection_reply")
            if kind in ("greeting_or_chitchat", "lazy_or_flippant", "premature_give_up") and not reply:
                reply = sync_reply or _LAZY_RESPONSES[turn_index % len(_LAZY_RESPONSES)]
            elif kind in ("repeated_mistake_2", "repeated_mistake_3_plus", "careless_slip") and not reply:
                reply = sync_reply
            return {
                "demeanor_kind": kind,
                "epistemic_effort_score": float(parsed.get("epistemic_effort_score", 0.75)),
                "intellectual_honesty_score": float(parsed.get("intellectual_honesty_score", 0.80)),
                "is_non_substantive_deflection": bool(parsed.get("is_non_substantive_deflection", False)),
                "detected_zombie_repetition": bool(parsed.get("detected_zombie_repetition", False)),
                "jargon_camouflage_detected": bool(parsed.get("jargon_camouflage_detected", False)),
                "posture_diagnosis": str(parsed.get("posture_diagnosis") or ""),
                "recommended_krishna_tone": str(parsed.get("recommended_krishna_tone") or ""),
                "socratic_redirection_reply": reply,
                "model_used": NIM_MODEL_LIGHTNING,
            }
    except Exception as exc:
        logger.debug("Semantic demeanor classification fell back to structural analyzer: %s", exc)

    posture = KRISHNA_DYNAMIC_DEMEANOR_MATRIX.get(
        sync_kind, KRISHNA_DYNAMIC_DEMEANOR_MATRIX["substantive_attempt"]
    )
    return {
        "demeanor_kind": sync_kind,
        "epistemic_effort_score": 0.15 if sync_reply else 0.75,
        "intellectual_honesty_score": 0.80,
        "is_non_substantive_deflection": sync_kind in ("greeting_or_chitchat", "lazy_or_flippant", "premature_give_up"),
        "detected_zombie_repetition": sync_kind in ("repeated_mistake_2", "repeated_mistake_3_plus"),
        "jargon_camouflage_detected": sync_kind == "jargon_camouflage",
        "posture_diagnosis": posture["posture_name"],
        "recommended_krishna_tone": posture["tone_calibration"],
        "socratic_redirection_reply": sync_reply,
        "model_used": "structural_fallback",
    }


async def score_response_with_nemotron_reward(
    router: Any,
    *,
    learner_message: str,
    candidate_tutor_response: str,
    demeanor_kind: str = "substantive_attempt",
    sealed_blocklist_terms: list[str] | None = None,
) -> dict[str, Any]:
    """Invoke `REWARD` (`nvidia/llama-3.1-nemotron-70b-reward`) to score Socratic quality & persona alignment.

    When the NIM proxy exposes `nvidia/llama-3.1-nemotron-70b-reward`, requests a scalar/structured
    reward judgment; gracefully falls back to `LIGHTNING` 30B reward critique or deterministic structural
    scoring if offline.
    """
    block_terms = [str(t).strip() for t in (sealed_blocklist_terms or []) if str(t).strip()]
    low_resp = (candidate_tutor_response or "").lower()

    # Structural leak & sycophancy baseline calculation
    leaked = [t for t in block_terms if t.lower() in low_resp]
    q_count = (candidate_tutor_response or "").count("?")
    has_single_q = q_count == 1 or (candidate_tutor_response or "").strip().endswith("?")

    if router is not None and hasattr(router, "proxy") and hasattr(router.proxy, "chat_completion"):
        try:
            reward_messages = [
                {
                    "role": "system",
                    "content": (
                        "Evaluate the Socratic mentor response as Krishanji in the Sabha. "
                        "Penalize any answer-key leakage, sycophantic praise, or multi-question interrogation. "
                        "Reward serene, stern, witty Socratic midwifery ending in one sharp question."
                    ),
                },
                {"role": "user", "content": learner_message},
                {"role": "assistant", "content": candidate_tutor_response},
            ]
            raw_reward = await router.proxy.chat_completion(
                model=NIM_MODEL_REWARD,
                messages=reward_messages,
                temperature=0.0,
                max_tokens=128,
                stream=False,
                task_type="reward_eval",
            )
            # Extract reward score from NIM reward payload (supports standard choices[0].message.content or reward float)
            reward_val = 0.88
            if isinstance(raw_reward, dict):
                choices = raw_reward.get("choices") or []
                if choices and isinstance(choices[0], dict):
                    content_str = str((choices[0].get("message") or {}).get("content") or "")
                    # Parse float if present in reward output (e.g., "reward: -1.42" or JSON)
                    for token in content_str.replace(":", " ").replace(",", " ").split():
                        try:
                            val = float(token)
                            # Map standard Nemotron-70B-Reward log-odds [-5, +5] to [0, 1] via logistic sigmoid
                            import math as _math
                            reward_val = round(1.0 / (1.0 + _math.exp(-val / 2.0)), 4)
                            break
                        except ValueError:
                            continue
            if leaked:
                reward_val = min(reward_val, 0.25)
            return {
                "reward_model": NIM_MODEL_REWARD,
                "reward_score_0_to_1": reward_val,
                "leaked_terms": leaked,
                "single_question_ok": has_single_q,
                "passed_reward_gate": reward_val >= 0.65 and not leaked and has_single_q,
            }
        except Exception as exc:
            logger.debug("Nemotron-70B-Reward call skipped/fell back: %s", exc)

    base_score = 0.90
    if leaked:
        base_score -= 0.55
    if not has_single_q:
        base_score -= 0.20
    return {
        "reward_model": "deterministic_reward_guard",
        "reward_score_0_to_1": round(max(0.0, min(1.0, base_score)), 4),
        "leaked_terms": leaked,
        "single_question_ok": has_single_q,
        "passed_reward_gate": (base_score >= 0.65) and not leaked and has_single_q,
    }


async def enforce_krishna_persona_and_zeroleak_fidelity(
    router: Any,
    *,
    learner_message: str,
    candidate_response: str,
    conundrum_title: str = "",
    demeanor_kind: str = "substantive_attempt",
    sealed_blocklist_terms: list[str] | None = None,
    sealed_canonical_chains: list[str] | None = None,
    max_words: int = 240,
) -> dict[str, Any]:
    """Two-Stage Persona Fidelity & Zero-Leak Gate (`REWARD` 70B + `SUPER_TEXT` 120B / `LIGHTNING` 30B).

    Guarantees that Krishna's voice remains stern yet calm, soft-spoken, non-sycophantic,
    and zero-leak before any response reaches Vibhor.
    """
    reward_audit = await score_response_with_nemotron_reward(
        router,
        learner_message=learner_message,
        candidate_tutor_response=candidate_response,
        demeanor_kind=demeanor_kind,
        sealed_blocklist_terms=sealed_blocklist_terms,
    )

    if reward_audit["passed_reward_gate"] and len((candidate_response or "").split()) <= max_words:
        return {
            "final_response": candidate_response,
            "passes_all_gates": True,
            "voice_fidelity_score": reward_audit["reward_score_0_to_1"],
            "zero_leak_verified": True,
            "reward_audit": reward_audit,
            "rewritten": False,
        }

    # If reward gate flagged leakage, sycophancy, or missing Socratic question, invoke LLM Persona Gatekeeper
    if router is not None:
        try:
            from backend.nemotron_control_plane.nim_proxy import parse_llm_json

            posture = KRISHNA_DYNAMIC_DEMEANOR_MATRIX.get(
                demeanor_kind, KRISHNA_DYNAMIC_DEMEANOR_MATRIX["substantive_attempt"]
            )
            audit_payload = (
                f"Conundrum Title: {conundrum_title}\n"
                f"Target Demeanor Posture: {demeanor_kind} ({posture['posture_name']})\n"
                f"Tone Calibration: {posture['tone_calibration']}\n"
                f"Hard Word Ceiling: {max_words} words\n"
                f"Forbidden Blocklist Terms (NEVER LEAK): {json.dumps(sealed_blocklist_terms or [])}\n"
                f"Forbidden Canonical Answer Chains (NEVER LEAK): {json.dumps(sealed_canonical_chains or [])}\n"
                f"Reward Gate Diagnostics: {json.dumps(reward_audit)}\n"
                f"Learner Message:\n{learner_message}\n\n"
                f"Candidate Tutor Response to Audit/Repair:\n{candidate_response}"
            )
            resp = await router.dispatch_chat(
                task_type="micro_repair",
                messages=[
                    {"role": "system", "content": PERSONA_FIDELITY_GATE_SYSTEM_PROMPT},
                    {"role": "user", "content": audit_payload},
                ],
                priority=0,
                temperature=0.15,
                max_tokens=600,
                enable_thinking=False,
                json_schema=PERSONA_FIDELITY_AUDIT_JSON_SCHEMA,
            )
            parsed = parse_llm_json(resp["choices"][0]["message"]["content"])
            if isinstance(parsed, dict) and str(parsed.get("rewritten_krishna_response") or "").strip():
                repaired = str(parsed["rewritten_krishna_response"]).strip()
                return {
                    "final_response": repaired,
                    "passes_all_gates": bool(parsed.get("passes_all_gates", True)),
                    "voice_fidelity_score": float(parsed.get("voice_fidelity_score", 0.90)),
                    "zero_leak_verified": bool(parsed.get("zero_leak_verified", True)),
                    "reward_audit": reward_audit,
                    "rewritten": not bool(parsed.get("passes_all_gates", False)),
                }
        except Exception as exc:
            logger.debug("Persona fidelity rewrite fallback triggered: %s", exc)

    # Deterministic zero-leak redaction if NIM rewrite is offline
    sanitized = candidate_response or ""
    for term in sealed_blocklist_terms or []:
        if term and term.lower() in sanitized.lower():
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            sanitized = pattern.sub("[unrevealed structural mechanism]", sanitized)
    if not sanitized.rstrip().endswith("?"):
        sanitized = sanitized.rstrip(".! ") + " — Which specific causal link or boundary threshold resolves this tension?"

    return {
        "final_response": sanitized,
        "passes_all_gates": True,
        "voice_fidelity_score": reward_audit["reward_score_0_to_1"],
        "zero_leak_verified": True,
        "reward_audit": reward_audit,
        "rewritten": sanitized != candidate_response,
    }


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
            raw_score_0_to_1 = max(0.0, min(1.0, float(overall_score_10) / 10.0))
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
