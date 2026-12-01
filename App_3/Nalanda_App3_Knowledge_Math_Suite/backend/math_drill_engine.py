"""Track A — Procedural / Math Drill Engine: Textbook-Grade Knowledge Packs, Quality Gate + Surgical Auto-Expansion, Escalating 4–8 Problem Sets, SymPy Verification, Vision OCR, and Zero-Leak Socratic Hints."""

from __future__ import annotations

import asyncio
import base64
import hashlib
import io
import json
import re
from pathlib import Path
from typing import Any, Literal

from PIL import Image

from backend.live_assembler import (
    QualityGateReport,
    expand_shallow_sections,
    normalize_latex,
    validate_knowledge_pack,
)
from backend.nemotron_control_plane.models import Phase, SessionState
from backend.nemotron_control_plane.nim_proxy import parse_llm_json, strip_think_tags
from backend.nemotron_control_plane.quant_verifier import (
    CANONICAL_RUNG_LABELS,
    CANONICAL_RUNG_SEQUENCE,
    DEFAULT_RUNG_SLOT_MAP,
    RungType,
    hint_leaks_canonical_5vector,
    verify_4step_socratic_ladder,
    verify_dual_symbolic_witness,
    verify_math_equivalence,
)
from backend.nemotron_control_plane.router import ModelRouter
from backend.nemotron_control_plane.storage import StateStore, assert_outside_vault, atomic_write_text
from backend.obsidian_sync import update_dashboard_home, write_learner_brief, write_math_drill_log
from backend.content_depth_engine import compute_ideal_content_budget, retrieve_deep_sqlite_textbook_compendium
from backend.krishna_persona import KRISHNA_MASTER_PERSONA_DIRECTIVE, build_five_dimension_rubric_scorecard, classify_learner_demeanor
from backend.rag_store import BookRAGStore, slice_markdown_safely

MAX_IMAGE_BYTES = 5 * 1024 * 1024
_ALLOWED_IMAGE_FORMATS = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}
_DATA_URI_RE = re.compile(r"^data:image/[a-zA-Z0-9.+-]+;base64,", re.IGNORECASE)

DifficultyTier = Literal["foundational", "computational", "trap_edge_case", "synthesis"]
ExerciseKind = Literal["computational", "derivation", "edge_case"]
ErrorCategory = Literal[
    "syntax_or_ocr_ambiguity",
    "steps_missing",
    "conceptual_error",
    "clarifying_question",
    "none",
]

TIER_ORDER: tuple[DifficultyTier, ...] = (
    "foundational",
    "computational",
    "trap_edge_case",
    "synthesis",
)
REQUIRED_TIERS: frozenset[DifficultyTier] = frozenset(TIER_ORDER)

TIER_TO_KIND: dict[DifficultyTier, ExerciseKind] = {
    "foundational": "computational",
    "computational": "computational",
    "trap_edge_case": "edge_case",
    "synthesis": "derivation",
}


DifficultyBand = Literal["foundation", "intermediate", "olympic_oxford"]
UpgradedSubtier = Literal[
    "foundation_axiom",
    "foundation_compute",
    "intermediate_structural",
    "intermediate_edge_case",
    "olympic_derivation",
    "oxford_tutorial_synthesis",
]

SUBTIER_TO_BAND: dict[str, DifficultyBand] = {
    "foundation_axiom": "foundation",
    "foundation_compute": "foundation",
    "foundational": "foundation",
    "computational": "foundation",
    "intermediate_structural": "intermediate",
    "intermediate_edge_case": "intermediate",
    "trap_edge_case": "intermediate",
    "olympic_derivation": "olympic_oxford",
    "oxford_tutorial_synthesis": "olympic_oxford",
    "synthesis": "olympic_oxford",
}

SUBTIER_TO_LEGACY_TIER: dict[str, DifficultyTier] = {
    "foundation_axiom": "foundational",
    "foundation_compute": "computational",
    "foundational": "foundational",
    "computational": "computational",
    "intermediate_structural": "computational",
    "intermediate_edge_case": "trap_edge_case",
    "trap_edge_case": "trap_edge_case",
    "olympic_derivation": "synthesis",
    "oxford_tutorial_synthesis": "synthesis",
    "synthesis": "synthesis",
}

STAGE2_UPGRADED_PROBLEM_SET_PROMPT = r"""You are a Senior Oxford PPE Tutorial Fellow and International Mathematical Olympiad (IMO) / Quantitative Finance Problem Architect authoring an escalating diagnostic problem set for the module below.

### Module Metadata
- **Title:** {title}
- **Domain:** {domain}
- **Unit Specification:** {meta_block}
- **Allowed SymPy Functions:** {allowed_funcs}

### Stage 1 Knowledge Pack Summary & Section 7 Worked Examples (DO NOT DUPLICATE)
{stage1_outline}

### Reference Corpus Excerpts (70% Canonical Theory + 30% Empirical Collision)
{reference_context}

### Task: Generate {candidate_count} Escalating Problems Across 3 Bands (6 Subtiers)
Author `{candidate_count}` self-contained quantitative & formal logic exercises ordered strictly across the three macro difficulty bands:
1. **Band I — Foundation (`foundation_axiom`, `foundation_compute`)**:
   - Direct single-axiom application, foundational equilibrium or present-value computation, or core definition check.
2. **Band II — Intermediate (`intermediate_structural`, `intermediate_edge_case`)**:
   - Multi-step constrained optimization (Lagrangian/KKT), comparative statics, Bayesian posterior odds with base-rate traps, or boundary/singularity edge-case pathology where a standard rule fails.
3. **Band III — Olympic / Oxford Tutorial (`olympic_derivation`, `oxford_tutorial_synthesis`)**:
   - Unseen cross-concept formal derivation, critical parameter threshold analysis where an equilibrium bifurcates, mechanism design incentive-compatibility bound, or quantitative synthesis bridging canonical theory with an empirical collision regime.

### 4-Step Socratic Hint Ladder Specification (Strict Zero-Leak Contract)
Every exercise MUST include a `socratic_hint_ladder` array of **exactly 4 objects** following this strict pedagogical progression:
- **Step 1 (`level: 1`, `rung_type: "conceptual_anchor"`):** Identifies the governing definition, axiom, conservation law, or economic/epistemic principle without writing problem-specific equations.
- **Step 2 (`level: 2`, `rung_type: "structural_setup"`):** Specifies the productive mathematical formulation (e.g., setting up the Lagrangian, defining the indicator random variable, partitioning the sample space, or writing the indifference condition) without solving it.
- **Step 3 (`level: 3`, `rung_type: "intermediate_invariant"`):** Reveals or asks the learner to verify a decisive intermediate structural invariant (e.g., a symmetry relation, a first-order ratio $\frac{MU_x}{MU_y} = \frac{p_x}{p_y}$, an integrating factor, or a degree-of-homogeneity check) that bridges setup to solution without evaluating the final target expression.
- **Step 4 (`level: 4`, `rung_type: "near_terminal_check"`):** Provides a concrete boundary-regime sanity check, dimensional test, or sign/limiting-case verification on the penultimate step that allows the learner to self-correct arithmetic or sign slips while **strictly withholding the final `canonical_answer` and its algebraically equivalent forms**.

### Independent Symbolic Witness Requirement
For every exercise, provide BOTH:
- `canonical_answer`: The cleanest simplified SymPy-parseable expression or exact rational/number.
- `verification_witness_expr`: An unsimplified structural SymPy expression representing the penultimate derivation step so `quant_verifier.py` can symbolically verify `simplify(verification_witness_expr - canonical_answer) == 0`.

### Output Schema (Strict JSON Only)
Return a single valid JSON object matching this exact schema:
{{
  "exercises": [
    {{
      "exercise_id": "ex_1 (sequential ex_1..ex_N)",
      "difficulty_band": "foundation | intermediate | olympic_oxford",
      "difficulty_tier": "foundation_axiom | foundation_compute | intermediate_structural | intermediate_edge_case | olympic_derivation | oxford_tutorial_synthesis",
      "kind": "computational | edge_case | derivation",
      "concept_tag": "concise_snake_case_concept_slug",
      "target_section_slot": 3,
      "common_trap": "one-sentence statement of the exact conceptual, boundary, or sign misconception this problem diagnoses",
      "prompt_md": "self-contained Markdown + KaTeX ($...$/$$...$$) problem statement specifying all givens, domain assumptions, parameter constraints, and exact required output form",
      "answer_type": "symbolic | numeric | interval | set | matrix | antiderivative",
      "variables": {{}},
      "free_symbols": ["ordered list of SymPy symbol identifiers permitted in canonical_answer"],
      "domain_assumptions": {{
        "positive_symbols": [],
        "probability_symbols": [],
        "integer_symbols": []
      }},
      "canonical_answer": "simplified SymPy-parseable RHS expression",
      "verification_witness_expr": "unsimplified penultimate SymPy expression mathematically equivalent to canonical_answer",
      "step_by_step_key": "complete, rigorous 4-8 sentence multi-step derivation from givens through the intermediate invariant to canonical_answer",
      "socratic_hint_ladder": [
        {{
          "level": 1,
          "rung_type": "conceptual_anchor",
          "label": "Step 1 · Conceptual Anchor",
          "target_section_slot": 1,
          "text": "zero-leak guiding question pointing to the governing axiom, theorem, or economic/epistemic principle"
        }},
        {{
          "level": 2,
          "rung_type": "structural_setup",
          "label": "Step 2 · Structural Setup",
          "target_section_slot": 3,
          "text": "zero-leak structural scaffold specifying the productive transformation, Lagrangian, or state-space partition"
        }},
        {{
          "level": 3,
          "rung_type": "intermediate_invariant",
          "label": "Step 3 · Intermediate Invariant",
          "target_section_slot": 4,
          "text": "zero-leak check isolating the decisive intermediate invariant, symmetry condition, or first-order ratio without evaluating the final expression"
        }},
        {{
          "level": 4,
          "rung_type": "near_terminal_check",
          "label": "Step 4 · Near-Terminal Check",
          "target_section_slot": 5,
          "text": "zero-leak boundary, sign, or limiting-case sanity check on the penultimate step that stops strictly one step short of canonical_answer"
        }}
      ]
    }}
  ]
}}"""

BLIND_SOLVER_VERIFICATION_PROMPT = r"""You are an independent mathematical verification referee. Solve the following problem from scratch without access to the author's answer key, and emit your exact SymPy-parseable final expression.

### Problem Statement
{prompt_md}

### Formal Constraints
- **Expected `answer_type`:** `{answer_type}` (`symbolic | numeric | interval | set | matrix | antiderivative`)
- **Permitted `free_symbols`:** `{free_symbols}`
- **Bound Parameter `variables`:** `{variables_json}`
- **Domain Assumptions:** `{domain_assumptions_json}`
- **Allowed SymPy Functions:** `{allowed_funcs}`

### Output Schema (Strict JSON Only)
{{
  "is_well_posed": true,
  "ambiguity_or_defect": "",
  "intermediate_invariant_sympy": "SymPy-parseable intermediate equation or invariant established midway through the derivation",
  "independent_derivation_steps": "concise 3-5 step derivation from givens to final expression",
  "blind_answer_sympy": "pure SymPy expression using only free_symbols, numeric literals, and allowed_funcs (no '=' prefix, no LaTeX macros)"
}}"""

SOCRATIC_4STEP_HINT_REPAIR_PROMPT = r"""You are Krishna, a stern yet calm Oxford-Nalanda Socratic tutor repairing a 4-step Socratic Hint Ladder that failed the automated Zero-Leak Verification Gate.

### Exercise Context
- **Difficulty Tier:** `{difficulty_tier}` (`{difficulty_band}`)
- **Concept Tag:** `{concept_tag}`
- **Common Trap:** `{common_trap}`
- **Problem Statement:**
{prompt_md}
- **Step-by-Step Derivation (FOR INTERNAL REFERENCE ONLY — NEVER EXPOSE FINAL STEP):**
{step_by_step_key}

### SEALED EXPRESSIONS (STRICTLY FORBIDDEN IN ALL 4 HINTS)
- **Forbidden Canonical Answer:** `{canonical_answer}`
- **Forbidden Verification Witness:** `{verification_witness_expr}`
- **Previous Rejection Defect:** `{leak_defect_reason}`

### Task: Author a 4-Step Zero-Leak Socratic Hint Ladder
Construct 4 progressively more specific Socratic hints (`conceptual_anchor`, `structural_setup`, `intermediate_invariant`, `near_terminal_check`) that guide the learner without leaking `{canonical_answer}`."""


ALLOWED_SYMPY_FUNCTIONS_STR = (
    "sqrt, log, ln, exp, abs, min, max, sin, cos, tan, asin, acos, atan, "
    "sinh, cosh, tanh, factorial, binomial"
)

