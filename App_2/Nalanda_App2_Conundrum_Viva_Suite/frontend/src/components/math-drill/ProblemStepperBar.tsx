import type { ReactNode } from "react";
import { CheckCircle2, Eye, Flame, XCircle } from "lucide-react";
import type { NormalizedExercise } from "./exerciseAdapter";

interface ProblemStepperBarProps {
  exercises: NormalizedExercise[];
  activeIdx: number;
  onSelect: (idx: number) => void;
  solvedCount: number;
  progressPct: number;
}

export function ProblemStepperBar({
  exercises,
  activeIdx,
  onSelect,
  solvedCount,
  progressPct,
}: ProblemStepperBarProps) {
  if (exercises.length === 0) {
    return null;
  }

  // Collapse cleanly to a compact single-problem header badge when <= 1 exercise
  if (exercises.length <= 1) {
    const ex = exercises[0];
    const isRevealed = !ex.solved && (Boolean(ex.solution_unlocked) || ex.attempts >= 2);
    return (
      <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#e8b84b]/18 bg-white/[0.025] px-3 py-2">
        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-[#f6dfa0]">
            {ex.title ? ex.title : "Problem 1"}
          </span>
          <span className={ex.tierBadgeClass}>{ex.tierLabel}</span>
        </div>
        <div className="flex items-center gap-2">
          {ex.solved ? (
            <span className="pill pill-emerald">
              <CheckCircle2 className="h-3 w-3" /> SOLVED
            </span>
          ) : isRevealed ? (
            <span className="pill pill-amber">
              <Eye className="h-3 w-3" /> Revealed
            </span>
          ) : ex.attempts > 0 ? (
            <span className="pill pill-rose">
              <XCircle className="h-3 w-3" /> {ex.attempts} {ex.attempts === 1 ? "try" : "tries"}
            </span>
          ) : (
            <span className="pill pill-amber">Active</span>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-2.5 rounded-xl border border-[#e8b84b]/15 bg-white/[0.02] p-3">
      {/* Top Mastery Progress Header & Segmented Bar */}
      <div className="flex items-center justify-between gap-2 text-[11px]">
        <div className="flex items-center gap-1.5 font-semibold text-[#f6dfa0]">
          <Flame className="h-3.5 w-3.5 text-[#e8b84b]" />
          <span>Problem Set Escalation</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="stat-number font-semibold text-[#e8b84b]">
            {solvedCount} / {exercises.length} Solved
          </span>
          <span className="stat-number rounded-full border border-[#e8b84b]/25 bg-[#e8b84b]/10 px-2 py-0.5 text-[10px] font-bold text-[#f6dfa0]">
            {progressPct}%
          </span>
        </div>
      </div>

      {/* Segmented Mastery Bar */}
      <div
        className="flex h-1.5 w-full gap-1 overflow-hidden rounded-full"
        role="progressbar"
        aria-valuenow={progressPct}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-label="Problem set mastery progress"
      >
        {exercises.map((ex, idx) => {
          const isRevealed = !ex.solved && (Boolean(ex.solution_unlocked) || ex.attempts >= 2);
          const segClass = ex.solved
            ? "bg-emerald-400"
            : isRevealed
              ? "bg-amber-400/80"
              : idx === activeIdx
                ? "bg-[#e8b84b]/65"
                : ex.attempts > 0
                  ? "bg-rose-400/60"
                  : "bg-white/10";
          return (
            <div
              key={ex.exercise_id}
              className={`h-full flex-1 rounded-full transition-colors duration-300 ${segClass}`}
            />
          );
        })}
      </div>

      {/* Scrollable / Wrapped Problem Pills (supports 1..N problems) */}
      <div className="flex flex-wrap items-center gap-1.5">
        {exercises.map((ex, idx) => {
          const isActive = idx === activeIdx;
          const isRevealed = !ex.solved && (Boolean(ex.solution_unlocked) || ex.attempts >= 2);

          let statusBadge: ReactNode;
          if (ex.solved) {
            statusBadge = (
              <span className="inline-flex items-center gap-0.5 text-[10px] font-semibold text-emerald-300">
                <CheckCircle2 className="h-3 w-3" /> Solved
              </span>
            );
          } else if (isRevealed) {
            statusBadge = (
              <span className="inline-flex items-center gap-0.5 text-[10px] font-semibold text-amber-300">
                <Eye className="h-3 w-3" /> Revealed
              </span>
            );
          } else if (ex.attempts > 0) {
            statusBadge = (
              <span className="inline-flex items-center gap-0.5 text-[10px] font-semibold text-rose-300">
                <XCircle className="h-3 w-3" /> {ex.attempts} {ex.attempts === 1 ? "try" : "tries"}
              </span>
            );
          } else if (isActive) {
            statusBadge = (
              <span className="text-[10px] font-semibold text-[#e8b84b]">Active</span>
            );
          } else {
            statusBadge = (
              <span className="text-[10px] text-[#f3efe4]/45">Pending</span>
            );
          }

          return (
            <button
              key={ex.exercise_id}
              type="button"
              onClick={() => onSelect(idx)}
              aria-current={isActive ? "step" : undefined}
              className={`flex items-center gap-1.5 rounded-xl border px-2.5 py-1.5 text-left text-[11px] transition cursor-pointer ${
                isActive
                  ? "nav-active border-[#e8b84b]/55 shadow-sm"
                  : ex.solved
                    ? "border-emerald-400/25 bg-emerald-400/[0.06] text-[#f3efe4]/90 hover:border-emerald-400/45"
                    : isRevealed
                      ? "border-amber-400/25 bg-amber-400/[0.06] text-[#f3efe4]/85 hover:border-amber-400/45"
                      : "border-white/10 bg-white/[0.02] text-[#f3efe4]/70 hover:border-[#e8b84b]/30 hover:text-[#f3efe4]"
              }`}
            >
              <span className="font-bold stat-number text-[#f6dfa0]">P{idx + 1}</span>
              <span className="hidden sm:inline text-[10px] text-[#f3efe4]/60">
                {ex.tierLabel}
              </span>
              <span className="text-white/20">·</span>
              {statusBadge}
            </button>
          );
        })}
      </div>
    </div>
  );
}
