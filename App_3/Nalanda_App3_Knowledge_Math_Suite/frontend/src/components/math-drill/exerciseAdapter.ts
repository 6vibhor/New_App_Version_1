import type { HintLadderStep, MathExercise } from "../../api/types";

export type NormalizedExerciseTier =
  | "foundational"
  | "computational"
  | "structural"
  | "edge_case"
  | "derivation"
  | "proof"
  | "synthesis";

export type ProgressiveDifficultyBand = "tier1_foundation" | "tier2_intermediate" | "tier3_oxford";

export interface NormalizedExercise extends MathExercise {
  normalizedTier: NormalizedExerciseTier;
  difficultyBand: ProgressiveDifficultyBand;
  difficultyBandLabel: string;
  tierLabel: string;
  tierBadgeClass: string;
  normalizedHints: Array<HintLadderStep & { rung_type?: string; target_section_slot?: number }>;
  displayOrder: number;
}

export interface ErrorCategoryInfo {
  code: string;
  label: string;
  badgeClass: string;
}

export const PROGRESSIVE_TIER_BANDS: ReadonlyArray<{
  id: ProgressiveDifficultyBand;
  shortLabel: string;
  fullLabel: string;
  description: string;
}> = [
  {
    id: "tier1_foundation",
    shortLabel: "Tier 1: Foundation Warmup",
    fullLabel: "Tier 1 · Foundation Warmup (Direct Axioms & Mechanics)",
    description: "Single-axiom application, core equilibrium mechanics, and closed-form setup.",
  },
  {
    id: "tier2_intermediate",
    shortLabel: "Tier 2: Intermediate Synthesis",
    fullLabel: "Tier 2 · Intermediate Synthesis (Multi-Step & Boundary Traps)",
    description: "Constrained optimization, comparative statics, and domain/singularity edge cases.",
  },
  {
    id: "tier3_oxford",
    shortLabel: "Tier 3: Oxford Tutorial Mastery",
    fullLabel: "Tier 3 · Oxford Tutorial & Olympiad Mastery (Formal Derivations)",
    description: "Unseen cross-concept formal derivations, threshold bifurcations, and capstone synthesis.",
  },
];

const TIER_META: Record<
  NormalizedExerciseTier,
  { label: string; badgeClass: string; band: ProgressiveDifficultyBand }
> = {
  foundational: {
    label: "Tier 1 · Foundation Warmup",
    badgeClass: "pill pill-teal",
    band: "tier1_foundation",
  },
  computational: {
    label: "Tier 1 · Foundation Compute",
    badgeClass: "pill pill-teal",
    band: "tier1_foundation",
  },
  structural: {
    label: "Tier 2 · Intermediate Structural",
    badgeClass: "pill pill-amber",
    band: "tier2_intermediate",
  },
  edge_case: {
    label: "Tier 2 · Intermediate Edge-Case",
    badgeClass: "pill pill-rose",
    band: "tier2_intermediate",
  },
  derivation: {
    label: "Tier 3 · Oxford Derivation",
    badgeClass: "pill pill-violet",
    band: "tier3_oxford",
  },
  proof: {
    label: "Tier 3 · Formal Proof",
    badgeClass: "pill pill-violet",
    band: "tier3_oxford",
  },
  synthesis: {
    label: "Tier 3 · Oxford Tutorial Mastery",
    badgeClass: "pill pill-amber",
    band: "tier3_oxford",
  },
};

function mapNumericTier(tierNum: number): NormalizedExerciseTier {
  switch (tierNum) {
    case 1:
      return "foundational";
    case 2:
      return "computational";
    case 3:
      return "structural";
    case 4:
      return "edge_case";
    case 5:
      return "derivation";
    case 6:
      return "proof";
    default:
      return tierNum >= 7 ? "synthesis" : "computational";
  }
}