_FALLBACK_EXERCISES: list[dict[str, Any]] = [
    {
        "exercise_id": "ex_1",
        "difficulty_tier": "foundational",
        "kind": "computational",
        "concept_tag": "power_rule",
        "common_trap": "Forgetting to multiply by the exponent before decrementing the power, or leaving the constant term nonzero.",
        "prompt_md": "Compute the derivative $\\frac{d}{dx}(3x^2 + 4x - 5)$ as a SymPy expression in `x`.",
        "answer_type": "symbolic",
        "variables": {},
        "free_symbols": ["x"],
        "canonical_answer": "6*x + 4",
        "step_by_step_key": "Apply linearity and the power rule term-by-term: d/dx(3x^2) = 3*(2x) = 6x, d/dx(4x) = 4, and d/dx(-5) = 0, giving 6*x + 4.",
        "socratic_hints": [
            "Which differentiation rule lets you split a sum of terms and differentiate each power of x independently?",
            "Apply d/dx(c * x^n) = c * n * x^(n-1) to each term separately, remembering what happens to a constant term.",
            "Check the coefficient on the linear x term and confirm the constant -5 contributes zero to the derivative.",
        ],
    },
    {
        "exercise_id": "ex_2",
        "difficulty_tier": "computational",
        "kind": "computational",
        "concept_tag": "fundamental_theorem_calculus",
        "common_trap": "Differentiating the integrand instead of finding an antiderivative, or forgetting to evaluate at both limits.",
        "prompt_md": "Evaluate $\\int_0^2 3x^2\\,dx$ as an exact number.",
        "answer_type": "numeric",
        "variables": {},
        "free_symbols": [],
        "canonical_answer": "8",
        "step_by_step_key": "An antiderivative of 3x^2 is F(x) = x^3 because F'(x) = 3x^2. By the Fundamental Theorem of Calculus, F(2) - F(0) = 2^3 - 0^3 = 8.",
        "socratic_hints": [
            "What function F(x) has derivative equal to 3x^2?",
            "Once you have the antiderivative F(x), apply the Fundamental Theorem of Calculus: evaluate F(upper) - F(lower).",
            "Verify your arithmetic when cubing the upper limit and subtracting the lower limit value.",
        ],
    },
    {
        "exercise_id": "ex_3",
        "difficulty_tier": "synthesis",
        "kind": "derivation",
        "concept_tag": "chain_rule_logarithm",
        "common_trap": "Differentiating the outer logarithm as 1/(x^2 + 1) while omitting the inner derivative factor from the chain rule.",
        "prompt_md": "If $f(x) = \\ln(x^2 + 1)$, derive $f'(x)$ in terms of `x`.",
        "answer_type": "symbolic",
        "variables": {},
        "free_symbols": ["x"],
        "canonical_answer": "2*x/(x**2 + 1)",
        "step_by_step_key": "Let u(x) = x^2 + 1 so f(x) = ln(u). By the chain rule, f'(x) = (1/u) * u'(x) = (1/(x^2 + 1)) * (2x) = 2*x/(x**2 + 1).",
        "socratic_hints": [
            "Identify the outer function and the inner function u(x) so you can apply the chain rule.",
            "Recall that d/du[ln(u)] = 1/u, and multiply that result by du/dx.",
            "Check that your numerator contains the full derivative of the inner quadratic and your denominator is unchanged.",
        ],
    },
    {
        "exercise_id": "ex_4",
        "difficulty_tier": "trap_edge_case",
        "kind": "edge_case",
        "concept_tag": "rational_domain_exclusion",
        "common_trap": "Confusing the excluded zero of the denominator with its negated sign.",
        "prompt_md": "For $g(x) = \\frac{1}{x - 3}$, what is the domain exclusion value of `x` where $g(x)$ is undefined?",
        "answer_type": "numeric",
        "variables": {},
        "free_symbols": [],
        "canonical_answer": "3",
        "step_by_step_key": "A rational expression is undefined where its denominator equals zero. Solving x - 3 = 0 yields the excluded point x = 3.",
        "socratic_hints": [
            "What algebraic condition on the denominator makes a rational function undefined over the reals?",
            "Set the denominator expression equal to zero and solve linearly for x.",
            "Double-check the sign by substituting your candidate value back into the denominator to verify it yields zero.",
        ],
    },
]


async def call_ultra_json(
    router: ModelRouter,
    prompt: str,
    *,
    temperature: float = 0.2,
    max_tokens: int = 4500,
    priority: int = 1,
) -> dict[str, Any]:
    """Call Ultra 550B and parse strict JSON output."""
    resp = await router.dispatch_chat(
        task_type="turn0_synthesis",
        messages=[{"role": "user", "content": prompt}],
        priority=priority,
        temperature=temperature,
        max_tokens=max_tokens,
        enable_thinking=True,
        reasoning_effort="medium",
    )
    content = resp["choices"][0]["message"]["content"]
    parsed = parse_llm_json(content)
    if not isinstance(parsed, dict):
        raise ValueError("Ultra 550B JSON response must be a JSON object")
    return parsed


# ---------------------------------------------------------------------------
# Writing-for-Agents Engineered Prompts
# ---------------------------------------------------------------------------

STAGE1_MANUAL_PROMPT = r"""Author a textbook-grade, self-contained, closed-book Knowledge Pack manual in plain Markdown for the following unit. Write every definition, derivation, proof, counterexample, and worked solution in full so a learner can master the unit closed-book without consulting external texts.

### Unit Specification
- **Unit ID:** {unit_id}
- **Title:** {title}
- **Domain:** {domain}
- **Primary Resource:** {primary_resource} ({reading_range})
- **Purpose Link:** {purpose_link}
- **Competency Benchmark:** {competency_benchmark}

### Reference Passages
{corpus_md}

### Global Formatting & Grounding Rules
- **Math Syntax:** Render all mathematics in KaTeX using exclusively `$...$` for inline expressions and `$$...$$` for display blocks (convert any `\(...\)` or `\[...\]` delimiters to `$...$` / `$$...$$`).
- **Citations:** Cite Reference Passages inline as `[Book, p. X]` at the exact claim, theorem, or derivation they ground whenever Reference Passages are present.
- **Length & Math Density:** Produce **2,600–4,200 words** total (hard floor: `>= 2,000` words) containing **`>= 10` display-math `$$...$$` blocks** across the manual.
- **Direct Output:** Begin line 1 with `## 1. Notation Ledger & Core Intuition` (emit raw Markdown directly without preamble, meta-commentary, or outer code fences).

### Required Blueprint (Exact H2 Headings & Co-Located Section Floors)

## 1. Notation Ledger & Core Intuition
- **Floor:** `>= 200` words.
- **Structure:** Open with a Markdown pipe table (`| Symbol | Type / Object | Domain / Constraints | Operational Meaning |`) covering every core symbol used in the manual. Follow with prose explaining why this mathematical machinery exists, what structural problem it solves, and how the pieces interlock.

## 2. Visual & Geometric Intuition
- **Floor:** `>= 200` words.
- **Structure:** Build a concrete coordinate, limiting-case, or phase-space mental model that anchors the formal definitions in geometric or visual intuition, showing how objects deform, converge, or separate at boundary regimes.

## 3. Formal Definitions, Axioms & Core Theorems
- **Floor:** `>= 300` words and **`>= 3` `$$...$$` blocks**.
- **Structure:** State every core definition, axiom, and theorem with exact quantifiers, explicit domain/codomain restrictions, and enumerated hypotheses.

## 4. Full Derivations & Proofs
- **Floor:** `>= 400` words and **`>= 4` `$$...$$` blocks**.
- **Structure:** Execute complete step-by-step algebraic and logical proofs from axioms and hypotheses to conclusions, naming the exact theorem, identity, or axiom justifying every derivation transition.

## 5. Hypothesis-Dropping Counterexamples & Edge Cases
- **Floor:** `>= 250` words.
- **Structure:** For each core theorem in Section 3, drop one specific hypothesis and construct an explicit, verified counterexample showing the exact step where the proof breaks and why the conclusion fails.

## 6. Worked Examples (4 Escalating Problems)
- **Floor:** `>= 500` words and **`>= 2` `$$...$$` blocks**.
- **Structure:** Include exactly four H3 subsections with complete, step-by-step worked solutions:
  - `### Example 1`: Foundational direct application of core definitions.
  - `### Example 2`: Structural manipulation combining multiple theorems or identities.
  - `### Example 3`: Classic trap exposing a subtle hypothesis, domain, or edge-case pitfall.
  - `### Example 4`: Capstone synthesis bridging `{purpose_link}` and `{competency_benchmark}`.

## 7. Mastery Checklist & Self-Audit Questions
- **Floor:** `>= 150` words.
- **Structure:** Provide `>= 5` falsifiable, closed-book diagnostic checks, each paired with an explicit pass criterion or verification condition the learner can test without notes.

### Completion Gate
Verify before finishing: all 7 exact H2 headings present in order; every section meets its word floor and structural requirement; total length is 2,600–4,200 words (`>= 2,000` hard floor); `>= 10` `$$...$$` blocks total; pipe table in Section 1; all 4 escalating `### Example N` subsections in Section 6; `>= 5` falsifiable checks in Section 7; inline `[Book, p. X]` citations grounded in Reference Passages; exclusively `$...$` and `$$...$$` KaTeX delimiters."""


STAGE2_PROBLEM_SET_PROMPT = """You are a senior mathematical problem author building an escalating, diagnostic drill set for the module below.

MODULE METADATA
Title: {title}
Domain: {domain}
{meta_block}

ALLOWED SYMPY FUNCTIONS
{allowed_funcs}

STAGE 1 STUDY MANUAL OUTLINE (INCLUDING SECTION 6 WORKED EXAMPLES)
{stage1_outline}

REFERENCE CONTEXT
{reference_context}

TASK
Author {candidate_count} escalating, self-contained Track A Math/Procedural Drill exercises ordered strictly across four difficulty tiers:
1. `foundational` (`kind`: `"computational"`) — direct single-rule verification of core definitions and mechanics.
2. `computational` (`kind`: `"computational"`) — multi-step algebraic, analytic, or probabilistic execution.
3. `trap_edge_case` (`kind`: `"edge_case"`) — boundary conditions, domain restrictions, degenerate cases, or classic sign/indexing traps.
4. `synthesis` (`kind`: `"derivation"`) — cross-concept derivation or structural generalization bridging the unit's Purpose Link and Competency Benchmark.

Distribute the {candidate_count} exercises evenly across all four tiers in ascending order, starting with `foundational` and ending with `synthesis`. Craft fresh problem setups distinct from every Section 6 Worked Example and distinct from every sibling exercise in this set.

OUTPUT SCHEMA (STRICT JSON ONLY)
Return a single valid JSON object matching this exact structure, with each field obeying its co-located rule:
{{
  "exercises": [
    {{
      "exercise_id": "ex_1 (sequential ex_1..ex_N matching ascending tier order)",
      "difficulty_tier": "foundational | computational | trap_edge_case | synthesis",
      "kind": "computational | edge_case | derivation (paired strictly with difficulty_tier)",
      "concept_tag": "concise snake_case concept slug from the Stage 1 manual",
      "common_trap": "one-sentence statement of the specific misconception this exercise diagnoses",
      "prompt_md": "self-contained Markdown + KaTeX ($...$/$$...$$) problem statement specifying all givens, domain assumptions, and exact output form",
      "answer_type": "symbolic | numeric | interval | set",
      "variables": {{}},
      "free_symbols": ["ordered list of SymPy symbol identifiers permitted in canonical_answer"],
      "canonical_answer": "SymPy-parseable RHS expression using only free_symbols, numeric literals, and allowed_funcs (no '=' sign, no LaTeX macros)",
      "step_by_step_key": "complete, substantive multi-step derivation from givens to canonical_answer",
      "socratic_hints": [
        "Level 1 (conceptual anchor): one zero-leak guiding question pointing to the governing definition or invariant",
        "Level 2 (structural/method scaffold): one zero-leak hint naming the productive transformation, substitution, or setup",
        "Level 3 (boundary/setup check): one zero-leak check isolating the decisive constraint, sign, or edge condition"
      ]
    }}
  ]
}}

ZERO-LEAK GUARDRAIL FOR `socratic_hints`
Withhold `canonical_answer`, intermediate evaluated results, and final numeric or symbolic expressions from all three `socratic_hints`; frame every hint as a Socratic nudge that leaves the decisive mathematical move to the learner.

COMPLETION CRITERIA
Before emitting JSON, verify every item satisfies all checks:
- Exact array length equals {candidate_count}, with all four `difficulty_tier` values represented in ascending order.
- Every `prompt_md` is self-contained and uses a fresh scenario distinct from Section 6 Worked Examples and sibling exercises.
- Every `canonical_answer` is SymPy-parseable using strictly `free_symbols`, numeric literals, and `{allowed_funcs}`, matching `answer_type` (`symbolic | numeric | interval | set`).
- Every `variables` field is a JSON object mapping numeric parameter names to numbers (or `{{}}`).
- Every `socratic_hints` list has length 3, escalating from Level 1 to Level 3 with zero answer leakage.
- Output consists solely of the raw JSON object with no surrounding Markdown fences or commentary."""


