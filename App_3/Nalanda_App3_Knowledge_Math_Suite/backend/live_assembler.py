"""Live Assembler & Shared Knowledge-Pack Quality Gate: Dual-Leg Collision, Deep Dossier Synthesis, LaTeX/Citation/Neutrality Validation, and Surgical Auto-Expansion."""

from __future__ import annotations

import asyncio
import hashlib
import json
import re
from dataclasses import dataclass, field
from typing import Any, Literal
from urllib.parse import urlparse

from backend.nemotron_control_plane.cold_grader import seal_rubric
from backend.nemotron_control_plane.linter import _tokens_lower, check_sealed_blocklist
from backend.nemotron_control_plane.models import (
    AmmoSlice,
    PackManifest,
    SealedConceptBlocklist,
)
from backend.nemotron_control_plane.nim_proxy import parse_llm_json, strip_think_tags
from backend.nemotron_control_plane.router import ModelRouter
from backend.nemotron_control_plane.storage import StateStore, assert_outside_vault, atomic_write_text
from backend.rag_store import BookRAGStore, coalesce_page_spans, slice_markdown_safely

# ---------------------------------------------------------------------------
# Shared Knowledge Pack Quality-Gate Data Models & Specifications
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SectionSpec:
    slot: int
    canonical_heading: str
    match_keywords: tuple[str, ...]
    min_words: int
    require_table: bool = False
    min_display_math: int = 0
    min_examples: int = 0
    min_checklist_items: int = 0
    require_counterexample_markers: bool = False
    require_derivation_markers: bool = False
    forbid_verdict_ending: bool = False


@dataclass(frozen=True)
class TrackSpec:
    track: Literal["track_a", "track_b"]
    hard_min_words: int
    target_min_words: int
    target_max_words: int
    min_display_math_total: int
    min_citations_when_rag: int
    enforce_latex: bool
    enforce_anti_slop: bool
    enforce_neutrality: bool
    sections: tuple[SectionSpec, ...]


@dataclass
class SectionAudit:
    slot: int
    canonical_heading: str
    found_heading: str | None
    present: bool
    word_count: int
    min_words: int
    display_math_count: int = 0
    has_table: bool = False
    item_count: int = 0
    defects: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.present and len(self.defects) == 0


@dataclass
class QualityGateReport:
    track: Literal["track_a", "track_b"]
    passed: bool
    total_words: int
    hard_min_words: int
    target_min_words: int
    display_math_blocks: int
    inline_math_spans: int
    citation_count: int
    rag_source_count: int
    latex_normalized_count: int
    section_audits: list[SectionAudit] = field(default_factory=list)
    global_defects: list[str] = field(default_factory=list)
    anti_slop_hits: list[str] = field(default_factory=list)
    neutrality_hits: list[str] = field(default_factory=list)
    blocklist_hits: list[str] = field(default_factory=list)
    verdict_ending_hits: list[str] = field(default_factory=list)
    expansion_passes_used: int = 0
    is_fallback: bool = False

    @property
    def deficient_slots(self) -> list[int]:
        return [sa.slot for sa in self.section_audits if not sa.passed]

    @property
    def total_defect_count(self) -> int:
        return (
            len(self.global_defects)
            + len(self.anti_slop_hits)
            + len(self.neutrality_hits)
            + len(self.blocklist_hits)
            + len(self.verdict_ending_hits)
            + sum(len(sa.defects) for sa in self.section_audits)
        )

    def to_summary_dict(self) -> dict[str, Any]:
        return {
            "kind": "quality_gate_report",
            "track": self.track,
            "passed": self.passed,
            "is_fallback": self.is_fallback,
            "total_words": self.total_words,
            "hard_min_words": self.hard_min_words,
            "target_min_words": self.target_min_words,
            "display_math_blocks": self.display_math_blocks,
            "inline_math_spans": self.inline_math_spans,
            "citation_count": self.citation_count,
            "rag_source_count": self.rag_source_count,
            "latex_normalized_count": self.latex_normalized_count,
            "expansion_passes_used": self.expansion_passes_used,
            "deficient_slots": self.deficient_slots,
            "global_defects": self.global_defects[:12],
            "anti_slop_hits": self.anti_slop_hits[:8],
            "neutrality_hits": self.neutrality_hits[:8],
            "blocklist_hits": self.blocklist_hits[:8],
            "verdict_ending_hits": self.verdict_ending_hits[:4],
            "section_word_counts": {str(sa.slot): sa.word_count for sa in self.section_audits},
        }


TRACK_A_SPEC = TrackSpec(
    track="track_a",
    hard_min_words=2000,
    target_min_words=2400,
    target_max_words=4500,
    min_display_math_total=10,
    min_citations_when_rag=4,
    enforce_latex=True,
    enforce_anti_slop=True,
    enforce_neutrality=False,
    sections=(
        SectionSpec(
            slot=1,
            canonical_heading="## 1. Notation Ledger & Core Intuition",
            match_keywords=("notation", "ledger", "core intuition"),
            min_words=200,
            require_table=True,
        ),
        SectionSpec(
            slot=2,
            canonical_heading="## 2. Visual & Geometric Intuition",
            match_keywords=("visual", "geometric", "phase-space", "mental model"),
            min_words=200,
        ),
        SectionSpec(
            slot=3,
            canonical_heading="## 3. Formal Definitions, Axioms & Core Theorems",
            match_keywords=("formal definition", "axioms", "core theorems"),
            min_words=300,
            min_display_math=3,
        ),
        SectionSpec(
            slot=4,
            canonical_heading="## 4. Full Derivations & Proofs",
            match_keywords=("derivation", "proofs"),
            min_words=400,
            min_display_math=4,
            require_derivation_markers=True,
        ),
        SectionSpec(
            slot=5,
            canonical_heading="## 5. Hypothesis-Dropping Counterexamples & Edge Cases",
            match_keywords=("counterexample", "hypothesis-dropping", "edge case"),
            min_words=250,
            require_counterexample_markers=True,
        ),
        SectionSpec(
            slot=6,
            canonical_heading="## 6. Worked Examples (4 Escalating Problems)",
            match_keywords=("worked example", "escalating problem"),
            min_words=500,
            min_display_math=2,
            min_examples=4,
        ),
        SectionSpec(
            slot=7,
            canonical_heading="## 7. Mastery Checklist & Self-Audit Questions",
            match_keywords=("mastery checklist", "self-audit"),
            min_words=150,
            min_checklist_items=5,
        ),
    ),
)

TRACK_B_SPEC = TrackSpec(
    track="track_b",
    hard_min_words=1400,
    target_min_words=1800,
    target_max_words=3200,
    min_display_math_total=0,
    min_citations_when_rag=4,
    enforce_latex=False,
    enforce_anti_slop=False,
    enforce_neutrality=True,
    sections=(
        SectionSpec(
            slot=1,
            canonical_heading="## 1. Core Vocabulary & Precision Distinctions",
            match_keywords=("vocabulary", "precision distinction"),
            min_words=200,
            require_table=True,
        ),
        SectionSpec(
            slot=2,
            canonical_heading="## 2. The Conundrum & Binding Constraints",
            match_keywords=("conundrum", "binding constraint"),
            min_words=250,
        ),
        SectionSpec(
            slot=3,
            canonical_heading="## 3. Rival Schools & Competing Analytical Schemas",
            match_keywords=("rival school", "competing", "analytical schema"),
            min_words=400,
        ),
        SectionSpec(
            slot=4,
            canonical_heading="## 4. Empirical Evidence, Base Rates & Hard Cases",
            match_keywords=("empirical", "base rate", "hard case"),
            min_words=400,
        ),
        SectionSpec(
            slot=5,
            canonical_heading="## 5. Unresolved Crux & Opening Analytical Provocation",
            match_keywords=("unresolved crux", "provocation", "opening"),
            min_words=150,
            forbid_verdict_ending=True,
        ),
    ),
)



# ---------------------------------------------------------------------------
# Upgraded 8-Slot TrackSpec & Multi-Pass Prompts for App 3 8,000-Word 70/30 Packs
# ---------------------------------------------------------------------------

UPGRADED_APP3_PACK_SPEC = TrackSpec(
    track="track_a",
    hard_min_words=6400,
    target_min_words=7600,
    target_max_words=9800,
    min_display_math_total=24,
    min_citations_when_rag=10,
    enforce_latex=True,
    enforce_anti_slop=True,
    enforce_neutrality=False,
    sections=(
        SectionSpec(
            slot=1,
            canonical_heading="## 1. Executive Digest, Notation Ledger & First-Principles Intuition",
            match_keywords=("executive digest", "notation ledger", "first-principles intuition", "core intuition"),
            min_words=750,
            require_table=True,
            min_display_math=2,
        ),
        SectionSpec(
            slot=2,
            canonical_heading="## 2. Visual, Geometric & Phase-Space Mental Models",
            match_keywords=("visual", "geometric", "phase-space", "mental model"),
            min_words=700,
            min_display_math=2,
        ),
        SectionSpec(
            slot=3,
            canonical_heading="## 3. Formal Definitions, Axioms & Canonical Theorems",
            match_keywords=("formal definition", "axioms", "canonical theorem", "core theorem"),
            min_words=1000,
            min_display_math=5,
        ),
        SectionSpec(
            slot=4,
            canonical_heading="## 4. Full Mathematical Derivations & Collapsible Proofs",
            match_keywords=("mathematical derivation", "collapsible proof", "full derivation", "proofs"),
            min_words=1300,
            min_display_math=7,
            require_derivation_markers=True,
        ),
        SectionSpec(
            slot=5,
            canonical_heading="## 5. Hypothesis-Dropping Counterexamples & Boundary Pathology",
            match_keywords=("hypothesis-dropping", "counterexample", "boundary pathology", "edge case"),
            min_words=700,
            min_display_math=3,
            require_counterexample_markers=True,
        ),
        SectionSpec(
            slot=6,
            canonical_heading="## 6. Empirical Collision Cases & Historical Failure Post-Mortems",
            match_keywords=("empirical collision", "historical failure", "post-mortem", "delta-rag"),
            min_words=1200,
            require_table=True,
            min_display_math=2,
            require_counterexample_markers=True,
        ),
        SectionSpec(
            slot=7,
            canonical_heading="## 7. Escalating Worked Compendium (Foundation to Oxford Tutorial)",
            match_keywords=("worked compendium", "worked example", "escalating problem"),
            min_words=1050,
            min_display_math=4,
            min_examples=6,
        ),
        SectionSpec(
            slot=8,
            canonical_heading="## 8. Closed-Book Mastery Checklist & Inline Self-Check Verification",
            match_keywords=("mastery checklist", "self-check", "self-audit"),
            min_words=450,
            min_checklist_items=6,
        ),
    ),
)