function resolveTier(ex: MathExercise): NormalizedExerciseTier {
  if (typeof ex.tier === "number" && Number.isFinite(ex.tier)) {
    return mapNumericTier(ex.tier);
  }

  const raw = String(
    (ex as MathExercise & { subtier?: string; difficulty_tier?: string }).subtier ??
      (ex as MathExercise & { difficulty_tier?: string }).difficulty_tier ??
      ex.difficulty ??
      ex.tier ??
      ex.kind ??
      "computational",
  )
    .trim()
    .toLowerCase()
    .replace(/[\s-]+/g, "_");

  if (
    raw === "foundational" ||
    raw === "foundation" ||
    raw === "foundation_axiom" ||
    raw === "warmup" ||
    raw === "basic" ||
    raw === "1"
  ) {
    return "foundational";
  }
  if (
    raw === "computational" ||
    raw === "foundation_compute" ||
    raw === "compute" ||
    raw === "calculation" ||
    raw === "2"
  ) {
    return "computational";
  }
  if (
    raw === "structural" ||
    raw === "intermediate_structural" ||
    raw === "intermediate" ||
    raw === "conceptual" ||
    raw === "3"
  ) {
    return "structural";
  }
  if (
    raw === "trap_edge_case" ||
    raw === "intermediate_edge_case" ||
    raw === "edge_case" ||
    raw === "trap" ||
    raw === "boundary" ||
    raw === "counterexample" ||
    raw === "4"
  ) {
    return "edge_case";
  }
  if (raw === "derivation" || raw === "olympic_derivation" || raw === "derive" || raw === "5") {
    return "derivation";
  }
  if (raw === "proof" || raw === "formal_proof" || raw === "6") {
    return "proof";
  }
  if (
    raw === "synthesis" ||
    raw === "oxford_tutorial_synthesis" ||
    raw === "olympic_oxford" ||
    raw === "capstone" ||
    raw === "benchmark" ||
    raw === "7"
  ) {
    return "synthesis";
  }

  return "computational";
}

function resolveBand(
  ex: MathExercise,
  normalizedTier: NormalizedExerciseTier,
): ProgressiveDifficultyBand {
  const rawBand = String(
    (ex as MathExercise & { difficulty_band?: string }).difficulty_band ?? "",
  )
    .trim()
    .toLowerCase();
  if (rawBand === "foundation" || rawBand === "tier1_foundation") {
    return "tier1_foundation";
  }
  if (rawBand === "intermediate" || rawBand === "tier2_intermediate") {
    return "tier2_intermediate";
  }
  if (rawBand === "olympic_oxford" || rawBand === "tier3_oxford") {
    return "tier3_oxford";
  }
  return TIER_META[normalizedTier].band;
}

const CANONICAL_4STEP_LABELS = [
  "Step 1 · Conceptual Anchor",
  "Step 2 · Structural Setup",
  "Step 3 · Intermediate Invariant",
  "Step 4 · Near-Terminal Check",
];

function normalizeHints(
  ex: MathExercise,
): Array<HintLadderStep & { rung_type?: string; target_section_slot?: number }> {
  const steps: Array<HintLadderStep & { rung_type?: string; target_section_slot?: number }> = [];

  if (Array.isArray(ex.hint_ladder) && ex.hint_ladder.length > 0) {
    ex.hint_ladder.forEach((step, idx) => {
      if (!step || typeof step.text !== "string" || !step.text.trim()) return;
      const extStep = step as HintLadderStep & {
        rung_type?: string;
        target_section_slot?: number;
      };
      steps.push({
        level:
          typeof step.level === "number" && Number.isFinite(step.level) ? step.level : idx + 1,
        label: step.label?.trim() || CANONICAL_4STEP_LABELS[Math.min(3, idx)],
        text: step.text.trim(),
        unlocked: step.unlocked,
        rung_type: extStep.rung_type,
        target_section_slot: extStep.target_section_slot,
      });
    });
  } else {
    const rawHints =
      Array.isArray(ex.hints) && ex.hints.length > 0
        ? ex.hints
        : (ex as MathExercise & { unlocked_hints?: string[] }).unlocked_hints;
    if (Array.isArray(rawHints) && rawHints.length > 0) {
      rawHints.forEach((hintText, idx) => {
        if (typeof hintText !== "string" || !hintText.trim()) return;
        steps.push({
          level: idx + 1,
          label: CANONICAL_4STEP_LABELS[Math.min(3, idx)],
          text: hintText.trim(),
          unlocked: true,
        });
      });
    }
  }

  steps.sort((a, b) => a.level - b.level);
  return steps;
}

export function normalizeMathExercises(
  exercises?: MathExercise[],
): NormalizedExercise[] {
  if (!Array.isArray(exercises) || exercises.length === 0) {
    return [];
  }

  return exercises.map((ex, idx) => {
    const normalizedTier = resolveTier(ex);
    const meta = TIER_META[normalizedTier];
    const difficultyBand = resolveBand(ex, normalizedTier);
    const bandObj =
      PROGRESSIVE_TIER_BANDS.find((b) => b.id === difficultyBand) ??
      PROGRESSIVE_TIER_BANDS[0];
    const displayOrder =
      typeof ex.order === "number" && Number.isFinite(ex.order)
        ? ex.order
        : idx + 1;

    return {
      ...ex,
      normalizedTier,
      difficultyBand,
      difficultyBandLabel: bandObj.shortLabel,
      tierLabel: meta.label,
      tierBadgeClass: meta.badgeClass,
      normalizedHints: normalizeHints(ex),
      displayOrder,
    };
  });
}

