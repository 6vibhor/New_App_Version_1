import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  Award,
  BarChart3,
  BookOpen,
  Briefcase,
  CheckCircle2,
  Compass,
  Layers,
  Loader2,
  MessageSquareText,
  Puzzle,
  RefreshCw,
  Target,
  TrendingUp,
  XCircle,
} from "lucide-react";
import { fetchAnalyticsOverview } from "../api/client";
import type { AnalyticsOverview, ScoreProgressionPoint } from "../api/types";

const DIMENSION_LABELS: Record<string, string> = {
  first_principles: "1. First-Principles & Problem Decomposition",
  structural_rigor: "2. Structural, Causal & Logical Rigor",
  quantitative_precision: "3. Quantitative & Mechanism Precision",
  adversarial_resilience: "4. Counterexample & Adversarial Resilience",
  epistemic_calibration: "5. Epistemic Calibration & Clarity",
};

function Sparkline({ scores }: { scores: number[] }) {
  if (!scores || scores.length === 0) {
    return <span className="text-[11px] text-[#f3efe4]/40">No attempts yet</span>;
  }
  const pts = scores.slice(-12);
  const w = 110;
  const h = 26;
  const step = pts.length > 1 ? w / (pts.length - 1) : w;
  const coords = pts
    .map((v, i) => {
      const x = Math.round(i * step);
      const y = Math.round(h - (Math.max(0, Math.min(100, v)) / 100) * (h - 6) - 3);
      return `${x},${y}`;
    })
    .join(" ");
  return (
    <svg width={w} height={h} className="overflow-visible">
      <polyline
        fill="none"
        stroke="#5eead4"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
        points={coords}
      />
      {pts.map((v, i) => {
        const x = Math.round(i * step);
        const y = Math.round(h - (Math.max(0, Math.min(100, v)) / 100) * (h - 6) - 3);
        return <circle key={i} cx={x} cy={y} r="2.2" fill="#e8b84b" />;
      })}
    </svg>
  );
}

