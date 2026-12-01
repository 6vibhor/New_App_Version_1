import { BookOpen, ChevronDown, ChevronRight, Lightbulb, Lock, Sparkles } from "lucide-react";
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
  rungType: string;
  label: string;
  text: string;
  unlocked: boolean;
  targetHeadingId?: string;
  targetHeadingTitle?: string;
}

const FOUR_STEP_DEFAULT_META = [
  {
    level: 1,
    rungType: "conceptual_anchor",
    label: "Step 1 · Conceptual Anchor",
    keywords: ["executive digest", "notation", "first-principles", "intuition", "definition"],
  },
  {
    level: 2,
    rungType: "structural_setup",
    label: "Step 2 · Structural Setup",
    keywords: ["formal definition", "axiom", "theorem", "mental model", "visual"],
  },
  {
    level: 3,
    rungType: "intermediate_invariant",
    label: "Step 3 · Intermediate Invariant",
    keywords: ["derivation", "proof", "collapsible", "lagrangian"],
  },
  {
    level: 4,
    rungType: "near_terminal_check",
    label: "Step 4 · Near-Terminal Check",
    keywords: ["counterexample", "boundary", "worked", "example", "checklist"],
  },
];

function findHeading(
  headings: StudyPackHeading[],
  keywords: string[],
  slotFallbackIdx: number,
): StudyPackHeading | undefined {
  for (const kw of keywords) {
    const found = headings.find((h) => h.text.toLowerCase().includes(kw));
    if (found) return found;
  }
  const h2s = headings.filter((h) => h.level === 2);
  if (h2s.length > 0) {
    return h2s[Math.min(slotFallbackIdx, h2s.length - 1)];
  }
  return headings[0];
}