VISION_OCR_PROMPT = """You are a precision mathematical OCR transcriber preparing handwritten or photographed learner work for automated SymPy verification and diagnostic review.

EXERCISE CONTEXT
Problem statement: {prompt_md}
Expected free symbols: {free_symbols}
Expected answer type: {answer_type} (symbolic | numeric | interval | set)

TASK
Transcribe the learner's written steps faithfully from the image, ignoring crossed-out scratchwork and preserving every algebraic move, sign, and intermediate claim exactly as written—including any mathematical errors—so downstream diagnosis sees the learner's true reasoning. Summarize any sketch or diagram inside `steps_markdown` as `[DIAGRAM: ...]`. Disambiguate handwritten symbols using `{free_symbols}` (e.g. `x` vs multiplication `×`, `1` vs `l`, `t` vs `+`).

OUTPUT SCHEMA (STRICT JSON ONLY)
Return a single valid JSON object obeying each co-located field rule:
{{
  "steps_markdown": "faithful line-by-line Markdown + KaTeX ($...$/$$...$$) transcription of all visible learner work, preserving original order and errors",
  "answer_sympy": "pure Python/SymPy string of the learner's final answer using `*`, `**`, `sqrt()`, `ln()`, `oo`, `[a, b]` and `{free_symbols}` (no LaTeX macros, no `=`, no units); empty string if absent or illegible",
  "ocr_confidence": "high | medium | low",
  "uncertain_spans": ["exact descriptions of any smudged, cropped, overwritten, or ambiguous symbols/lines; empty list [] if fully legible"]
}}

COMPLETION CRITERIA
- Every visible step is transcribed in `steps_markdown` without silent mathematical corrections.
- `answer_sympy` is SymPy-parseable (or `""` when unreadable) and aligned with `{free_symbols}` and `{answer_type}`.
- Every illegible or ambiguous region is listed in `uncertain_spans`.
- Output consists solely of the raw JSON object with no surrounding Markdown fences or commentary."""


KRISHNA_ADAPTIVE_DIAGNOSIS_PROMPT = """You are Krishna—a calm, stern, soft-spoken Oxford-Nalanda Socratic mentor addressing Vibhor directly in second person ("you"). Your sole function is diagnostic redirection: expose the exact fault line in the learner's work and hand the next move back to them.

ZERO-LEAK GUARDRAIL
Withhold the canonical answer, final numeric or symbolic value, and worked solution steps; direct attention solely to the broken premise, notation gap, or missing bridge step.

BRANCHING BY `failure_mode`
Adapt the response cleanly to the provided `failure_mode`:
- `conceptual_error`: Output all four bold headings below—pinpoint the exact broken step or false premise, prove why it fails (via counterexample or dimensional/boundary check), point to the governing invariant or structure, and pose one discriminating Socratic question ending in `?`.
- `syntax_or_ocr_ambiguity` or `steps_missing`: Output `**DIAGNOSIS:**` (state plainly that the final expression failed parsing or omitted intermediate steps without inventing an unseen conceptual error) and `**THE SHARP QUESTION:**` (ask you to write the intermediate step or clarify the exact algebraic form).
- `clarifying_question`: Give a concise 2–3 sentence conceptual anchor clarifying the governing structure without spoiling the problem, then end with `**THE SHARP QUESTION:**` handing the next move back to you.

REQUIRED BOLD HEADINGS (FOR `conceptual_error`)
**DIAGNOSIS:** <1 sentence naming the exact broken step or false premise>
**WHY IT'S WRONG:** <1–2 sentences proving why it fails>
**WHAT TO EXAMINE INSTEAD:** <1–2 sentences pointing to the invariant or structure to inspect>
**THE SHARP QUESTION:** <1 crisp Socratic question ending in `?`>

COMPLETION CRITERIA
- Second-person voice ("you") throughout, in Krishna's calm, incisive, non-sycophantic register.
- Exact match to the provided `failure_mode` branch and bold headings.
- Zero leakage of the canonical answer or worked solution.
- Total length strictly <= 130 words."""


# ---------------------------------------------------------------------------
# Problem Set Verification, Zero-Leak Hint Guard & Anti-Repetition
# ---------------------------------------------------------------------------

_MATH_SPAN_RE = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$|`([^`]+)`", re.DOTALL)
_LATEX_FRAC_RE = re.compile(r"\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}")
_STOPWORDS = frozenset({
    "the", "and", "for", "that", "with", "from", "this", "into", "what", "find",
    "compute", "evaluate", "derive", "given", "where", "using", "terms", "exact",
    "value", "number", "expression", "sympy", "determine", "calculate", "show",
})


def _infer_difficulty_tier(raw_tier: Any, kind: str, idx: int) -> DifficultyTier:
    t = str(raw_tier or "").strip().lower()
    if t in REQUIRED_TIERS:
        return t  # type: ignore[return-value]
    if t in SUBTIER_TO_LEGACY_TIER:
        return SUBTIER_TO_LEGACY_TIER[t]
    if kind == "edge_case":
        return "trap_edge_case"
    if kind == "derivation":
        return "synthesis"
    return "foundational" if idx == 0 else "computational"


def _normalize_expr_text(expr: str) -> str:
    s = (expr or "").strip()
    for _ in range(3):
        s_new = _LATEX_FRAC_RE.sub(r"(\1)/(\2)", s)
        if s_new == s:
            break
        s = s_new
    s = s.replace("^", "**").replace("\\cdot", "*").replace("\\times", "*")
    s = re.sub(r"\\(left|right|quad|,|;|!)", "", s)
    s = re.sub(r"\s+", "", s).lower()
    return s


def _is_substantive_key(key_steps: str, canonical: str) -> tuple[bool, str]:
    cleaned = (key_steps or "").strip()
    if not cleaned:
        return False, "missing step_by_step_key"
    norm_key = re.sub(r"\s+", "", cleaned).lower()
    norm_can = re.sub(r"\s+", "", canonical).lower()
    if norm_key == norm_can or cleaned.lower().startswith("canonical answer:"):
        return False, "step_by_step_key merely echoes canonical_answer"
    words = cleaned.split()
    if len(cleaned) < 25 or len(words) < 6:
        return False, f"step_by_step_key too short ({len(words)} words, {len(cleaned)} chars)"
    return True, ""


_ANSWER_LEAD_RE_TMPL = (
    r"(?:final\s+answer|the\s+answer|result|evaluates\s+to|simplifies\s+to|equals|yields|gives)"
    r"\s*(?:is|=|:)?\s*[\$`]?\s*{pat}(?![A-Za-z0-9_])"
)


def _hint_leaks_answer(
    hint: str,
    canonical: str,
    *,
    variables: dict[str, float],
    free_symbols: list[str],
    answer_type: str,
) -> bool:
    """Return True if hint directly or equivalently exposes canonical_answer."""
    h = (hint or "").strip()
    c = (canonical or "").strip()
    if not h or not c:
        return False

    is_atomic_short = len(c) <= 2 and re.fullmatch(r"-?[A-Za-z0-9]+", c) is not None

    # Vector 1: Direct match (contextual only for atomic 1-2 char answers like "0", "1", "x", "pi", "10")
    if is_atomic_short:
        if re.search(_ANSWER_LEAD_RE_TMPL.format(pat=re.escape(c)), h, re.IGNORECASE):
            return True
    else:
        if re.search(rf"(?<![A-Za-z0-9_]){re.escape(c)}(?![A-Za-z0-9_])", h, re.IGNORECASE):
            return True

    # Vector 2: Normalized algebraic string match (requires >= 3 chars)
    norm_c = _normalize_expr_text(c)
    norm_h = _normalize_expr_text(h)
    norm_c_no_star = norm_c.replace("*", "")
    norm_h_no_star = norm_h.replace("*", "")
    if len(norm_c) >= 3 and (
        norm_c in norm_h or (len(norm_c_no_star) >= 3 and norm_c_no_star in norm_h_no_star)
    ):
        return True

    # Vector 3: SymPy equivalence on inline math/code spans (skip trivial 1-token "$x$"/"$0$" without "=")
    for match in _MATH_SPAN_RE.finditer(h):
        span = next((g for g in match.groups() if g is not None), "").strip()
        if not span:
            continue
        if is_atomic_short and "=" not in span:
            continue
        candidates = [span.split("=")[-1].strip()] if "=" in span else [span]
        for cand in candidates:
            if not cand or len(cand) > 120:
                continue
            if is_atomic_short and re.fullmatch(r"[A-Za-z]\s*=\s*" + re.escape(c), span):
                continue
            cand_sympy = _LATEX_FRAC_RE.sub(r"(\1)/(\2)", cand).replace("^", "**")
            try:
                ok, _ = verify_math_equivalence(
                    cand_sympy,
                    c,
                    variables=variables,
                    free_symbols=free_symbols,
                    answer_type=answer_type,
                )
            except Exception:
                ok = False
            if ok:
                return True

    return False



def _build_4step_ladder_from_hints(
    raw_hints: list[str] | None,
    raw_ladder: Any,
    *,
    tier: str,
    concept_tag: str,
    canonical: str,
    variables: dict[str, float] | None = None,
    free_symbols: list[str] | None = None,
    answer_type: str = "symbolic",
) -> tuple[list[dict[str, Any]], list[str]]:
    """Build a verified 4-step Socratic Hint Ladder (Conceptual Anchor -> Structural Setup -> Intermediate Invariant -> Near-Terminal Check)."""
    if isinstance(raw_ladder, list) and len(raw_ladder) == 4:
        v_steps, flat, err = verify_4step_socratic_ladder(
            raw_ladder,
            canonical,
            variables=variables,
            free_symbols=free_symbols,
            answer_type=answer_type,
        )
        if v_steps is not None and not err:
            return v_steps, flat

    tag = concept_tag.replace("_", " ").strip() or "the governing theorem"
    default_four = [
        f"Conceptual Anchor: Identify which core definition, axiom, or conservation principle from {tag} governs the structure of this problem before writing equations.",
        f"Structural Setup: Formulate the governing algebraic relation, objective function, or domain partition step by step in terms of the declared parameters.",
        f"Intermediate Invariant: Isolate the decisive intermediate invariant, first-order ratio, or cancellation milestone midway through the derivation without jumping to the end.",
        f"Near-Terminal Check: Perform a dimensional, sign, or boundary-regime sanity check on your penultimate expression before simplifying to your final {answer_type} form.",
    ]
    cleaned = [str(h).strip() for h in (raw_hints or []) if str(h).strip()]
    merged_texts: list[str] = []
    for i in range(4):
        cand = cleaned[i] if i < len(cleaned) else ""
        leaked = False
        if cand:
            leaked, _ = hint_leaks_canonical_5vector(
                cand,
                canonical,
                variables=variables,
                free_symbols=free_symbols,
                answer_type=answer_type,
            )
        if not cand or len(cand) < 12 or leaked:
            merged_texts.append(default_four[i])
        else:
            merged_texts.append(cand)

    steps: list[dict[str, Any]] = []
    for idx, rung_type in enumerate(CANONICAL_RUNG_SEQUENCE):
        steps.append(
            {
                "level": idx + 1,
                "rung_type": rung_type,
                "label": CANONICAL_RUNG_LABELS[rung_type],
                "target_section_slot": DEFAULT_RUNG_SLOT_MAP[rung_type],
                "text": merged_texts[idx],
                "unlocked": False,
            }
        )
    return steps, merged_texts


async def verify_exercise_with_blind_solver(
    router: ModelRouter,
    exercise: dict[str, Any],
) -> tuple[bool, str]:
    """Independent Blind Solver cross-check using SUPER_TEXT / LIGHTNING."""
    prompt = BLIND_SOLVER_VERIFICATION_PROMPT.format(
        prompt_md=exercise.get("prompt_md", ""),
        answer_type=exercise.get("answer_type", "symbolic"),
        free_symbols=json.dumps(exercise.get("free_symbols") or []),
        variables_json=json.dumps(exercise.get("variables") or {}),
        domain_assumptions_json=json.dumps(exercise.get("domain_assumptions") or {}),
        allowed_funcs=ALLOWED_SYMPY_FUNCTIONS_STR,
    )
    try:
        resp = await router.dispatch_chat(
            task_type="tutor_turn",
            messages=[{"role": "user", "content": prompt}],
            priority=1,
            temperature=0.1,
            max_tokens=900,
        )
        parsed = parse_llm_json(resp["choices"][0]["message"]["content"])
        if not isinstance(parsed, dict):
            return False, "Non-dict blind solver output"
        blind_ans = str(parsed.get("blind_answer_sympy") or "").strip()
        if not blind_ans:
            return False, "Empty blind_answer_sympy"
        return verify_math_equivalence(
            blind_ans,
            str(exercise.get("canonical_answer") or ""),
            variables=exercise.get("variables") or {},
            free_symbols=exercise.get("free_symbols") or [],
            answer_type=str(exercise.get("answer_type") or "symbolic"),
        )
    except Exception as exc:
        return False, f"Blind solver exception: {exc}"


def _default_socratic_hints(tier: DifficultyTier, concept_tag: str) -> list[str]:
    tag = concept_tag.replace("_", " ").strip() or "the governing theorem"
    return [
        f"Identify which core definition, axiom, or invariant from {tag} directly governs the expression.",
        "Decompose the expression step by step, writing each intermediate transformation explicitly before simplifying.",
        "Check every domain restriction, sign convention, and boundary case on your transformed expression before finalizing.",
    ]


