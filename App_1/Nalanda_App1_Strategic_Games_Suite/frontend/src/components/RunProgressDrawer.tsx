import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import {
  Activity,
  CheckCircle2,
  Database,
  Loader2,
  Radio,
  Square,
  XCircle,
} from "lucide-react";
import { cancelRun, fetchRunStatus, fetchTelemetryJobs } from "../api/client";
import type { ActiveJobTelemetryItem, JobStatusResponse, UnitTrack } from "../api/types";

const TRACK_B_STAGES = [
  { key: "recon", label: "Epistemology Recon" },
  { key: "discovery", label: "Open-Web Discovery" },
  { key: "citation", label: "1-Hop Citation Chase" },
  { key: "collision", label: "Book Collision" },
  { key: "ready", label: "Brief & Sealed Rubric Ready" },
] as const;

const TRACK_A_STAGES = [
  { key: "research", label: "Corpus Retrieval (SQLite/LanceDB)" },
  { key: "synthesizing", label: "Textbook Study Pack Synthesis" },
  { key: "ready", label: "SymPy Verification Ready" },
] as const;

function mapCheckpointToStageIndex(
  stage: string | null,
  status: string,
  track?: UnitTrack,
): number {
  const total = track === "math_drill" ? TRACK_A_STAGES.length : TRACK_B_STAGES.length;
  if (status === "succeeded" || stage === "done") return total;
  const normalized = (stage || "").trim().toLowerCase();

  if (track === "math_drill") {
    switch (normalized) {
      case "research":
        return 0;
      case "synthesizing":
      case "quality_gate":
      case "expanding":
      case "verifying":
      case "validating":
        return 1;
      default:
        return 0;
    }
  }

  switch (normalized) {
    case "research":
      return 1;
    case "assembling":
      return 3;
    case "synthesizing":
    case "quality_gate":
    case "expanding":
    case "verifying":
    case "validating":
      return 4;
    default:
      return 0;
  }
}

export interface RunProgressDrawerProps {
  jobId: string;
  sessionId: string;
  title: string;
  track?: UnitTrack;
  onSucceeded: (sessionId: string) => void;
  onClose: () => void;
}