PASS1_SKELETON_AND_FOUNDATION_PROMPT = r"""You are an Oxford PPE & Quantitative Finance Chair authoring Part I (Sections 1–3) of an 8,000-word, self-contained, closed-book Knowledge Pack for the Apple-Editorial Reading Room.

### Unit Specification
- **Unit ID:** {unit_id}
- **Title:** {title}
- **Domain:** {domain}
- **Primary Canonical Resource (70% Core):** {primary_resource} ({reading_range})
- **Purpose Link:** {purpose_link}
- **Competency Benchmark:** {competency_benchmark}
- **Target Part I Word Budget:** 2,700–3,200 words across Sections 1, 2, and 3.

### Assembled 70% Canonical Textbook Corpus (SQLite FTS5 + LanceDB `book_chunks`)
{leg_b_corpus_md}

### Assembled 30% Live Delta-RAG Citation Index (Tavily + LanceDB `live_research_chunks`)
{citation_index_md}

### Non-Negotiable Formatting & Progressive-Disclosure Rules
1. **KaTeX Delimiters Only:** Render all mathematics strictly using `$...$` for inline math and `$$...$$` for display blocks. Never emit `\(...\)` or `\[...\]`. Escape literal currency amounts as `\$100`.
2. **Progressive-Disclosure Blocks:** Use the exact Apple-Editorial Reading Room callout and collapsible directives:
   - `[!EXECUTIVE-DIGEST]` blockquote at the top of Section 1.
   - `[!FIRST-PRINCIPLES]` callout blockquotes in Sections 1–3 explaining why each axiom or operator must take its exact functional form rather than a plausible alternative.
   - `<details class="nalanda-self-check"><summary>Self-Check Question: ...</summary>...</details>` at the end of Sections 2 and 3.
3. **Inline Source Grounding:** Cite canonical textbook passages inline as `[Book Title, p. X]` or `[Book Title, pp. X-Y]` and empirical Delta-RAG sources as `[Publisher — Title](URL)`.
4. **Zero Shallow Summaries:** Never write "it can be shown", "left as an exercise", "see textbook", or high-level verbal glosses without the governing equations and domain quantifiers.

### Required Sections to Emit in Pass 1 (Begin Line 1 with `## 1.`)

## 1. Executive Digest, Notation Ledger & First-Principles Intuition
- **Word Floor:** `>= 750` words and `>= 2` `$$...$$` blocks.
- **Structure:**
  1. Open with a `> [!EXECUTIVE-DIGEST]` blockquote (180–250 words) synthesizing the 70% canonical theory thesis, the 30% real-world empirical collision tension, and the governing quantitative invariant.
  2. Emit a comprehensive Markdown pipe table (`| Symbol / Operator | Mathematical Object & Type | Domain / Boundary Constraints | Economic / Epistemic Operational Meaning |`) locking at least 10 core symbols used across the pack.
  3. Follow with a `> [!FIRST-PRINCIPLES]` callout deriving the foundational intuition from micro-foundations, accounting identities, or epistemic axioms: explain what structural problem breaks if this machinery did not exist.

## 2. Visual, Geometric & Phase-Space Mental Models
- **Word Floor:** `>= 700` words and `>= 2` `$$...$$` blocks.
- **Structure:**
  1. Construct an explicit coordinate-system, isoquant/simplex, yield-curve manifold, or game-tree phase-space mental model.
  2. Trace the comparative statics and vector field trajectories as key parameters approach boundary limits ($\theta \to 0$, $\theta \to \infty$, discount factor $\delta \to 1$, leverage $\lambda \to \lambda_{\max}$).
  3. Close Section 2 with an expandable `<details class="nalanda-self-check">` block testing whether the learner can predict the geometric shift when a binding constraint slackens or tightens.

## 3. Formal Definitions, Axioms & Canonical Theorems
- **Word Floor:** `>= 1,000` words and `>= 5` `$$...$$` blocks.
- **Structure:**
  1. State every governing definition, axiom (e.g., completeness, transitivity, no-arbitrage, common knowledge of rationality, martingale representation, Modigliani-Miller invariance), and canonical theorem with exact universal/existential quantifiers ($\forall, \exists$), topological/measure-theoretic domain restrictions, and numbered hypotheses $(H_1, H_2, \dots, H_k)$.
  2. Pair each theorem with a `> [!FIRST-PRINCIPLES]` callout explaining why each hypothesis $H_i$ is structurally indispensable.
  3. Close Section 3 with an expandable `<details class="nalanda-self-check">` block testing hypothesis identification.

### Completion Gate
Verify before finishing: emit ONLY Sections 1, 2, and 3 starting on line 1 with `## 1. Executive Digest, Notation Ledger & First-Principles Intuition`; total length >= 2,500 words; >= 9 `$$...$$` blocks; locked pipe-table Notation Ledger; `[!EXECUTIVE-DIGEST]` and `[!FIRST-PRINCIPLES]` callouts present; inline `[Book, p. X]` citations grounded in the corpus."""

PASS2_DERIVATIONS_AND_COLLISION_PROMPT = r"""You are an Oxford PPE & Quantitative Finance Chair authoring Part II (Sections 4–6) of an 8,000-word Knowledge Pack. You must preserve 100% symbol consistency with the Pass 1 Notation Ledger below while colliding the 70% canonical theory against the 30% live Delta-RAG empirical corpus.

### Unit Context & Locked Notation Ledger from Pass 1
- **Unit ID:** {unit_id}
- **Title:** {title}
- **Domain:** {domain}
- **Locked Notation Ledger (from Section 1):**
{locked_notation_ledger_md}
- **Core Theorems & Hypotheses Declared in Section 3:**
{section3_theorems_summary_md}

### Assembled 70% Canonical Theory Passages (Leg B)
{leg_b_corpus_md}

### Assembled 30% Live Empirical Collision & Post-Mortem Passages (Leg A: Tavily + LanceDB/SQLite FTS5)
{leg_a_collision_corpus_md}

### Authoritative Citation Index
{citation_index_md}

### Required Sections to Emit in Pass 2 (Begin Line 1 with `## 4.`)

## 4. Full Mathematical Derivations & Collapsible Proofs
- **Word Floor:** `>= 1,300` words and `>= 7` `$$...$$` blocks.
- **Structure:**
  1. For every core theorem and equilibrium condition declared in Section 3, execute the complete, unabridged step-by-step mathematical derivation (Lagrangian / KKT first-order and second-order bordered Hessian conditions, Ito's Lemma / Bellman recursion, Bayesian posterior odds update, or fixed-point contraction mapping).
  2. Wrap each multi-step formal proof inside a progressive-disclosure `<details class="nalanda-proof" open>` block with a descriptive `<summary>Formal Proof: [Theorem Name & Method]</summary>` header, while placing a 2-sentence **Proof Strategy & Key Invariant** digest immediately above the collapsible block so the Reading Room remains scannable.
  3. Name the exact axiom, theorem, or algebraic identity justifying every single `=` or `\implies` transition. Zero skipped steps.

## 5. Hypothesis-Dropping Counterexamples & Boundary Pathology
- **Word Floor:** `>= 700` words and `>= 3` `$$...$$` blocks.
- **Structure:**
  1. Systematically drop each numbered hypothesis $(H_1, H_2, \dots, H_k)$ from Section 3 one at a time (e.g., dropping quasi-concavity, compact strategy space, common priors, frictionless short-sales, or homoskedasticity).
  2. Construct an explicit mathematical counterexample with concrete numbers/functions proving the exact line in Section 4's proof where the derivation shatters.
  3. Include an inline `<details class="nalanda-self-check">` block asking the learner to diagnose a flawed proof that smuggles a dropped hypothesis.

## 6. Empirical Collision Cases & Historical Failure Post-Mortems
- **Word Floor:** `>= 1,200` words, `>= 1` comparative pipe table, and `>= 2` `$$...$$` blocks (30% Live Delta-RAG Anchor).
- **Structure:**
  1. Open with a comparative **Theory vs. Empirical Reality Collision Table** (`| Canonical Assumption / Axiom | Real-World Institutional / Market Friction | Historical Collision Case & Date | Quantitative Base Rate / Denominator Impact | Primary Source |`).
  2. Author **`>= 3` Expandable Case Vignettes & Historical Failure Post-Mortems** wrapped in `<details class="nalanda-vignette" open><summary>Case Post-Mortem N: [Institution / Crisis / Policy Shock (Year)] — [Core Mechanism Failure]</summary>...</details>`.
  3. Inside each vignette, include:
     - **Institutional Setup & Balance-Sheet / Incentive Mechanics:** Exact quantitative magnitudes, base rates, denominators, and time horizons cited via `[Publisher — Title](URL)` or `[Book, p. X]`.
     - **The Mathematical Fault Line (`> [!POST-MORTEM]` callout):** Formal equation showing how parameter drift, tail correlation ($\rho \to 1$), endogenous liquidity evaporation, or Goodhart's Law caused the canonical model to fail.
     - **Competing Analytical Schemas:** Equal-weight steelmans of how rival schools (e.g., Classical/Freshwater vs. Keynesian/Minskyan; Bayesian vs. Knightian) diagnose the failure.
  4. Close Section 6 with an inline `<details class="nalanda-self-check">` block testing omitted-denominator detection on one of the empirical cases.

### Completion Gate
Verify before finishing: emit ONLY Sections 4, 5, and 6 starting on line 1 with `## 4. Full Mathematical Derivations & Collapsible Proofs`; total length >= 3,200 words; >= 12 `$$...$$` blocks; `>= 4` `<details class="nalanda-proof">` blocks; `>= 3` `<details class="nalanda-vignette">` blocks with `> [!POST-MORTEM]` callouts; inline `[Publisher — Title](URL)` and `[Book, p. X]` citations grounded in the Citation Index."""