const KNOWN_ERROR_CATEGORIES: Record<string, ErrorCategoryInfo> = {
  conceptual_error: {
    code: "conceptual_error",
    label: "Conceptual Gap",
    badgeClass: "pill pill-rose",
  },
  conceptual_gap: {
    code: "conceptual_error",
    label: "Conceptual Gap",
    badgeClass: "pill pill-rose",
  },
  boundary_trap: {
    code: "boundary_trap",
    label: "Domain / Boundary Trap",
    badgeClass: "pill pill-amber",
  },
  domain_error: {
    code: "boundary_trap",
    label: "Domain / Boundary Trap",
    badgeClass: "pill pill-amber",
  },
  algebraic_slip: {
    code: "algebraic_slip",
    label: "Algebraic / Sign Slip",
    badgeClass: "pill pill-amber",
  },
  sign_error: {
    code: "algebraic_slip",
    label: "Algebraic / Sign Slip",
    badgeClass: "pill pill-amber",
  },
  syntax_or_ocr_ambiguity: {
    code: "syntax_or_ocr_ambiguity",
    label: "Syntax / OCR Ambiguity",
    badgeClass: "pill pill-blue",
  },
  syntax_error: {
    code: "syntax_or_ocr_ambiguity",
    label: "Syntax / OCR Ambiguity",
    badgeClass: "pill pill-blue",
  },
  steps_missing: {
    code: "steps_missing",
    label: "Missing Steps",
    badgeClass: "pill pill-violet",
  },
  missing_steps: {
    code: "steps_missing",
    label: "Missing Steps",
    badgeClass: "pill pill-violet",
  },
  clarifying_question: {
    code: "clarifying_question",
    label: "Clarification",
    badgeClass: "pill pill-teal",
  },
};

function formatUnknownCategoryLabel(raw: string): string {
  return raw
    .trim()
    .replace(/[_-]+/g, " ")
    .replace(/\b\w/g, (ch) => ch.toUpperCase());
}

export function classifyErrorCategory(
  errorCategory?: string | null,
  sympyDetail?: string,
  diagnosis?: string,
): ErrorCategoryInfo | null {
  if (errorCategory && errorCategory.trim()) {
    const key = errorCategory.trim().toLowerCase().replace(/[\s-]+/g, "_");
    if (KNOWN_ERROR_CATEGORIES[key]) {
      return KNOWN_ERROR_CATEGORIES[key];
    }
    return {
      code: key,
      label: formatUnknownCategoryLabel(errorCategory),
      badgeClass: "pill pill-rose",
    };
  }

  const combined = `${sympyDetail || ""} ${diagnosis || ""}`.trim().toLowerCase();
  if (!combined) return null;

  if (
    combined.includes("parse") ||
    combined.includes("syntax") ||
    combined.includes("ocr") ||
    combined.includes("unrecognized") ||
    combined.includes("could not interpret") ||
    combined.includes("ambiguous expression")
  ) {
    return KNOWN_ERROR_CATEGORIES.syntax_or_ocr_ambiguity;
  }

  if (
    combined.includes("domain") ||
    combined.includes("boundary") ||
    combined.includes("edge case") ||
    combined.includes("singular") ||
    combined.includes("divide by zero") ||
    combined.includes("endpoint") ||
    combined.includes("hypothesis")
  ) {
    return KNOWN_ERROR_CATEGORIES.boundary_trap;
  }

  if (
    combined.includes("sign") ||
    combined.includes("factor of") ||
    combined.includes("algebra") ||
    combined.includes("arithmetic") ||
    combined.includes("off by") ||
    combined.includes("constant") ||
    combined.includes("negative")
  ) {
    return KNOWN_ERROR_CATEGORIES.algebraic_slip;
  }

  if (
    combined.includes("missing step") ||
    combined.includes("show your") ||
    combined.includes("derivation") ||
    combined.includes("justify") ||
    combined.includes("incomplete")
  ) {
    return KNOWN_ERROR_CATEGORIES.steps_missing;
  }

  if (combined.includes("clarif")) {
    return KNOWN_ERROR_CATEGORIES.clarifying_question;
  }

  return KNOWN_ERROR_CATEGORIES.conceptual_error;
}