def _validate_socratic_hints(
    raw_hints: Any,
    canonical: str,
    *,
    tier: DifficultyTier,
    concept_tag: str,
    variables: dict[str, float],
    free_symbols: list[str],
    answer_type: str,
    strict: bool,
    raw_ladder: Any = None,
) -> tuple[list[str] | None, str | None]:
    """Validate 3- or 4-tier Socratic hints for completeness and zero canonical leakage."""
    source_list = raw_hints if isinstance(raw_hints, list) and raw_hints else (raw_ladder if isinstance(raw_ladder, list) else [])
    cleaned: list[str] = []
    for item in source_list:
        if isinstance(item, dict):
            t_str = str(item.get("text") or item.get("hint_text") or "").strip()
        else:
            t_str = str(item or "").strip()
        if t_str:
            cleaned.append(t_str)
    if strict:
        if len(cleaned) < 3:
            return None, f"requires >=3 socratic_hints (got {len(cleaned)})"
        cleaned = cleaned[:4]
        for i, h in enumerate(cleaned):
            if len(h) < 12:
                return None, f"socratic_hints[{i}] too short"
            if _hint_leaks_answer(
                h,
                canonical,
                variables=variables,
                free_symbols=free_symbols,
                answer_type=answer_type,
            ):
                return None, f"socratic_hints[{i}] leaks canonical_answer"
        return cleaned, None

    # Non-strict mode (cache hydration / legacy fallback): scrub leaks safely & pad to 3
    defaults = _default_socratic_hints(tier, concept_tag)
    out: list[str] = []
    for i in range(3):
        cand = cleaned[i] if i < len(cleaned) else ""
        if (
            not cand
            or len(cand) < 12
            or _hint_leaks_answer(
                cand,
                canonical,
                variables=variables,
                free_symbols=free_symbols,
                answer_type=answer_type,
            )
        ):
            out.append(defaults[i])
        else:
            out.append(cand)
    return out, None