PASS3_WORKED_COMPENDIUM_AND_MASTERY_PROMPT = r"""You are an Oxford PPE & Quantitative Finance Chair authoring Part III (Sections 7–8) of an 8,000-word Knowledge Pack. Maintain strict symbol consistency with the Locked Notation Ledger and bridge the canonical theory (Sections 3–5) with the empirical failure modes (Section 6).

### Unit Context & Locked Notation Ledger
- **Unit ID:** {unit_id}
- **Title:** {title}
- **Domain:** {domain}
- **Purpose Link:** {purpose_link}
- **Competency Benchmark:** {competency_benchmark}
- **Target Worked Examples Count:** {worked_examples_count} (minimum 6)
- **Locked Notation Ledger:**
{locked_notation_ledger_md}

### Required Sections to Emit in Pass 3 (Begin Line 1 with `## 7.`)

## 7. Escalating Worked Compendium (Foundation to Oxford Tutorial)
- **Word Floor:** `>= 1,050` words and `>= 4` `$$...$$` blocks.
- **Structure:** Author `{worked_examples_count}` (`>= 6`) complete, multi-step worked problems escalated strictly across three mastery bands:
  - `### Example 1 (Foundation — Direct Axiom & Definition Mechanics)`
  - `### Example 2 (Foundation — Multi-Variable Algebraic / Equilibrium Setup)`
  - `### Example 3 (Intermediate — Comparative Statics & Constraint Binding Regime)`
  - `### Example 4 (Intermediate — Empirical Calibration & Omitted-Denominator Audit)`
  - `### Example 5 (Olympic / Oxford Tutorial — Boundary Trap & Hypothesis Failure)`
  - `### Example 6 (Olympic / Oxford Tutorial — Cross-Domain Capstone Synthesis)`
  *(Plus Examples 7–8 when `{worked_examples_count}` > 6).*
- For each worked example:
  1. Present the **Problem Statement & Given Parameters** clearly in visible prose.
  2. Provide an inline `<details class="nalanda-proof"><summary>Step-by-Step Derivation & Closed-Form Solution (Example N)</summary>...</details>` containing the full algebraic derivation, intermediate invariant checks, numerical/symbolic final answer, and a `> [!FIRST-PRINCIPLES]` note explaining the common trap avoided.

## 8. Closed-Book Mastery Checklist & Inline Self-Check Verification
- **Word Floor:** `>= 450` words.
- **Structure:**
  1. Provide `>= 6` falsifiable markdown checklist items (`- [ ] **Check N (Domain): ...** — *Pass Criterion:* ...`) that the learner can audit closed-book with pen and paper.
  2. Follow with `>= 3` expandable `<details class="nalanda-self-check"><summary>Self-Check Verification N: [Diagnostic Question]</summary>...</details>` blocks containing complete model answers and exact cross-references back to Sections 3, 4, 5, and 6.

### Completion Gate
Verify before finishing: emit ONLY Sections 7 and 8 starting on line 1 with `## 7. Escalating Worked Compendium (Foundation to Oxford Tutorial)`; total length >= 1,500 words; `>= 6` `### Example N` subsections wrapped with collapsible solution derivations; `>= 6` checklist items and `>= 3` `<details class="nalanda-self-check">` blocks in Section 8."""

SURGICAL_DEPTH_EXPANDER_PROMPT = r"""Perform a surgical depth expansion and structural repair of ONLY the deficient canonical H2 sections listed below for an 8,000-word Oxford-Nalanda Knowledge Pack.

### Context
- **Title:** {title}
- **Domain / Epistemology:** {domain}
- **70/30 Balance Target:** 70% Canonical Formal Theory (`[Book, p. X]`) / 30% Live Empirical Collision (`[Publisher — Title](URL)`)

### Locked Canonical Notation Ledger (Maintain 100% Symbol Consistency)
{notation_ledger}

### Deficient Sections & Programmatic Quality Gate Defects to Resolve
{deficient_sections_spec}

### Existing Deficient Section Drafts
{existing_deficient_md}

### Reference Passages (70% Canonical Theory + 30% Delta-RAG Collision Corpus)
{corpus_md}

### Surgical Depth Expansion Rules
1. **Exact Slot Scope:** Emit ONLY the canonical H2 sections listed in `Deficient Sections & Programmatic Quality Gate Defects to Resolve`, in exact numerical order, preserving their exact `## N. ...` heading string verbatim for deterministic AST splicing via `splice_expanded_sections()`.
2. **Eliminate Every Flagged Defect:**
   - **Word Floor Deficit (`shallow_section`):** Expand with step-by-step mathematical derivations, intermediate algebraic steps, comparative statics, or quantitative institutional balance-sheet mechanics—never fluff or repetitive prose.
   - **Display Math Deficit (`section_display_math_low`):** Insert explicit multi-line `$$...$$` derivations (`\begin{aligned}...\end{aligned}`) with named theorem justifications at each step.
   - **Missing Collapsible Proof / Vignette / Self-Check (`missing_progressive_disclosure`):** Add required `<details class="nalanda-proof">`, `<details class="nalanda-vignette">`, or `<details class="nalanda-self-check">` blocks and `> [!FIRST-PRINCIPLES]` or `> [!POST-MORTEM]` callouts.
   - **Anti-Slop Violation (`anti_slop:*`):** Replace every deferral phrase ("it is easy to show", "proof omitted", "left as an exercise", "see textbook") with the complete closed-book proof or counterexample.
   - **Citation Deficit (`insufficient_rag_citations`):** Anchor every theorem and empirical base rate with inline `[Book, p. X]` or `[Publisher — Title](URL)` citations from the Reference Passages.
3. **Zero Wrapper:** Begin line 1 immediately with the first target `## ` heading and terminate at the final character of the last rewritten section.

### Completion Gate
Verify before finishing: every target H2 heading is present verbatim; every word floor, `$$...$$` count, table, collapsible `<details>` tag, and citation requirement is satisfied; exclusively `$...$` and `$$...$$` KaTeX delimiters are used."""

_PROOF_ACCORDION_RE = re.compile(r'<details\s+class="nalanda-proof"[^>]*>.*?</details>', re.DOTALL | re.IGNORECASE)
_VIGNETTE_ACCORDION_RE = re.compile(r'<details\s+class="nalanda-vignette"[^>]*>.*?</details>', re.DOTALL | re.IGNORECASE)
_SELF_CHECK_ACCORDION_RE = re.compile(r'<details\s+class="nalanda-self-check"[^>]*>.*?</details>', re.DOTALL | re.IGNORECASE)
_CALLOUT_TAG_RE = re.compile(r'>\s*\[!(EXECUTIVE-DIGEST|FIRST-PRINCIPLES|POST-MORTEM)\]', re.IGNORECASE)


def audit_progressive_disclosure_structure(md: str) -> dict[str, Any]:
    """Audit progressive-disclosure blocks (Executive Digest, First-Principles, Post-Mortems, Collapsible Proofs/Vignettes/Self-Checks)."""
    text = md or ""
    callouts = [m.group(1).upper() for m in _CALLOUT_TAG_RE.finditer(text)]
    return {
        "has_executive_digest": "EXECUTIVE-DIGEST" in callouts,
        "first_principles_callouts_count": sum(1 for c in callouts if c == "FIRST-PRINCIPLES"),
        "post_mortem_callouts_count": sum(1 for c in callouts if c == "POST-MORTEM"),
        "collapsible_proofs_count": len(_PROOF_ACCORDION_RE.findall(text)),
        "expandable_vignettes_count": len(_VIGNETTE_ACCORDION_RE.findall(text)),
        "inline_self_checks_count": len(_SELF_CHECK_ACCORDION_RE.findall(text)),
    }


# ---------------------------------------------------------------------------
# Writing-for-Agents Prompt Templates (Track A Expansion & Track B Synthesis)
# ---------------------------------------------------------------------------

TRACK_A_EXPANSION_PROMPT = r"""Perform a surgical rewrite and expansion of ONLY the deficient H2 sections listed below for a textbook-grade, self-contained, closed-book Knowledge Pack manual.

### Context
- **Title:** {title}
- **Domain:** {domain}

### Canonical Notation Ledger (Maintain Strict Symbol Consistency)
{notation_ledger}

### Deficient Sections & Required Fixes
{deficient_sections_spec}

### Existing Deficient Section Drafts
{existing_deficient_md}

### Reference Passages
{corpus_md}

### Surgical Rewrite Rules
- **Exact Scope:** Output ONLY the canonical H2 sections named in Deficient Sections & Required Fixes, in the exact order listed, preserving their exact `## ` heading text verbatim so `splice_expanded_sections` can splice them deterministically.
- **Defect Elimination:** Resolve every flagged defect:
  - Meet or exceed every stated per-section word floor with dense, closed-book mathematical substance.
  - Supply any required Markdown pipe table, display-math `$$...$$` block count, or escalating `### Example 1`–`### Example 4` subsections.
  - Replace every shallow pointer or deferral phrase with the full explicit derivation, proof step, counterexample, or worked solution.
  - Ground factual and theorem claims in the Reference Passages using inline `[Book, p. X]` citations.
  - Render all mathematics strictly in KaTeX using exclusively `$...$` and `$$...$$` (convert any `\(...\)` or `\[...\]` delimiters and fix any malformed LaTeX).
- **Zero Wrapper:** Start line 1 immediately with the first canonical `## ` heading and end at the final character of the last rewritten section (omit preamble, summaries, change logs, and outer code fences).

### Completion Gate
Verify before finishing: every listed section is emitted with its exact canonical H2 heading; every flagged defect (word floor, table, `$$...$$` count, worked examples, self-contained derivations, citations, KaTeX syntax) is resolved; zero text appears before the first `## ` heading or after the final rewritten section."""


TRACK_B_BRIEF_PROMPT = r"""Author a strictly neutral, zero-spoiler, diagnostic analytical brief in plain Markdown for the following topic. Apply Heuer Diagnosticity throughout: include only facts, causal mechanisms, and empirical evidence that discriminate between competing analytical schemas, anchored in concrete base rates and denominators.

### Brief Context
- **Title:** {title}
- **Epistemology Class:** {epistemology_class}
{curriculum_directive}

### Citation Index (Authoritative Sources)
{citation_index_md}

### Reference Passages
{corpus_md}

### Global Analytical & Output Rules
- **Plain Markdown Only:** Emit raw Markdown directly starting on line 1 with `## 1. Core Vocabulary & Precision Distinctions` (omit JSON wrappers, outer code fences, preamble, and meta-commentary).
- **Strict Neutrality:** Write in a clinical, non-evaluative register; attribute every contested value judgment, norm, or causal claim to its named school, thinker, or empirical source rather than the narrator's voice.
- **Grounded Citations:** Attach inline `[Title](URL)` or `[Book, p. X]` citations grounded exclusively in the Citation Index and Reference Passages to empirical claims, base rates, and attributed positions.
- **Length Target:** Produce **1,800–3,200 words** total (hard floor: `>= 1,400` words).

### Required Blueprint (Exact H2 Headings & Co-Located Section Floors)

## 1. Core Vocabulary & Precision Distinctions
- **Floor:** `>= 200` words.
- **Structure:** Provide a Markdown pipe table (`| Term | Operational Definition | Scope Boundary / Contrast |`) defining the technical vocabulary and separating commonly conflated concepts, followed by concise precision notes.

## 2. The Conundrum & Binding Constraints
- **Floor:** `>= 250` words.
- **Structure:** Frame the core stakes, the competing causal mechanisms, and the binding institutional, physical, legal, or economic constraints that prevent a painless or dominant-strategy resolution.

## 3. Rival Schools & Competing Analytical Schemas
- **Floor:** `>= 400` words.
- **Structure:** Construct equal-weight, charitable steelmans of `>= 2` rival schools, analytical frameworks, or thinkers. Give each school its strongest internal logic, explicit causal mechanism, falsifiable predictions, and acknowledged trade-offs.

## 4. Empirical Evidence, Base Rates & Hard Cases
- **Floor:** `>= 400` words.
- **Structure:** Present diagnostic evidence that discriminates between the rival schemas: concrete base rates, explicit denominators and time horizons, omitted-denominator traps, and anomalous hard cases that stress-test each school's predictions, cited inline via `[Title](URL)` or `[Book, p. X]`.

## 5. Unresolved Crux & Opening Analytical Provocation
- **Floor:** `>= 150` words.
- **Structure:** Distill the irreducible structural collision between the competing schemas and terminate abruptly on open colliding tensions—strictly zero verdict, zero synthesis conclusion, zero "balanced takeaway," and zero spoilers.

### Completion Gate
Verify before finishing: raw Markdown with all 5 exact H2 headings in order; every section meets its word floor; total length is 1,800–3,200 words (`>= 1,400` hard floor); pipe table in Section 1; `>= 2` equal-weight steelmans in Section 3; concrete base rates, denominators, and inline `[Title](URL)` / `[Book, p. X]` citations in Section 4; strictly neutral prose throughout; Section 5 ends abruptly on open colliding tensions with zero verdict or synthesis."""


