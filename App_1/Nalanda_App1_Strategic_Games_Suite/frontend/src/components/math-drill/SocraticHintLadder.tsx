import { BookOpen, ChevronDown, ChevronRight, Lightbulb, Sparkles } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import type { StudyPackHeading } from "../../utils/studyPackParser";
import { MarkdownMath } from "../MarkdownMath";
import type { NormalizedExercise } from "./exerciseAdapter";

interface SocraticHintLadderProps {
  exercise: NormalizedExercise;
  manualHeadings: StudyPackHeading[];
  hintsRevealed: number;
  onRevealNextHint: () => void;
  onJumpToManualSection?: (headingId: string) => void;
}

interface ResolvedHintStep {
  level: number;
  label: string;
  text: string;
  targetHeadingId?: string;
  targetHeadingTitle?: string;
}

function findHeading(
  headings: StudyPackHeading[],
  keywords: string[],
): StudyPackHeading | undefined {
  for (const kw of keywords) {
    const found = headings.find((h) => h.text.toLowerCase().includes(kw));
    if (found) return found;
  }
  return undefined;
}

export function SocraticHintLadder({
  exercise,
  manualHeadings,
  hintsRevealed,
  onRevealNextHint,
  onJumpToManualSection,
}: SocraticHintLadderProps) {
  const [expanded, setExpanded] = useState(true);

  // Reset local collapse state cleanly when switching exercises
  useEffect(() => {
    setExpanded(true);
  }, [exercise.exercise_id]);

  const steps: ResolvedHintStep[] = useMemo(() => {
    const notationHeading =
      findHeading(manualHeadings, ["notation", "definition", "axiom", "theorem", "intuition"]) ??
      manualHeadings[0];
    const setupHeading =
      findHeading(manualHeadings, ["derivation", "proof", "counterexample", "edge", "trap"]) ??
      manualHeadings[Math.min(2, Math.max(0, manualHeadings.length - 1))];
    const exampleHeading =
      findHeading(manualHeadings, ["worked example", "example", "mastery", "checklist"]) ??
      manualHeadings[Math.min(4, Math.max(0, manualHeadings.length - 1))];

    if (exercise.normalizedHints.length > 0) {
      return exercise.normalizedHints.map((h, idx) => {
        const heading = idx === 0 ? notationHeading : idx === 1 ? setupHeading : exampleHeading;
        return {
          level: h.level,
          label: h.label || `Hint ${idx + 1}`,
          text: h.text,
          targetHeadingId: heading?.id,
          targetHeadingTitle: heading?.text,
        };
      });
    }

    const symbolsText =
      exercise.free_symbols && exercise.free_symbols.length > 0
        ? `Check how your expression depends on the free symbols: \`${exercise.free_symbols.join("`, `")}\`.`
        : "Verify all symbols and dimensions match the definitions in the Study Pack.";

    const conceptsText =
      exercise.concepts_tested && exercise.concepts_tested.length > 0
        ? `Key concepts tested: **${exercise.concepts_tested.join("**, **")}**.`
        : "Identify the governing theorem or invariant before manipulating symbols.";

    return [
      {
        level: 1,
        label: "Tier 1 · Governing Invariant & Notation",
        text: `${conceptsText} ${symbolsText} Expected answer form: \`${exercise.answer_type}\`.`,
        targetHeadingId: notationHeading?.id,
        targetHeadingTitle: notationHeading?.text,
      },
      {
        level: 2,
        label: "Tier 2 · Structural Setup & Boundary Check",
        text:
          exercise.normalizedTier === "edge_case"
            ? "Inspect every hypothesis and boundary condition (domain endpoints, singularities, zero denominators, or degenerate limits) before simplifying."
            : "Write down the exact governing equation or identity first, then check whether a substitution, symmetry, or boundary constraint simplifies the structure.",
        targetHeadingId: setupHeading?.id,
        targetHeadingTitle: setupHeading?.text,
      },
      {
        level: 3,
        label: "Tier 3 · First-Step Strategy",
        text: "Isolate the target quantity step-by-step, verify your intermediate step on a simple sanity-check value (like $0$ or $1$ where valid), and write the simplified final expression cleanly.",
        targetHeadingId: exampleHeading?.id,
        targetHeadingTitle: exampleHeading?.text,
      },
    ];
  }, [exercise, manualHeadings]);

  const totalHints = steps.length;
  const clampedRevealed = Math.max(0, Math.min(hintsRevealed, totalHints));
  const canRevealMore = clampedRevealed < totalHints;

  return (
    <div className="rounded-xl border border-[#8b7fff]/25 bg-[#8b7fff]/[0.05] px-3 py-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <button
          type="button"
          onClick={() => setExpanded((v) => !v)}
          className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-[#cfc8ff] hover:text-white cursor-pointer"
        >
          {expanded ? (
            <ChevronDown className="h-3.5 w-3.5 text-[#8b7fff]" />
          ) : (
            <ChevronRight className="h-3.5 w-3.5 text-[#8b7fff]" />
          )}
          <Lightbulb className="h-3.5 w-3.5 text-[#e8b84b]" />
          <span>Socratic Hint Ladder</span>
          <span className="rounded-full border border-[#8b7fff]/30 bg-[#8b7fff]/15 px-1.5 py-0.5 text-[10px] stat-number text-[#cfc8ff]">
            {clampedRevealed}/{totalHints}
          </span>
        </button>

        {canRevealMore && (
          <button
            type="button"
            onClick={() => {
              setExpanded(true);
              onRevealNextHint();
            }}
            className="btn-ghost-gold inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-[11px] font-medium cursor-pointer"
          >
            <Sparkles className="h-3 w-3" />
            <span>Reveal Hint {clampedRevealed + 1}</span>
          </button>
        )}
      </div>

      {expanded && clampedRevealed > 0 && (
        <div className="mt-2 space-y-2 border-t border-white/10 pt-2">
          {steps.slice(0, clampedRevealed).map((step, idx) => (
            <div
              key={`${exercise.exercise_id}-hint-${step.level}-${idx}`}
              className="rounded-lg border border-white/10 bg-[#05050b]/55 px-2.5 py-2 text-xs text-[#f3efe4]/85"
            >
              <div className="mb-1 flex flex-wrap items-center justify-between gap-2">
                <span className="text-[10px] font-bold uppercase tracking-wider text-[#e8b84b]">
                  {step.label}
                </span>
                {step.targetHeadingId && onJumpToManualSection && (
                  <button
                    type="button"
                    onClick={() => onJumpToManualSection(step.targetHeadingId!)}
                    className="inline-flex items-center gap-1 rounded-md border border-[#e8b84b]/25 bg-[#e8b84b]/10 px-2 py-0.5 text-[10px] font-medium text-[#f6dfa0] hover:bg-[#e8b84b]/20 cursor-pointer"
                  >
                    <BookOpen className="h-2.5 w-2.5" />
                    <span className="max-w-[180px] truncate">
                      {step.targetHeadingTitle || "Jump to Study Pack"}
                    </span>
                  </button>
                )}
              </div>
              <div className="text-xs leading-relaxed">
                <MarkdownMath content={step.text} enableHeadingIds={false} />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