export function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsOverview | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [selectedTrack, setSelectedTrack] = useState<string>("all");
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const loadAnalytics = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetchAnalyticsOverview();
      setData(res);
      setErrorMsg(null);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to load analytics.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadAnalytics();
  }, [loadAnalytics]);

  const filteredProgression = useMemo<ScoreProgressionPoint[]>(() => {
    const all = data?.score_progression ?? [];
    if (selectedTrack === "all") return all;
    if (selectedTrack === "puzzle_armory" || selectedTrack === "puzzle") {
      return all.filter((p) => p.track === "puzzle_armory" || p.track === "puzzle");
    }
    return all.filter((p) => p.track === selectedTrack);
  }, [data, selectedTrack]);

  const totalAttempts = data?.mastery?.total_attempts ?? 0;
  const correctAttempts = data?.mastery?.correct_attempts ?? 0;
  const accuracyPct = data?.mastery?.overall_accuracy_pct ?? 0;
  const avgScorePct = data?.mastery?.avg_score_pct ?? 0;

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6">
      {/* Header */}
      <div className="liquid-glass p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-3xl space-y-2">
            <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.26em] text-[#e8b84b]">
              <BarChart3 className="h-3.5 w-3.5" />
              <span>Total Academy Performance &amp; Longitudinal Analytics</span>
            </div>
            <h2 className="text-2xl font-semibold tracking-tight text-[#f6dfa0] sm:text-3xl">
              Cross-Track Mastery, Question Completion, Rubric Dimensions &amp; Historical Improvement.
            </h2>
            <p className="text-sm text-[#f3efe4]/70">
              Track your exact volume of questions solved, per-track accuracy, 5-dimension Krishanji rubric scores, and longitudinal trajectory across Track 1 (NCERT Class 10 + Degree Math &amp; Philosophy), Track 2, Track 3, Track 4, and Track 5.
            </p>
          </div>
          <button
            type="button"
            onClick={() => void loadAnalytics()}
            className="btn-ghost-gold inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs cursor-pointer"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
            <span>Refresh Analytics</span>
          </button>
        </div>
      </div>

      {errorMsg && (
        <div role="alert" className="glass rounded-xl border-rose-500/35 p-3 text-xs text-rose-200">
          {errorMsg}
        </div>
      )}

      {/* Top KPI Cards */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        <div className="glass rounded-2xl p-4">
          <div className="text-[10px] uppercase tracking-wider text-[#f3efe4]/55">
            Questions Done
          </div>
          <div className="mt-1 text-2xl font-semibold stat-number text-[#e8b84b]">
            {totalAttempts}
          </div>
          <div className="mt-0.5 text-[11px] text-[#f3efe4]/55">
            {correctAttempts} passed · {accuracyPct}% acc
          </div>
        </div>

        <div className="glass rounded-2xl p-4">
          <div className="text-[10px] uppercase tracking-wider text-[#f3efe4]/55">
            Mean Rubric Score
          </div>
          <div className="mt-1 text-2xl font-semibold stat-number text-[#5eead4]">
            {avgScorePct}%
          </div>
          <div className="mt-0.5 text-[11px] text-[#f3efe4]/55">
            5-Dimension Krishanji Avg
          </div>
        </div>

        <div className="glass rounded-2xl p-4">
          <div className="text-[10px] uppercase tracking-wider text-[#f3efe4]/55">
            Class 10 NCERT Math
          </div>
          <div className="mt-1 text-2xl font-semibold stat-number text-emerald-300">
            {data?.curriculum?.class10_math_completed ?? 0} /{" "}
            {data?.curriculum?.class10_math_total || 14}
          </div>
          <div className="mt-0.5 text-[11px] text-[#f3efe4]/55">
            Foundational chapters
          </div>
        </div>

        <div className="glass rounded-2xl p-4">
          <div className="text-[10px] uppercase tracking-wider text-[#f3efe4]/55">
            Cached Study Books
          </div>
          <div className="mt-1 text-2xl font-semibold stat-number text-[#cfc8ff]">
            {data?.curriculum?.cached_study_packs ?? 0}
          </div>
          <div className="mt-0.5 text-[11px] text-[#f3efe4]/55">
            Saved permanently in DB
          </div>
        </div>

        <div className="glass rounded-2xl p-4">
          <div className="text-[10px] uppercase tracking-wider text-[#f3efe4]/55">
            Puzzles &amp; Cases
          </div>
          <div className="mt-1 text-2xl font-semibold stat-number text-[#f6dfa0]">
            {data?.puzzles?.solved ?? 0}P · {data?.cases?.completed ?? 0}C
          </div>
          <div className="mt-0.5 text-[11px] text-[#f3efe4]/55">
            Track 3 &amp; Track 4 solved
          </div>
        </div>

        <div className="glass rounded-2xl p-4">
          <div className="text-[10px] uppercase tracking-wider text-[#f3efe4]/55">
            Track 5 Simulator
          </div>
          <div className="mt-1 text-2xl font-semibold stat-number text-emerald-300">
            {data?.written_comm?.completed ?? 0} / {data?.written_comm?.total ?? 0}
          </div>
          <div className="mt-0.5 text-[11px] text-[#f3efe4]/55">
            Masterclass comms closed
          </div>
        </div>
      </div>

      {/* Unified Multi-Track Performance & Improvement Table */}
      <div className="glass rounded-2xl p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
          <div className="flex items-center gap-2">
            <Layers className="h-4 w-4 text-[#e8b84b]" />
            <h3 className="text-sm font-semibold text-[#f6dfa0]">
              Per-Track Performance, Accuracy &amp; Historical Improvement Table
            </h3>
          </div>
          <span className="pill pill-amber">Tracks 1A, 1B, 3, 4 &amp; 5</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-white/10 text-[10px] uppercase tracking-wider text-[#f3efe4]/55">
                <th className="py-2.5 pr-3">Track</th>
                <th className="py-2.5 pr-3">Units / Items Completed</th>
                <th className="py-2.5 pr-3">Questions / Turns Done</th>
                <th className="py-2.5 pr-3">Passed</th>
                <th className="py-2.5 pr-3">Accuracy %</th>
                <th className="py-2.5 pr-3">Avg Rubric Score</th>
                <th className="py-2.5 pr-3">Improvement Trend</th>
                <th className="py-2.5">Score Trajectory</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {(data?.track_summary ?? []).map((row) => {
                const delta = row.trend_delta_pct || 0;
                return (
                  <tr key={row.track_key} className="hover:bg-white/[0.03]">
                    <td className="py-3 pr-3 font-semibold text-[#f6dfa0]">{row.track_label}</td>
                    <td className="py-3 pr-3 font-mono text-[#f3efe4]/85">
                      {row.completed_items} / {row.total_items}
                    </td>
                    <td className="py-3 pr-3 font-mono text-[#e8b84b] font-semibold">
                      {row.attempts}
                    </td>
                    <td className="py-3 pr-3 font-mono text-emerald-300">{row.correct}</td>
                    <td className="py-3 pr-3">
                      <span
                        className={`pill font-mono ${
                          row.accuracy_pct >= 75
                            ? "pill-emerald"
                            : row.accuracy_pct >= 50
                              ? "pill-amber"
                              : "pill-violet"
                        }`}
                      >
                        {row.accuracy_pct}%
                      </span>
                    </td>
                    <td className="py-3 pr-3 font-mono text-[#5eead4] font-semibold">
                      {row.avg_score_pct}%
                    </td>
                    <td className="py-3 pr-3 font-mono">
                      <span
                        className={
                          delta > 0
                            ? "text-emerald-300"
                            : delta < 0
                              ? "text-rose-300"
                              : "text-[#f3efe4]/55"
                        }
                      >
                        {delta > 0 ? `+${delta}%` : `${delta}%`}
                      </span>
                    </td>
                    <td className="py-3">
                      <Sparkline scores={row.recent_scores} />
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Longitudinal Score Improvement Chart + 5-Dimension Rubric Breakdown */}
      <div className="grid gap-6 lg:grid-cols-12">
        {/* Left 7 Cols: Chronological Score & Rolling Average Progression Chart */}
        <div className="lg:col-span-7 glass rounded-2xl p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
            <div className="flex items-center gap-2">
              <TrendingUp className="h-4 w-4 text-[#5eead4]" />
              <h3 className="text-sm font-semibold text-[#f6dfa0]">
                Performance Improvement Over Time (Attempt Score vs. 10-Attempt Rolling Avg)
              </h3>
            </div>
            <div className="flex flex-wrap gap-1">
              {[
                { id: "all", label: "All" },
                { id: "math_drill", label: "T1 Math" },
                { id: "conundrum_spar", label: "T1/T2 Spar" },
                { id: "puzzle_armory", label: "T3 Puzzles" },
                { id: "case_engine", label: "T4 Cases" },
                { id: "written_comm", label: "T5 Comm" },
                { id: "master_conundrum_viva", label: "Master Viva" },
              ].map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setSelectedTrack(t.id)}
                  className={`rounded-lg px-2 py-1 text-[10px] font-medium transition cursor-pointer ${
                    selectedTrack === t.id
                      ? "nav-active"
                      : "text-[#f3efe4]/60 hover:text-[#f3efe4]"
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </div>
          </div>

          {filteredProgression.length === 0 ? (
            <div className="py-12 text-center text-xs text-[#f3efe4]/50">
              No graded attempts recorded for this track filter yet. Complete a problem, puzzle, case, or communication turn to see your longitudinal learning curve.
            </div>
          ) : (
            <div className="space-y-3">
              {/* Bar + Rolling Line Chart */}
              <div className="flex h-48 items-end gap-1.5 rounded-xl border border-white/10 bg-black/35 p-4 overflow-x-auto">
                {filteredProgression.slice(-32).map((pt) => {
                  const hPct = Math.max(6, Math.min(100, Math.round(pt.score_pct)));
                  return (
                    <div
                      key={`${pt.attempt_index}-${pt.question_id}`}
                      className="group relative flex flex-1 min-w-[14px] flex-col items-center justify-end h-full"
                      title={`#${pt.attempt_index} (${pt.track}) · Score: ${pt.score_pct}% · Rolling Avg: ${pt.rolling_avg_pct}%`}
                    >
                      <div
                        className={`w-full rounded-t-md transition-all ${
                          pt.is_correct
                            ? "bg-gradient-to-t from-emerald-500/60 to-[#5eead4]"
                            : "bg-gradient-to-t from-amber-500/50 to-[#e8b84b]"
                        }`}
                        style={{ height: `${hPct}%` }}
                      />
                      <span className="mt-1 font-mono text-[9px] text-[#f3efe4]/45">
                        #{pt.attempt_index}
                      </span>
                    </div>
                  );
                })}
              </div>
              <div className="flex items-center justify-between text-[11px] text-[#f3efe4]/60">
                <span>
                  Earliest Shown:{" "}
                  <strong className="font-mono text-[#e8b84b]">
                    {filteredProgression[0]?.score_pct ?? 0}%
                  </strong>
                </span>
                <span>
                  Latest Rolling Average:{" "}
                  <strong className="font-mono text-emerald-300">
                    {filteredProgression[filteredProgression.length - 1]?.rolling_avg_pct ?? 0}%
                  </strong>
                </span>
              </div>
            </div>
          )}
        </div>

        {/* Right 5 Cols: 5-Dimension Krishanji Rubric Diagnostic Profile */}
        <div className="lg:col-span-5 glass rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between border-b border-white/10 pb-3">
            <div className="flex items-center gap-2">
              <Award className="h-4 w-4 text-[#e8b84b]" />
              <h3 className="text-sm font-semibold text-[#f6dfa0]">
                5-Dimension Krishanji Rubric Profile
              </h3>
            </div>
            <span className="pill pill-emerald">Diagnostic Breakdown</span>
          </div>

          <div className="space-y-3">
            {Object.entries(DIMENSION_LABELS).map(([dimKey, label]) => {
              const val = data?.rubric_dimension_averages?.[dimKey] ?? 0;
              return (
                <div key={dimKey} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-[#f3efe4]/85">{label}</span>
                    <span className="font-mono font-semibold text-[#e8b84b]">{val}%</span>
                  </div>
                  <div className="h-2 w-full overflow-hidden rounded-full bg-white/10">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-[#e8b84b] to-[#5eead4]"
                      style={{ width: `${Math.min(100, Math.max(4, val))}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          {/* Error Taxonomy Chips */}
          <div className="border-t border-white/10 pt-3 space-y-2">
            <div className="text-[11px] font-semibold uppercase tracking-wider text-[#f3efe4]/60">
              Recurring Error Taxonomy Breakdown
            </div>
            {(data?.mastery?.error_breakdown ?? []).length > 0 ? (
              <div className="flex flex-wrap gap-1.5">
                {(data?.mastery?.error_breakdown ?? []).map((err) => (
                  <span key={err.error_category} className="pill pill-rose font-mono text-[11px]">
                    {err.error_category}: {err.count} ({err.pct ?? 0}%)
                  </span>
                ))}
              </div>
            ) : (
              <p className="text-xs text-[#f3efe4]/45">
                No recurring error categories flagged yet.
              </p>
            )}
          </div>
        </div>
      </div>

      {/* Domain Mastery & Weak Spots */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="glass rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-semibold text-[#f6dfa0]">
            Domain Mastery Breakdown (Recency-Weighted)
          </h3>
          {(data?.mastery?.by_domain ?? []).length === 0 ? (
            <p className="text-xs text-[#f3efe4]/50">
              Complete curriculum exercises to populate per-domain mastery scores.
            </p>
          ) : (
            <div className="space-y-2.5">
              {(data?.mastery?.by_domain ?? []).map((d) => (
                <div key={d.domain} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-[#f3efe4]">{d.domain}</span>
                    <span className="font-mono text-[#e8b84b]">
                      {d.mastery_score}% ({d.attempts_total} attempts · {d.units_practiced} units)
                    </span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-[#e8b84b] to-emerald-400"
                      style={{ width: `${Math.min(100, Math.max(0, d.mastery_score))}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="glass rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-semibold text-[#f6dfa0]">
            Priority Weak Spots &amp; Spaced-Repetition Queue
          </h3>
          {(data?.mastery?.weak_spots ?? []).length === 0 ? (
            <p className="text-xs text-[#f3efe4]/50">
              Zero weak spots flagged below the 85% mastery threshold.
            </p>
          ) : (
            <div className="space-y-2">
              {(data?.mastery?.weak_spots ?? []).map((w) => (
                <div
                  key={w.unit_id}
                  className="flex items-center justify-between gap-3 rounded-xl border border-rose-400/25 bg-rose-500/5 px-3.5 py-2.5 text-xs"
                >
                  <div className="min-w-0">
                    <div className="truncate font-semibold text-[#f6dfa0]">
                      {w.unit_id} · {w.title || "Curriculum Unit"}
                    </div>
                    <div className="text-[11px] text-[#f3efe4]/60">
                      {w.domain} · {w.attempts_total} attempts · Top Error:{" "}
                      {w.top_error_category || "none"}
                    </div>
                  </div>
                  <span className="pill pill-rose font-mono">{w.mastery_score}%</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