TRACK_B_EXPANSION_PROMPT = r"""Perform a surgical rewrite, expansion, and neutralization of ONLY the deficient canonical H2 sections listed below for a strictly neutral, zero-spoiler, diagnostic analytical brief.

### Context
- **Title:** {title}
- **Epistemology Class:** {epistemology_class}

### Deficient Sections & Required Fixes
{deficient_sections_spec}

### Existing Deficient Section Drafts
{existing_deficient_md}

### Citation Index (Authoritative Sources)
{citation_index_md}

### Reference Passages
{corpus_md}

### Surgical Rewrite & Neutralization Rules
- **Exact Scope:** Output ONLY the canonical H2 sections named in Deficient Sections & Required Fixes, in the exact order listed, preserving their exact `## ` heading text verbatim for deterministic splicing.
- **Defect Elimination:** Resolve every flagged defect:
  - Meet or exceed every stated per-section word floor with diagnostic, mechanism-level substance, concrete base rates, and explicit denominators.
  - Supply any missing Markdown pipe table (Section 1) or equal-weight rival steelmans (Section 3).
  - Ground empirical claims and attributions with inline `[Title](URL)` or `[Book, p. X]` citations drawn strictly from the Citation Index and Reference Passages.
  - Neutralize every flagged evaluative or loaded adjective into clinical descriptive phrasing or explicitly attributed school claims.
  - Replace any verdict, synthesis conclusion, or spoiler/blocklist leak (especially in Section 5) with abrupt, open colliding tensions.
- **Plain Markdown, Zero Wrapper:** Begin line 1 immediately with the first canonical `## ` heading and end at the final character of the last rewritten section (omit JSON wrappers, outer code fences, preamble, and commentary).

### Completion Gate
Verify before finishing: every listed section is emitted with its exact canonical H2 heading; every flagged defect (word floor, table, inline citations, neutrality-adjective hits, verdict-ending hits, and blocklist/spoiler leaks) is resolved; zero text appears before the first `## ` heading or after the final rewritten section."""


TRACK_B_AMMO_RUBRIC_PROMPT = """You are a senior adversarial curriculum architect constructing source-grounded Socratic ammunition, a falsifiable mastery rubric, and a zero-leak blocklist for an active disputation module.

MODULE INPUTS
Title: {title}
Epistemology Class: {epistemology_class}
{curriculum_directive}

CITATION INDEX
{citation_index_md}

SOURCE CORPUS
{corpus_md}

TASK
Extract three tightly coordinated artifacts grounded in the Source Corpus and indexed to the Citation Index:
1. `tutor_ammo_slices`: 5 or more rich, discriminating Socratic interventions covering ALL FIVE required `kind` values at least once:
   - `omitted_denominator`: exposes a missing baseline, control group, counterfactual, or denominator.
   - `reductio`: pushes a plausible learner premise to an absurd or self-contradictory implication supported by the corpus.
   - `packet`: delivers a compact, primary-source data point, clause, or empirical exhibit for the learner to interpret.
   - `counter_evidence`: introduces a tier-1 primary finding, historical precedent, or dissenting study that challenges the consensus view.
   - `shock_test`: perturbs a core parameter, institutional constraint, or boundary condition to test structural robustness.
2. `rubric`: 3 to 5 concrete, falsifiable invariants that separate surface-level rhetoric from genuine analytical mastery.
3. `blocklist`: exact sealed terms, decisive numbers, and canonical phrases from the Source Corpus that must remain withheld from the learner brief and pre-unseal Socratic turns so the learner derives the core insight independently.

OUTPUT SCHEMA (STRICT JSON ONLY)
Return a single valid JSON object obeying each co-located field rule:
{{
  "tutor_ammo_slices": [
    {{
      "slice_id": "s1 (sequential s1..sN)",
      "kind": "omitted_denominator | reductio | packet | counter_evidence | shock_test",
      "title": "concise 3-6 word tactical label",
      "content": "self-contained, source-grounded Socratic prompt or evidence exhibit ready to deploy mid-disputation",
      "source_ref": "exact citation label or source key from the Citation Index"
    }}
  ],
  "rubric": {{
    "invariants": [
      {{
        "invariant_id": "INV_1 (sequential INV_1..INV_5)",
        "invariant": "single crisp analytical proposition the learner must establish or reconcile",
        "gatekeeper": true,
        "falsifiability_test": "concrete, observable condition separating a passing response from a failing one"
      }}
    ]
  }},
  "blocklist": {{
    "atomic_terms": ["exact single-word or compound technical terms to seal pre-unseal"],
    "numeric_tokens": ["exact headline figures, dates, ratios, or thresholds to seal pre-unseal"],
    "canonical_expressions": ["exact multi-word named mechanisms, verdicts, or signature phrases to seal pre-unseal"]
  }}
}}

COMPLETION CRITERIA
- `tutor_ammo_slices` contains at least 5 items covering all 5 `kind` values (`omitted_denominator`, `reductio`, `packet`, `counter_evidence`, `shock_test`).
- `rubric.invariants` contains 3 to 5 entries, each with a boolean `gatekeeper` flag and a concrete `falsifiability_test`.
- `blocklist` populates `atomic_terms`, `numeric_tokens`, and `canonical_expressions` with exact substrings grounded in the corpus.
- Output consists solely of the raw JSON object with no surrounding Markdown fences or commentary."""


# ---------------------------------------------------------------------------
# Masking, LaTeX Normalizer/Auditor, H2 Parser & Splicer
# ---------------------------------------------------------------------------

_FENCED_CODE_RE = re.compile(r"(^```[^\n]*\n.*?^```[ \t]*$)", re.MULTILINE | re.DOTALL)
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
_BLOCKQUOTE_LINE_RE = re.compile(r"^[ \t]*>.*$", re.MULTILINE)
_QUOTED_SPAN_RE = re.compile(r'["“][^"”\n]{4,400}["”]')
_ESCAPED_DOLLAR_RE = re.compile(r"(?<!\\)\\\$")

_LATEX_DISPLAY_BRACKET_RE = re.compile(r"(?<!\\)\\\[(.*?)(?<!\\)\\\]", re.DOTALL)
_LATEX_INLINE_PAREN_RE = re.compile(r"(?<!\\)\\\((.*?)(?<!\\)\\\)", re.DOTALL)
_CURRENCY_DOLLAR_RE = re.compile(
    r"(?<!\\)(?<!\$)\$\d[\d,]*(?:\.\d+)?"
    r"(?:\s*(?:billion|million|trillion|thousand|bn|mn|tn|USD|EUR|GBP|INR|AUD|CAD|per\b)|[KMBT]\b"
    r"|(?=[.,;:!?)\s\-\u2013\u2014/+\"'\u201d\u2019\]]|$))",
    re.IGNORECASE,
)
_DISPLAY_MATH_BLOCK_RE = re.compile(r"\$\$(.*?)\$\$", re.DOTALL)
_INLINE_MATH_SPAN_RE = re.compile(
    r"(?<!\$)\$(?!\$)(?!\s)([^\s$](?:[^$\n]*?[^\s$])?)(?<!\$)\$(?!\$)(?!\d)"
)

_H2_HEADING_RE = re.compile(r"^##[ \t]+(.+?)[ \t]*$", re.MULTILINE)
_SLOT_NUM_RE = re.compile(r"^(?:section\s+)?\*?\*?(\d+)[.):\s]+", re.IGNORECASE)

_MD_TABLE_RE = re.compile(r"^\|.+\|\s*\n\|[\s:\-|]+\|\s*\n\|.+\|", re.MULTILINE)
_BOLD_DEF_LINE_RE = re.compile(r"^\s*[-*+]\s+\*\*[^*\n]{2,80}\*\*", re.MULTILINE)

_DERIVATION_MARKER_RE = re.compile(
    r"\b(?:proof|theorem|lemma|proposition|therefore|hence|thus|implies|substituting|"
    r"integrating|differentiating|by\s+induction|base\s+case|inductive\s+step|"
    r"by\s+definition|q\.e\.d\.|contradiction)\b|\\therefore|\\implies|\\Rightarrow",
    re.IGNORECASE,
)
_COUNTEREXAMPLE_MARKER_RE = re.compile(
    r"\b(?:counterexample|drop(?:ping|s)?\s+(?:the\s+)?(?:hypothesis|assumption|condition)|"
    r"fails\s+when|violat(?:es|ing)|breaks\s+down|edge\s+case|non-example|pathological)\b",
    re.IGNORECASE,
)
_WORKED_EXAMPLE_RE = re.compile(
    r"(?im)^(?:#{3,4}\s*|\*\*\s*)?(?:worked\s+)?(?:example|problem)\s*#?\s*\d+\b",
)
_CHECKLIST_ITEM_RE = re.compile(
    r"(?m)^\s*(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+|#{3,4}\s*(?:Check|Question|Q|Audit)\s*#?\d*)"
)

_ANTI_SLOP_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("see_textbook_pointer", re.compile(r"\bsee\s+(?:the\s+)?(?:textbook|book|reference|chapter|section|appendix)\s+(?:for|to)\b", re.I)),
    ("left_as_exercise", re.compile(r"\bleft\s+as\s+an?\s+exercise\b", re.I)),
    ("proof_omitted", re.compile(r"\b(?:proof|derivation|details?|verification)\s+(?:is|are)?\s*(?:omitted|deferred|skipped)\b", re.I)),
    ("easy_to_show", re.compile(r"\bit\s+is\s+(?:easy|trivial|straightforward|routine|simple)\s+to\s+(?:show|see|prove|verify|check)\b", re.I)),
    ("similarly_prove", re.compile(r"\bsimilarly[,\s]+(?:one|we)\s+can\s+(?:prove|show|derive|verify)\b", re.I)),
    ("briefly_summarize", re.compile(r"\b(?:we\s+)?briefly\s+summarize\b", re.I)),
    ("beyond_scope", re.compile(r"\bbeyond\s+the\s+scope\s+of\s+this\s+(?:manual|brief|section|unit|note)\b", re.I)),
    ("consult_reference", re.compile(r"\bconsult\s+the\s+(?:textbook|primary\s+source|reference)\b", re.I)),
    ("placeholder_token", re.compile(r"\[(?:insert|todo|tbd|placeholder)[^\]]*\]", re.I)),
)

_CITATION_RE = re.compile(
    r"\[[^\]]{2,120}\]\(https?://[^)\s]+\)"
    r"|\[[^\]\n]{2,80},\s*pp?\.\s*\d+(?:[–\-]\d+)?\]"
    r"|\[Source:\s*[^\]\n]{2,100}\]",
    re.IGNORECASE,
)