export function RunProgressDrawer({
  jobId,
  sessionId,
  title,
  track,
  onSucceeded,
  onClose,
}: RunProgressDrawerProps) {
  const stages = track === "math_drill" ? TRACK_A_STAGES : TRACK_B_STAGES;
  const [stageIndex, setStageIndex] = useState<number>(0);
  const [statusText, setStatusText] = useState<string>("queued");
  const [connectionMode, setConnectionMode] = useState<"sse" | "polling">("sse");
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [cancelling, setCancelling] = useState<boolean>(false);
  const [liveTelemetry, setLiveTelemetry] = useState<ActiveJobTelemetryItem | null>(null);

  const onSucceededRef = useRef(onSucceeded);
  useEffect(() => {
    onSucceededRef.current = onSucceeded;
  }, [onSucceeded]);

  // Poll live SQLite/LanceDB page & word-count progress while running
  useEffect(() => {
    let cancelled = false;
    const pollTelemetry = async () => {
      try {
        const res = await fetchTelemetryJobs();
        if (cancelled) return;
        const found = (res.active_jobs || []).find((j) => j.job_id === jobId);
        if (found) setLiveTelemetry(found);
      } catch {
        // non-fatal
      }
    };
    void pollTelemetry();
    const timer = window.setInterval(() => {
      void pollTelemetry();
    }, 1800);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, [jobId]);

  useEffect(() => {
    let closed = false;
    let terminalHandled = false;
    let pollTimer: number | undefined;
    let succeededTimer: number | undefined;
    let es: EventSource | null = null;

    setStageIndex(0);
    setStatusText("queued");
    setConnectionMode("sse");
    setErrorMsg(null);
    setCancelling(false);

    const handleJobTerminal = (status: string, errCode?: string | null) => {
      if (closed || terminalHandled) return;
      terminalHandled = true;
      if (status === "succeeded") {
        setStageIndex((prev) => Math.max(prev, stages.length));
        setStatusText("succeeded");
        succeededTimer = window.setTimeout(() => {
          if (!closed) onSucceededRef.current(sessionId);
        }, 500);
      } else if (status === "failed" || status === "interrupted") {
        setStatusText(status);
        setErrorMsg(
          errCode === "USER_CANCELLED"
            ? "Generation stopped by user. You can restart or choose another block anytime."
            : errCode
              ? `Job ${status}: ${errCode}`
              : `Job ${status}. Please try again.`,
        );
      }
    };

    const startPolling = () => {
      if (closed || terminalHandled) return;
      setConnectionMode("polling");
      const poll = async () => {
        if (closed || terminalHandled) return;
        try {
          const job: JobStatusResponse = await fetchRunStatus(jobId);
          if (closed || terminalHandled) return;
          setStatusText(job.status);
          setStageIndex((prev) =>
            Math.max(prev, mapCheckpointToStageIndex(job.checkpoint_stage, job.status, track)),
          );
          if (job.status === "succeeded" || job.status === "failed" || job.status === "interrupted") {
            handleJobTerminal(job.status, job.error_code);
            return;
          }
        } catch {
          // Keep polling calmly on transient error
        }
        if (!closed && !terminalHandled) {
          pollTimer = window.setTimeout(poll, 1500);
        }
      };
      void poll();
    };

    try {
      es = new EventSource(`/api/runs/${encodeURIComponent(jobId)}/events`, {
        withCredentials: true,
      });

      es.addEventListener("stage", (ev) => {
        if (closed || terminalHandled) return;
        try {
          const data = JSON.parse((ev as MessageEvent).data) as { stage?: string };
          setStatusText("running");
          setStageIndex((prev) =>
            Math.max(prev, mapCheckpointToStageIndex(data.stage || null, "running", track)),
          );
        } catch {
          // ignore malformed payload
        }
      });

      es.addEventListener("done", (ev) => {
        if (closed || terminalHandled) return;
        es?.close();
        try {
          const data = JSON.parse((ev as MessageEvent).data) as {
            status?: string;
            error_code?: string;
          };
          if (data.status === "failed" || data.status === "interrupted") {
            handleJobTerminal(data.status, data.error_code);
          } else {
            handleJobTerminal("succeeded");
          }
        } catch {
          handleJobTerminal("succeeded");
        }
      });

      es.addEventListener("error", (ev) => {
        if (closed || terminalHandled) return;
        const msgEvent = ev as MessageEvent;
        if (msgEvent.data) {
          try {
            const data = JSON.parse(msgEvent.data) as { error_code?: string };
            es?.close();
            handleJobTerminal("failed", data.error_code);
            return;
          } catch {
            // fall through to polling
          }
        }
        es?.close();
        startPolling();
      });
    } catch {
      startPolling();
    }

    return () => {
      closed = true;
      es?.close();
      if (pollTimer !== undefined) window.clearTimeout(pollTimer);
      if (succeededTimer !== undefined) window.clearTimeout(succeededTimer);
    };
  }, [jobId, sessionId, track, stages.length]);

  const handleStopGeneration = async () => {
    if (cancelling || statusText === "succeeded" || statusText === "failed" || statusText === "interrupted") {
      return;
    }
    setCancelling(true);
    try {
      await cancelRun(jobId);
      setStatusText("interrupted");
      setErrorMsg("Generation stopped by user. You can close this bar or launch another block.");
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to stop generation.");
    } finally {
      setCancelling(false);
    }
  };

  const computedPct =
    statusText === "succeeded"
      ? 100
      : liveTelemetry?.progress_pct ??
        Math.min(95, Math.max(8, Math.round(((stageIndex + 0.5) / stages.length) * 100)));

  const isRunning = statusText === "queued" || statusText === "running";
  const sqlitePages =
    (liveTelemetry?.sqlite_pages_read ?? 0) + (liveTelemetry?.sqlite_pages_written ?? 0);
  const lanceChunks = liveTelemetry?.lancedb_chunks_scanned ?? 0;
  const wordsBuilt = liveTelemetry?.words_built ?? 0;
  const wordsTarget = liveTelemetry?.words_target ?? 4500;

  return (
    <div className="fixed inset-x-0 bottom-0 z-40 border-t border-[#e8b84b]/30 glass-strong shadow-2xl print:hidden">
      <div className="mx-auto max-w-5xl px-4 py-4 sm:px-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2 text-xs font-medium uppercase tracking-wider text-[#e8b84b]">
              <Radio className="h-3.5 w-3.5 animate-pulse" />
              <span>
                Background Synthesis ({connectionMode === "sse" ? "Live Stream" : "Polling"} ·{" "}
                {computedPct}% Complete)
              </span>
              <span className="pill pill-emerald text-[10px]">
                Persists Across Tabs
              </span>
            </div>
            <h3 className="mt-1 text-base font-semibold text-[#f3efe4] line-clamp-1">{title}</h3>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Link
              to="/telemetry"
              className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-medium text-[#5eead4] hover:text-[#f3efe4]"
            >
              <Activity className="h-3.5 w-3.5" />
              <span>Live API &amp; DB Telemetry</span>
            </Link>

            {isRunning && (
              <button
                type="button"
                onClick={() => void handleStopGeneration()}
                disabled={cancelling}
                className="inline-flex items-center gap-1.5 rounded-xl border border-rose-400/45 bg-rose-500/20 px-3.5 py-1.5 text-xs font-semibold text-rose-200 hover:bg-rose-500/35 transition cursor-pointer disabled:opacity-50"
              >
                {cancelling ? (
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <Square className="h-3.5 w-3.5 fill-current" />
                )}
                <span>{cancelling ? "Stopping…" : "Stop Generation"}</span>
              </button>
            )}

            {!isRunning && (
              <button
                type="button"
                onClick={onClose}
                className="btn-ghost rounded-xl px-3 py-1.5 text-xs font-medium text-[#f3efe4]/80 hover:text-[#f3efe4] cursor-pointer"
              >
                Dismiss
              </button>
            )}
          </div>
        </div>

        {/* Progress Bar + Live DB & Token Telemetry Strip */}
        <div className="mt-2.5 space-y-1.5">
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
            <div
              className="h-full rounded-full bg-gradient-to-r from-[#e8b84b] to-[#5eead4] transition-all duration-500"
              style={{ width: `${Math.min(100, Math.max(5, computedPct))}%` }}
            />
          </div>
          <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-[#f3efe4]/65">
            <div className="flex flex-wrap items-center gap-3">
              <span className="inline-flex items-center gap-1">
                <Database className="h-3 w-3 text-[#e8b84b]" />
                SQLite Pages Touched: <strong className="text-[#f6dfa0] font-mono">{sqlitePages}</strong>
              </span>
              <span>
                LanceDB Chunks Scanned: <strong className="text-[#5eead4] font-mono">{lanceChunks}</strong>
              </span>
              {wordsBuilt > 0 && (
                <span>
                  Study Pack Words: <strong className="text-emerald-300 font-mono">{wordsBuilt} / {wordsTarget}</strong>
                </span>
              )}
              {(liveTelemetry?.api_calls_count ?? 0) > 0 && (
                <span>
                  NIM/Tavily Calls: <strong className="text-[#cfc8ff] font-mono">{liveTelemetry?.api_calls_count}</strong>
                </span>
              )}
            </div>
            {liveTelemetry?.elapsed_sec !== undefined && (
              <span className="font-mono text-[#f3efe4]/55">
                Elapsed: {Math.round(liveTelemetry.elapsed_sec)}s
              </span>
            )}
          </div>
        </div>

        <div
          className={`mt-3 grid grid-cols-1 gap-2 ${
            stages.length === 3 ? "sm:grid-cols-3" : "sm:grid-cols-5"
          }`}
        >
          {stages.map((stage, idx) => {
            const done = stageIndex > idx || statusText === "succeeded";
            const active = !done && stageIndex === idx && !errorMsg;
            return (
              <div
                key={stage.key}
                className={`flex items-center gap-2 rounded-xl border px-3 py-2 text-xs font-medium transition-colors ${
                  done
                    ? "border-emerald-400/30 bg-emerald-500/12 text-emerald-200"
                    : active
                      ? "border-[#e8b84b]/45 bg-[#e8b84b]/14 text-[#f6dfa0]"
                      : "border-[#e8b84b]/12 bg-white/[0.03] text-[#f3efe4]/45"
                }`}
              >
                {done ? (
                  <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
                ) : active ? (
                  <Loader2 className="h-4 w-4 shrink-0 animate-spin text-[#e8b84b]" />
                ) : (
                  <span className="flex h-4 w-4 shrink-0 items-center justify-center rounded-full border border-current text-[10px]">
                    {idx + 1}
                  </span>
                )}
                <span className="truncate">{stage.label}</span>
              </div>
            );
          })}
        </div>

        {errorMsg && (
          <div className="mt-3 flex items-center gap-2 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3 py-2 text-xs text-rose-200">
            <XCircle className="h-4 w-4 shrink-0 text-rose-400" />
            <span>{errorMsg}</span>
          </div>
        )}
      </div>
    </div>
  );
}