export function SocraticHintLadder({
  exercise,
  manualHeadings,
  hintsRevealed,
  onRevealNextHint,
  onJumpToManualSection,
}: SocraticHintLadderProps) {
  const [drawerOpen, setDrawerOpen] = useState(true);
  const [openRungs, setOpenRungs] = useState<Record<number, boolean>>({ 1: true, 2: true, 3: true, 4: true });

  useEffect(() => {
    setDrawerOpen(true);
    setOpenRungs({ 1: true, 2: true, 3: true, 4: true });
  }, [exercise.exercise_id]);

  const steps: ResolvedHintStep[] = useMemo(() => {
    const symbolsText =
      exercise.free_symbols && exercise.free_symbols.length > 0
        ? `Check how your expression depends on the free symbols: \`${exercise.free_symbols.join("`, `")}\`.`
        : "Verify all symbols and dimensions match the definitions in the Study Pack.";

    const fallbackTexts = [
      `Identify which governing definition, axiom, or conservation principle directly anchors this ${exercise.tierLabel} problem. ${symbolsText}`,
      "Write down the structural mathematical setup (e.g., Lagrangian, state-space partition, or first-order condition) before simplifying.",
      "Isolate the decisive intermediate invariant, symmetry ratio, or cancellation milestone midway through the derivation.",
      `Perform a near-terminal boundary, sign, or dimensional check on your penultimate step before writing the final \`${exercise.answer_type}\` answer.`,
    ];

    const maxCount = Math.max(4, exercise.normalizedHints.length);
    return Array.from({ length: maxCount }, (_, idx) => {
      const meta = FOUR_STEP_DEFAULT_META[Math.min(3, idx)];
      const existing = exercise.normalizedHints[idx];
      const heading = findHeading(manualHeadings, meta.keywords, idx);
      const isUnlocked = idx < hintsRevealed || Boolean(existing?.unlocked && idx < hintsRevealed);
      return {
        level: idx + 1,
        rungType: existing?.rung_type || meta.rungType,
        label: existing?.label || meta.label,
        text: existing?.text || fallbackTexts[Math.min(3, idx)],
        unlocked: isUnlocked,
        targetHeadingId: heading?.id,
        targetHeadingTitle: heading?.text,
      };
    });
  }, [exercise, manualHeadings, hintsRevealed]);

  const totalHints = steps.length;
  const clampedRevealed = Math.max(0, Math.min(hintsRevealed, totalHints));
  const canRevealMore = clampedRevealed < totalHints;

  const toggleRung = (lvl: number) => {
    setOpenRungs((prev) => ({ ...prev, [lvl]: !prev[lvl] }));
  };

  return (
    <div className="rounded-2xl border border-[#E5B84B]/22 bg-white/[0.025] px-3.5 py-2.5 backdrop-blur-xl">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <button
          type="button"
          onClick={() => setDrawerOpen((v) => !v)}
          className="inline-flex items-center gap-2 text-xs font-semibold text-[#F5F5F7] hover:text-[#E5B84B] cursor-pointer"
        >
          {drawerOpen ? (
            <ChevronDown className="h-3.5 w-3.5 text-[#E5B84B]" />
          ) : (
            <ChevronRight className="h-3.5 w-3.5 text-[#E5B84B]" />
          )}
          <Lightbulb className="h-3.5 w-3.5 text-[#E5B84B]" />
          <span>4-Step Zero-Leak Socratic Hint Ladder</span>
          <span className="rounded-full border border-[#E5B84B]/35 bg-[#E5B84B]/15 px-2 py-0.5 text-[10.5px] stat-number text-[#E5B84B]">
            {clampedRevealed}/{totalHints} Unlocked
          </span>
        </button>

        {canRevealMore && (
          <button
            type="button"
            onClick={() => {
              const nextLvl = clampedRevealed + 1;
              setDrawerOpen(true);
              setOpenRungs((prev) => ({ ...prev, [nextLvl]: true }));
              onRevealNextHint();
            }}
            className="btn-ghost-gold inline-flex items-center gap-1.5 rounded-xl px-3 py-1 text-[11px] font-semibold cursor-pointer"
          >
            <Sparkles className="h-3 w-3" />
            <span>
              Unlock {steps[clampedRevealed]?.label || `Step ${clampedRevealed + 1}`}
            </span>
          </button>
        )}
      </div>

      {drawerOpen && (
        <div className="mt-2.5 space-y-2 border-t border-white/10 pt-2.5">
          {steps.map((step, idx) => {
            const isUnlocked = idx < clampedRevealed;
            const isRungOpen = Boolean(openRungs[step.level]);
            return (
              <div
                key={`${exercise.exercise_id}-hint-rung-${step.level}`}
                className={`rounded-xl border transition-all ${
                  isUnlocked
                    ? "border-[#E5B84B]/28 bg-[#090A0F]/65"
                    : "border-white/10 bg-white/[0.015] opacity-65"
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2 px-3 py-2">
                  <button
                    type="button"
                    disabled={!isUnlocked}
                    onClick={() => toggleRung(step.level)}
                    className="inline-flex items-center gap-1.5 text-left text-[11px] font-semibold text-[#F5F5F7] disabled:cursor-default cursor-pointer"
                  >
                    {isUnlocked ? (
                      isRungOpen ? (
                        <ChevronDown className="h-3.5 w-3.5 text-[#E5B84B]" />
                      ) : (
                        <ChevronRight className="h-3.5 w-3.5 text-[#E5B84B]" />
                      )
                    ) : (
                      <Lock className="h-3 w-3 text-[#F5F5F7]/45" />
                    )}
                    <span className={isUnlocked ? "text-[#E5B84B]" : "text-[#F5F5F7]/55"}>
                      {step.label}
                    </span>
                  </button>

                  {isUnlocked && step.targetHeadingId && onJumpToManualSection && (
                    <button
                      type="button"
                      onClick={() => onJumpToManualSection(step.targetHeadingId!)}
                      className="inline-flex items-center gap-1 rounded-lg border border-[#E5B84B]/25 bg-[#E5B84B]/10 px-2 py-0.5 text-[10px] font-medium text-[#E5B84B] hover:bg-[#E5B84B]/20 cursor-pointer"
                    >
                      <BookOpen className="h-2.5 w-2.5" />
                      <span className="max-w-[190px] truncate">
                        {step.targetHeadingTitle || "Jump to Reading Room"}
                      </span>
                    </button>
                  )}
                </div>

                {isUnlocked && isRungOpen && (
                  <div className="border-t border-white/10 px-3 py-2.5 text-xs leading-relaxed text-[#F5F5F7]/90 animate-fade-up">
                    <MarkdownMath content={step.text} enableHeadingIds={false} />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