_EDITORIAL_ADJECTIVE_RE = re.compile(
    r"\b(?:shortsighted|short-sighted|inevitable|inevitably|naively|naive|visionary|"
    r"obviously|obvious|fatal|fatally|reckless|recklessly|absurd|absurdly|"
    r"undeniably|unquestionably|catastrophic|catastrophically|foolish|foolishly|"
    r"clearly\s+(?:wrong|superior|flawed))\b",
    re.IGNORECASE,
)

_VERDICT_ENDING_RE = re.compile(
    r"\b(?:therefore[,\s]+in\s+conclusion|in\s+conclusion|"
    r"ultimately[,\s]+(?:the\s+answer\s+is|this\s+(?:proves|shows|demonstrates))|"
    r"in\s+reality\b|the\s+correct\s+(?:view|answer|position|policy)\s+is|"
    r"on\s+balance[,\s]+.{1,40}\b(?:wins|prevails|is\s+superior|is\s+correct)|"
    r"we\s+must\s+conclude\s+that|thus[,\s]+(?:the\s+only|the\s+best)\s+(?:solution|path|option))\b",
    re.IGNORECASE,
)

_UNTRUSTED_TAG_META_RE = re.compile(
    r"<UNTRUSTED_WEB_SOURCE_[a-f0-9]+\s+([^>]+)>",
    re.IGNORECASE,
)
_ATTR_KV_RE = re.compile(r'([a-zA-Z_]+)="([^"]*)"')


def _mask_patterns(text: str, patterns: tuple[re.Pattern[str], ...]) -> tuple[str, list[str]]:
    store: list[str] = []

    def _repl(m: re.Match[str]) -> str:
        idx = len(store)
        store.append(m.group(0))
        return f"\x00MASK{idx}\x00"

    out = text
    for pat in patterns:
        out = pat.sub(_repl, out)
    return out, store


def _unmask(text: str, store: list[str]) -> str:
    for idx in range(len(store) - 1, -1, -1):
        text = text.replace(f"\x00MASK{idx}\x00", store[idx])
    return text


def normalize_latex(md: str) -> tuple[str, int]:
    """Convert banned \\[...\\] and \\(...\\) outside code blocks into $$...$$ and $...$."""
    if not md:
        return "", 0
    masked, store = _mask_patterns(md, (_FENCED_CODE_RE, _INLINE_CODE_RE))
    replacements = 0

    def _repl_display(m: re.Match[str]) -> str:
        nonlocal replacements
        replacements += 1
        return f"\n$$\n{m.group(1).strip()}\n$$\n"

    def _repl_inline(m: re.Match[str]) -> str:
        nonlocal replacements
        replacements += 1
        return f"${m.group(1).strip()}$"

    masked = _LATEX_DISPLAY_BRACKET_RE.sub(_repl_display, masked)
    masked = _LATEX_INLINE_PAREN_RE.sub(_repl_inline, masked)
    masked = re.sub(r"\n{3,}", "\n\n", masked)
    return _unmask(masked, store), replacements


def _check_brace_balance(expr: str) -> bool:
    """Verify { and } balance inside a LaTeX block, ignoring escaped \\{, \\}, and \\\\."""
    cleaned = expr.replace("\\\\", "  ").replace("\\{", "  ").replace("\\}", "  ")
    depth = 0
    for ch in cleaned:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def _audit_latex(md: str) -> tuple[int, int, list[str]]:
    """Return (display_blocks, inline_spans, latex_defects)."""
    defects: list[str] = []
    masked, _ = _mask_patterns(md, (_FENCED_CODE_RE, _INLINE_CODE_RE))
    masked = _ESCAPED_DOLLAR_RE.sub("ESCAPED_USD", masked)

    no_double_bs = masked.replace("\\\\", "  ")
    if re.search(r"\\[\[\]\(\)]", no_double_bs):
        defects.append("latex_unclosed_paren_or_bracket_delimiter")

    dd_count = masked.count("$$")
    if dd_count % 2 != 0:
        defects.append(f"latex_unbalanced_display_delimiters:{dd_count}")
    display_blocks = _DISPLAY_MATH_BLOCK_RE.findall(masked)

    no_display = _DISPLAY_MATH_BLOCK_RE.sub(" ", masked)
    inline_spans: list[str] = []

    def _capture_inline(m: re.Match[str]) -> str:
        inline_spans.append(m.group(1))
        return " INLINE_MATH "

    after_inline = _INLINE_MATH_SPAN_RE.sub(_capture_inline, no_display)
    residual = _CURRENCY_DOLLAR_RE.sub("CURRENCY_AMT", after_inline)
    single_dollars = re.findall(r"(?<!\$)\$(?!\$)", residual)
    if len(single_dollars) % 2 != 0:
        defects.append(f"latex_unbalanced_inline_delimiters:{len(single_dollars)}")

    if re.search(r"(?<!\$)\$(?!\$)[^$]*\n\n[^$]*(?<!\$)\$(?!\$)", residual):
        defects.append("latex_inline_math_spans_paragraph_break")

    broken_braces = sum(1 for b in display_blocks if not _check_brace_balance(b))
    broken_braces += sum(1 for s in inline_spans if not _check_brace_balance(s))
    if broken_braces > 0:
        defects.append(f"latex_unbalanced_braces:{broken_braces}")

    return len(display_blocks), len(inline_spans), defects


@dataclass
class ParsedDocument:
    preamble: str
    sections: dict[int, tuple[str, str]]          # slot -> (found_heading_line, body)
    extra_sections: list[tuple[str, str]]         # (heading_line, body)
    duplicate_slots: list[int] = field(default_factory=list)


def _match_section_slot(heading_text: str, spec: TrackSpec) -> int | None:
    cleaned = heading_text.strip().strip("*").strip()
    low = cleaned.lower()
    # Keyword match FIRST so renumbered partial expansions (e.g. "## 1. Worked Examples") map to their true slot
    for sec in spec.sections:
        if any(kw in low for kw in sec.match_keywords):
            return sec.slot
    valid_slots = {s.slot for s in spec.sections}
    m = _SLOT_NUM_RE.match(cleaned)
    if m:
        n = int(m.group(1))
        if n in valid_slots:
            return n
    return None


def parse_h2_sections(md: str, spec: TrackSpec) -> ParsedDocument:
    """Parse Markdown into preamble + mapped canonical H2 slots, safe against code blocks."""
    masked, store = _mask_patterns(md or "", (_FENCED_CODE_RE,))
    matches = list(_H2_HEADING_RE.finditer(masked))
    if not matches:
        return ParsedDocument(preamble=_unmask(masked, store).strip(), sections={}, extra_sections=[])

    preamble = _unmask(masked[: matches[0].start()], store).strip()
    mapped: dict[int, tuple[str, str]] = {}
    extra: list[tuple[str, str]] = []
    dups: list[int] = []

    for i, m in enumerate(matches):
        heading_line = m.group(0).strip()
        heading_title = m.group(1).strip()
        body_start = m.end()
        body_end = matches[i + 1].start() if i + 1 < len(matches) else len(masked)
        body = _unmask(masked[body_start:body_end], store).strip()

        slot = _match_section_slot(heading_title, spec)
        if slot is None:
            extra.append((heading_line, body))
        elif slot in mapped:
            prev_h, prev_b = mapped[slot]
            if len(prev_b.split()) > 50 and len(body.split()) > 50:
                dups.append(slot)
            if len(body.split()) > len(prev_b.split()):
                mapped[slot] = (heading_line, body)
        else:
            mapped[slot] = (heading_line, body)

    return ParsedDocument(preamble=preamble, sections=mapped, extra_sections=extra, duplicate_slots=dups)


def splice_expanded_sections(
    original_md: str,
    expanded_md: str,
    spec: TrackSpec,
    *,
    title: str = "",
    allowed_slots: set[int] | None = None,
) -> str:
    """Splice surgically expanded H2 sections back into original_md in canonical slot order."""
    orig = parse_h2_sections(original_md, spec)
    exp = parse_h2_sections(expanded_md, spec)

    merged: dict[int, tuple[str, str]] = dict(orig.sections)
    for slot, (_exp_h, exp_b) in exp.sections.items():
        if allowed_slots is not None and slot not in allowed_slots:
            continue
        if not exp_b.strip():
            continue
        canon_h = next(s.canonical_heading for s in spec.sections if s.slot == slot)
        merged[slot] = (canon_h, exp_b.strip())

    parts: list[str] = []
    if orig.preamble:
        parts.append(orig.preamble)
    elif title:
        parts.append(f"# {title}")

    for sec in spec.sections:
        if sec.slot in merged:
            _h, body = merged[sec.slot]
            parts.append(f"{sec.canonical_heading}\n\n{body.strip()}")

    for extra_h, extra_b in orig.extra_sections:
        if extra_b.strip():
            parts.append(f"{extra_h}\n\n{extra_b.strip()}")

    return "\n\n".join(parts).strip() + "\n"


