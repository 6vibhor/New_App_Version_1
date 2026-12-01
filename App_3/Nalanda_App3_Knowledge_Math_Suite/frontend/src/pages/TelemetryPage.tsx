import { useCallback, useEffect, useState } from "react";
import {
  Activity,
  ArrowDownLeft,
  ArrowUpRight,
  CheckCircle2,
  Cpu,
  Database,
  HardDrive,
  Key,
  Layers,
  Loader2,
  Play,
  Radio,
  RefreshCw,
  Settings,
  ShieldCheck,
  Square,
  XCircle,
} from "lucide-react";
import {
  cancelRun,
  fetchTelemetryModelsAudit,
  fetchTelemetryOverview,
  probeTelemetryTarget,
} from "../api/client";
import type {
  ModelAuditEntry,
  TelemetryOverviewResponse,
  TelemetryProbeResponse,
} from "../api/types";
import type { GlobalActiveJob } from "../App";

export interface TelemetryPageProps {
  activeJob?: GlobalActiveJob | null;
  onStopActiveJob?: () => void;
  onOpenSettings?: () => void;
}

function fmtBytes(n?: number): string {
  const val = Number(n || 0);
  if (val < 1024) return `${val} B`;
  if (val < 1024 * 1024) return `${(val / 1024).toFixed(1)} KB`;
  if (val < 1024 * 1024 * 1024) return `${(val / (1024 * 1024)).toFixed(2)} MB`;
  return `${(val / (1024 * 1024 * 1024)).toFixed(2)} GB`;
}

