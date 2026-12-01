import type { HintLadderStep, MathExercise } from "../../api/types";

export type NormalizedExerciseTier =
  | "foundational"
  | "computational"
  | "structural"
  | "edge_case"
  | "derivation"
  | "proof"
  | "synthesis";

export interface NormalizedExercise extends MathExercise {
  normalizedTier: NormalizedExerciseTier;
  tierLabel: string;
  tierBadgeClass: string;
  normalizedHints: HintLadderStep[];
  displayOrder: number;
}

export interface ErrorCategoryInfo {
  code: string;
  label: string;
  badgeClass: string;
}

const TIER_META: Record<
  NormalizedExerciseTier,
  { label: string; badgeClass: string }
> = {
  foundational: { label: "Foundational", badgeClass: "pill pill-teal" },
  computational: { label: "Computational", badgeClass: "pill pill-amber" },
  structural: { label: "Structural", badgeClass: "pill pill-blue" },
  edge_case: { label: "Trap / Edge-Case", badgeClass: "pill pill-rose" },
  derivation: { label: "Derivation", badgeClass: "pill pill-violet" },
  proof: { label: "Proof", badgeClass: "pill pill-violet" },
  synthesis: { label: "Synthesis", badgeClass: "pill pill-amber" },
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
    (ex as MathExercise & { difficulty_tier?: string }).difficulty_tier ??
      ex.difficulty ??
      ex.tier ??
      ex.kind ??
      "computational",
  )
    .trim()
    .toLowerCase()
    .replace(/[\s-]+/g, "_");

  if (raw === "foundational" || raw === "foundation" || raw === "warmup" || raw === "basic" || raw === "1") {
    return "foundational";
  }
  if (raw === "computational" || raw === "compute" || raw === "calculation" || raw === "2") {
    return "computational";
  }
  if (raw === "structural" || raw === "conceptual" || raw === "3") {
    return "structural";
  }
  if (
    raw === "trap_edge_case" ||
    raw === "edge_case" ||
    raw === "trap" ||
    raw === "boundary" ||
    raw === "counterexample" ||
    raw === "4"
  ) {
    return "edge_case";
  }
  if (raw === "derivation" || raw === "derive" || raw === "5") {
    return "derivation";
  }
  if (raw === "proof" || raw === "formal_proof" || raw === "6") {
    return "proof";
  }
  if (raw === "synthesis" || raw === "capstone" || raw === "benchmark" || raw === "7") {
    return "synthesis";
  }

  return "computational";
}

function normalizeHints(ex: MathExercise): HintLadderStep[] {
  const steps: HintLadderStep[] = [];

  if (Array.isArray(ex.hint_ladder) && ex.hint_ladder.length > 0) {
    ex.hint_ladder.forEach((step, idx) => {
      if (!step || typeof step.text !== "string" || !step.text.trim()) return;
      steps.push({
        level: typeof step.level === "number" && Number.isFinite(step.level) ? step.level : idx + 1,
        label: step.label?.trim() || undefined,
        text: step.text.trim(),
        unlocked: step.unlocked,
      });
    });
  } else {
    const rawHints = Array.isArray(ex.hints) && ex.hints.length > 0
      ? ex.hints
      : (ex as MathExercise & { unlocked_hints?: string[] }).unlocked_hints;
    if (Array.isArray(rawHints) && rawHints.length > 0) {
      rawHints.forEach((hintText, idx) => {
        if (typeof hintText !== "string" || !hintText.trim()) return;
        steps.push({
          level: idx + 1,
          text: hintText.trim(),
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
    const displayOrder =
      typeof ex.order === "number" && Number.isFinite(ex.order)
        ? ex.order
        : idx + 1;

    return {
      ...ex,
      normalizedTier,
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