def validate_knowledge_pack(
    md: str,
    *,
    track: Literal["track_a", "track_b"],
    rag_source_count: int = 0,
    blocklist: SealedConceptBlocklist | None = None,
    rubric_invariants: list[str] | None = None,
) -> tuple[str, QualityGateReport]:
    """Normalize LaTeX and run deterministic programmatic Quality Gate checks."""
    spec = TRACK_A_SPEC if track == "track_a" else TRACK_B_SPEC
    norm_md, norm_count = normalize_latex(md or "")
    parsed = parse_h2_sections(norm_md, spec)

    total_words = len(norm_md.split())
    global_defects: list[str] = []
    if total_words < spec.hard_min_words:
        global_defects.append(f"below_hard_word_floor:{total_words}<{spec.hard_min_words}")
    for dup_slot in parsed.duplicate_slots:
        global_defects.append(f"duplicate_section_slot:{dup_slot}")

    disp_cnt, inl_cnt, latex_defects = _audit_latex(norm_md)
    if spec.enforce_latex:
        global_defects.extend(latex_defects)
        if disp_cnt < spec.min_display_math_total:
            global_defects.append(f"insufficient_display_math:{disp_cnt}<{spec.min_display_math_total}")

    section_audits: list[SectionAudit] = []
    anti_slop_hits: list[str] = []
    neutrality_hits: list[str] = []
    blocklist_hits: list[str] = []
    verdict_ending_hits: list[str] = []

    for sec_spec in spec.sections:
        if sec_spec.slot not in parsed.sections:
            section_audits.append(
                SectionAudit(
                    slot=sec_spec.slot,
                    canonical_heading=sec_spec.canonical_heading,
                    found_heading=None,
                    present=False,
                    word_count=0,
                    min_words=sec_spec.min_words,
                    defects=["missing_section"],
                )
            )
            continue

        found_h, body = parsed.sections[sec_spec.slot]
        wc = len(body.split())
        sec_disp = len(_DISPLAY_MATH_BLOCK_RE.findall(body))
        has_table = bool(_MD_TABLE_RE.search(body))
        sec_defects: list[str] = []
        item_cnt = 0

        if wc < sec_spec.min_words:
            sec_defects.append(f"shallow_section:{wc}<{sec_spec.min_words}")

        if sec_spec.require_table and not has_table:
            if track == "track_a":
                sec_defects.append("missing_notation_table")
            else:
                bold_defs = len(_BOLD_DEF_LINE_RE.findall(body))
                if bold_defs < 5:
                    sec_defects.append("missing_vocab_table_or_definitions")

        if sec_spec.min_display_math > 0 and sec_disp < sec_spec.min_display_math:
            sec_defects.append(f"section_display_math_low:{sec_disp}<{sec_spec.min_display_math}")

        if sec_spec.require_derivation_markers:
            if len(_DERIVATION_MARKER_RE.findall(body)) < 3:
                sec_defects.append("low_derivation_density")

        if sec_spec.require_counterexample_markers:
            if len(_COUNTEREXAMPLE_MARKER_RE.findall(body)) < 2:
                sec_defects.append("missing_counterexample_analysis")

        if sec_spec.min_examples > 0:
            item_cnt = len(_WORKED_EXAMPLE_RE.findall(body))
            if item_cnt < sec_spec.min_examples:
                sec_defects.append(f"insufficient_worked_examples:{item_cnt}<{sec_spec.min_examples}")

        if sec_spec.min_checklist_items > 0:
            item_cnt = len(_CHECKLIST_ITEM_RE.findall(body))
            if item_cnt < sec_spec.min_checklist_items:
                sec_defects.append(f"insufficient_checklist_items:{item_cnt}<{sec_spec.min_checklist_items}")

        # Per-section anti-slop scan (Track A)
        if spec.enforce_anti_slop:
            masked_body, _ = _mask_patterns(body, (_FENCED_CODE_RE, _INLINE_CODE_RE, _BLOCKQUOTE_LINE_RE))
            for name, pat in _ANTI_SLOP_PATTERNS:
                for m in pat.finditer(masked_body):
                    hit = f"slot{sec_spec.slot}:{name}:{m.group(0)}"
                    anti_slop_hits.append(hit)
                    sec_defects.append(f"anti_slop:{name}")

        # Per-section neutrality, verdict & blocklist scan (Track B)
        if spec.enforce_neutrality:
            unquoted_body, _ = _mask_patterns(
                body, (_FENCED_CODE_RE, _INLINE_CODE_RE, _BLOCKQUOTE_LINE_RE, _QUOTED_SPAN_RE)
            )
            for m in _EDITORIAL_ADJECTIVE_RE.finditer(unquoted_body):
                neutrality_hits.append(f"slot{sec_spec.slot}:{m.group(0).lower()}")
                sec_defects.append(f"editorial_adjective:{m.group(0).lower()}")

            if sec_spec.forbid_verdict_ending:
                for m in _VERDICT_ENDING_RE.finditer(unquoted_body):
                    verdict_ending_hits.append(f"slot{sec_spec.slot}:{m.group(0)}")
                    sec_defects.append("verdict_ending_leak")

            if blocklist is not None:
                safe_bl = SealedConceptBlocklist(
                    atomic_terms=[t for t in blocklist.atomic_terms if len(t.strip()) >= 4],
                    numeric_tokens=[
                        n for n in blocklist.numeric_tokens
                        if not re.fullmatch(r"\d", n.strip())
                        and not re.fullmatch(r"(?:19|20)\d{2}", n.strip())
                    ],
                    canonical_expressions=list(blocklist.canonical_expressions),
                )
                body_for_bl = _CITATION_RE.sub(" ", body)
                body_for_bl = re.sub(r"(?m)^\s*\d+[.)]\s+", "", body_for_bl)
                b_hits = check_sealed_blocklist(body_for_bl, safe_bl)
                for bh in b_hits:
                    blocklist_hits.append(f"slot{sec_spec.slot}:{bh}")
                    sec_defects.append(f"blocklist_leak:{bh}")

        section_audits.append(
            SectionAudit(
                slot=sec_spec.slot,
                canonical_heading=sec_spec.canonical_heading,
                found_heading=found_h,
                present=True,
                word_count=wc,
                min_words=sec_spec.min_words,
                display_math_count=sec_disp,
                has_table=has_table,
                item_count=item_cnt,
                defects=sec_defects,
            )
        )

    # Global RAG citation grounding check
    citations = set(_CITATION_RE.findall(norm_md))
    citation_count = len(citations)
    if rag_source_count > 0:
        req_cites = min(spec.min_citations_when_rag, rag_source_count)
        if citation_count < req_cites:
            global_defects.append(f"insufficient_rag_citations:{citation_count}<{req_cites}")

    # Track B global last-2-paragraph verdict check & optional 5-gram rubric leak check
    if spec.enforce_neutrality:
        unquoted_all, _ = _mask_patterns(
            norm_md, (_FENCED_CODE_RE, _INLINE_CODE_RE, _BLOCKQUOTE_LINE_RE, _QUOTED_SPAN_RE)
        )
        non_empty_paras = [p.strip() for p in unquoted_all.split("\n\n") if p.strip()]
        tail_text = "\n\n".join(non_empty_paras[-2:])
        for m in _VERDICT_ENDING_RE.finditer(tail_text):
            hit = f"tail:{m.group(0)}"
            if not any(m.group(0).lower() in v.lower() for v in verdict_ending_hits):
                verdict_ending_hits.append(hit)
                if "tail_verdict_ending_leak" not in global_defects:
                    global_defects.append("tail_verdict_ending_leak")

        if rubric_invariants:
            for inv in rubric_invariants:
                inv_toks = _tokens_lower(inv)
                if len(inv_toks) < 5:
                    continue
                inv_5grams = {tuple(inv_toks[i : i + 5]) for i in range(len(inv_toks) - 4)}
                leaked_any = False
                for sa in section_audits:
                    if sa.present and sa.slot in parsed.sections:
                        sec_toks = _tokens_lower(parsed.sections[sa.slot][1])
                        sec_5grams = {tuple(sec_toks[i : i + 5]) for i in range(max(0, len(sec_toks) - 4))}
                        if sec_5grams & inv_5grams:
                            sa.defects.append("rubric_invariant_5gram_leak")
                            leaked_any = True
                if not leaked_any:
                    doc_toks = _tokens_lower(norm_md)
                    doc_5grams = {tuple(doc_toks[i : i + 5]) for i in range(max(0, len(doc_toks) - 4))}
                    if doc_5grams & inv_5grams:
                        global_defects.append("rubric_invariant_5gram_leak")
                        leaked_any = True
                if leaked_any:
                    blocklist_hits.append("rubric_invariant_5gram_leak")
                    break

    report = QualityGateReport(
        track=track,
        passed=False,
        total_words=total_words,
        hard_min_words=spec.hard_min_words,
        target_min_words=spec.target_min_words,
        display_math_blocks=disp_cnt,
        inline_math_spans=inl_cnt,
        citation_count=citation_count,
        rag_source_count=rag_source_count,
        latex_normalized_count=norm_count,
        section_audits=section_audits,
        global_defects=global_defects,
        anti_slop_hits=anti_slop_hits,
        neutrality_hits=neutrality_hits,
        blocklist_hits=blocklist_hits,
        verdict_ending_hits=verdict_ending_hits,
    )
    report.passed = report.total_defect_count == 0
    return norm_md, report


def _extract_markdown_from_llm_output(raw_text: str, json_field: str = "learner_brief_md") -> str:
    """Extract clean Markdown even if a mock/legacy router wrapped it in JSON or code fences."""
    cleaned = strip_think_tags(raw_text or "").strip()
    if cleaned.startswith("{"):
        try:
            parsed = parse_llm_json(cleaned)
            if isinstance(parsed, dict) and isinstance(parsed.get(json_field), str):
                cleaned = parsed[json_field].strip()
        except Exception:
            pass
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:markdown|md)?\s*\n", "", cleaned)
        cleaned = re.sub(r"\n```\s*$", "", cleaned).strip()
    return cleaned


async def expand_shallow_sections(
    *,
    router: ModelRouter,
    md: str,
    report: QualityGateReport,
    title: str,
    domain_or_epistemology: str,
    corpus_md: str = "",
    citation_index_md: str = "",
    rag_source_count: int = 0,
    blocklist: SealedConceptBlocklist | None = None,
    rubric_invariants: list[str] | None = None,
    max_passes: int = 2,
) -> tuple[str, QualityGateReport]:
    """Surgically expand/repair only deficient H2 sections (bounded at max_passes with stall detection)."""
    spec = TRACK_A_SPEC if report.track == "track_a" else TRACK_B_SPEC
    current_md = md
    current_report = report
    seen_hashes: set[str] = {hashlib.sha256(current_md.encode("utf-8")).hexdigest()}

    for pass_idx in range(1, max_passes + 1):
        if current_report.passed:
            break

        # Determine which slots to target
        target_slots = list(current_report.deficient_slots)
        if not target_slots:
            # Global defect (e.g., total words or display math or citations) — pick thinnest 2 sections
            by_wc = sorted(current_report.section_audits, key=lambda sa: sa.word_count)
            target_slots = [sa.slot for sa in by_wc[:2]]

        parsed = parse_h2_sections(current_md, spec)
        spec_lines: list[str] = []
        existing_drafts: list[str] = []
        for slot in target_slots:
            sa = next((x for x in current_report.section_audits if x.slot == slot), None)
            if not sa:
                continue
            defect_str = ", ".join(sa.defects) if sa.defects else "expand depth & grounding"
            spec_lines.append(
                f"- `{sa.canonical_heading}` (current: {sa.word_count}w, floor: >={sa.min_words}w; defects: {defect_str})"
            )
            if slot in parsed.sections:
                existing_drafts.append(f"{sa.canonical_heading}\n\n{parsed.sections[slot][1]}")
            else:
                existing_drafts.append(f"{sa.canonical_heading}\n\n(Section currently missing — author in full.)")

        if current_report.global_defects:
            spec_lines.append(f"- Global defects to resolve: {', '.join(current_report.global_defects)}")

        if report.track == "track_a":
            notation_ledger = parsed.sections.get(1, ("", "(Not yet authored)"))[1][:3500]
            prompt = TRACK_A_EXPANSION_PROMPT.format(
                title=title,
                domain=domain_or_epistemology,
                notation_ledger=notation_ledger,
                deficient_sections_spec="\n".join(spec_lines),
                existing_deficient_md="\n\n".join(existing_drafts)[:12000],
                corpus_md=slice_markdown_safely(corpus_md, max_chars=24000) or "(Use canonical foundations.)",
            )
        else:
            prompt = TRACK_B_EXPANSION_PROMPT.format(
                title=title,
                epistemology_class=domain_or_epistemology,
                deficient_sections_spec="\n".join(spec_lines),
                existing_deficient_md="\n\n".join(existing_drafts)[:10000],
                citation_index_md=citation_index_md or "(No external citations indexed.)",
                corpus_md=slice_markdown_safely(corpus_md, max_chars=24000) or "(Use retrieved context.)",
            )

        try:
            resp = await router.dispatch_chat(
                task_type="turn0_synthesis",
                messages=[{"role": "user", "content": prompt}],
                priority=1,
                temperature=0.25,
                max_tokens=9000,
                enable_thinking=True,
                reasoning_effort="medium",
            )
            expanded_raw = _extract_markdown_from_llm_output(resp["choices"][0]["message"]["content"])
        except Exception:
            break

        if not expanded_raw or len(expanded_raw.split()) < 40:
            break

        spliced = splice_expanded_sections(current_md, expanded_raw, spec, title=title, allowed_slots=set(target_slots))
        h = hashlib.sha256(spliced.encode("utf-8")).hexdigest()
        if h in seen_hashes:
            break
        seen_hashes.add(h)

        next_md, next_report = validate_knowledge_pack(
            spliced,
            track=report.track,
            rag_source_count=rag_source_count,
            blocklist=blocklist,
            rubric_invariants=rubric_invariants,
        )
        next_report.expansion_passes_used = pass_idx

        # Accept expansion if it strictly reduced defects or increased word count without adding defects
        if (
            next_report.total_defect_count < current_report.total_defect_count
            or (
                next_report.total_defect_count == current_report.total_defect_count
                and next_report.total_words > current_report.total_words + 50
            )
        ):
            current_md = next_md
            current_report = next_report
        else:
            break

    return current_md, current_report