export function TelemetryPage({
  activeJob,
  onStopActiveJob,
  onOpenSettings,
}: TelemetryPageProps) {
  const [data, setData] = useState<TelemetryOverviewResponse | null>(null);
  const [auditList, setAuditList] = useState<ModelAuditEntry[]>([]);
  const [optimizations, setOptimizations] = useState<string[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [autoRefresh, setAutoRefresh] = useState<boolean>(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Interactive API / Model / DB Probe Console state
  const [probeTarget, setProbeTarget] = useState<string>("nvidia");
  const [probeModelId, setProbeModelId] = useState<string>(
    "nvidia/nemotron-3.5-lightning-30b-a3b",
  );
  const [probeKeySlot, setProbeKeySlot] = useState<string>("");
  const [probePrompt, setProbePrompt] = useState<string>(
    "Reply with a 1-sentence Socratic greeting from Krishna verifying NIM telemetry.",
  );
  const [probing, setProbing] = useState<boolean>(false);
  const [probeResult, setProbeResult] = useState<TelemetryProbeResponse | null>(null);
  const [expandedEventId, setExpandedEventId] = useState<string | null>(null);
  const [stoppingJobId, setStoppingJobId] = useState<string | null>(null);

  const loadTelemetry = useCallback(async () => {
    try {
      const [ov, aud] = await Promise.all([
        fetchTelemetryOverview(80),
        fetchTelemetryModelsAudit().catch(() => ({
          models: [],
          router_optimizations_applied: [],
        })),
      ]);
      setData(ov);
      const resolvedModels = aud?.models ?? (aud as unknown as { models_audit?: ModelAuditEntry[] })?.models_audit ?? [];
      if (resolvedModels.length > 0) setAuditList(resolvedModels);
      const resolvedOpts = aud?.router_optimizations_applied ?? [];
      if (resolvedOpts.length > 0) {
        setOptimizations(resolvedOpts);
      }
      setErrorMsg(null);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to load telemetry overview.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadTelemetry();
  }, [loadTelemetry]);

  useEffect(() => {
    if (!autoRefresh) return;
    const timer = window.setInterval(() => {
      void loadTelemetry();
    }, 3000);
    return () => window.clearInterval(timer);
  }, [autoRefresh, loadTelemetry]);

  const handleRunProbe = async () => {
    if (probing) return;
    setProbing(true);
    setProbeResult(null);
    try {
      const res = await probeTelemetryTarget({
        target: probeTarget,
        model_id: probeTarget === "nvidia" ? probeModelId : undefined,
        key_slot: probeKeySlot || undefined,
        prompt: probePrompt,
      });
      setProbeResult(res);
      await loadTelemetry();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Probe request failed.");
    } finally {
      setProbing(false);
    }
  };

  const handleCancelJob = async (jobId: string) => {
    if (stoppingJobId) return;
    setStoppingJobId(jobId);
    try {
      await cancelRun(jobId);
      if (activeJob?.jobId === jobId) {
        onStopActiveJob?.();
      }
      await loadTelemetry();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to stop job.");
    } finally {
      setStoppingJobId(null);
    }
  };

  const apiTotals = data?.api_totals ?? {
    total_calls: 0,
    success_calls: 0,
    error_calls: 0,
    total_bytes_out: 0,
    total_bytes_in: 0,
    total_prompt_tokens: 0,
    total_completion_tokens: 0,
    avg_latency_ms: 0,
  };

  const sqliteCatalog = data?.database_page_stats?.sqlite?.catalog_sqlite;
  const sqliteStudio = data?.database_page_stats?.sqlite?.studio_sqlite;
  const lancedbStats = data?.database_page_stats?.lancedb;

  const totalSqliteUsedPages =
    (sqliteCatalog?.used_pages ?? 0) + (sqliteStudio?.used_pages ?? 0);
  const totalSqlitePageCount =
    (sqliteCatalog?.page_count ?? 0) + (sqliteStudio?.page_count ?? 0);
  const totalLanceVectorPages = lancedbStats?.estimated_vector_pages ?? 0;

  const models = data?.model_breakdown?.length ? data.model_breakdown : auditList;
  const maxModelBytes = Math.max(
    1,
    ...models.map((m) => (m.bytes_out ?? 0) + (m.bytes_in ?? 0)),
  );

  const runningJobs = (data?.active_jobs ?? []).filter(
    (j) => j.status === "running" || j.status === "queued",
  );

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6">
      {/* Header Banner */}
      <div className="liquid-glass p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-3xl space-y-2">
            <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.26em] text-[#5eead4]">
              <Activity className="h-3.5 w-3.5" />
              <span>Real-Time API, Model &amp; Database Telemetry Center</span>
            </div>
            <h2 className="text-2xl font-semibold tracking-tight text-[#f6dfa0] sm:text-3xl">
              Inspect every byte going out &amp; coming in across all 8 NVIDIA Models, Tavily, Chatterbox, SQLite &amp; LanceDB.
            </h2>
            <p className="text-sm text-[#f3efe4]/70">
              Monitor live knowledge-pack synthesis progress, SQLite B-tree page consumption, LanceDB vector scans, 4-key NVIDIA failover rotation (160 RPM capacity), and run interactive live probes.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => setAutoRefresh((v) => !v)}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-2 text-xs font-medium transition cursor-pointer ${
                autoRefresh ? "pill-emerald border border-emerald-400/40" : "btn-ghost"
              }`}
            >
              <Radio className={`h-3.5 w-3.5 ${autoRefresh ? "animate-pulse" : ""}`} />
              <span>{autoRefresh ? "Live Polling (3s)" : "Auto-Refresh Paused"}</span>
            </button>
            <button
              type="button"
              onClick={() => void loadTelemetry()}
              className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-3 py-2 text-xs cursor-pointer"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin text-[#e8b84b]" : ""}`} />
              <span>Refresh Now</span>
            </button>
            {onOpenSettings && (
              <button
                type="button"
                onClick={onOpenSettings}
                className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs cursor-pointer"
              >
                <Settings className="h-3.5 w-3.5" />
                <span>Manage API Keys (4x NVIDIA / 3x Tavily / Chatterbox)</span>
              </button>
            )}
          </div>
        </div>
      </div>

      {errorMsg && (
        <div role="alert" className="glass rounded-xl border-rose-500/35 p-3 text-xs text-rose-200">
          {errorMsg}
        </div>
      )}

      {/* Top KPI Cards: Data Out, Data In, API Throughput, Database Pages */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <div className="glass rounded-2xl p-4 space-y-1">
          <div className="flex items-center justify-between text-[10px] uppercase tracking-widest text-[#f3efe4]/55">
            <span>Data Going Out (Requests)</span>
            <ArrowUpRight className="h-4 w-4 text-[#e8b84b]" />
          </div>
          <div className="text-2xl font-semibold stat-number text-[#e8b84b]">
            {fmtBytes(apiTotals.total_bytes_out)}
          </div>
          <div className="text-[11px] text-[#f3efe4]/60">
            ~{apiTotals.total_prompt_tokens.toLocaleString()} prompt tokens sent
          </div>
        </div>

        <div className="glass rounded-2xl p-4 space-y-1">
          <div className="flex items-center justify-between text-[10px] uppercase tracking-widest text-[#f3efe4]/55">
            <span>Data Coming In (Responses)</span>
            <ArrowDownLeft className="h-4 w-4 text-[#5eead4]" />
          </div>
          <div className="text-2xl font-semibold stat-number text-[#5eead4]">
            {fmtBytes(apiTotals.total_bytes_in)}
          </div>
          <div className="text-[11px] text-[#f3efe4]/60">
            ~{apiTotals.total_completion_tokens.toLocaleString()} completion tokens received
          </div>
        </div>

        <div className="glass rounded-2xl p-4 space-y-1">
          <div className="flex items-center justify-between text-[10px] uppercase tracking-widest text-[#f3efe4]/55">
            <span>API Calls &amp; Failover Pool</span>
            <Cpu className="h-4 w-4 text-[#cfc8ff]" />
          </div>
          <div className="text-2xl font-semibold stat-number text-[#cfc8ff]">
            {apiTotals.success_calls} / {apiTotals.total_calls}
          </div>
          <div className="text-[11px] text-[#f3efe4]/60">
            Avg {Math.round(apiTotals.avg_latency_ms || 0)} ms · Pool:{" "}
            {data?.key_pool?.nvidia_total_rpm_capacity ?? 40} RPM
          </div>
        </div>

        <div className="glass rounded-2xl p-4 space-y-1">
          <div className="flex items-center justify-between text-[10px] uppercase tracking-widest text-[#f3efe4]/55">
            <span>SQLite &amp; LanceDB Pages</span>
            <Database className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-semibold stat-number text-emerald-300">
            {totalSqliteUsedPages.toLocaleString()} / {totalSqlitePageCount.toLocaleString()}
          </div>
          <div className="text-[11px] text-[#f3efe4]/60">
            SQLite pages · {totalLanceVectorPages.toLocaleString()} LanceDB vector pages
          </div>
        </div>
      </div>

      {/* Live Active Process & Knowledge Pack Build Progress Monitor */}
      <div className="glass-strong rounded-2xl border border-[#e8b84b]/30 p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
          <div className="flex items-center gap-2">
            <Radio
              className={`h-4 w-4 ${
                runningJobs.length > 0 ? "animate-pulse text-emerald-400" : "text-[#e8b84b]"
              }`}
            />
            <h3 className="text-sm font-semibold text-[#f6dfa0]">
              Live Active Process &amp; Knowledge Pack Synthesis Monitor
            </h3>
          </div>
          <span className={`pill ${runningJobs.length > 0 ? "pill-emerald" : "pill-amber"}`}>
            {runningJobs.length > 0
              ? `${runningJobs.length} Active Process Running`
              : "Idle · Ready for Synthesis"}
          </span>
        </div>

        {(data?.active_jobs ?? []).length === 0 ? (
          <p className="text-xs text-[#f3efe4]/60">
            No background synthesis jobs have been launched in this session yet. Start any Track 1 unit or Track 2 conundrum to watch live stage progress, word count built, SQLite pages read/written, and LanceDB vector chunks scanned in real time.
          </p>
        ) : (
          <div className="space-y-3">
            {(data?.active_jobs ?? []).slice(0, 5).map((job) => {
              const isJobActive = job.status === "running" || job.status === "queued";
              const pct =
                job.status === "succeeded"
                  ? 100
                  : Math.min(99, Math.max(5, Number(job.progress_pct ?? 15)));
              return (
                <div
                  key={job.job_id}
                  className={`rounded-2xl border p-4 space-y-3 ${
                    isJobActive
                      ? "border-[#e8b84b]/45 bg-[#e8b84b]/10"
                      : job.status === "succeeded"
                        ? "border-emerald-400/25 bg-emerald-500/5"
                        : "border-rose-400/25 bg-rose-500/5"
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-sm font-semibold text-[#f6dfa0]">
                          {job.title || job.unit_id || job.job_id}
                        </span>
                        <span className="pill pill-amber text-[10px]">
                          {job.track === "math_drill" ? "Track 1A · Math Pack" : "Track 1B/2 · Study Pack"}
                        </span>
                        <span
                          className={`pill text-[10px] ${
                            job.status === "succeeded"
                              ? "pill-emerald"
                              : isJobActive
                                ? "pill-blue"
                                : "pill-rose"
                          }`}
                        >
                          {job.status.toUpperCase()} · {job.stage || job.checkpoint_stage || "init"}
                        </span>
                      </div>
                      {job.detail && (
                        <p className="mt-0.5 text-xs text-[#f3efe4]/70">{job.detail}</p>
                      )}
                    </div>

                    <div className="flex items-center gap-2">
                      <span className="font-mono text-sm font-bold text-[#e8b84b]">{pct}%</span>
                      {isJobActive && (
                        <button
                          type="button"
                          onClick={() => void handleCancelJob(job.job_id)}
                          disabled={stoppingJobId === job.job_id}
                          className="inline-flex items-center gap-1.5 rounded-xl border border-rose-400/40 bg-rose-500/20 px-3 py-1.5 text-xs font-semibold text-rose-200 hover:bg-rose-500/35 cursor-pointer"
                        >
                          {stoppingJobId === job.job_id ? (
                            <Loader2 className="h-3.5 w-3.5 animate-spin" />
                          ) : (
                            <Square className="h-3.5 w-3.5 fill-current" />
                          )}
                          <span>Stop Generation</span>
                        </button>
                      )}
                    </div>
                  </div>

                  <div className="h-2 w-full overflow-hidden rounded-full bg-black/40">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-[#e8b84b] to-[#5eead4] transition-all duration-500"
                      style={{ width: `${pct}%` }}
                    />
                  </div>

                  <div className="grid grid-cols-2 gap-2 sm:grid-cols-4 lg:grid-cols-7 text-xs">
                    <div className="rounded-xl border border-white/10 bg-black/25 p-2.5">
                      <div className="text-[10px] uppercase text-[#f3efe4]/50">Words Built</div>
                      <div className="font-mono font-semibold text-[#f6dfa0]">
                        {(job.words_built ?? 0).toLocaleString()} / {(job.words_target ?? 4500).toLocaleString()}
                      </div>
                    </div>
                    <div className="rounded-xl border border-white/10 bg-black/25 p-2.5">
                      <div className="text-[10px] uppercase text-[#f3efe4]/50">Sections / Exercises</div>
                      <div className="font-mono font-semibold text-emerald-300">
                        {job.sections_built ?? 0}/{job.sections_target ?? 8} sec · {job.exercises_built ?? 0} ex
                      </div>
                    </div>
                    <div className="rounded-xl border border-white/10 bg-black/25 p-2.5">
                      <div className="text-[10px] uppercase text-[#f3efe4]/50">SQLite Pages Used</div>
                      <div className="font-mono font-semibold text-[#e8b84b]">
                        {(job.sqlite_pages_read ?? 0) + (job.sqlite_pages_written ?? 0)} ({job.sqlite_pages_read ?? 0}R / {job.sqlite_pages_written ?? 0}W)
                      </div>
                    </div>
                    <div className="rounded-xl border border-white/10 bg-black/25 p-2.5">
                      <div className="text-[10px] uppercase text-[#f3efe4]/50">LanceDB Pages/Chunks</div>
                      <div className="font-mono font-semibold text-[#5eead4]">
                        {job.lancedb_chunks_scanned ?? 0} scanned · {job.lancedb_rows_written ?? 0} upserted
                      </div>
                    </div>
                    <div className="rounded-xl border border-white/10 bg-black/25 p-2.5">
                      <div className="text-[10px] uppercase text-[#f3efe4]/50">API Calls Made</div>
                      <div className="font-mono font-semibold text-[#cfc8ff]">
                        {job.api_calls_count ?? 0} calls
                      </div>
                    </div>
                    <div className="rounded-xl border border-white/10 bg-black/25 p-2.5">
                      <div className="text-[10px] uppercase text-[#f3efe4]/50">Job Data Out / In</div>
                      <div className="font-mono font-semibold text-[#f3efe4]">
                        {fmtBytes(job.bytes_out)} / {fmtBytes(job.bytes_in)}
                      </div>
                    </div>
                    <div className="rounded-xl border border-white/10 bg-black/25 p-2.5">
                      <div className="text-[10px] uppercase text-[#f3efe4]/50">Elapsed Time</div>
                      <div className="font-mono font-semibold text-[#f6dfa0]">
                        {job.elapsed_sec !== undefined ? `${job.elapsed_sec}s` : "—"}
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Multi-Key Fallback Pool & Per-Slot 40 RPM Rate-Limit Monitor */}
      <div className="glass rounded-2xl p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
          <div className="flex items-center gap-2">
            <Key className="h-4 w-4 text-[#e8b84b]" />
            <h3 className="text-sm font-semibold text-[#f6dfa0]">
              Multi-Key Fallback Rotation Pool (4x NVIDIA 40-RPM Keys + 3x Tavily Keys + Chatterbox Voice TTS)
            </h3>
          </div>
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="pill pill-emerald">
              NVIDIA Configured: {data?.key_pool?.nvidia_configured_keys ?? 1}/4 ({data?.key_pool?.nvidia_total_rpm_capacity ?? 40} RPM)
            </span>
            <span className="pill pill-blue">
              Tavily Configured: {data?.key_pool?.tavily_configured_keys ?? 0}/3
            </span>
            <span className={`pill ${data?.key_pool?.chatterbox_configured ? "pill-emerald" : "pill-amber"}`}>
              Chatterbox TTS: {data?.key_pool?.chatterbox_configured ? "Configured" : "WebSpeech Fallback"}
            </span>
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {(data?.key_pool?.slots ?? []).map((slot) => {
            const rpmPct = Math.min(
              100,
              Math.round(((slot.rpm_used_last_60s || 0) / Math.max(1, slot.rpm_limit || 40)) * 100),
            );
            return (
              <div
                key={slot.slot}
                className={`rounded-xl border p-3.5 space-y-2 text-xs ${
                  slot.in_cooldown
                    ? "border-rose-400/40 bg-rose-500/10"
                    : slot.configured
                      ? "border-emerald-400/25 bg-emerald-500/5"
                      : "border-white/10 bg-white/[0.02]"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono font-semibold text-[#f6dfa0]">{slot.slot}</span>
                  <span
                    className={`pill text-[10px] ${
                      slot.in_cooldown
                        ? "pill-rose"
                        : slot.configured
                          ? "pill-emerald"
                          : "pill-amber"
                    }`}
                  >
                    {slot.in_cooldown
                      ? `Cooldown (${slot.cooldown_remaining_sec}s)`
                      : slot.configured
                        ? "Active"
                        : "Unconfigured"}
                  </span>
                </div>
                <div className="font-mono text-[11px] text-[#f3efe4]/65">
                  {slot.env_key}: {slot.masked_preview || "(add in Settings)"}
                </div>
                <div className="space-y-1">
                  <div className="flex items-center justify-between text-[11px]">
                    <span className="text-[#f3efe4]/55">60s Sliding Window</span>
                    <span className="font-mono text-[#e8b84b]">
                      {slot.rpm_used_last_60s} / {slot.rpm_limit} RPM
                    </span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                    <div
                      className={`h-full rounded-full ${
                        slot.in_cooldown
                          ? "bg-rose-400"
                          : rpmPct > 75
                            ? "bg-[#e8b84b]"
                            : "bg-emerald-400"
                      }`}
                      style={{ width: `${rpmPct}%` }}
                    />
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Charts & Visual Analytics Section: Per-Model Traffic Bar Chart + Database Page & I/O Breakdown */}
      <div className="grid gap-6 lg:grid-cols-12">
        {/* Left 7 Cols: 8-Model NVIDIA + Tavily + Chatterbox Traffic & Routing Matrix */}
        <div className="lg:col-span-7 glass rounded-2xl p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
            <div className="flex items-center gap-2">
              <Cpu className="h-4 w-4 text-[#e8b84b]" />
              <h3 className="text-sm font-semibold text-[#f6dfa0]">
                Per-Model Traffic Graph &amp; 8-Model NVIDIA Routing Matrix (Models.xlsx Audit)
              </h3>
            </div>
            <span className="pill pill-violet">8 NVIDIA Models + Tavily + Chatterbox</span>
          </div>

          <div className="space-y-3">
            {models.map((m) => {
              const bOut = m.bytes_out ?? 0;
              const bIn = m.bytes_in ?? 0;
              const totalB = bOut + bIn;
              const outWidth = totalB > 0 ? Math.max(4, Math.round((bOut / maxModelBytes) * 100)) : 2;
              const inWidth = totalB > 0 ? Math.max(4, Math.round((bIn / maxModelBytes) * 100)) : 2;
              return (
                <div
                  key={m.model_id}
                  className="rounded-xl border border-white/10 bg-white/[0.02] p-3.5 space-y-2 text-xs"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="font-mono font-semibold text-[#f6dfa0]">{m.model_id}</span>
                        <span className="pill pill-amber text-[10px]">{m.key}</span>
                        <span className="pill pill-blue text-[10px]">{m.modality}</span>
                      </div>
                      <p className="mt-0.5 text-[11px] text-[#f3efe4]/70">{m.role}</p>
                    </div>
                    <div className="text-right font-mono text-[11px]">
                      <div className="text-emerald-300">
                        {m.success_calls ?? 0} ok / {m.calls ?? 0} calls
                      </div>
                      <div className="text-[#f3efe4]/55">
                        Avg {Math.round(m.avg_latency_ms ?? 0)} ms
                      </div>
                    </div>
                  </div>

                  {/* Dual Visual Bars: Data Out (Gold) vs Data In (Teal) */}
                  <div className="space-y-1">
                    <div className="flex items-center justify-between text-[11px]">
                      <span className="text-[#e8b84b]">
                        Out: {fmtBytes(bOut)} (~{(m.prompt_tokens_est ?? 0).toLocaleString()} tok)
                      </span>
                      <span className="text-[#5eead4]">
                        In: {fmtBytes(bIn)} (~{(m.completion_tokens_est ?? 0).toLocaleString()} tok)
                      </span>
                    </div>
                    <div className="flex h-2 w-full overflow-hidden rounded-full bg-black/40 gap-0.5">
                      <div
                        className="h-full bg-[#e8b84b] transition-all"
                        style={{ width: `${outWidth}%` }}
                        title={`Bytes Out: ${bOut}`}
                      />
                      <div
                        className="h-full bg-[#5eead4] transition-all"
                        style={{ width: `${inWidth}%` }}
                        title={`Bytes In: ${bIn}`}
                      />
                    </div>
                  </div>

                  <div className="rounded-lg border border-emerald-400/20 bg-emerald-500/5 px-2.5 py-1.5 text-[11px] text-emerald-200">
                    <strong>Routing Audit:</strong> {m.audit_verdict}
                  </div>
                </div>
              );
            })}
          </div>

          {optimizations.length > 0 && (
            <div className="rounded-xl border border-[#5eead4]/25 bg-[#5eead4]/5 p-3.5 space-y-1.5 text-xs">
              <div className="flex items-center gap-1.5 font-semibold text-[#5eead4]">
                <ShieldCheck className="h-4 w-4" />
                <span>Applied Control-Plane Routing Optimizations</span>
              </div>
              {optimizations.map((opt, idx) => (
                <p key={idx} className="text-[#f3efe4]/80">• {opt}</p>
              ))}
            </div>
          )}
        </div>

        {/* Right 5 Cols: Database Page Telemetry (SQLite & LanceDB) + Interactive Live Probe Console */}
        <div className="lg:col-span-5 space-y-6">
          {/* Database Page & Table Utilization */}
          <div className="glass rounded-2xl p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-white/10 pb-3">
              <div className="flex items-center gap-2">
                <HardDrive className="h-4 w-4 text-emerald-400" />
                <h3 className="text-sm font-semibold text-[#f6dfa0]">
                  Database Storage, B-Tree Pages &amp; Vector Chunks
                </h3>
              </div>
              <span className="pill pill-emerald">SQLite + LanceDB</span>
            </div>

            {/* Database I/O Summary */}
            <div className="grid grid-cols-2 gap-2.5 text-xs">
              {(data?.db_totals ?? []).map((dbt) => (
                <div
                  key={dbt.db_engine}
                  className="rounded-xl border border-white/10 bg-black/25 p-3 space-y-1"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold uppercase text-[#e8b84b]">{dbt.db_engine}</span>
                    <span className="font-mono text-[11px] text-[#5eead4]">{dbt.total_ops} ops</span>
                  </div>
                  <div className="text-[11px] text-[#f3efe4]/75">
                    Rows Read: <strong className="font-mono">{dbt.total_rows_read.toLocaleString()}</strong> · Written:{" "}
                    <strong className="font-mono">{dbt.total_rows_written.toLocaleString()}</strong>
                  </div>
                  <div className="text-[11px] text-[#f3efe4]/75">
                    Data Out (Read): <strong className="font-mono text-[#5eead4]">{fmtBytes(dbt.total_bytes_out)}</strong> · In (Write):{" "}
                    <strong className="font-mono text-[#e8b84b]">{fmtBytes(dbt.total_bytes_in)}</strong>
                  </div>
                  <div className="text-[11px] text-emerald-300 font-mono">
                    Pages/Chunks Touched: {dbt.total_pages_touched.toLocaleString()}
                  </div>
                </div>
              ))}
            </div>

            {/* SQLite catalog.sqlite & studio.sqlite Page Details */}
            {[
              { label: "Catalog SQLite (Books, Pages, Curriculum, Study Packs)", info: sqliteCatalog },
              { label: "Studio SQLite (Sessions, Cases, Comm, Telemetry)", info: sqliteStudio },
            ].map(
              ({ label, info }) =>
                info && (
                  <div
                    key={label}
                    className="rounded-xl border border-white/10 bg-white/[0.02] p-3.5 space-y-2 text-xs"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-[#f6dfa0]">{label}</span>
                      <span className="pill pill-amber font-mono">
                        {fmtBytes(info.size_bytes)}
                      </span>
                    </div>
                    <div className="grid grid-cols-3 gap-2 text-center">
                      <div className="rounded-lg bg-black/30 p-2">
                        <div className="text-[10px] text-[#f3efe4]/50">Used Pages</div>
                        <div className="font-mono font-semibold text-emerald-300">
                          {(info.used_pages ?? 0).toLocaleString()}
                        </div>
                      </div>
                      <div className="rounded-lg bg-black/30 p-2">
                        <div className="text-[10px] text-[#f3efe4]/50">Total Pages</div>
                        <div className="font-mono font-semibold text-[#e8b84b]">
                          {(info.page_count ?? 0).toLocaleString()}
                        </div>
                      </div>
                      <div className="rounded-lg bg-black/30 p-2">
                        <div className="text-[10px] text-[#f3efe4]/50">Page Size</div>
                        <div className="font-mono font-semibold text-[#5eead4]">
                          {info.page_size ?? 4096} B
                        </div>
                      </div>
                    </div>
                    {info.tables && Object.keys(info.tables).length > 0 && (
                      <div className="flex flex-wrap gap-1.5 pt-1">
                        {Object.entries(info.tables).map(([tName, cnt]) => (
                          <span
                            key={tName}
                            className="rounded-md border border-white/10 bg-black/30 px-2 py-0.5 font-mono text-[10px] text-[#f3efe4]/80"
                          >
                            {tName}: {Number(cnt).toLocaleString()}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                ),
            )}

            {/* LanceDB Details */}
            {lancedbStats && (
              <div className="rounded-xl border border-[#5eead4]/25 bg-[#5eead4]/5 p-3.5 space-y-2 text-xs">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-[#5eead4]">
                    LanceDB Vector Store (library.lancedb)
                  </span>
                  <span className="pill pill-teal font-mono">
                    {fmtBytes(lancedbStats.size_bytes)}
                  </span>
                </div>
                <div className="text-[11px] text-[#f3efe4]/80">
                  Estimated Vector Index Pages:{" "}
                  <strong className="font-mono text-[#f6dfa0]">
                    {lancedbStats.estimated_vector_pages.toLocaleString()}
                  </strong>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {Object.entries(lancedbStats.tables || {}).map(([tName, cnt]) => (
                    <span
                      key={tName}
                      className="rounded-md border border-[#5eead4]/30 bg-black/30 px-2 py-0.5 font-mono text-[10px] text-[#5eead4]"
                    >
                      {tName}: {Number(cnt).toLocaleString()} vectors
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Interactive Live API / Model / DB Probe Console */}
          <div className="glass-strong rounded-2xl border border-[#e8b84b]/30 p-5 space-y-3.5">
            <div className="flex items-center justify-between border-b border-white/10 pb-2.5">
              <div className="flex items-center gap-2">
                <Play className="h-4 w-4 text-[#e8b84b]" />
                <h3 className="text-sm font-semibold text-[#f6dfa0]">
                  Interactive Live API, Model &amp; Database Probe Console
                </h3>
              </div>
              <span className="pill pill-amber">Test Individual Endpoints</span>
            </div>

            <div className="space-y-2.5 text-xs">
              <div>
                <label className="block text-[11px] font-medium text-[#f3efe4]/75 mb-1">
                  Target Provider / Engine
                </label>
                <select
                  value={probeTarget}
                  onChange={(e) => setProbeTarget(e.target.value)}
                  className="glass-input w-full rounded-xl px-3 py-2 text-xs"
                >
                  <option value="nvidia" className="bg-[#05050b]">
                    NVIDIA NIM Control Plane (Test Any of the 8 Models)
                  </option>
                  <option value="tavily" className="bg-[#05050b]">
                    Tavily Open-Web Research API (Slots 1–3)
                  </option>
                  <option value="chatterbox" className="bg-[#05050b]">
                    Chatterbox Expressive Voice TTS API (Track 5)
                  </option>
                  <option value="databases" className="bg-[#05050b]">
                    SQLite &amp; LanceDB Live Page &amp; Vector Scan Probe
                  </option>
                </select>
              </div>

              {probeTarget === "nvidia" && (
                <div className="grid gap-2 sm:grid-cols-2">
                  <div>
                    <label className="block text-[11px] font-medium text-[#f3efe4]/75 mb-1">
                      NVIDIA Model (All 8 Models)
                    </label>
                    <select
                      value={probeModelId}
                      onChange={(e) => setProbeModelId(e.target.value)}
                      className="glass-input w-full rounded-xl px-2.5 py-2 text-xs"
                    >
                      <option value="nvidia/nemotron-3-ultra-550b-a55b" className="bg-[#05050b]">
                        1. Ultra 550B (nemotron-3-ultra-550b-a55b)
                      </option>
                      <option value="nvidia/nemotron-3-super-120b-a12b" className="bg-[#05050b]">
                        2. Super 120B Text (nemotron-3-super-120b-a12b)
                      </option>
                      <option value="nvidia/nemotron-3.5-super-vl-120b-a12b" className="bg-[#05050b]">
                        3. Super VL 120B Multimodal (nemotron-3.5-super-vl-120b-a12b)
                      </option>
                      <option value="nvidia/nemotron-3.5-lightning-30b-a3b" className="bg-[#05050b]">
                        4. Lightning 30B Fast (nemotron-3.5-lightning-30b-a3b)
                      </option>
                      <option value="nvidia/llama-nemotron-embed-vl-1b-v2" className="bg-[#05050b]">
                        5. Embed VL 1B v2 (llama-nemotron-embed-vl-1b-v2)
                      </option>
                      <option value="nvidia/llama-nemotron-rerank-vl-1b-v2" className="bg-[#05050b]">
                        6. Rerank VL 1B v2 (llama-nemotron-rerank-vl-1b-v2)
                      </option>
                      <option value="nvidia/llama-3.1-nemotron-70b-reward" className="bg-[#05050b]">
                        7. Reward 70B (llama-3.1-nemotron-70b-reward)
                      </option>
                      <option value="nvidia/nemotron-parse" className="bg-[#05050b]">
                        8. Nemotron Parse OCR (nemotron-parse)
                      </option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-[11px] font-medium text-[#f3efe4]/75 mb-1">
                      Key Slot Override
                    </label>
                    <select
                      value={probeKeySlot}
                      onChange={(e) => setProbeKeySlot(e.target.value)}
                      className="glass-input w-full rounded-xl px-2.5 py-2 text-xs"
                    >
                      <option value="" className="bg-[#05050b]">
                        Auto Failover (Key 1 → 2 → 3 → 4)
                      </option>
                      <option value="NVIDIA_KEY_1" className="bg-[#05050b]">NVIDIA_KEY_1</option>
                      <option value="NVIDIA_KEY_2" className="bg-[#05050b]">NVIDIA_KEY_2</option>
                      <option value="NVIDIA_KEY_3" className="bg-[#05050b]">NVIDIA_KEY_3</option>
                      <option value="NVIDIA_KEY_4" className="bg-[#05050b]">NVIDIA_KEY_4</option>
                    </select>
                  </div>
                </div>
              )}

              {probeTarget !== "databases" && (
                <div>
                  <label className="block text-[11px] font-medium text-[#f3efe4]/75 mb-1">
                    Probe Payload / Prompt
                  </label>
                  <textarea
                    rows={2}
                    value={probePrompt}
                    onChange={(e) => setProbePrompt(e.target.value)}
                    className="glass-input w-full rounded-xl p-2.5 text-xs"
                  />
                </div>
              )}

              <button
                type="button"
                onClick={() => void handleRunProbe()}
                disabled={probing}
                className="btn-gold w-full inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-xs font-semibold cursor-pointer"
              >
                {probing ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Play className="h-4 w-4" />
                )}
                <span>{probing ? "Executing Live Probe…" : "Run Live Probe & Record Packet"}</span>
              </button>

              {probeResult && (
                <div className="rounded-xl border border-white/15 bg-black/40 p-3 space-y-2 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-[#f6dfa0]">
                      Probe Result: {probeResult.target.toUpperCase()}
                      {probeResult.model_id ? ` · ${probeResult.model_id}` : ""}
                    </span>
                    <span className={`pill ${probeResult.ok ? "pill-emerald" : "pill-rose"}`}>
                      {probeResult.ok ? "OK" : "ERROR"} · {Math.round(probeResult.latency_ms)} ms
                    </span>
                  </div>
                  {(probeResult.bytes_out !== undefined || probeResult.bytes_in !== undefined) && (
                    <div className="font-mono text-[11px] text-[#5eead4]">
                      Slot: {probeResult.key_slot || "AUTO"} · Out: {fmtBytes(probeResult.bytes_out)} · In:{" "}
                      {fmtBytes(probeResult.bytes_in)}
                    </div>
                  )}
                  {probeResult.response_preview && (
                    <pre className="max-h-40 overflow-auto rounded-lg bg-black/50 p-2 font-mono text-[11px] text-[#f3efe4]/85 whitespace-pre-wrap">
                      {probeResult.response_preview}
                    </pre>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Live API Packet Inspector Table */}
      <div className="glass rounded-2xl p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
          <div className="flex items-center gap-2">
            <Layers className="h-4 w-4 text-[#e8b84b]" />
            <h3 className="text-sm font-semibold text-[#f6dfa0]">
              Live Outgoing &amp; Incoming API Packet Log (Click Any Row to Inspect Request &amp; Response Payloads)
            </h3>
          </div>
          <span className="text-xs text-[#f3efe4]/55">
            Showing {(data?.recent_api_events ?? []).length} recent packets
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-white/10 text-[10px] uppercase tracking-wider text-[#f3efe4]/55">
                <th className="py-2 pr-3">Time</th>
                <th className="py-2 pr-3">Provider &amp; Slot</th>
                <th className="py-2 pr-3">Model</th>
                <th className="py-2 pr-3">Task</th>
                <th className="py-2 pr-3">Data Out</th>
                <th className="py-2 pr-3">Data In</th>
                <th className="py-2 pr-3">Latency</th>
                <th className="py-2">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {(data?.recent_api_events ?? []).map((ev) => {
                const isExpanded = expandedEventId === ev.event_id;
                const ok = Boolean(ev.ok);
                return (
                  <>
                    <tr
                      key={ev.event_id}
                      onClick={() =>
                        setExpandedEventId((prev) => (prev === ev.event_id ? null : ev.event_id))
                      }
                      className="hover:bg-white/[0.04] cursor-pointer transition"
                    >
                      <td className="py-2 pr-3 font-mono text-[11px] text-[#f3efe4]/65">
                        {ev.timestamp?.slice(11, 19) || ev.timestamp}
                      </td>
                      <td className="py-2 pr-3">
                        <span className="pill pill-amber text-[10px]">{ev.key_slot || ev.provider}</span>
                        {ev.fallback_attempt > 1 && (
                          <span className="ml-1 pill pill-rose text-[9px]">
                            Failover #{ev.fallback_attempt}
                          </span>
                        )}
                      </td>
                      <td className="py-2 pr-3 font-mono text-[11px] text-[#f6dfa0]">
                        {ev.model_id}
                      </td>
                      <td className="py-2 pr-3 text-[#f3efe4]/80">{ev.task_type}</td>
                      <td className="py-2 pr-3 font-mono text-[#e8b84b]">
                        {fmtBytes(ev.bytes_out)} ({ev.prompt_tokens_est}t)
                      </td>
                      <td className="py-2 pr-3 font-mono text-[#5eead4]">
                        {fmtBytes(ev.bytes_in)} ({ev.completion_tokens_est}t)
                      </td>
                      <td className="py-2 pr-3 font-mono text-[#cfc8ff]">
                        {Math.round(ev.latency_ms)} ms
                      </td>
                      <td className="py-2">
                        <span className={`pill text-[10px] ${ok ? "pill-emerald" : "pill-rose"}`}>
                          {ok ? <CheckCircle2 className="h-3 w-3" /> : <XCircle className="h-3 w-3" />}
                          {ev.status_code}
                        </span>
                      </td>
                    </tr>
                    {isExpanded && (
                      <tr key={`${ev.event_id}-detail`} className="bg-black/40">
                        <td colSpan={8} className="p-3 space-y-2">
                          <div className="grid gap-3 sm:grid-cols-2">
                            <div>
                              <div className="mb-1 text-[10px] font-bold uppercase text-[#e8b84b]">
                                Outgoing Request Payload Preview ({fmtBytes(ev.bytes_out)})
                              </div>
                              <pre className="max-h-48 overflow-auto rounded-lg border border-white/10 bg-black/60 p-2.5 font-mono text-[11px] text-[#f3efe4]/85 whitespace-pre-wrap">
                                {ev.request_preview || "(empty)"}
                              </pre>
                            </div>
                            <div>
                              <div className="mb-1 text-[10px] font-bold uppercase text-[#5eead4]">
                                Incoming Response Payload Preview ({fmtBytes(ev.bytes_in)})
                              </div>
                              <pre className="max-h-48 overflow-auto rounded-lg border border-white/10 bg-black/60 p-2.5 font-mono text-[11px] text-[#f3efe4]/85 whitespace-pre-wrap">
                                {ev.response_preview || ev.error_message || "(empty)"}
                              </pre>
                            </div>
                          </div>
                        </td>
                      </tr>
                    )}
                  </>
                );
              })}
              {(data?.recent_api_events ?? []).length === 0 && (
                <tr>
                  <td colSpan={8} className="py-8 text-center text-xs text-[#f3efe4]/50">
                    No API packets recorded yet. Click &ldquo;Run Live Probe &amp; Record Packet&rdquo; above to test an endpoint immediately.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Live Database Operation Log Table (SQLite & LanceDB) */}
      <div className="glass rounded-2xl p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
          <div className="flex items-center gap-2">
            <Database className="h-4 w-4 text-emerald-400" />
            <h3 className="text-sm font-semibold text-[#f6dfa0]">
              Recent Database I/O &amp; Page Access Log (SQLite &amp; LanceDB)
            </h3>
          </div>
          <span className="text-xs text-[#f3efe4]/55">
            Showing {(data?.recent_db_events ?? []).length} recent operations
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-white/10 text-[10px] uppercase tracking-wider text-[#f3efe4]/55">
                <th className="py-2 pr-3">Time</th>
                <th className="py-2 pr-3">Engine</th>
                <th className="py-2 pr-3">Operation</th>
                <th className="py-2 pr-3">Table</th>
                <th className="py-2 pr-3">Rows Read / Written</th>
                <th className="py-2 pr-3">Pages / Chunks</th>
                <th className="py-2 pr-3">Bytes Out / In</th>
                <th className="py-2 pr-3">Latency</th>
                <th className="py-2">Detail</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {(data?.recent_db_events ?? []).map((dbEv) => (
                <tr key={dbEv.event_id} className="hover:bg-white/[0.03]">
                  <td className="py-2 pr-3 font-mono text-[11px] text-[#f3efe4]/65">
                    {dbEv.timestamp?.slice(11, 19) || dbEv.timestamp}
                  </td>
                  <td className="py-2 pr-3">
                    <span
                      className={`pill text-[10px] ${
                        dbEv.db_engine === "lancedb" ? "pill-teal" : "pill-amber"
                      }`}
                    >
                      {dbEv.db_engine.toUpperCase()}
                    </span>
                  </td>
                  <td className="py-2 pr-3 font-mono text-[11px] text-[#f6dfa0]">
                    {dbEv.operation}
                  </td>
                  <td className="py-2 pr-3 font-mono text-[11px] text-[#f3efe4]/85">
                    {dbEv.table_name}
                  </td>
                  <td className="py-2 pr-3 font-mono">
                    {dbEv.rows_read}R / {dbEv.rows_written}W
                  </td>
                  <td className="py-2 pr-3 font-mono text-emerald-300">
                    {dbEv.pages_touched}
                  </td>
                  <td className="py-2 pr-3 font-mono">
                    <span className="text-[#5eead4]">{fmtBytes(dbEv.bytes_out)}</span> /{" "}
                    <span className="text-[#e8b84b]">{fmtBytes(dbEv.bytes_in)}</span>
                  </td>
                  <td className="py-2 pr-3 font-mono text-[#cfc8ff]">
                    {Math.round(dbEv.latency_ms)} ms
                  </td>
                  <td className="py-2 text-[#f3efe4]/70">{dbEv.detail}</td>
                </tr>
              ))}
              {(data?.recent_db_events ?? []).length === 0 && (
                <tr>
                  <td colSpan={9} className="py-8 text-center text-xs text-[#f3efe4]/50">
                    No database I/O events logged yet. Run a Database Probe or open any study unit.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
