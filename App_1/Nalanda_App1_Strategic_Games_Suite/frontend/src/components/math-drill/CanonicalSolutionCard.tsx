import { ArrowRight, CheckCircle2, KeyRound, LockOpen } from "lucide-react";
import { MarkdownMath } from "../MarkdownMath";
import type { NormalizedExercise } from "./exerciseAdapter";

interface CanonicalSolutionCardProps {
  exercise: NormalizedExercise;
  hasNextUnsolved: boolean;
  onNextUnsolved?: () => void;
  allSolved?: boolean;
}

export function CanonicalSolutionCard({
  exercise,
  hasNextUnsolved,
  onNextUnsolved,
  allSolved,
}: CanonicalSolutionCardProps) {
  // Strict 2-attempt spoiler firewall
  const isUnlocked = Boolean(
    exercise.solution_unlocked || exercise.solved || exercise.attempts >= 2,
  );
  if (!isUnlocked) {
    return null;
  }

  const canonicalAnswer = exercise.canonical_answer?.trim();
  const stepByStepKey = exercise.step_by_step_key?.trim();
  const studentAnswer = exercise.last_student_answer?.trim();

  if (!canonicalAnswer && !stepByStepKey) {
    return null;
  }

  const canonicalMathContent =
    canonicalAnswer && canonicalAnswer.includes("$")
      ? canonicalAnswer
      : canonicalAnswer
        ? `$${canonicalAnswer}$`
        : "";

  return (
    <div className="rounded-2xl border border-amber-400/35 bg-amber-400/[0.07] p-4 space-y-3 animate-fade-up">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          {exercise.solved ? (
            <CheckCircle2 className="h-4 w-4 text-emerald-300" />
          ) : (
            <LockOpen className="h-4 w-4 text-[#e8b84b]" />
          )}
          <span className="text-xs font-bold uppercase tracking-[0.16em] text-[#e8b84b]">
            {exercise.solved
              ? "Verified Canonical Solution"
              : "2-Attempt Firewall · Canonical Solution Unlocked"}
          </span>
        </div>

        {hasNextUnsolved && onNextUnsolved && (
          <button
            type="button"
            onClick={onNextUnsolved}
            className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs cursor-pointer"
          >
            <span>Next Unsolved Problem</span>
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        )}
      </div>

      {/* Canonical vs. Student Answer Comparison */}
      {canonicalAnswer && (
        <div
          className={`grid gap-2.5 ${studentAnswer ? "sm:grid-cols-2" : "grid-cols-1"}`}
        >
          <div className="rounded-xl border border-emerald-400/25 bg-[#05050b]/60 p-3 min-w-0">
            <div className="mb-1 flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-emerald-300">
              <KeyRound className="h-3 w-3" />
              <span>Canonical Answer</span>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <code className="rounded bg-white/[0.06] px-2 py-0.5 font-mono text-xs text-[#f6dfa0]">
                {canonicalAnswer}
              </code>
            </div>
            <div className="mt-1.5 text-xs text-[#f3efe4]/90 overflow-x-auto">
              <MarkdownMath
                content={canonicalMathContent}
                enableHeadingIds={false}
              />
            </div>
          </div>

          {studentAnswer && (
            <div className="rounded-xl border border-white/10 bg-[#05050b]/50 p-3 min-w-0">
              <div className="mb-1 text-[10px] font-bold uppercase tracking-wider text-[#f3efe4]/55">
                Your Last Submitted Answer
              </div>
              <code className="block truncate rounded bg-white/[0.05] px-2 py-0.5 font-mono text-xs text-[#f3efe4]/85">
                {studentAnswer}
              </code>
            </div>
          )}
        </div>
      )}

      {/* Worked Step-by-Step Key */}
      {stepByStepKey && (
        <div className="rounded-xl border border-white/10 bg-[#05050b]/45 p-3 min-w-0">
          <div className="mb-1.5 text-[10px] font-bold uppercase tracking-wider text-[#f6dfa0]/80">
            Step-by-Step Derivation Key
          </div>
          <div className="text-xs leading-relaxed">
            <MarkdownMath content={stepByStepKey} enableHeadingIds={false} />
          </div>
        </div>
      )}

      {allSolved && (
        <div className="text-xs font-medium text-emerald-300">
          All problems in this set are solved. Review the bonus matched puzzles in the Codex panel when ready.
        </div>
      )}
    </div>
  );
}