# ---------------------------------------------------------------------------
# Dual-Leg Live Assembly (Zero Double SQLite Hydration + Citation Grounding)
# ---------------------------------------------------------------------------


def _extract_untrusted_tag_meta(markdown: str) -> dict[str, str]:
    m = _UNTRUSTED_TAG_META_RE.search(markdown or "")
    if not m:
        return {}
    return {k.lower(): v for k, v in _ATTR_KV_RE.findall(m.group(1))}


def _build_citation_label(span: dict[str, Any], tag_meta: dict[str, str]) -> tuple[str, str, str]:
    """Return (citation_label, publisher, source_tier) for a passage span."""
    source_url = str(span.get("source_url") or tag_meta.get("url") or "").strip()
    publisher = str(span.get("publisher") or tag_meta.get("publisher") or "").strip()
    source_tier = str(span.get("source_tier") or tag_meta.get("tier") or "").strip()
    title = str(span.get("book_title") or tag_meta.get("title") or span.get("book_id") or "").strip()

    if source_url:
        if not publisher:
            publisher = urlparse(source_url).hostname or "Web Source"
        label_title = f"{publisher} — {title}" if (title and title.lower() != publisher.lower()) else publisher
        return f"[{label_title}]({source_url})", publisher, source_tier or "live_web"

    p_start = int(span.get("page_start") or 1)
    p_end = int(span.get("page_end") or p_start)
    page_str = f"p. {p_start}" if p_start == p_end else f"pp. {p_start}-{p_end}"
    book_name = title or "Primary Book"
    return f"[{book_name}, {page_str}]", book_name, source_tier or "local_book"


def _trim_markdown_words_safely(md: str, max_words: int) -> str:
    """Trim Markdown to <= max_words at paragraph/table boundaries without breaking blocks."""
    if max_words <= 0 or len(md.split()) <= max_words:
        return md
    blocks = md.split("\n\n")
    kept: list[str] = []
    words_used = 0
    for blk in blocks:
        bw = len(blk.split())
        if words_used + bw > max_words:
            if not kept:
                lines = blk.splitlines()
                l_kept: list[str] = []
                lw_used = 0
                for ln in lines:
                    lw = len(ln.split())
                    if lw_used + lw > max_words:
                        break
                    l_kept.append(ln)
                    lw_used += lw
                return "\n".join(l_kept) if l_kept else " ".join(blk.split()[:max_words])
            break
        kept.append(blk)
        words_used += bw
    return "\n\n".join(kept)