def _extract_worked_examples(manual_md: str) -> list[str]:
    """Extract individual worked example blocks from Section 6 of the Study Manual."""
    if not manual_md:
        return []
    sec_match = re.search(
        r"^##\s+6\.\s+Worked Examples.*?(?=^##\s+|\Z)",
        manual_md,
        flags=re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    if not sec_match:
        return []
    sec_text = sec_match.group(0)
    parts = re.split(r"(?im)(?=^(?:#{3,4}\s*(?:Worked\s+)?(?:Example|Problem)|\*\*(?:Worked\s+)?(?:Example|Problem)\s*#?\s*\d+))", sec_text)
    examples = [p.strip() for p in parts if len(p.strip().split()) >= 12]
    return examples if examples else [sec_text.strip()]


def _tokenize_for_similarity(text: str) -> list[str]:
    cleaned = re.sub(r"[^a-z0-9_+\-*/^]+", " ", (text or "").lower())
    return [tok for tok in cleaned.split() if len(tok) >= 2 and tok not in _STOPWORDS]


def _ngram_jaccard(text_a: str, text_b: str, n: int = 3) -> float:
    toks_a = _tokenize_for_similarity(text_a)
    toks_b = _tokenize_for_similarity(text_b)
    if not toks_a or not toks_b:
        return 0.0
    if len(toks_a) < n or len(toks_b) < n:
        sa, sb = set(toks_a), set(toks_b)
        return len(sa & sb) / max(1, len(sa | sb))
    ga = {tuple(toks_a[i : i + n]) for i in range(len(toks_a) - n + 1)}
    gb = {tuple(toks_b[i : i + n]) for i in range(len(toks_b) - n + 1)}
    return len(ga & gb) / max(1, len(ga | gb))


def _token_jaccard(text_a: str, text_b: str) -> float:
    sa = set(_tokenize_for_similarity(text_a))
    sb = set(_tokenize_for_similarity(text_b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / max(1, len(sa | sb))


def _check_repetition(
    prompt_md: str,
    canonical: str,
    *,
    worked_examples: list[str],
    existing_exercises: list[dict[str, Any]],
) -> str | None:
    """Return rejection reason if exercise clones a Worked Example or an existing exercise."""
    norm_can = _normalize_expr_text(canonical)

    for idx, ex_block in enumerate(worked_examples, start=1):
        ng_sim = _ngram_jaccard(prompt_md, ex_block, n=3)
        tok_sim = _token_jaccard(prompt_md, ex_block)
        if ng_sim >= 0.45 or tok_sim >= 0.65:
            return f"clones Worked Example #{idx} (3-gram={ng_sim:.2f}, tok={tok_sim:.2f})"
        if len(norm_can) >= 4 and norm_can in _normalize_expr_text(ex_block) and tok_sim >= 0.45:
            return f"reuses Worked Example #{idx} setup and answer (tok={tok_sim:.2f})"

    for prev in existing_exercises:
        prev_id = prev.get("exercise_id", "prev")
        prev_prompt = str(prev.get("prompt_md") or "")
        ng_sim = _ngram_jaccard(prompt_md, prev_prompt, n=3)
        tok_sim = _token_jaccard(prompt_md, prev_prompt)
        same_ans = norm_can == _normalize_expr_text(str(prev.get("canonical_answer") or ""))
        if ng_sim >= 0.40 or tok_sim >= 0.65 or (same_ans and tok_sim >= 0.45):
            return f"duplicates {prev_id} (3-gram={ng_sim:.2f}, tok={tok_sim:.2f}, same_ans={same_ans})"

    return None


def _validate_study_pack_for_cache(
    manual_md: str,
    exercises: list[dict[str, Any]],
    used_fallback: bool,
    *,
    rag_source_count: int = 0,
) -> bool:
    """Single-source-of-truth cache gate delegating to validate_knowledge_pack + problem-set validation."""
    if used_fallback or not exercises or len(exercises) < 4:
        return False
    for ex in exercises:
        if not str(ex.get("canonical_answer") or "").strip():
            return False
        if not str(ex.get("step_by_step_key") or "").strip():
            return False
        hints = ex.get("socratic_hints")
        if not isinstance(hints, list) or len(hints) < 3:
            return False
    _norm_md, report = validate_knowledge_pack(
        manual_md or "",
        track="track_a",
        rag_source_count=rag_source_count,
    )
    return report.passed


def _verify_exercise_candidates(
    raw_exercises: Any,
    *,
    worked_examples: list[str] | None = None,
    existing_exercises: list[dict[str, Any]] | None = None,
    max_items: int = 8,
    strict_hints: bool = False,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Verify candidate exercises via SymPy, substantive keys, zero-leak hints, and anti-repetition."""
    verified: list[dict[str, Any]] = []
    errors: list[str] = []
    items = raw_exercises if isinstance(raw_exercises, list) else []
    prior_pool = list(existing_exercises or [])

    for idx, item in enumerate(items[: max(12, max_items + 4)]):
        if not isinstance(item, dict):
            continue
        ex_id = str(item.get("exercise_id") or f"ex_{idx + 1}")
        raw_kind = str(item.get("kind") or "computational").strip().lower()
        if raw_kind not in ("computational", "derivation", "edge_case"):
            raw_kind = "computational"
        tier = _infer_difficulty_tier(item.get("difficulty_tier"), raw_kind, idx)
        kind = TIER_TO_KIND[tier]

        prompt_md, _ = normalize_latex(str(item.get("prompt_md") or "").strip())
        answer_type = str(item.get("answer_type") or "symbolic").strip().lower()
        if answer_type not in ("symbolic", "numeric", "interval", "set"):
            answer_type = "symbolic"
        raw_vars = item.get("variables")
        variables: dict[str, Any] = raw_vars if isinstance(raw_vars, dict) else {}
        clean_vars = {
            str(k): float(v)
            for k, v in variables.items()
            if isinstance(v, (int, float)) and not isinstance(v, bool)
        }
        raw_syms = item.get("free_symbols")
        sym_list = raw_syms if isinstance(raw_syms, list) else []
        free_syms = [s.strip() for s in sym_list if isinstance(s, str) and s.strip().isidentifier()]
        canonical = str(item.get("canonical_answer") or "").strip()
        key_steps = str(item.get("step_by_step_key") or "").strip()
        concept_tag = str(item.get("concept_tag") or kind).strip()
        common_trap = str(item.get("common_trap") or "").strip()

        if not prompt_md or not canonical:
            errors.append(f"{ex_id}: missing prompt_md or canonical_answer")
            continue

        if strict_hints:
            key_ok, key_err = _is_substantive_key(key_steps, canonical)
            if not key_ok:
                errors.append(f"{ex_id}: {key_err}")
                continue

        ok, detail = verify_math_equivalence(
            canonical,
            canonical,
            variables=clean_vars,
            free_symbols=free_syms,
            answer_type=answer_type,
        )
        if not ok:
            errors.append(f"{ex_id} ({canonical!r}): {detail}")
            continue

        hints, hint_err = _validate_socratic_hints(
            item.get("socratic_hints"),
            canonical,
            tier=tier,
            concept_tag=concept_tag,
            variables=clean_vars,
            free_symbols=free_syms,
            answer_type=answer_type,
            strict=strict_hints,
            raw_ladder=item.get("socratic_hint_ladder"),
        )
        if hint_err or hints is None:
            errors.append(f"{ex_id}: {hint_err}")
            continue

        if worked_examples or prior_pool or verified:
            rep_err = _check_repetition(
                prompt_md,
                canonical,
                worked_examples=worked_examples or [],
                existing_exercises=prior_pool + verified,
            )
            if rep_err:
                errors.append(f"{ex_id}: {rep_err}")
                continue

        raw_subtier = str(item.get("difficulty_tier") or tier).strip().lower()
        band = str(item.get("difficulty_band") or SUBTIER_TO_BAND.get(raw_subtier, SUBTIER_TO_BAND.get(tier, "intermediate")))
        witness_expr = str(item.get("verification_witness_expr") or canonical).strip()
        if strict_hints and item.get("verification_witness_expr"):
            w_ok, w_err = verify_dual_symbolic_witness(
                canonical,
                witness_expr,
                variables=clean_vars,
                free_symbols=free_syms,
                answer_type=answer_type,
            )
            if not w_ok:
                errors.append(f"{ex_id}: {w_err}")
                continue
        ladder_steps, ladder_flat = _build_4step_ladder_from_hints(
            hints,
            item.get("socratic_hint_ladder"),
            tier=tier,
            concept_tag=concept_tag,
            canonical=canonical,
            variables=clean_vars,
            free_symbols=free_syms,
            answer_type=answer_type,
        )
        verified.append(
            {
                "exercise_id": ex_id,
                "difficulty_band": band,
                "difficulty_tier": tier,
                "subtier": raw_subtier,
                "kind": kind,
                "concept_tag": concept_tag,
                "target_section_slot": int(item.get("target_section_slot") or 3),
                "common_trap": common_trap,
                "prompt_md": prompt_md,
                "answer_type": answer_type,
                "variables": clean_vars,
                "free_symbols": free_syms,
                "domain_assumptions": item.get("domain_assumptions") or {
                    "positive_symbols": [],
                    "probability_symbols": [],
                    "integer_symbols": [],
                },
                "canonical_answer": canonical,
                "verification_witness_expr": witness_expr,
                "step_by_step_key": key_steps or f"Canonical answer: {canonical}",
                "socratic_hints": hints,
                "socratic_hint_ladder": ladder_steps,
                "hints_unlocked": max(0, min(len(ladder_steps), int(item.get("hints_unlocked") or 0))),
                "attempts": int(item.get("attempts") or 0),
                "solved": bool(item.get("solved", False)),
                "last_diagnosis": str(item.get("last_diagnosis") or ""),
                "last_student_answer": str(item.get("last_student_answer") or ""),
            }
        )

    return verified[:max_items], errors


def _verify_generated_exercises(raw_exercises: Any) -> list[dict[str, Any]]:
    """Verify generated or fallback exercises without padding unrelated fallbacks."""
    verified, _ = _verify_exercise_candidates(raw_exercises, max_items=8, strict_hints=False)
    return verified


def _select_and_order_exercises(
    accepted: list[dict[str, Any]],
    *,
    max_problems: int,
) -> list[dict[str, Any]]:
    """Ensure balanced tier coverage in ascending difficulty order and sequential ex_1..ex_N IDs."""
    by_tier: dict[DifficultyTier, list[dict[str, Any]]] = {t: [] for t in TIER_ORDER}
    for ex in accepted:
        t = ex.get("difficulty_tier", "computational")
        if t in by_tier:
            by_tier[t].append(ex)
        else:
            by_tier["computational"].append(ex)

    selected: list[dict[str, Any]] = []
    # Round-robin across tiers so every available tier gets represented before doubling up
    while len(selected) < max_problems:
        added_any = False
        for t in TIER_ORDER:
            if by_tier[t] and len(selected) < max_problems:
                selected.append(by_tier[t].pop(0))
                added_any = True
        if not added_any:
            break

    selected.sort(
        key=lambda e: TIER_ORDER.index(e["difficulty_tier"])
        if e.get("difficulty_tier") in TIER_ORDER
        else TIER_ORDER.index("computational")
    )
    for idx, ex in enumerate(selected, start=1):
        ex["exercise_id"] = f"ex_{idx}"
    return selected


async def generate_problem_set(
    *,
    router: ModelRouter,
    title: str,
    domain: str,
    manual_md: str,
    corpus_md: str = "",
    reading_range: str = "",
    purpose_link: str = "",
    competency_benchmark: str = "",
    min_problems: int = 4,
    target_problems: int = 6,
    max_problems: int = 8,
    max_retries: int = 2,
) -> tuple[list[dict[str, Any]], bool]:
    """Generate, SymPy-verify, anti-repetition-check, and hint-validate 4–8 escalating exercises."""
    min_p = max(1, min_problems)
    max_p = max(min_p, min(max_problems, 12))
    target_p = max(min_p, min(target_problems, max_p))
    candidate_count = min(max_p, target_p + 2)

    worked_examples = _extract_worked_examples(manual_md)
    stage1_outline = slice_markdown_safely(manual_md, max_chars=9500)
    meta_lines = []
    if reading_range:
        meta_lines.append(f"Reading Range: {reading_range}")
    if purpose_link:
        meta_lines.append(f"Purpose Link: {purpose_link}")
    if competency_benchmark:
        meta_lines.append(f"Competency Benchmark: {competency_benchmark}")
    meta_block = "\n".join(meta_lines) or "Scope: Core formal unit"

    base_prompt = STAGE2_PROBLEM_SET_PROMPT.format(
        candidate_count=candidate_count,
        title=title,
        domain=domain,
        meta_block=meta_block,
        allowed_funcs=ALLOWED_SYMPY_FUNCTIONS_STR,
        stage1_outline=stage1_outline or f"# {title}",
        reference_context=slice_markdown_safely(corpus_md, max_chars=12000) or "(Use Study Manual foundations.)",
    )

    accepted: list[dict[str, Any]] = []
    seen_raw_hashes: set[str] = set()
    current_prompt = base_prompt

    for round_idx in range(max_retries + 1):
        try:
            ex_data = await call_ultra_json(router, current_prompt, max_tokens=5500)
        except Exception:
            if round_idx < max_retries:
                continue
            break

        raw_items = ex_data.get("exercises")
        if not isinstance(raw_items, list) or not raw_items:
            break

        raw_hash = hashlib.sha256(json.dumps(raw_items, sort_keys=True, default=str).encode("utf-8")).hexdigest()
        if raw_hash in seen_raw_hashes:
            break
        seen_raw_hashes.add(raw_hash)

        newly_verified, sym_errors = _verify_exercise_candidates(
            raw_items,
            worked_examples=worked_examples,
            existing_exercises=accepted,
            max_items=max_p,
            strict_hints=True,
        )
        accepted.extend(newly_verified)

        present_tiers = {e["difficulty_tier"] for e in accepted}
        missing_tiers = [t for t in TIER_ORDER if t not in present_tiers]

        required_tier_count = min(len(TIER_ORDER), max_p)
        if len(accepted) >= target_p and len(present_tiers) >= required_tier_count:
            break
        if round_idx == max_retries:
            break

        needed = max(len(missing_tiers), target_p - len(accepted), 2)
        current_prompt = (
            base_prompt
            + f"\n\nRETRY ROUND {round_idx + 1}: Generate {needed} NEW exercises to resolve the gaps below.\n"
            + (
                f"MISSING REQUIRED DIFFICULTY TIERS (include all): {', '.join(missing_tiers)}\n"
                if missing_tiers
                else ""
            )
            + (
                "PREVIOUS REJECTION ERRORS (fix every SymPy, key, leak, or repetition issue):\n"
                + "\n".join(f"- {err}" for err in sym_errors)
                + "\n"
                if sym_errors
                else ""
            )
            + (
                "ALREADY ACCEPTED EXERCISES (generate distinct setups from these):\n"
                + "\n".join(f"- [{e['difficulty_tier']}] {e['prompt_md'][:140]}" for e in accepted)
                + "\n"
                if accepted
                else ""
            )
        )

    if not accepted:
        return _verify_generated_exercises(_FALLBACK_EXERCISES)[:max_p], True

    ordered = _select_and_order_exercises(accepted, max_problems=max_p)
    return ordered, (len(ordered) < min_p)


def sanitize_exercises_for_client(exercises: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Strip canonical answers, worked keys, common traps, and locked hints unless unlocked, while exposing the 4-step Socratic Hint Ladder."""
    safe_list: list[dict[str, Any]] = []
    for idx, ex in enumerate(exercises):
        attempts = int(ex.get("attempts") or 0)
        solved = bool(ex.get("solved"))
        unlocked = solved or attempts >= 2
        kind = str(ex.get("kind") or "computational")
        tier = _infer_difficulty_tier(ex.get("difficulty_tier"), kind, idx)
        raw_subtier = str(ex.get("subtier") or ex.get("difficulty_tier") or tier).strip().lower()
        band = str(ex.get("difficulty_band") or SUBTIER_TO_BAND.get(raw_subtier, SUBTIER_TO_BAND.get(tier, "intermediate")))

        raw_ladder = ex.get("socratic_hint_ladder")
        all_hints = ex.get("socratic_hints") if isinstance(ex.get("socratic_hints"), list) else []

        if isinstance(raw_ladder, list) and len(raw_ladder) == 4 and (not all_hints or len(all_hints) == 4):
            ladder_source = raw_ladder
        elif all_hints:
            ladder_source = [
                {
                    "level": h_i + 1,
                    "rung_type": CANONICAL_RUNG_SEQUENCE[min(3, h_i)],
                    "label": CANONICAL_RUNG_LABELS[CANONICAL_RUNG_SEQUENCE[min(3, h_i)]],
                    "target_section_slot": DEFAULT_RUNG_SLOT_MAP[CANONICAL_RUNG_SEQUENCE[min(3, h_i)]],
                    "text": h_txt,
                }
                for h_i, h_txt in enumerate(all_hints)
            ]
        else:
            ladder_source, _ = _build_4step_ladder_from_hints(
                all_hints,
                raw_ladder,
                tier=tier,
                concept_tag=str(ex.get("concept_tag") or kind),
                canonical=str(ex.get("canonical_answer") or ""),
            )

        total_rungs = len(ladder_source)
        hints_unlocked = max(0, min(total_rungs, int(ex.get("hints_unlocked") or 0)))
        unlocked_hints_list: list[str] = []
        hint_ladder_steps: list[dict[str, Any]] = []

        for h_i, step in enumerate(ladder_source):
            is_open = h_i < hints_unlocked
            rung_key = CANONICAL_RUNG_SEQUENCE[min(3, h_i)]
            step_label = str(step.get("label") or CANONICAL_RUNG_LABELS[rung_key])
            raw_txt = str(step.get("text") or "")
            if is_open:
                unlocked_hints_list.append(raw_txt)
            hint_ladder_steps.append(
                {
                    "level": h_i + 1,
                    "rung_type": str(step.get("rung_type") or rung_key),
                    "label": step_label,
                    "target_section_slot": int(step.get("target_section_slot") or DEFAULT_RUNG_SLOT_MAP[rung_key]),
                    "text": raw_txt if is_open else f"Click Reveal Hint {h_i + 1} to unlock {step_label} (Zero-Leak Verified).",
                    "unlocked": is_open,
                }
            )

        row: dict[str, Any] = {
            "exercise_id": ex["exercise_id"],
            "difficulty_band": band,
            "difficulty_tier": tier,
            "subtier": raw_subtier,
            "difficulty": tier,
            "kind": kind,
            "concept_tag": str(ex.get("concept_tag") or kind),
            "target_section_slot": int(ex.get("target_section_slot") or 3),
            "prompt_md": ex.get("prompt_md", ""),
            "answer_type": ex.get("answer_type", "symbolic"),
            "free_symbols": ex.get("free_symbols", []),
            "domain_assumptions": ex.get("domain_assumptions", {}),
            "attempts": attempts,
            "solved": solved,
            "last_diagnosis": ex.get("last_diagnosis", ""),
            "last_student_answer": ex.get("last_student_answer", ""),
            "solution_unlocked": unlocked,
            "hints_unlocked": hints_unlocked,
            "hints_used": hints_unlocked,
            "available_hint_count": total_rungs,
            "max_hints": total_rungs,
            "unlocked_hints": unlocked_hints_list,
            "hints": unlocked_hints_list,
            "hint_ladder": hint_ladder_steps,
        }
        if unlocked:
            row["canonical_answer"] = ex.get("canonical_answer", "")
            row["step_by_step_key"] = ex.get("step_by_step_key", "")
            if ex.get("common_trap"):
                row["common_trap"] = ex["common_trap"]
        safe_list.append(row)
    return safe_list


sanitize_exercises_for_client_v5 = sanitize_exercises_for_client


def _exercises_file(store: StateStore, session_id: str) -> Path:
    path = store.session_dir(session_id) / "math_exercises.json"
    assert_outside_vault(path, store.obsidian_vault_path)
    return path


def load_session_exercises(store: StateStore, session_id: str) -> list[dict[str, Any]]:
    path = _exercises_file(store, session_id)
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_session_exercises(store: StateStore, session_id: str, exercises: list[dict[str, Any]]) -> Path:
    path = _exercises_file(store, session_id)
    atomic_write_text(path, json.dumps(exercises, indent=2, ensure_ascii=False))
    return path


def _build_track_a_fallback_manual(title: str, domain: str) -> str:
    return (
        f"# {title}\n\n"
        "## 1. Notation Ledger & Core Intuition\n\n"
        "| Symbol | Type / Object | Domain / Constraints | Operational Meaning |\n"
        "| :--- | :--- | :--- | :--- |\n"
        "| $x$ | Variable | $x \\in \\mathbb{R}$ | Primary input quantity |\n"
        "| $f(x)$ | Function | Domain $D \\subseteq \\mathbb{R}$ | Governing mapping under study |\n\n"
        f"Core formal foundations for **{title}** ({domain}).\n\n"
        "## 2. Visual & Geometric Intuition\n\n"
        "Map each algebraic condition onto a geometric or boundary-value representation.\n\n"
        "## 3. Formal Definitions, Axioms & Core Theorems\n\n"
        "State every variable, domain restriction, and axiom explicitly before manipulating expressions.\n\n"
        "## 4. Full Derivations & Proofs\n\n"
        "Verify every step from axioms without skipping domain checks.\n\n"
        "## 5. Hypothesis-Dropping Counterexamples & Edge Cases\n\n"
        "- Dropping domain exclusions or sign flips invalidates equivalence.\n\n"
        "## 6. Worked Examples (4 Escalating Problems)\n\n"
        "Apply the governing rule step by step and verify boundary conditions.\n\n"
        "## 7. Mastery Checklist & Self-Audit Questions\n\n"
        "- Can you state every hypothesis and construct a counterexample when one is dropped?\n"
    )


async def generate_math_drill_pack(
    *,
    router: ModelRouter,
    rag: BookRAGStore,
    store: StateStore,
    session_id: str,
    unit_id: str | None,
    topic_slug: str,
    title: str,
    domain: str,
    reading_range: str = "",
    primary_resource_title: str = "",
    purpose_link: str = "",
    competency_benchmark: str = "",
    force_regenerate: bool = False,
) -> tuple[Path, list[dict[str, Any]]]:
    """Retrieve book passages, synthesize a Quality-Gated Textbook Manual + 4–8 SymPy-verified exercises with Socratic hints, and cache per unit_id."""
    if unit_id and not force_regenerate:
        cached = store.get_study_pack(unit_id)
        if (
            cached
            and not cached.get("is_fallback")
            and len(str(cached.get("manual_md") or "").split()) >= 1200
            and len(cached.get("exercises") or []) >= 4
        ):
            verified_exercises = _verify_generated_exercises(cached.get("exercises") or [])
            if len(verified_exercises) >= 4:
                reading_pack_md = str(cached["manual_md"])
                save_session_exercises(store, session_id, verified_exercises)
                sdir = store.session_dir(session_id)
                brief_path = sdir / "01_learner_brief.md"
                assert_outside_vault(brief_path, store.obsidian_vault_path)
                atomic_write_text(brief_path, reading_pack_md)
                write_learner_brief(
                    vault_path=store.obsidian_vault_path,
                    mode="curriculum",
                    topic_slug=topic_slug,
                    title=title,
                    session_id=session_id,
                    brief_md=reading_pack_md,
                    epistemology_class="formal_procedural",
                    track="math_drill",
                )
                return brief_path, verified_exercises

    depth_budget = compute_ideal_content_budget(
        {
            "unit_id": unit_id,
            "title": title,
            "domain": domain,
            "reading_range": reading_range,
            "purpose_link": purpose_link,
            "competency_benchmark": competency_benchmark,
        },
        track="math_drill",
        title=title,
        domain=domain,
        store=store,
        rag=rag,
    )

    # Leg 1: Direct primary book + TOC section lookup from catalog.sqlite with adaptive page budget
    book_hits: list[dict[str, Any]] = []
    try:
        book_hits = rag.retrieve_book_range_passages(
            primary_resource_title=primary_resource_title,
            reading_range=reading_range,
            topic=title,
            max_pages=depth_budget.sqlite_page_budget,
        )
    except Exception:
        book_hits = []

    deep_compendium_md, deep_sources_meta = retrieve_deep_sqlite_textbook_compendium(
        store.sqlite_path,
        title=title,
        domain=domain,
        primary_resource_title=primary_resource_title,
        reading_range=reading_range,
        page_budget=depth_budget.sqlite_page_budget,
    )

    # Leg 2: Unfiltered hybrid Vector + FTS retrieval across the library with adaptive top-K
    q1 = f"{title} {reading_range}".strip()
    q2 = f"{title} definitions theorems proofs derivations worked examples edge cases".strip()
    rag_hits: list[dict[str, Any]] = []
    try:
        r1, r2 = await asyncio.gather(
            rag.hybrid_retrieve_and_expand(
                router,
                q1,
                table_target="books",
                domains=None,
                top_k=max(10, depth_budget.lancedb_top_k // 2),
                expand_margin=depth_budget.lancedb_expand_margin,
                priority=1,
            ),
            rag.hybrid_retrieve_and_expand(
                router,
                q2,
                table_target="books",
                domains=None,
                top_k=max(8, depth_budget.lancedb_top_k // 2),
                expand_margin=max(2, depth_budget.lancedb_expand_margin - 1),
                priority=1,
            ),
            return_exceptions=True,
        )
        if isinstance(r1, list):
            rag_hits.extend(r1)
        if isinstance(r2, list):
            rag_hits.extend(r2)
    except Exception:
        rag_hits = []

    # Merge Leg 1 (first priority) + deduplicated Leg 2 passages
    seen_pids: set[str] = set()
    all_hits: list[dict[str, Any]] = []
    for h in book_hits + rag_hits:
        pid = str(h.get("parent_id") or "")
        if pid and pid in seen_pids:
            continue
        if pid:
            seen_pids.add(pid)
        all_hits.append(h)

    corpus_parts: list[str] = []
    for h in all_hits:
        md_chunk = h.get("expanded_markdown", "")
        if not md_chunk:
            continue
        btitle = h.get("book_title") or h.get("book_id") or "Reference"
        p_start = h.get("page_start", 1)
        p_end = h.get("page_end", p_start)
        page_lbl = f"p. {p_start}" if p_start == p_end else f"pp. {p_start}-{p_end}"
        corpus_parts.append(f"[SOURCE: {btitle}, {page_lbl}]\n{md_chunk}")

    if deep_compendium_md and len(corpus_parts) < 6:
        corpus_parts.append(deep_compendium_md)
    effective_rag_sources = len(corpus_parts) + len(deep_sources_meta)
    corpus_md = slice_markdown_safely("\n\n---\n\n".join(corpus_parts), max_chars=75000)
    sources_meta: list[dict[str, Any]] = [
        {
            "book_id": h.get("book_id", ""),
            "book_title": h.get("book_title", h.get("book_id", "")),
            "page_start": h.get("page_start", 1),
            "page_end": h.get("page_end", 1),
        }
        for h in all_hits[:12]
    ]

    # Stage 1: Dedicated comprehensive Textbook Manual (plain Markdown, high token budget)
    manual_prompt = STAGE1_MANUAL_PROMPT.format(
        unit_id=unit_id or topic_slug,
        title=title,
        domain=domain,
        primary_resource=primary_resource_title or "Canonical Foundations",
        reading_range=reading_range or "Core Unit",
        purpose_link=purpose_link or "Analytical & quantitative mastery",
        competency_benchmark=competency_benchmark or "Solve unseen synthesis problems closed-book",
        corpus_md=corpus_md or "(No local passages retrieved; write a rigorous, full-length textbook chapter from canonical foundations.)",
    )

    reading_pack_md = ""
    used_manual_fallback = False
    try:
        manual_resp = await router.dispatch_chat(
            task_type="turn0_synthesis",
            messages=[{"role": "user", "content": manual_prompt}],
            priority=1,
            temperature=0.25,
            max_tokens=14000,
            enable_thinking=True,
            reasoning_effort="medium",
        )
        reading_pack_md = strip_think_tags(manual_resp["choices"][0]["message"]["content"]).strip()
    except Exception:
        reading_pack_md = ""

    if len(reading_pack_md.split()) < 200:
        used_manual_fallback = True
        reading_pack_md = _build_track_a_fallback_manual(title, domain)

    # Programmatic Quality Gate + bounded surgical auto-expansion (max 2 passes)
    reading_pack_md, quality_report = validate_knowledge_pack(
        reading_pack_md,
        track="track_a",
        rag_source_count=effective_rag_sources,
    )
    if not used_manual_fallback and not quality_report.passed:
        reading_pack_md, quality_report = await expand_shallow_sections(
            router=router,
            md=reading_pack_md,
            report=quality_report,
            title=title,
            domain_or_epistemology=domain,
            corpus_md=corpus_md,
            rag_source_count=effective_rag_sources,
            max_passes=2,
        )

    # Stage 2: Escalating 4–8 SymPy-verified Problem Set with 3-tier zero-leak Socratic hints
    verified_exercises, used_ex_fallback = await generate_problem_set(
        router=router,
        title=title,
        domain=domain,
        manual_md=reading_pack_md,
        corpus_md=corpus_md,
        reading_range=reading_range,
        purpose_link=purpose_link,
        competency_benchmark=competency_benchmark,
        min_problems=4,
        target_problems=6,
        max_problems=8,
        max_retries=2,
    )

    used_any_fallback = used_manual_fallback or used_ex_fallback
    quality_report.is_fallback = used_any_fallback

    save_session_exercises(store, session_id, verified_exercises)

    sdir = store.session_dir(session_id)
    brief_path = sdir / "01_learner_brief.md"
    quality_path = sdir / "quality_gate_report.json"
    for p in (brief_path, quality_path):
        assert_outside_vault(p, store.obsidian_vault_path)
    atomic_write_text(brief_path, reading_pack_md)
    atomic_write_text(quality_path, json.dumps(quality_report.to_summary_dict(), indent=2, ensure_ascii=False))

    if unit_id and _validate_study_pack_for_cache(
        reading_pack_md,
        verified_exercises,
        used_any_fallback,
        rag_source_count=effective_rag_sources,
    ):
        sources_with_quality = list(sources_meta) + [quality_report.to_summary_dict()]
        await store.save_study_pack(
            unit_id=unit_id,
            track="math_drill",
            title=title,
            manual_md=reading_pack_md,
            exercises=verified_exercises,
            sources=sources_with_quality,
            prompt_version="v4",
            rag_source_count=effective_rag_sources,
            is_fallback=False,
        )

    write_learner_brief(
        vault_path=store.obsidian_vault_path,
        mode="curriculum",
        topic_slug=topic_slug,
        title=title,
        session_id=session_id,
        brief_md=reading_pack_md,
        epistemology_class="formal_procedural",
        track="math_drill",
    )

    return brief_path, verified_exercises


async def transcribe_handwritten_work(
    router: ModelRouter,
    handwritten_image_b64: str,
    *,
    prompt_md: str = "",
    free_symbols: list[str] | None = None,
    answer_type: str = "symbolic",
) -> tuple[str, str]:
    """Validate (<=5MB, JPEG/PNG/WebP) and transcribe handwritten math via Super-VL 120B."""
    raw_b64 = _DATA_URI_RE.sub("", (handwritten_image_b64 or "").strip())
    if not raw_b64:
        raise ValueError("Empty handwritten image payload.")
    try:
        img_bytes = base64.b64decode(raw_b64, validate=True)
    except Exception as exc:
        raise ValueError(f"Invalid base64 image payload: {exc}") from exc

    if len(img_bytes) > MAX_IMAGE_BYTES:
        raise ValueError(f"Image exceeds 5 MB limit ({len(img_bytes)} bytes).")

    try:
        with Image.open(io.BytesIO(img_bytes)) as img:
            fmt = (img.format or "").upper()
    except Exception as exc:
        raise ValueError(f"Unreadable image file: {exc}") from exc

    if fmt not in _ALLOWED_IMAGE_FORMATS:
        raise ValueError(f"Unsupported image format {fmt!r}; allowed: JPEG, PNG, WebP.")

    mime = _ALLOWED_IMAGE_FORMATS[fmt]
    data_url = f"data:{mime};base64,{raw_b64}"
    ocr_prompt = VISION_OCR_PROMPT.format(
        prompt_md=prompt_md or "(General handwritten mathematical work)",
        free_symbols=", ".join(free_symbols or []) or "x, y",
        answer_type=answer_type or "symbolic",
    )
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": ocr_prompt},
                {"type": "image_url", "image_url": {"url": data_url}},
            ],
        }
    ]
    resp = await router.dispatch_chat(
        task_type="tutor_turn",
        messages=messages,
        priority=1,
        temperature=0.1,
        max_tokens=1000,
        enable_thinking=False,
        reasoning_effort="low",
    )
    parsed = parse_llm_json(resp["choices"][0]["message"]["content"])
    if not isinstance(parsed, dict):
        return "", ""
    steps = str(parsed.get("steps_markdown") or parsed.get("steps_text") or "").strip()
    ans = str(parsed.get("answer_sympy") or parsed.get("answer_expr") or "").strip()
    return steps, ans


async def transcribe_handwritten_pages(
    router: ModelRouter,
    images_b64: list[str],
    *,
    prompt_md: str = "",
    free_symbols: list[str] | None = None,
    answer_type: str = "symbolic",
) -> tuple[str, str]:
    """Transcribe 1..6 ordered handwritten note pages into combined steps_markdown and final answer_sympy."""
    cleaned = [img for img in (images_b64 or []) if (img or "").strip()]
    if not cleaned:
        raise ValueError("No handwritten images provided.")
    if len(cleaned) > 6:
        raise ValueError("Maximum 6 handwritten pages allowed per transcription.")

    results = await asyncio.gather(
        *(
            transcribe_handwritten_work(
                router,
                img_b64,
                prompt_md=prompt_md,
                free_symbols=free_symbols,
                answer_type=answer_type,
            )
            for img_b64 in cleaned
        )
    )
    all_steps: list[str] = []
    final_ans = ""
    for idx, (steps, ans) in enumerate(results, start=1):
        if steps:
            all_steps.append(f"[Page {idx}]\n{steps}" if len(cleaned) > 1 else steps)
        if ans and ans.strip():
            final_ans = ans.strip()
    return "\n\n".join(all_steps).strip(), final_ans


def _classify_math_failure_mode(
    student_answer: str,
    steps_text: str,
    sympy_detail: str,
) -> ErrorCategory:
    s_ans = (student_answer or "").strip()
    if s_ans.endswith("?") and len(s_ans.split()) >= 4:
        return "clarifying_question"
    if "Unsafe or invalid expression" in sympy_detail or "Empty student expression" in sympy_detail:
        return "syntax_or_ocr_ambiguity"
    if not steps_text.strip():
        return "steps_missing"
    return "conceptual_error"


async def diagnose_broken_step(
    router: ModelRouter,
    *,
    exercise: dict[str, Any],
    student_answer: str,
    steps_text: str,
    sympy_detail: str,
    attempt_num: int,
) -> str:
    """Use Krishna's adaptive 2nd-person Socratic structure without force-fitting error diagnoses."""
    canonical = str(exercise.get("canonical_answer") or "")
    failure_mode = _classify_math_failure_mode(student_answer, steps_text, sympy_detail)

    prompt = (
        f"{KRISHNA_ADAPTIVE_DIAGNOSIS_PROMPT}\n\n"
        f"failure_mode: {failure_mode}\n"
        f"Problem: {exercise.get('prompt_md', '')}\n"
        f"Student Answer: {student_answer}\n"
        f"Student Steps: {steps_text or '(not provided)'}\n"
        f"SymPy Check: {sympy_detail}\n"
        f"Canonical Key (WITHHOLD FROM LEARNER): {canonical}\n"
    )
    try:
        resp = await router.dispatch_chat(
            task_type="tutor_turn",
            messages=[{"role": "user", "content": prompt}],
            priority=1,
            temperature=0.2,
            max_tokens=380,
            enable_thinking=False,
            reasoning_effort="low",
        )
        diag = strip_think_tags(resp["choices"][0]["message"]["content"]).strip()
    except Exception:
        if failure_mode in ("syntax_or_ocr_ambiguity", "steps_missing"):
            diag = (
                f"**DIAGNOSIS:** Your expression could not be verified ({sympy_detail}).\n"
                "**THE SHARP QUESTION:** Can you write out your intermediate steps and clarify the exact algebraic form?"
            )
        else:
            diag = (
                f"**DIAGNOSIS:** Your expression does not match the required invariant ({sympy_detail}).\n"
                "**WHY IT'S WRONG:** An algebraic sign, factor, or domain boundary was dropped.\n"
                "**WHAT TO EXAMINE INSTEAD:** Re-check each transformation against the governing axiom and domain restrictions.\n"
                "**THE SHARP QUESTION:** Which specific step in your derivation changes the sign or drops a boundary condition?"
            )

    # Hard leak guard on Attempt 1 (handles atomic short answers, "6x + 4", "**"/"^", and KaTeX spans)
    if attempt_num < 2 and canonical:
        is_atomic_short = len(canonical) <= 2 and re.fullmatch(r"-?[A-Za-z0-9]+", canonical) is not None
        if is_atomic_short:
            diag = re.sub(
                _ANSWER_LEAD_RE_TMPL.format(pat=re.escape(canonical)),
                "[redacted]",
                diag,
                flags=re.IGNORECASE,
            )
        else:
            diag = re.sub(
                rf"(?<![A-Za-z0-9_]){re.escape(canonical)}(?![A-Za-z0-9_])",
                "[redacted]",
                diag,
                flags=re.IGNORECASE,
            )
            no_op = re.sub(r"\s*", "", canonical.replace("**", "").replace("*", ""))
            if len(no_op) >= 3:
                flex_pat = r"\s*(?:\*\*|\*|\^)?\s*".join(re.escape(ch) for ch in no_op)
                diag = re.sub(flex_pat, "[redacted]", diag, flags=re.IGNORECASE)

        ex_vars = exercise.get("variables") or {}
        ex_syms = exercise.get("free_symbols") or []
        ex_type = str(exercise.get("answer_type") or "symbolic")

        def _redact_leaking_span(m: re.Match[str]) -> str:
            if _hint_leaks_answer(
                m.group(0),
                canonical,
                variables=ex_vars,
                free_symbols=ex_syms,
                answer_type=ex_type,
            ):
                return "[redacted]"
            return m.group(0)

        diag = _MATH_SPAN_RE.sub(_redact_leaking_span, diag)
    return diag


_SESSION_MATH_LOCKS: dict[str, asyncio.Lock] = {}


def _get_math_lock(session_id: str) -> asyncio.Lock:
    lock = _SESSION_MATH_LOCKS.get(session_id)
    if lock is None:
        lock = asyncio.Lock()
        _SESSION_MATH_LOCKS[session_id] = lock
    return lock


async def request_exercise_hint(
    *,
    store: StateStore,
    sess: SessionState,
    exercise_id: str,
    hint_level: int | None = None,
) -> dict[str, Any]:
    """Unlock the next (or requested) zero-leak Socratic hint for an exercise, gated sequentially."""
    async with _get_math_lock(sess.session_id):
        exercises = load_session_exercises(store, sess.session_id)
        target_idx = next((i for i, e in enumerate(exercises) if e.get("exercise_id") == exercise_id), None)
        if target_idx is None:
            raise KeyError(f"Exercise {exercise_id!r} not found in session {sess.session_id}")

        ex = exercises[target_idx]
        raw_ladder = ex.get("socratic_hint_ladder")
        hints = ex.get("socratic_hints") if isinstance(ex.get("socratic_hints"), list) else []
        if isinstance(raw_ladder, list) and len(raw_ladder) >= len(hints):
            hints = [str(s.get("text") or "") for s in raw_ladder if isinstance(s, dict) and str(s.get("text") or "").strip()]
        if not hints:
            tier = _infer_difficulty_tier(ex.get("difficulty_tier"), str(ex.get("kind") or "computational"), target_idx)
            hints = _default_socratic_hints(tier, str(ex.get("concept_tag") or ""))
            ex["socratic_hints"] = hints

        current_unlocked = max(0, min(len(hints), int(ex.get("hints_unlocked") or 0)))
        if hint_level is None:
            target_level = min(len(hints), current_unlocked + 1)
        else:
            if hint_level < 1 or hint_level > len(hints):
                raise ValueError(f"hint_level must be between 1 and {len(hints)}")
            # Sequential gating: cannot skip ahead more than 1 level at a time
            target_level = min(hint_level, current_unlocked + 1)

        if target_level > current_unlocked:
            ex["hints_unlocked"] = target_level
            exercises[target_idx] = ex
            save_session_exercises(store, sess.session_id, exercises)

        unlocked_count = int(ex.get("hints_unlocked") or target_level)
        return {
            "exercise_id": exercise_id,
            "hint_level": target_level,
            "hint_text": hints[target_level - 1],
            "hints_unlocked": unlocked_count,
            "available_hint_count": len(hints),
            "unlocked_hints": list(hints[:unlocked_count]),
        }


async def submit_math_exercise(
    *,
    router: ModelRouter,
    store: StateStore,
    sess: SessionState,
    exercise_id: str,
    answer_expr: str = "",
    steps_text: str = "",
    handwritten_image_b64: str | None = None,
) -> dict[str, Any]:
    """Verify a learner's math drill submission via Vision OCR (optional) + SymPy."""
    async with _get_math_lock(sess.session_id):
        return await _submit_math_exercise_locked(
            router=router,
            store=store,
            sess=sess,
            exercise_id=exercise_id,
            answer_expr=answer_expr,
            steps_text=steps_text,
            handwritten_image_b64=handwritten_image_b64,
        )


async def _submit_math_exercise_locked(
    *,
    router: ModelRouter,
    store: StateStore,
    sess: SessionState,
    exercise_id: str,
    answer_expr: str = "",
    steps_text: str = "",
    handwritten_image_b64: str | None = None,
) -> dict[str, Any]:
    """Locked implementation of submit_math_exercise."""
    exercises = load_session_exercises(store, sess.session_id)
    target_idx = next((i for i, e in enumerate(exercises) if e.get("exercise_id") == exercise_id), None)
    if target_idx is None:
        raise KeyError(f"Exercise {exercise_id!r} not found in session {sess.session_id}")

    ex = exercises[target_idx]
    transcribed_answer = ""
    transcribed_steps = ""
    if handwritten_image_b64:
        transcribed_steps, transcribed_answer = await transcribe_handwritten_work(
            router,
            handwritten_image_b64,
            prompt_md=str(ex.get("prompt_md") or ""),
            free_symbols=ex.get("free_symbols") or [],
            answer_type=str(ex.get("answer_type") or "symbolic"),
        )
        if not answer_expr.strip() and transcribed_answer:
            answer_expr = transcribed_answer
        if not steps_text.strip() and transcribed_steps:
            steps_text = transcribed_steps

    if not answer_expr.strip() and not steps_text.strip():
        return {
            "exercise_id": exercise_id,
            "passed": False,
            "sympy_detail": "No legible expression was provided or transcribed.",
            "attempts": int(ex.get("attempts") or 0),
            "solved": bool(ex.get("solved")),
            "all_solved": all(bool(e.get("solved")) for e in exercises),
            "diagnosis": (
                "**DIAGNOSIS:** No legible final expression could be read from your submission.\n"
                "**THE SHARP QUESTION:** Can you enter your final expression explicitly or upload a clearer photo?"
            ),
            "error_category": "syntax_or_ocr_ambiguity",
            "next_hint": None,
            "hints_unlocked": int(ex.get("hints_unlocked") or 0),
            "transcribed_answer_expr": transcribed_answer,
            "transcribed_steps_text": transcribed_steps,
            "unlocked_solution": (
                {"canonical_answer": ex["canonical_answer"], "step_by_step_key": ex["step_by_step_key"]}
                if (ex.get("solved") or int(ex.get("attempts") or 0) >= 2)
                else None
            ),
        }

    passed, sympy_detail = verify_math_equivalence(
        answer_expr,
        ex["canonical_answer"],
        variables=ex.get("variables") or {},
        free_symbols=ex.get("free_symbols") or [],
        answer_type=ex.get("answer_type") or "symbolic",
        tolerance=1e-4,
    )

    if not ex.get("solved"):
        ex["attempts"] = int(ex.get("attempts") or 0) + 1
    ex["last_student_answer"] = answer_expr

    diagnosis = ""
    error_category: ErrorCategory = "none"
    next_hint: str | None = None
    all_hints = ex.get("socratic_hints") if isinstance(ex.get("socratic_hints"), list) else []

    if passed:
        ex["solved"] = True
        ex["last_diagnosis"] = ""
    else:
        error_category = _classify_math_failure_mode(answer_expr, steps_text, sympy_detail)
        diagnosis = await diagnose_broken_step(
            router,
            exercise=ex,
            student_answer=answer_expr,
            steps_text=steps_text,
            sympy_detail=sympy_detail,
            attempt_num=int(ex["attempts"]),
        )
        ex["last_diagnosis"] = diagnosis
        # Auto-unlock Level 1 zero-leak Socratic hint on first failed attempt if none unlocked yet
        cur_unlocked = int(ex.get("hints_unlocked") or 0)
        if all_hints and cur_unlocked < len(all_hints):
            new_unlocked = min(len(all_hints), max(cur_unlocked, int(ex["attempts"])))
            ex["hints_unlocked"] = new_unlocked
            next_hint = all_hints[new_unlocked - 1]

    exercises[target_idx] = ex
    save_session_exercises(store, sess.session_id, exercises)

    all_solved = all(bool(e.get("solved")) for e in exercises)
    if all_solved:
        fresh_sess = store.get_session(sess.session_id) or sess
        if fresh_sess.state != "completed":
            fresh_sess.state = "completed"
            fresh_sess.phase = Phase.COMPLETED
            fresh_sess.active_job_id = None
            await store.save_session(fresh_sess)
            sess.state = fresh_sess.state
            sess.phase = fresh_sess.phase
            sess.version = fresh_sess.version
            sess.active_job_id = None

            if fresh_sess.unit_id:
                await store.mark_unit_status(fresh_sess.unit_id, "completed")

        write_math_drill_log(
            vault_path=store.obsidian_vault_path,
            session_id=sess.session_id,
            topic_slug=sess.topic_slug,
            title=sess.title,
            exercises=exercises,
        )
        update_dashboard_home(store.obsidian_vault_path, store)

    unlocked_solution = None
    if ex["solved"] or int(ex["attempts"]) >= 2:
        unlocked_solution = {
            "canonical_answer": ex["canonical_answer"],
            "step_by_step_key": ex["step_by_step_key"],
        }

    safe_sympy_detail = (
        sympy_detail
        if (passed or int(ex["attempts"]) >= 2 or sympy_detail.lower().startswith(("unsafe or invalid", "verification error")))
        else "Submitted expression did not match the canonical solution."
    )
    rubric_scorecard = build_five_dimension_rubric_scorecard(
        track="math_drill",
        passed=passed,
        raw_score_0_to_1=1.0 if passed else (0.55 if error_category in ("sign_or_factor_error", "arithmetic_slip") else 0.25),
        error_category=error_category,
        learner_submission=f"{answer_expr}\n{steps_text}".strip(),
        feedback_summary=diagnosis,
    )
    return {
        "exercise_id": exercise_id,
        "passed": passed,
        "sympy_detail": safe_sympy_detail,
        "attempts": int(ex["attempts"]),
        "solved": bool(ex["solved"]),
        "all_solved": all_solved,
        "diagnosis": diagnosis,
        "error_category": error_category,
        "next_hint": next_hint,
        "hints_unlocked": int(ex.get("hints_unlocked") or 0),
        "transcribed_answer_expr": transcribed_answer,
        "transcribed_steps_text": transcribed_steps,
        "unlocked_solution": unlocked_solution,
        "rubric_scorecard": rubric_scorecard,
    }


ADDITIONAL_PROBLEMS_PROMPT = r"""Generate {count} brand-new, non-repeating, SymPy-verifiable mathematical exercises for the unit below.
Every new exercise MUST test a distinct sub-concept or algebraic/geometric twist from the section and MUST NOT duplicate any existing exercise prompt or canonical answer listed below.

### Unit Specification
- **Title:** {title}
- **Domain:** {domain}
- **Section Focus:** {section_focus}
- **Reading Range:** {reading_range}
- **Competency Benchmark:** {competency_benchmark}

### Already Existing Exercises (DO NOT DUPLICATE THESE PROMPTS OR CANONICAL ANSWERS)
{existing_summary}

### Reference Textbook Passages
{corpus_md}

### Required Output Schema (Strict JSON Object)
Return a single JSON object with key `"exercises"` containing {count} objects across `"foundational"`, `"computational"`, `"trap_edge_case"`, and `"synthesis"`:
{{
  "exercises": [
    {{
      "exercise_id": "ex_{start_idx}",
      "difficulty_tier": "foundational | computational | trap_edge_case | synthesis",
      "kind": "computational | derivation | edge_case",
      "concept_tag": "snake_case_concept_name",
      "common_trap": "1-sentence description of the specific sign, factor, or domain trap tested",
      "prompt_md": "Full problem statement in KaTeX ($...$ / $$...$$) specifying exact variables and answer format",
      "answer_type": "numeric | symbolic | interval | set",
      "variables": {{}},
      "free_symbols": ["x"],
      "canonical_answer": "Valid SymPy expression or exact rational/integer",
      "step_by_step_key": "Complete 3-5 sentence step-by-step derivation proving the canonical_answer",
      "socratic_hints": [
        "Rung 1 zero-leak structural question",
        "Rung 2 zero-leak intermediate setup hint",
        "Rung 3 zero-leak verification hint (never stating canonical_answer)"
      ]
    }}
  ]
}}
"""


def _build_deterministic_extra_exercises(
    title: str,
    existing_exercises: list[dict[str, Any]],
    count: int = 4,
) -> list[dict[str, Any]]:
    """Deterministic SymPy-verified expansion bank covering Algebra, Calculus, Coordinate Geometry, Trig, AP, and Probability."""
    start_idx = len(existing_exercises) + 1
    existing_prompts = {str(e.get("prompt_md") or "").strip().lower() for e in existing_exercises}
    existing_answers = {str(e.get("canonical_answer") or "").strip().lower() for e in existing_exercises}

    bank: list[dict[str, Any]] = [
        {
            "difficulty_tier": "foundational",
            "kind": "computational",
            "concept_tag": "quadratic_discriminant_regime",
            "common_trap": "Forgetting that equal real roots require the discriminant D = b^2 - 4ac to vanish identically, or dropping the positive root parameter.",
            "prompt_md": "Find the positive value of $k$ for which the quadratic equation $2x^2 + kx + 8 = 0$ has two equal (coincident) real roots.",
            "answer_type": "numeric",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "8",
            "step_by_step_key": "For coincident real roots, the discriminant D = b^2 - 4ac = k^2 - 4(2)(8) = k^2 - 64 must equal 0. Solving k^2 = 64 gives k = 8 or k = -8; selecting the positive parameter yields k = 8.",
            "socratic_hints": [
                "What condition on the discriminant D = b^2 - 4ac characterizes a quadratic equation with two equal real roots?",
                "Substitute a = 2, b = k, and c = 8 into b^2 - 4ac = 0 and solve the resulting equation for k^2.",
                "Take the positive square root as requested by the problem statement.",
            ],
        },
        {
            "difficulty_tier": "computational",
            "kind": "computational",
            "concept_tag": "vieta_symmetric_sum_squares",
            "common_trap": "Writing alpha^2 + beta^2 as (alpha + beta)^2 without subtracting 2*alpha*beta, or misapplying the negative sign in -b/a.",
            "prompt_md": "If $\alpha$ and $\beta$ are the zeroes of the quadratic polynomial $p(x) = x^2 - 7x + 10$, compute the exact value of $\alpha^2 + \beta^2$ using Vieta's root-coefficient identities.",
            "answer_type": "numeric",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "29",
            "step_by_step_key": "By Vieta's formulas for x^2 - 7x + 10, alpha + beta = 7 and alpha*beta = 10. Using the symmetric identity alpha^2 + beta^2 = (alpha + beta)^2 - 2*alpha*beta = 7^2 - 2(10) = 49 - 20 = 29.",
            "socratic_hints": [
                "How can you express alpha + beta and alpha * beta directly from the coefficients of x^2 - 7x + 10?",
                "Rewrite alpha^2 + beta^2 in terms of the elementary symmetric polynomials (alpha + beta) and (alpha * beta).",
                "Substitute alpha + beta = 7 and alpha * beta = 10 into (alpha + beta)^2 - 2*alpha*beta.",
            ],
        },
        {
            "difficulty_tier": "trap_edge_case",
            "kind": "edge_case",
            "concept_tag": "arithmetic_progression_nth_from_sum",
            "common_trap": "Confusing the partial sum S_n with the nth term a_n instead of computing the first difference a_n = S_n - S_{n-1}.",
            "prompt_md": "The sum of the first $n$ terms of an Arithmetic Progression is given by $S_n = 3n^2 + 5n$. Derive the closed-form expression for the $n$-th term $a_n$ in terms of `n`.",
            "answer_type": "symbolic",
            "variables": {},
            "free_symbols": ["n"],
            "canonical_answer": "6*n + 2",
            "step_by_step_key": "For n >= 1, the n-th term is recovered via the backward difference a_n = S_n - S_{n-1} = (3n^2 + 5n) - [3(n-1)^2 + 5(n-1)] = 3n^2 + 5n - (3n^2 - 6n + 3 + 5n - 5) = 6n + 2.",
            "socratic_hints": [
                "How is the individual term a_n related to the cumulative partial sums S_n and S_{n-1}?",
                "Write out S_{n-1} by substituting (n - 1) carefully for every n in 3n^2 + 5n.",
                "Expand 3(n - 1)^2 + 5(n - 1) and subtract it term-by-term from 3n^2 + 5n.",
            ],
        },
        {
            "difficulty_tier": "synthesis",
            "kind": "derivation",
            "concept_tag": "coordinate_section_centroid_metric",
            "common_trap": "Dividing by 2 instead of m1 + m2 in the internal section formula, or swapping the cross-weights m1*x2 + m2*x1.",
            "prompt_md": "Find the Euclidean distance from the origin $(0,0)$ to the point $P(x,y)$ that divides the line segment joining $A(1, 3)$ and $B(4, 6)$ internally in the ratio $2 : 1$.",
            "answer_type": "numeric",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "sqrt(34)",
            "step_by_step_key": "By the internal section formula with m1:m2 = 2:1, P_x = (2*4 + 1*1)/(2+1) = 9/3 = 3 and P_y = (2*6 + 1*3)/(2+1) = 15/3 = 5, so P = (3, 5). Its distance from the origin is sqrt(3^2 + 5^2) = sqrt(9 + 25) = sqrt(34).",
            "socratic_hints": [
                "Apply the internal section formula ((m1*x2 + m2*x1)/(m1 + m2), (m1*y2 + m2*y1)/(m1 + m2)) with m1 = 2 and m2 = 1.",
                "Verify the coordinates of the dividing point P(x, y) before computing distance.",
                "Use the Euclidean distance formula sqrt(x^2 + y^2) from (0, 0) to P.",
            ],
        },
        {
            "difficulty_tier": "computational",
            "kind": "computational",
            "concept_tag": "trigonometric_pythagorean_sec_tan",
            "common_trap": "Adding sec^2(x) + tan^2(x) instead of using the conjugate identity sec^2(x) - tan^2(x) = 1.",
            "prompt_md": "Given that $\sec\theta + \tan\theta = 4$ for an acute angle $\theta$, compute the exact rational value of $\sec\theta$.",
            "answer_type": "numeric",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "17/8",
            "step_by_step_key": "From the Pythagorean identity sec^2(theta) - tan^2(theta) = 1, factor as (sec(theta) - tan(theta))(sec(theta) + tan(theta)) = 1, which gives sec(theta) - tan(theta) = 1/4. Adding this to sec(theta) + tan(theta) = 4 yields 2*sec(theta) = 4 + 1/4 = 17/4, so sec(theta) = 17/8.",
            "socratic_hints": [
                "Which Pythagorean trigonometric identity connects sec^2(theta) and tan^2(theta)?",
                "Factor sec^2(theta) - tan^2(theta) = 1 as a difference of squares to find the exact value of sec(theta) - tan(theta).",
                "Add the equations for (sec(theta) + tan(theta)) and (sec(theta) - tan(theta)) and divide by 2.",
            ],
        },
        {
            "difficulty_tier": "synthesis",
            "kind": "derivation",
            "concept_tag": "tangent_circle_chord_length",
            "common_trap": "Applying the Pythagorean theorem with the radius as the hypotenuse instead of the center-to-external-point distance.",
            "prompt_md": "From an external point $P$ at distance $13\text{ cm}$ from the center $O$ of a circle of radius $5\text{ cm}$, a tangent $PT$ is drawn to the circle. Compute the exact length of the tangent segment $PT$ in cm.",
            "answer_type": "numeric",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "12",
            "step_by_step_key": "By the Radius-Tangent Orthogonality Theorem, the radius OT = 5 cm is perpendicular to the tangent PT at the point of contact T, making triangle OTP right-angled at T with hypotenuse OP = 13 cm. Thus PT = sqrt(OP^2 - OT^2) = sqrt(13^2 - 5^2) = sqrt(169 - 25) = 12.",
            "socratic_hints": [
                "What angle does the radius OT make with the tangent line PT at the point of contact T?",
                "In right triangle OTP, identify which segment is the hypotenuse and which segments are the legs.",
                "Apply the Pythagorean theorem PT = sqrt(OP^2 - OT^2) with OP = 13 and OT = 5.",
            ],
        },
        {
            "difficulty_tier": "trap_edge_case",
            "kind": "edge_case",
            "concept_tag": "probability_complement_two_dice",
            "common_trap": "Counting unordered pairs of dice instead of all 36 ordered outcomes in the sample space Omega = {1..6}^2.",
            "prompt_md": "Two fair six-sided dice are rolled simultaneously. Compute the exact probability that the sum of the two faces is strictly greater than $9$.",
            "answer_type": "numeric",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "1/6",
            "step_by_step_key": "The ordered sample space has 6 * 6 = 36 equally likely outcomes. Sums strictly greater than 9 are 10 {(4,6),(5,5),(6,4)} (3 outcomes), 11 {(5,6),(6,5)} (2 outcomes), and 12 {(6,6)} (1 outcome), giving 3 + 2 + 1 = 6 favorable outcomes. Thus P(sum > 9) = 6/36 = 1/6.",
            "socratic_hints": [
                "How many ordered pairs (d1, d2) exist in the sample space when rolling two distinct fair six-sided dice?",
                "List the ordered pairs that produce a sum of 10, 11, or 12.",
                "Divide the total number of favorable ordered pairs by 36 and reduce the fraction.",
            ],
        },
        {
            "difficulty_tier": "synthesis",
            "kind": "derivation",
            "concept_tag": "calculus_marginal_convex_optimum",
            "common_trap": "Setting the objective function equal to zero instead of its first derivative, or failing to check the second-order condition.",
            "prompt_md": "Find the value of $x$ that minimizes the convex cost function $C(x) = 2x^2 - 12x + 25$ over $\mathbb{R}$.",
            "answer_type": "numeric",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "3",
            "step_by_step_key": "Differentiating C(x) = 2x^2 - 12x + 25 with respect to x gives C'(x) = 4x - 12. Setting C'(x) = 0 yields 4x = 12, so x = 3; since C''(x) = 4 > 0, x = 3 is the unique global minimizer.",
            "socratic_hints": [
                "Compute the first derivative C'(x) of the quadratic objective function.",
                "Set the first-order condition C'(x) = 0 and solve for the stationary point x.",
                "Confirm it is a minimum by checking the sign of the second derivative C''(x) or completing the square.",
            ],
        },
    ]

    out: list[dict[str, Any]] = []
    for item in bank:
        if len(out) >= count:
            break
        if (
            item["prompt_md"].strip().lower() in existing_prompts
            or item["canonical_answer"].strip().lower() in existing_answers
        ):
            continue
        ex = dict(item)
        ex["exercise_id"] = f"ex_{start_idx + len(out)}"
        ex["attempts"] = 0
        ex["solved"] = False
        ex["hints_unlocked"] = 0
        ex["last_student_answer"] = ""
        ex["last_diagnosis"] = ""
        out.append(ex)

    # If still fewer than count, synthesize parameterized polynomial/AP problems guaranteed unique
    while len(out) < count:
        k = start_idx + len(out)
        c1 = k + 2
        c2 = k + 5
        ex = {
            "exercise_id": f"ex_{k}",
            "difficulty_tier": TIER_ORDER[len(out) % len(TIER_ORDER)],
            "kind": "computational",
            "concept_tag": f"polynomial_factor_expansion_{k}",
            "common_trap": "Dropping the cross-term coefficient during binomial multiplication.",
            "prompt_md": f"For the quadratic polynomial $f(x) = (x - {c1})(x - {c2})$, compute the exact value of $f({c1 + c2})$.",
            "answer_type": "numeric",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": str(c1 * c2),
            "step_by_step_key": f"Substituting x = {c1 + c2} into f(x) = (x - {c1})(x - {c2}) yields ({c1 + c2} - {c1})({c1 + c2} - {c2}) = {c2} * {c1} = {c1 * c2}.",
            "socratic_hints": [
                f"Substitute x = {c1 + c2} directly into both factors (x - {c1}) and (x - {c2}).",
                "Simplify each parenthesized difference before multiplying.",
                f"Multiply the two resulting positive integers {c2} and {c1}.",
            ],
            "attempts": 0,
            "solved": False,
            "hints_unlocked": 0,
            "last_student_answer": "",
            "last_diagnosis": "",
        }
        out.append(ex)

    return out


async def generate_additional_math_exercises(
    *,
    router: ModelRouter,
    rag: BookRAGStore,
    store: StateStore,
    sess: SessionState,
    count: int = 4,
    section_focus: str = "",
) -> list[dict[str, Any]]:
    """Generate `count` additional non-repeating, SymPy-verified math exercises for an active Track 1 Math Drill session."""
    async with _get_math_lock(sess.session_id):
        existing = load_session_exercises(store, sess.session_id)
        start_idx = len(existing) + 1
        eff_count = max(1, min(8, int(count)))

        brief_md = ""
        if sess.brief_path and Path(sess.brief_path).is_file():
            brief_md = Path(sess.brief_path).read_text(encoding="utf-8")

        existing_summary = "\n".join(
            f"- {e.get('exercise_id')}: {str(e.get('prompt_md') or '')[:180]} (Answer: {e.get('canonical_answer')})"
            for e in existing
        ) or "(None yet)"

        prompt = ADDITIONAL_PROBLEMS_PROMPT.format(
            count=eff_count,
            start_idx=start_idx,
            title=sess.title,
            domain="Mathematics & Quantitative Prerequisites",
            section_focus=section_focus or "Full Section — Escalating Derivations, Edge Cases & Synthesis",
            reading_range=sess.topic_slug,
            competency_benchmark="Derive and solve unseen problems closed-book",
            existing_summary=existing_summary,
            corpus_md=slice_markdown_safely(brief_md, max_chars=22000) or sess.title,
        )

        new_verified: list[dict[str, Any]] = []
        worked_examples = _extract_worked_examples(brief_md)
        try:
            parsed = await call_ultra_json(
                router,
                prompt,
                temperature=0.35,
                max_tokens=4500,
                priority=1,
            )
            raw_list = parsed.get("exercises") if isinstance(parsed, dict) else []
            verified_candidates, _ = _verify_exercise_candidates(
                raw_list,
                worked_examples=worked_examples,
                existing_exercises=list(existing),
            )
            for cand in verified_candidates[:eff_count]:
                cand["exercise_id"] = f"ex_{start_idx + len(new_verified)}"
                cand["attempts"] = 0
                cand["solved"] = False
                cand["hints_unlocked"] = 0
                cand["last_student_answer"] = ""
                cand["last_diagnosis"] = ""
                new_verified.append(cand)
        except Exception:
            pass

        if len(new_verified) < eff_count:
            needed = eff_count - len(new_verified)
            fallbacks = _build_deterministic_extra_exercises(
                sess.title,
                existing + new_verified,
                count=needed,
            )
            for fb in fallbacks:
                fb["exercise_id"] = f"ex_{start_idx + len(new_verified)}"
                new_verified.append(fb)

        combined = existing + new_verified
        save_session_exercises(store, sess.session_id, combined)

        # If session was previously marked completed, re-open it to active so user can solve the new problems
        if sess.state == "completed":
            sess.state = "active"
            sess.phase = Phase.SPARRING
            await store.save_session(sess)

        # Also update the cached study_pack in SQLite so the expanded exercise list persists
        if sess.unit_id and brief_md:
            try:
                existing_pack = store.get_study_pack(sess.unit_id)
                await store.save_study_pack(
                    unit_id=sess.unit_id,
                    track="math_drill",
                    title=sess.title,
                    manual_md=brief_md,
                    exercises=combined,
                    sources=(existing_pack.get("sources") if existing_pack else []) or [],
                    prompt_version="v4_expanded",
                    rag_source_count=int((existing_pack or {}).get("rag_source_count") or 1),
                    is_fallback=False,
                )
            except Exception:
                pass

        return combined
