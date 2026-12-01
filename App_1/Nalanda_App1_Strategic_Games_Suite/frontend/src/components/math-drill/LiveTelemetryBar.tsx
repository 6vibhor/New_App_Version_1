import { useEffect, useState } from "react";
import {
  AlertTriangle,
  Clock,
  FlaskConical,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import type { ErrorCategoryInfo, NormalizedExercise } from "./exerciseAdapter";

interface LiveTelemetryBarProps {
  sessionId: string;
  exercise: NormalizedExercise;
  totalExercises: number;
  lastErrorCategory?: ErrorCategoryInfo | null;
  lastMasteryDelta?: number | null;
  lastVerificationMethod?: "sympy" | "rubric" | null;
}

function formatDuration(totalSeconds: number): string {
  const safe = Math.max(0, Math.floor(totalSeconds));
  const mins = Math.floor(safe / 60);
  const secs = safe % 60;
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}

export function LiveTelemetryBar({
  sessionId,
  exercise,
  totalExercises,
  lastErrorCategory,
  lastMasteryDelta,
  lastVerificationMethod,
}: LiveTelemetryBarProps) {
  const timerKey = `nalanda_math_timer_${sessionId}_${exercise.exercise_id}`;

  const [elapsedSec, setElapsedSec] = useState<number>(() => {
    try {
      const raw = window.sessionStorage.getItem(timerKey);
      const parsed = raw ? Number(raw) : 0;
      return Number.isFinite(parsed) && parsed >= 0 ? parsed : 0;
    } catch {
      return 0;
    }
  });

  // Sync timer when active exercise changes
  useEffect(() => {
    try {
      const raw = window.sessionStorage.getItem(timerKey);
      const parsed = raw ? Number(raw) : 0;
      setElapsedSec(Number.isFinite(parsed) && parsed >= 0 ? parsed : 0);
    } catch {
      setElapsedSec(0);
    }
  }, [timerKey]);

  // Tick every second while visible and unsolved
  useEffect(() => {
    if (exercise.solved) return;

    let paused = document.visibilityState === "hidden";
    const handleVisibility = () => {
      paused = document.visibilityState === "hidden";
    };
    document.addEventListener("visibilitychange", handleVisibility);

    const intervalId = window.setInterval(() => {
      if (paused) return;
      setElapsedSec((prev) => {
        const next = prev + 1;
        try {
          window.sessionStorage.setItem(timerKey, String(next));
        } catch {
          // ignore storage errors
        }
        return next;
      });
    }, 1000);

    return () => {
      window.clearInterval(intervalId);
      document.removeEventListener("visibilitychange", handleVisibility);
    };
  }, [exercise.solved, timerKey]);

  const effectiveMasteryDelta =
    typeof lastMasteryDelta === "number" && Number.isFinite(lastMasteryDelta)
      ? Math.round(lastMasteryDelta)
      : typeof exercise.mastery_delta === "number" && Number.isFinite(exercise.mastery_delta)
        ? Math.round(exercise.mastery_delta)
        : exercise.solved && totalExercises > 0
          ? Math.round(100 / totalExercises)
          : null;

  const isRubricTier =
    lastVerificationMethod === "rubric" ||
    exercise.normalizedTier === "proof" ||
    exercise.normalizedTier === "synthesis";

  const firewallUnlocked = Boolean(exercise.solution_unlocked) || exercise.attempts >= 2;

  return (
    <div className="flex flex-wrap items-center gap-2 rounded-xl border border-[#e8b84b]/15 bg-[#05050b]/60 px-3 py-2 text-[11px] backdrop-blur-md">
      {/* Attempt Counter + 2-Attempt Firewall Indicator */}
      <div className="inline-flex items-center gap-1.5 rounded-lg border border-white/10 bg-white/[0.03] px-2 py-1 text-[#f3efe4]/85">
        <Sparkles className="h-3 w-3 text-[#e8b84b]" />
        {exercise.solved ? (
          <span className="font-semibold text-emerald-300">
            Solved on Attempt {Math.max(1, exercise.attempts)}
          </span>
        ) : (
          <span className="stat-number font-medium">
            Attempt {exercise.attempts}/2
          </span>
        )}
        {!exercise.solved && (
          <span
            className={`ml-0.5 rounded px-1.5 py-0.5 text-[9px] font-semibold uppercase tracking-wider ${
              firewallUnlocked
                ? "bg-amber-400/15 text-amber-300"
                : "bg-white/[0.05] text-[#f3efe4]/55"
            }`}
          >
            {firewallUnlocked ? "Firewall Open" : "2-Try Firewall"}
          </span>
        )}
      </div>

      {/* Active Elapsed Timer */}
      <div
        className="inline-flex items-center gap-1 rounded-lg border border-white/10 bg-white/[0.03] px-2 py-1 text-[#f3efe4]/75"
        title={exercise.solved ? "Timer stopped on solve" : "Active problem timer (pauses when tab is hidden)"}
      >
        <Clock className="h-3 w-3 text-[#5eead4]" />
        <span className="tabular-nums font-mono font-medium">{formatDuration(elapsedSec)}</span>
      </div>

      {/* Verification Method Badge */}
      {isRubricTier ? (
        <span className="pill pill-violet">
          <ShieldCheck className="h-3 w-3" /> Rubric Check
        </span>
      ) : (
        <span className="pill pill-emerald">
          <FlaskConical className="h-3 w-3" /> SymPy Verified
        </span>
      )}

      {/* Mastery Delta Badge */}
      {effectiveMasteryDelta !== null && effectiveMasteryDelta > 0 && (
        <span className="pill pill-emerald">
          <TrendingUp className="h-3 w-3" /> +{effectiveMasteryDelta}% Mastery
        </span>
      )}

      {/* Error Category Taxonomy Badge (when last attempt failed and not yet solved) */}
      {!exercise.solved && exercise.attempts > 0 && lastErrorCategory && (
        <span className={lastErrorCategory.badgeClass}>
          <AlertTriangle className="h-3 w-3" /> {lastErrorCategory.label}
        </span>
      )}
    </div>
  );
}