def _budget_trim_spans(
    spans: list[dict[str, Any]],
    *,
    budget_words: int,
    min_span_words: int = 180,
) -> tuple[list[dict[str, Any]], int]:
    """Allocate word budget across all spans without greedy break dropping later competing-POV spans."""
    if not spans or budget_words <= 0:
        return [], 0
    out: list[dict[str, Any]] = []
    total_words = 0
    n = len(spans)
    for idx, span in enumerate(spans):
        md = span.get("expanded_markdown", "")
        if not md:
            continue
        remaining_slots = max(1, n - idx)
        remaining_words = max(min_span_words, budget_words - total_words)
        slot_cap = max(min_span_words, remaining_words // remaining_slots)
        trimmed = _trim_markdown_words_safely(md, slot_cap)
        w_cnt = len(trimmed.split())
        if w_cnt == 0:
            continue
        tag_meta = _extract_untrusted_tag_meta(md)
        citation_label, publisher, source_tier = _build_citation_label(span, tag_meta)
        out.append(
            {
                "book_id": span.get("book_id", ""),
                "parent_id": span.get("parent_id", ""),
                "page_start": span.get("page_start", 1),
                "page_end": span.get("page_end", 1),
                "logit": float(span.get("logit", 0.0)),
                "word_count": w_cnt,
                "visual_blob_paths": span.get("visual_blob_paths", []),
                "source_url": span.get("source_url") or tag_meta.get("url", ""),
                "publisher": publisher,
                "source_tier": source_tier,
                "citation_label": citation_label,
                "markdown": trimmed,
            }
        )
        total_words += w_cnt
    return out, total_words


async def assemble_unit_live(
    rag: BookRAGStore,
    router: ModelRouter,
    *,
    queries: list[str],
    domains: list[str] | None = None,
    topic_slug: str | None = None,
    top_k_per_query: int = 14,
    max_words: int = 36000,
    leg_a_ratio: float = 0.30,
    leg_b_ratio: float = 0.70,
) -> dict[str, Any]:
    """Parallel asyncio.gather dual-leg retrieval (Leg A live_research_chunks + Leg B frozen books)."""
    tasks: list[Any] = []
    task_legs: list[str] = []

    for q in queries:
        if topic_slug:
            tasks.append(
                rag.hybrid_retrieve_and_expand(
                    router,
                    q,
                    table_target="live",
                    topic_slug=topic_slug,
                    top_k=top_k_per_query,
                    priority=1,
                )
            )
            task_legs.append("A")

        tasks.append(
            rag.hybrid_retrieve_and_expand(
                router,
                q,
                table_target="books",
                domains=domains,
                top_k=top_k_per_query,
                expand_margin=4,
                priority=1,
            )
        )
        task_legs.append("B")

    raw_results = await asyncio.gather(*tasks, return_exceptions=True)

    leg_a_hits: list[dict[str, Any]] = []
    leg_b_hits: list[dict[str, Any]] = []
    for leg, res in zip(task_legs, raw_results):
        if isinstance(res, BaseException) or not isinstance(res, list) or not res:
            continue
        if leg == "A":
            leg_a_hits.extend(res)
        else:
            leg_b_hits.extend(res)

    seen_a: dict[str, dict[str, Any]] = {}
    for h in leg_a_hits:
        pid = h["parent_id"]
        if pid not in seen_a or h["logit"] > seen_a[pid]["logit"]:
            seen_a[pid] = h
    leg_a_spans = sorted(seen_a.values(), key=lambda x: x["logit"], reverse=True)

    leg_b_spans = coalesce_page_spans(leg_b_hits)
    # Hydrate only if expanded_markdown was missing on Leg B (zero double hydration)
    for span in leg_b_spans:
        if not span.get("expanded_markdown"):
            pages = rag._get_expanded_pages(span["book_id"], span["page_start"], span["page_end"])
            span["expanded_markdown"] = "\n\n".join(
                f"<!-- p.{p['page_num']} | {p.get('source_url') or span['book_id']} -->\n{p['markdown_text']}"
                for p in pages
            )

    if leg_a_spans and leg_b_spans:
        budget_a = int(max_words * leg_a_ratio)
        budget_b = max_words - budget_a
    elif leg_a_spans:
        budget_a, budget_b = max_words, 0
    else:
        budget_a, budget_b = 0, max_words

    passages_a, words_a = _budget_trim_spans(leg_a_spans, budget_words=budget_a)
    passages_b, words_b = _budget_trim_spans(leg_b_spans, budget_words=budget_b)
    assembled = passages_a + passages_b

    visual_paths = sorted(
        {vp for p in assembled for vp in p.get("visual_blob_paths", []) if vp}
    )

    seen_cites: set[str] = set()
    citation_index: list[dict[str, Any]] = []
    for p in assembled:
        lbl = str(p.get("citation_label") or "").strip()
        if lbl and lbl not in seen_cites:
            seen_cites.add(lbl)
            citation_index.append(
                {
                    "citation_label": lbl,
                    "publisher": p.get("publisher", ""),
                    "source_tier": p.get("source_tier", ""),
                    "source_url": p.get("source_url", ""),
                    "book_id": p.get("book_id", ""),
                    "page_start": p.get("page_start", 1),
                    "page_end": p.get("page_end", 1),
                }
            )

    tot_w = max(1, words_a + words_b)
    return {
        "queries_executed": queries,
        "leg_a_spans": len(passages_a),
        "leg_b_spans": len(passages_b),
        "passage_spans": len(assembled),
        "total_words": words_a + words_b,
        "synthesis_ratio_audit": {
            "leg_b_canonical_spans": len(passages_b),
            "leg_b_canonical_words": words_b,
            "leg_a_empirical_spans": len(passages_a),
            "leg_a_empirical_words": words_a,
            "achieved_canonical_share": round(words_b / tot_w, 4) if (words_a + words_b) > 0 else 0.70,
            "achieved_empirical_share": round(words_a / tot_w, 4) if (words_a + words_b) > 0 else 0.30,
        },
        "visual_blob_paths": visual_paths,
        "citation_index": citation_index,
        "passages": assembled,
    }


# ---------------------------------------------------------------------------
# Track B Turn-0 Synthesis (Deep Neutral Brief + Ammo/Rubric + Quality Gate)
# ---------------------------------------------------------------------------


def _format_citation_index_md(assembled_bundle: dict[str, Any]) -> str:
    idx = assembled_bundle.get("citation_index") or []
    if not idx:
        passages = assembled_bundle.get("passages") or []
        lines = []
        for i, p in enumerate(passages[:12], start=1):
            lbl = p.get("citation_label") or p.get("source_url") or p.get("book_id") or f"Source {i}"
            lines.append(f"- {lbl}")
        return "\n".join(lines) if lines else "(No external sources indexed; ground in canonical analytical frameworks.)"
    lines = [
        f"- {item['citation_label']} (tier: {item.get('source_tier', 'source')})"
        for item in idx[:16]
    ]
    return "\n".join(lines)


def _build_track_b_fallback_brief(title: str, epistemology_class: str, unit_context: dict[str, Any] | None) -> str:
    povs = str((unit_context or {}).get("competing_povs") or "Rival institutional and structural mechanisms")
    return (
        f"# {title}\n\n"
        "## 1. Core Vocabulary & Precision Distinctions\n\n"
        "| Term | Operational Definition | Scope Boundary / Contrast |\n"
        "| :--- | :--- | :--- |\n"
        f"| Core Mechanism | Primary causal transmission channel operating in {title} | Distinct from surface correlation |\n"
        "| Binding Constraint | Physical, legal, or incentive ceiling limiting feasible policies | Distinct from reversible preferences |\n"
        "| Denominator / Base Rate | Reference population or baseline rate against which effects are scaled | Distinct from raw numerator counts |\n\n"
        "## 2. The Conundrum & Binding Constraints\n\n"
        f"Analyze the primary causal mechanisms, binding constraints, and empirical falsifiers in **{title}** "
        f"(Epistemology class: `{epistemology_class}`).\n\n"
        "## 3. Rival Schools & Competing Analytical Schemas\n\n"
        f"Competing perspectives in scope: {povs}.\n\n"
        "## 4. Empirical Evidence, Base Rates & Hard Cases\n\n"
        "Identify the discriminating base rates, counterfactual baselines, and boundary cases separating the rival schemas.\n\n"
        "## 5. Unresolved Crux & Opening Analytical Provocation\n\n"
        "State your causal chain (`A -> B -> C`), identify the sharpest omitted denominator, and commit to a falsifiable condition that would overturn your position.\n"
    )


async def synthesize_turn0_artifacts(
    *,
    router: ModelRouter,
    store: StateStore,
    session_id: str,
    mode: str,
    unit_id: str | None,
    topic_slug: str,
    title: str,
    epistemology_class: str,
    assembled_bundle: dict[str, Any],
    secret_key: str,
    unit_context: dict[str, Any] | None = None,
) -> tuple[PackManifest, list[AmmoSlice]]:
    """Use Ultra 550B to synthesize a deep, neutral, quality-gated Track B brief, sealed tutor ammo, and HMAC-sealed rubric."""
    passages = assembled_bundle.get("passages") or []
    corpus_parts: list[str] = []
    for p in passages:
        lbl = p.get("citation_label") or ""
        header = f"[SOURCE: {lbl}]\n" if lbl else ""
        corpus_parts.append(f"{header}{p.get('markdown', '')}")
    corpus_md = slice_markdown_safely("\n\n---\n\n".join(corpus_parts), max_chars=60000)
    citation_index_md = _format_citation_index_md(assembled_bundle)

    curriculum_directive = ""
    if mode in ("curriculum", "nalanda") and unit_context:
        curriculum_directive = (
            "CURRICULUM CONUNDRUM SYNTHESIS (Track B):\n"
            "Synthesize a sharp, non-trivial conundrum directly from this curriculum unit's metadata "
            "collided with the retrieved book passages (and any anchored real-world case below):\n"
            f"- Title: {unit_context.get('title', title)}\n"
            f"- Domain: {unit_context.get('domain', '')}\n"
            f"- Purpose Link: {unit_context.get('purpose_link', '')}\n"
            f"- Competency Benchmark: {unit_context.get('competency_benchmark', '')}\n"
            f"- Competing POVs: {unit_context.get('competing_povs', '')}\n"
            "Frame the conundrum in the brief with a clear tension between competing schools/mechanisms "
            "while keeping all sealed rubric invariants withheld."
        )

    prompt_call1 = TRACK_B_BRIEF_PROMPT.format(
        title=title,
        epistemology_class=epistemology_class,
        curriculum_directive=curriculum_directive or "(Open inquiry conundrum.)",
        citation_index_md=citation_index_md,
        corpus_md=corpus_md or "(No local passages retrieved; ground in primary institutional frameworks.)",
    )
    prompt_call2 = TRACK_B_AMMO_RUBRIC_PROMPT.format(
        title=title,
        epistemology_class=epistemology_class,
        curriculum_directive=curriculum_directive or "(Open inquiry conundrum.)",
        citation_index_md=citation_index_md,
        corpus_md=slice_markdown_safely(corpus_md, max_chars=32000) or "(No local passages retrieved.)",
    )

    # Decoupled parallel execution so a failure in Call 1 never discards Call 2 (or vice versa)
    r1_res, r2_res = await asyncio.gather(
        router.dispatch_chat(
            task_type="turn0_synthesis",
            messages=[{"role": "user", "content": prompt_call1}],
            priority=1,
            temperature=0.25,
            max_tokens=10000,
            enable_thinking=True,
            reasoning_effort="medium",
        ),
        router.dispatch_chat(
            task_type="turn0_synthesis",
            messages=[{"role": "user", "content": prompt_call2}],
            priority=1,
            temperature=0.2,
            max_tokens=4500,
            enable_thinking=True,
            reasoning_effort="medium",
        ),
        return_exceptions=True,
    )

    # Parse Call 2 (Ammo, Rubric, Blocklist) first so blocklist/rubric can audit the brief
    d2: dict[str, Any] = {}
    used_ammo_fallback = False
    if not isinstance(r2_res, BaseException):
        try:
            parsed_d2 = parse_llm_json(r2_res["choices"][0]["message"]["content"])
            if isinstance(parsed_d2, dict):
                d2 = parsed_d2
        except Exception:
            d2 = {}

    if not isinstance(d2.get("tutor_ammo_slices"), list) or not d2["tutor_ammo_slices"]:
        used_ammo_fallback = True
        d2 = {
            "tutor_ammo_slices": [
                {
                    "slice_id": "s1",
                    "kind": "counter_evidence",
                    "title": "Primary Counter-Evidence",
                    "content": "Demand the omitted denominator and boundary condition under stress.",
                    "source_ref": topic_slug,
                },
                {
                    "slice_id": "s2",
                    "kind": "reductio",
                    "title": "Reductio Stress Test",
                    "content": "Push the learner's causal chain to its extreme boundary case.",
                    "source_ref": topic_slug,
                },
                {
                    "slice_id": "s3",
                    "kind": "omitted_denominator",
                    "title": "Omitted Denominator Check",
                    "content": "Ask what baseline rate or counterfactual cohort is missing from the numerator.",
                    "source_ref": topic_slug,
                },
                {
                    "slice_id": "s4",
                    "kind": "packet",
                    "title": "Primary Empirical Exhibit",
                    "content": "Present the core institutional constraint and ask how it reshapes incentives.",
                    "source_ref": topic_slug,
                },
            ],
            "rubric": {
                "invariants": [
                    {
                        "invariant_id": "INV_1",
                        "invariant": "Explicit causal mechanism A -> B -> C",
                        "gatekeeper": True,
                        "falsifiability_test": "Names actor, incentive, and transmission step without jargon shortcuts.",
                    },
                    {
                        "invariant_id": "INV_2",
                        "invariant": "4-part falsifier with metric, threshold, horizon, and model change",
                        "gatekeeper": True,
                        "falsifiability_test": "Specifies exact observable threshold and how thesis updates if crossed.",
                    },
                ]
            },
            "blocklist": {"atomic_terms": [], "numeric_tokens": [], "canonical_expressions": []},
        }

    ammo_slices: list[AmmoSlice] = []
    for idx, s in enumerate(d2.get("tutor_ammo_slices") or []):
        if isinstance(s, dict):
            try:
                ammo_slices.append(AmmoSlice(**s))
            except Exception:
                ammo_slices.append(
                    AmmoSlice(
                        slice_id=str(s.get("slice_id") or f"s{idx + 1}"),
                        kind="counter_evidence",
                        title=str(s.get("title") or "Counter-Evidence"),
                        content=str(s.get("content") or ""),
                        source_ref=str(s.get("source_ref") or topic_slug),
                    )
                )

    raw_rubric = d2.get("rubric")
    rubric_obj: dict[str, Any] = raw_rubric if isinstance(raw_rubric, dict) else {"invariants": []}
    rubric_inv_texts = [
        str(inv.get("invariant") or "")
        for inv in (rubric_obj.get("invariants") or [])
        if isinstance(inv, dict) and inv.get("invariant")
    ]
    raw_blocklist = d2.get("blocklist")
    clean_blocklist: dict[str, Any] = (
        {str(k): v for k, v in raw_blocklist.items()} if isinstance(raw_blocklist, dict) else {}
    )
    try:
        blocklist = SealedConceptBlocklist(**clean_blocklist)
    except Exception:
        blocklist = SealedConceptBlocklist()

    # Parse Call 1 (Neutral Learner Brief)
    used_brief_fallback = False
    brief_md = ""
    if not isinstance(r1_res, BaseException):
        try:
            brief_md = _extract_markdown_from_llm_output(
                r1_res["choices"][0]["message"]["content"], json_field="learner_brief_md"
            )
        except Exception:
            brief_md = ""

    if not brief_md.strip():
        used_brief_fallback = True
        brief_md = _build_track_b_fallback_brief(title, epistemology_class, unit_context)

    # Programmatic Quality Gate + bounded surgical auto-expansion (max 2 passes)
    rag_src_cnt = len(assembled_bundle.get("citation_index") or []) or len(passages)
    brief_md, quality_report = validate_knowledge_pack(
        brief_md,
        track="track_b",
        rag_source_count=rag_src_cnt,
        blocklist=blocklist,
        rubric_invariants=rubric_inv_texts,
    )
    if not used_brief_fallback and not quality_report.passed:
        brief_md, quality_report = await expand_shallow_sections(
            router=router,
            md=brief_md,
            report=quality_report,
            title=title,
            domain_or_epistemology=epistemology_class,
            corpus_md=corpus_md,
            citation_index_md=citation_index_md,
            rag_source_count=rag_src_cnt,
            blocklist=blocklist,
            rubric_invariants=rubric_inv_texts,
            max_passes=2,
        )
    quality_report.is_fallback = used_brief_fallback or used_ammo_fallback

    ammo_md = "\n\n".join(f"## {s.slice_id}: {s.title} ({s.kind})\n{s.content}" for s in ammo_slices)
    sealed_b64, rubric_sha = seal_rubric(rubric_obj, secret_key)

    sdir = store.session_dir(session_id)
    brief_path = sdir / "01_learner_brief.md"
    ammo_path = sdir / "03_tutor_ammo.md"
    rubric_path = sdir / ".sealed_rubric.b64"
    quality_path = sdir / "quality_gate_report.json"
    for p in (brief_path, ammo_path, rubric_path, quality_path):
        assert_outside_vault(p, store.obsidian_vault_path)

    atomic_write_text(brief_path, brief_md)
    atomic_write_text(ammo_path, ammo_md)
    atomic_write_text(rubric_path, sealed_b64)
    atomic_write_text(quality_path, json.dumps(quality_report.to_summary_dict(), indent=2, ensure_ascii=False))

    manifest = PackManifest(
        session_id=session_id,
        mode=mode,  # type: ignore[arg-type]
        unit_id=unit_id,
        topic_slug=topic_slug,
        title=title,
        epistemology_class=epistemology_class,
        brief_path=str(brief_path),
        ammo_path=str(ammo_path),
        rubric_path=str(rubric_path),
        rubric_sha256=rubric_sha,
        blocklist=blocklist,
    )
    return manifest, ammo_slices
