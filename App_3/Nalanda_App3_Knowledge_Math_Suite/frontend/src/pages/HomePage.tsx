import { useCallback, useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BarChart3,
  BookMarked,
  BookOpen,
  Calculator,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Circle,
  Database,
  Filter,
  History,
  Layers,
  Loader2,
  RefreshCw,
  Search,
  Settings,
  Sparkles,
  Target,
  TrendingUp,
} from "lucide-react";
import {
  ApiError,
  createRun,
  fetchAnalyticsOverview,
  fetchCurriculumSequence,
  fetchHealth,
  fetchSessions,
  newUuid,
} from "../api/client";
import type {
  AnalyticsOverview,
  CurriculumUnit,
  HealthResponse,
  SessionListItem,
  SessionMode,
  UnitTrack,
} from "../api/types";
import type { GlobalActiveJob } from "../App";
import { RunProgressDrawer } from "../components/RunProgressDrawer";
import { normalizeAnalyticsOverview } from "../utils/studyPackParser";

export interface HomePageProps {
  activeJob?: GlobalActiveJob | null;
  onStartJob?: (job: GlobalActiveJob | null) => void;
  onJobRunningChange?: (running: boolean) => void;
  onOpenSettings?: () => void;
  settingsVersion?: number;
}

const PAGE_SIZE = 12;

export function resolveUnitTrack(u: CurriculumUnit): UnitTrack {
  const uid = (u.unit_id || "").trim().toUpperCase();
  const dom = (u.domain || u.domain_l1 || "").trim().toLowerCase();

  if (uid.startsWith("MATH-")) return "math_drill";
  if (
    uid.startsWith("PHIL-") ||
    uid.startsWith("PSYC-") ||
    uid.startsWith("NEGO-") ||
    uid.startsWith("POWR-") ||
    uid.startsWith("GEOP-") ||
    uid.startsWith("CLAW-") ||
    uid.startsWith("HIST-") ||
    uid.startsWith("PECO-") ||
    uid.startsWith("LEAD-") ||
    uid.startsWith("NKE-")
  ) {
    return "conundrum_spar";
  }
  if (
    dom.includes("philosophy") ||
    dom.includes("psychology") ||
    dom.includes("negotiation") ||
    dom.includes("geopolitics") ||
    dom.includes("history") ||
    dom.includes("law") ||
    dom.includes("political")
  ) {
    return "conundrum_spar";
  }
  if (dom.includes("math") || dom.includes("quant")) return "math_drill";
  return u.track === "math_drill" ? "math_drill" : "conundrum_spar";
}

export function HomePage({
  activeJob: externalActiveJob,
  onStartJob,
  onJobRunningChange,
  onOpenSettings,
  settingsVersion,
}: HomePageProps = {}) {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const rawMode = searchParams.get("mode");
  const activeMode: "all" | "knowledge_packs" | "quant_math" =
    rawMode === "knowledge_packs" || rawMode === "quant_math" ? rawMode : "all";

  const [units, setUnits] = useState<CurriculumUnit[]>([]);
  const [loadingUnits, setLoadingUnits] = useState(true);
  const [unitsError, setUnitsError] = useState<string | null>(null);

  const [statusFilter, setStatusFilter] = useState<"all" | "remaining" | "completed" | "saved">("all");
  const [domainFilter, setDomainFilter] = useState<string>("all");
  const [search, setSearch] = useState("");
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);
  const [expandedPreviewIds, setExpandedPreviewIds] = useState<Record<string, boolean>>({});

  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthOffline, setHealthOffline] = useState(false);
  const [analytics, setAnalytics] = useState<AnalyticsOverview | null>(null);
  const [recentSessions, setRecentSessions] = useState<SessionListItem[]>([]);

  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const [localActiveJob, setLocalActiveJob] = useState<GlobalActiveJob | null>(null);
  const activeJob = externalActiveJob !== undefined ? externalActiveJob : localActiveJob;
  const setActiveJob = useCallback(
    (job: GlobalActiveJob | null) => {
      if (onStartJob) {
        onStartJob(job);
      } else {
        setLocalActiveJob(job);
      }
    },
    [onStartJob],
  );

  useEffect(() => {
    onJobRunningChange?.(Boolean(activeJob));
  }, [activeJob, onJobRunningChange]);

  const loadAll = useCallback(async () => {
    setLoadingUnits(true);
    setUnitsError(null);
    try {
      const [healthRes, seqRes, statsRes, sessRes] = await Promise.all([
        fetchHealth()
          .then((h) => ({ ok: true as const, data: h }))
          .catch(() => ({ ok: false as const, data: null })),
        fetchCurriculumSequence(600),
        fetchAnalyticsOverview().catch(() => null),
        fetchSessions(12).catch(() => ({ sessions: [] })),
      ]);

      if (healthRes.ok) {
        setHealth(healthRes.data);
        setHealthOffline(false);
      } else {
        setHealth(null);
        setHealthOffline(true);
      }

      setUnits(seqRes.units ?? []);
      if (statsRes) setAnalytics(statsRes);
      setRecentSessions(sessRes.sessions ?? []);
    } catch (err) {
      setUnitsError(err instanceof Error ? err.message : "Failed to load curriculum sequence.");
      setHealthOffline(true);
    } finally {
      setLoadingUnits(false);
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll, settingsVersion]);

  useEffect(() => {
    setVisibleCount(PAGE_SIZE);
  }, [statusFilter, domainFilter, activeMode, search]);

  const distinctDomains = useMemo(() => {
    const set = new Set<string>();
    for (const u of units) {
      const d = (u.domain || u.domain_l1 || "").trim();
      if (d) set.add(d);
    }
    return Array.from(set).sort((a, b) => a.localeCompare(b));
  }, [units]);

  const nextUnit = useMemo(
    () => units.find((u) => (u.status || "unread").toLowerCase() !== "completed") ?? null,
    [units],
  );

  const filteredSequence = useMemo(() => {
    const q = search.trim().toLowerCase();
    return units.filter((u) => {
      const done = (u.status || "unread").toLowerCase() === "completed";
      const hasSaved = Boolean(u.has_study_pack || u.cached_session_id);
      const resolvedTrack = resolveUnitTrack(u);
      const isClass10 =
        Boolean(u.is_class10_foundation) ||
        u.unit_id.toUpperCase().startsWith("MATH-C10-");

      if (activeMode === "quant_math" && resolvedTrack !== "math_drill") return false;
      if (statusFilter === "completed" && !done) return false;
      if (statusFilter === "remaining" && done) return false;
      if (statusFilter === "saved" && !hasSaved) return false;

      if (domainFilter === "class10_ncert" && !isClass10) return false;
      if (
        domainFilter !== "all" &&
        domainFilter !== "class10_ncert" &&
        (u.domain || u.domain_l1 || "").trim() !== domainFilter
      ) {
        return false;
      }

      if (q) {
        return (
          u.title.toLowerCase().includes(q) ||
          (u.domain || "").toLowerCase().includes(q) ||
          u.unit_id.toLowerCase().includes(q) ||
          (u.reading_range || "").toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [units, activeMode, statusFilter, domainFilter, search]);

  const masteryOverview = useMemo(
    () => (analytics ? normalizeAnalyticsOverview(analytics) : null),
    [analytics],
  );

  const handleJobSucceeded = useCallback(
    (sid: string) => {
      setActiveJob(null);
      navigate(`/session/${encodeURIComponent(sid)}`);
    },
    [navigate, setActiveJob],
  );

  const togglePreview = useCallback((unitId: string) => {
    setExpandedPreviewIds((prev) => ({
      ...prev,
      [unitId]: !prev[unitId],
    }));
  }, []);

  const launchUnit = async (unit: CurriculumUnit, opts?: { forceRegenerate?: boolean }) => {
    const forceRegen = Boolean(opts?.forceRegenerate);

    if (!forceRegen && unit.cached_session_id) {
      navigate(`/session/${encodeURIComponent(unit.cached_session_id)}`);
      return;
    }

    if (submitting || activeJob) return;
    setSubmitting(true);
    setSubmitError(null);
    const mode: SessionMode =
      unit.unit_kind === "nalanda_conundrum" ? "nalanda" : "curriculum";
    const resolvedTrack = resolveUnitTrack(unit);
    try {
      const res = await createRun({
        run_type: "turn0_start",
        idempotency_key: newUuid(),
        mode,
        unit_id: unit.unit_id,
        force_regenerate: forceRegen,
      });

      if (res.cached || res.status === "succeeded") {
        navigate(`/session/${encodeURIComponent(res.session_id)}`);
        return;
      }

      setActiveJob({
        jobId: res.job_id,
        sessionId: res.session_id,
        title: unit.title,
        track: resolvedTrack,
      });
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        setSubmitError("A background Knowledge Pack synthesis job is already running.");
      } else {
        setSubmitError(err instanceof Error ? err.message : "Failed to start unit.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  const completedUnits = units.filter((u) => (u.status || "unread").toLowerCase() === "completed").length;
  const savedPacksCount = units.filter((u) => Boolean(u.has_study_pack || u.cached_session_id)).length;
  const mathUnitsCount = units.filter((u) => resolveUnitTrack(u) === "math_drill").length;
  const class10Count = units.filter(
    (u) => u.is_class10_foundation || u.unit_id.toUpperCase().startsWith("MATH-C10-"),
  ).length;

  const booksEmpty = health !== null && health.lancedb_books_rows === 0;
  const curriculumEmpty = !loadingUnits && units.length === 0;
  const showReadinessBanner = healthOffline || booksEmpty || curriculumEmpty;

  const shownUnits = filteredSequence.slice(0, visibleCount);
  const trackACompleted = analytics?.curriculum?.track_a_completed ?? 0;

  return (
    <div className="mx-auto max-w-[1440px] space-y-6 px-4 py-6 sm:px-6">
      {/* Apple-Editorial Hero Header */}
      <div className="glass rounded-3xl p-6 sm:p-7">
        <div className="flex flex-wrap items-start justify-between gap-5">
          <div className="flex items-start gap-4 max-w-3xl">
            <img
              src="/assets/Krishna.png"
              alt="Nalanda Knowledge Pack & Quant Math Lab"
              className="h-14 w-14 sm:h-16 sm:w-16 shrink-0 rounded-2xl object-cover border border-[#E5B84B]/45 shadow-[0_4px_24px_rgba(229,184,75,0.22)]"
            />
            <div className="space-y-2 min-w-0">
              <div className="flex flex-wrap items-center gap-2 text-xs uppercase tracking-[0.16em] text-[#E5B84B] font-semibold">
                <BookOpen className="h-3.5 w-3.5 shrink-0" />
                <span>APP 3 · NALANDA KNOWLEDGE PACK &amp; QUANTITATIVE MATH LAB</span>
                <span className="pill pill-amber text-[11px] normal-case tracking-normal">
                  70% Canonical Theory / 30% Delta-RAG · 4-Step Socratic Ladder
                </span>
              </div>
              <h2 className="text-2xl font-bold tracking-tight text-[#F5F5F7] sm:text-3xl">
                {activeMode === "quant_math"
                  ? "Track 1B · Progressive 3-Tier Quantitative Math & Logic Lab."
                  : activeMode === "knowledge_packs"
                    ? "Track 1A · Deep 70/30 Knowledge Packs & Apple-Editorial Reading Room."
                    : "Closed-Book 8,000-Word Knowledge Packs & SymPy-Verified Quantitative Drills."}
              </h2>
              <p className="text-sm leading-relaxed text-[#F5F5F7]/75">
                Synthesize self-contained 8-section textbook manuals with collapsible proofs, first-principles callouts, empirical failure post-mortems, and progressive 3-tier mathematical problem sets (`Foundation Warmup` → `Intermediate Synthesis` → `Oxford Tutorial Mastery`).
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {nextUnit && (
              <button
                type="button"
                onClick={() => void launchUnit(nextUnit)}
                disabled={submitting || Boolean(activeJob)}
                className="btn-gold inline-flex max-w-full sm:max-w-sm items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-semibold cursor-pointer"
                title={`Continue Next Unit: ${nextUnit.title}`}
              >
                <span className="truncate">
                  Continue: {(nextUnit.seq_num ?? nextUnit.seq_order) != null ? `#${nextUnit.seq_num ?? nextUnit.seq_order} · ` : ""}{nextUnit.title}
                </span>
                <ArrowRight className="h-3.5 w-3.5 shrink-0" />
              </button>
            )}
          </div>
        </div>

        {/* Clean 4-Card Apple KPI Strip */}
        <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-2xl border border-white/10 bg-[#090A0F]/60 p-3.5">
            <div className="flex items-center justify-between text-[11px] uppercase tracking-wider text-[#F5F5F7]/60">
              <span>Curriculum Blocks</span>
              <BookOpen className="h-3.5 w-3.5 text-[#E5B84B]" />
            </div>
            <div className="mt-1 text-xl font-semibold stat-number text-[#F5F5F7]">
              {completedUnits} / {units.length || "—"}
            </div>
            <div className="text-[11px] text-[#F5F5F7]/55">
              {savedPacksCount} Saved Knowledge Packs cached
            </div>
          </div>

          <div className="rounded-2xl border border-white/10 bg-[#090A0F]/60 p-3.5">
            <div className="flex items-center justify-between text-[11px] uppercase tracking-wider text-[#F5F5F7]/60">
              <span>Quant Math Lab</span>
              <Calculator className="h-3.5 w-3.5 text-[#38bdf8]" />
            </div>
            <div className="mt-1 text-xl font-semibold stat-number text-[#38bdf8]">
              {trackACompleted} / {mathUnitsCount || "—"}
            </div>
            <div className="text-[11px] text-[#F5F5F7]/55">
              Includes {class10Count || 14} NCERT Class 10 Foundations
            </div>
          </div>

          <div className="rounded-2xl border border-white/10 bg-[#090A0F]/60 p-3.5">
            <div className="flex items-center justify-between text-[11px] uppercase tracking-wider text-[#F5F5F7]/60">
              <span>Textbook Corpus</span>
              <Database className="h-3.5 w-3.5 text-[#34d399]" />
            </div>
            <div className="mt-1 text-xl font-semibold stat-number text-[#34d399]">
              {health ? health.lancedb_books_rows.toLocaleString() : "—"}
            </div>
            <div className="text-[11px] text-[#F5F5F7]/55">
              70% Canonical + 30% Delta-RAG ({health?.lancedb_live_rows ?? 0} live chunks)
            </div>
          </div>

          <div className="rounded-2xl border border-white/10 bg-[#090A0F]/60 p-3.5">
            <div className="flex items-center justify-between text-[11px] uppercase tracking-wider text-[#F5F5F7]/60">
              <span>SymPy &amp; Mastery</span>
              <Target className="h-3.5 w-3.5 text-[#E5B84B]" />
            </div>
            <div className="mt-1 text-xl font-semibold stat-number text-[#E5B84B]">
              {masteryOverview?.hasTrackingData ? `${masteryOverview.accuracyPct}%` : "Ready"}
            </div>
            <div className="text-[11px] text-[#F5F5F7]/55">
              Dual-Witness AST + 5-Vector Zero-Leak Gate
            </div>
          </div>
        </div>
      </div>

      {/* Conditional Database & RAG Readiness Banner */}
      {showReadinessBanner && (
        <div
          role="status"
          className={`glass flex flex-wrap items-center justify-between gap-3 rounded-2xl px-4 py-3 text-xs ${
            healthOffline ? "border-rose-500/35 bg-rose-500/5" : "border-[#E5B84B]/35 bg-[#E5B84B]/10"
          }`}
        >
          <div className="flex items-start gap-2.5 min-w-0 flex-1">
            {healthOffline ? (
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-rose-400" />
            ) : (
              <Database className="mt-0.5 h-4 w-4 shrink-0 text-[#E5B84B]" />
            )}
            <div className="space-y-0.5">
              <div className={`font-semibold ${healthOffline ? "text-rose-200" : "text-[#E5B84B]"}`}>
                {healthOffline
                  ? "App 3 backend is offline or unreachable"
                  : booksEmpty
                    ? "RAG Textbook Corpus is empty (0 LanceDB rows)"
                    : "Curriculum database has no loaded blocks"}
              </div>
              <p className="text-[#F5F5F7]/75">
                {healthOffline
                  ? "Start the local backend server on port 8783 or verify your database paths in Settings."
                  : "Place your LanceDB and SQLite files inside the databases/ folder, or configure custom paths in Settings."}
              </p>
            </div>
          </div>

          {onOpenSettings && (
            <button
              type="button"
              onClick={() => onOpenSettings()}
              className="btn-ghost-gold inline-flex shrink-0 items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-medium cursor-pointer"
            >
              <Settings className="h-3.5 w-3.5" />
              <span>Open Settings</span>
            </button>
          )}
        </div>
      )}

      {submitError && (
        <div role="alert" className="glass rounded-xl border-rose-500/30 p-3 text-xs text-rose-300">
          {submitError}
        </div>
      )}

      {/* Apple-HIG Progressive-Disclosure Filter Bar: Search + Domain Dropdown + Track Mode + Status */}
      <section className="glass rounded-2xl p-4 space-y-3" aria-label="Curriculum & Quant Lab Filter Controls">
        <div className="flex flex-wrap items-center gap-3">
          {/* Search Input */}
          <div className="relative flex-1 min-w-[240px]">
            <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[#F5F5F7]/45" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              aria-label="Search Knowledge Packs and Math Drills"
              placeholder="Search by unit ID (e.g. MATH-C10-01), title, theorem, or reading range…"
              className="glass-input w-full rounded-xl py-2 pl-10 pr-3 text-xs sm:text-sm"
            />
          </div>

          {/* Clean Domain Filter Dropdown */}
          <div className="flex items-center gap-2">
            <Filter className="h-3.5 w-3.5 text-[#E5B84B] shrink-0" />
            <select
              aria-label="Filter by Curriculum Domain"
              value={domainFilter}
              onChange={(e) => setDomainFilter(e.target.value)}
              className="glass-input rounded-xl px-3 py-2 text-xs font-medium cursor-pointer"
            >
              <option value="all">All Curriculum Domains ({units.length})</option>
              <option value="class10_ncert">
                NCERT Class 10 Math Foundation ({class10Count || 14})
              </option>
              {distinctDomains.map((dom) => (
                <option key={dom} value={dom}>
                  {dom}
                </option>
              ))}
            </select>
          </div>

          {/* Track Mode Switcher */}
          <div className="flex items-center gap-1 rounded-xl border border-white/10 bg-[#090A0F]/70 p-1">
            {(
              [
                { id: "all", label: "All Modules" },
                { id: "knowledge_packs", label: "Track 1A · Reading Room Packs" },
                { id: "quant_math", label: "Track 1B · Quant Math Lab" },
              ] as const
            ).map((m) => (
              <button
                key={m.id}
                type="button"
                aria-pressed={activeMode === m.id}
                onClick={() =>
                  setSearchParams(m.id === "all" ? {} : { mode: m.id })
                }
                className={`rounded-lg px-3 py-1.5 text-xs font-medium transition cursor-pointer ${
                  activeMode === m.id
                    ? "nav-active text-[#F5F5F7]"
                    : "text-[#F5F5F7]/65 hover:text-[#F5F5F7]"
                }`}
              >
                {m.label}
              </button>
            ))}
          </div>

          {/* Status Filter */}
          <div className="flex items-center gap-1 rounded-xl border border-white/10 bg-[#090A0F]/70 p-1">
            {(
              [
                { id: "all", label: "All" },
                { id: "saved", label: "Saved Packs" },
                { id: "remaining", label: "Remaining" },
                { id: "completed", label: "Completed" },
              ] as const
            ).map((f) => (
              <button
                key={f.id}
                type="button"
                aria-pressed={statusFilter === f.id}
                onClick={() => setStatusFilter(f.id)}
                className={`rounded-lg px-2.5 py-1.5 text-xs font-medium transition cursor-pointer ${
                  statusFilter === f.id
                    ? "nav-active text-[#F5F5F7]"
                    : "text-[#F5F5F7]/65 hover:text-[#F5F5F7]"
                }`}
              >
                {f.label}
              </button>
            ))}
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#F5F5F7]/60">
          <span>
            Showing {shownUnits.length} of {filteredSequence.length} focused modules (Paginated {PAGE_SIZE} per view for zero visual clutter)
          </span>
          <span className="text-[#E5B84B]">
            Click &ldquo;Preview Syllabus &amp; Objectives&rdquo; on any card to inspect its reading range and 3-tier drill plan.
          </span>
        </div>
      </section>

      {unitsError && (
        <div role="alert" className="glass rounded-xl border-rose-500/30 p-3 text-xs text-rose-300">
          {unitsError}
        </div>
      )}

      {/* Clean Progressive-Disclosure Module Grid (12 cards per view) */}
      {loadingUnits ? (
        <div className="grid place-items-center py-16">
          <Loader2 className="h-6 w-6 animate-spin text-[#E5B84B]" />
        </div>
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {shownUnits.map((u) => {
              const done = (u.status || "unread").toLowerCase() === "completed";
              const resolvedTrack = resolveUnitTrack(u);
              const hasCachedPack = Boolean(u.has_study_pack || u.cached_session_id);
              const isPreviewOpen = Boolean(expandedPreviewIds[u.unit_id]);

              return (
                <div
                  key={u.unit_id}
                  className="glass group flex flex-col justify-between gap-3.5 rounded-2xl p-5 text-left transition hover:border-[#E5B84B]/45"
                >
                  <div className="space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-1.5">
                      <span className="pill pill-amber">
                        {(u.seq_num ?? u.seq_order) != null ? `#${u.seq_num ?? u.seq_order} · ` : ""}
                        {u.unit_id}
                      </span>
                      <div className="flex items-center gap-1">
                        {hasCachedPack && (
                          <span
                            className="pill pill-emerald text-[11px]"
                            title="Knowledge Pack generated & cached permanently in SQLite"
                          >
                            <BookMarked className="h-3 w-3" /> Saved Pack
                          </span>
                        )}
                        {done ? (
                          <span className="pill pill-emerald">
                            <CheckCircle2 className="h-3 w-3" /> Done
                          </span>
                        ) : (
                          <span
                            className={`pill ${
                              resolvedTrack === "math_drill" ? "pill-teal" : "pill-amber"
                            }`}
                          >
                            <Circle className="h-3 w-3" />{" "}
                            {resolvedTrack === "math_drill"
                              ? "Track 1B · Quant Lab"
                              : "Track 1A · Knowledge Pack"}
                          </span>
                        )}
                      </div>
                    </div>

                    <div>
                      <h3 className="text-[15px] font-semibold leading-snug text-[#F5F5F7] group-hover:text-[#E5B84B] transition-colors">
                        {u.title}
                      </h3>
                      <p className="mt-1 text-xs text-[#F5F5F7]/65">
                        {u.domain || u.domain_l1 || "Oxford PPE & Quantitative Core"}
                      </p>
                    </div>

                    {/* Progressive Disclosure: "Preview Syllabus & Objectives" Dropdown */}
                    <div className="rounded-xl border border-white/10 bg-[#090A0F]/65">
                      <button
                        type="button"
                        onClick={() => togglePreview(u.unit_id)}
                        aria-expanded={isPreviewOpen}
                        className="flex w-full items-center justify-between gap-2 px-3 py-2 text-left text-[11px] font-semibold text-[#E5B84B] hover:text-[#F5F5F7] cursor-pointer"
                      >
                        <span className="inline-flex items-center gap-1.5">
                          <Layers className="h-3.5 w-3.5" />
                          <span>Preview Syllabus &amp; Objectives</span>
                        </span>
                        {isPreviewOpen ? (
                          <ChevronUp className="h-3.5 w-3.5" />
                        ) : (
                          <ChevronDown className="h-3.5 w-3.5" />
                        )}
                      </button>

                      {isPreviewOpen && (
                        <div className="border-t border-white/10 px-3 py-2.5 space-y-1.5 text-[11px] leading-relaxed text-[#F5F5F7]/80 animate-fade-up">
                          <div>
                            <span className="font-semibold text-[#E5B84B]">Reading Scope: </span>
                            <span>{u.reading_range || "Canonical Textbook Chapters + Live Empirical Collision"}</span>
                          </div>
                          <div>
                            <span className="font-semibold text-[#E5B84B]">Target Mastery: </span>
                            <span>{u.target_mastery_tier || "Tier 3: Oxford Tutorial & Olympic Mastery"}</span>
                          </div>
                          <div>
                            <span className="font-semibold text-[#E5B84B]">Architecture: </span>
                            <span>
                              {resolvedTrack === "math_drill"
                                ? "8-Section 70/30 Manual + 3-Tier SymPy Drill Set (Foundation → Intermediate → Oxford) + 4-Step Socratic Ladder"
                                : "70% Canonical Theory + 30% Delta-RAG Empirical Collision + Collapsible Proofs & Post-Mortems"}
                            </span>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>

                  <div className="flex items-center gap-1.5 pt-1">
                    <button
                      type="button"
                      onClick={() => void launchUnit(u)}
                      disabled={submitting || (Boolean(activeJob) && !hasCachedPack)}
                      aria-label={u.title}
                      className="btn-gold inline-flex flex-1 items-center justify-center gap-1.5 rounded-xl px-3 py-2 text-xs font-semibold disabled:opacity-50 cursor-pointer"
                    >
                      <span>
                        {hasCachedPack
                          ? "Open Saved Pack"
                          : resolvedTrack === "math_drill"
                            ? "Synthesize Pack & Quant Lab"
                            : "Synthesize Knowledge Pack"}
                      </span>
                      <ArrowRight className="h-3.5 w-3.5" />
                    </button>
                    {hasCachedPack && (
                      <button
                        type="button"
                        onClick={() => void launchUnit(u, { forceRegenerate: true })}
                        disabled={submitting || Boolean(activeJob)}
                        title="Force re-synthesize this Knowledge Pack from LanceDB & SQLite"
                        className="btn-ghost rounded-xl px-2.5 py-2 text-xs text-[#F5F5F7]/70 hover:text-[#E5B84B] cursor-pointer disabled:opacity-40"
                      >
                        <RefreshCw className="h-3.5 w-3.5" />
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          {filteredSequence.length > visibleCount && (
            <div className="flex justify-center pt-2">
              <button
                type="button"
                onClick={() => setVisibleCount((prev) => prev + PAGE_SIZE)}
                className="btn-ghost-gold rounded-xl px-5 py-2.5 text-xs font-semibold cursor-pointer"
              >
                Show Next {Math.min(PAGE_SIZE, filteredSequence.length - visibleCount)} Modules ({filteredSequence.length - visibleCount} remaining)
              </button>
            </div>
          )}
        </>
      )}

      {/* Recent Knowledge Pack & Quant Math Sessions + Analytics Summary */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-6 glass rounded-2xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="flex items-center gap-2 text-sm font-semibold text-[#E5B84B]">
              <History className="h-4 w-4" /> Recent Knowledge Pack &amp; Quant Lab Sessions
            </h3>
          </div>
          <div className="space-y-2">
            {recentSessions.slice(0, 5).map((s) => (
              <Link
                key={s.session_id}
                to={`/session/${encodeURIComponent(s.session_id)}`}
                className="flex items-center justify-between gap-3 rounded-xl border border-white/10 bg-[#090A0F]/65 px-4 py-3 transition hover:border-[#E5B84B]/45"
              >
                <div className="min-w-0">
                  <div className="truncate text-xs font-semibold text-[#F5F5F7]">{s.title}</div>
                  <div className="text-[11px] text-[#F5F5F7]/60">
                    {s.track === "math_drill"
                      ? "Track 1B · Quant Math Lab"
                      : "Track 1A · Reading Room Knowledge Pack"}{" "}
                    · {s.phase}
                  </div>
                </div>
                <span className={`pill ${s.state === "completed" ? "pill-emerald" : "pill-amber"}`}>
                  {s.state}
                </span>
              </Link>
            ))}
            {recentSessions.length === 0 && (
              <div className="rounded-xl border border-white/10 bg-[#090A0F]/50 p-6 text-center text-xs text-[#F5F5F7]/60">
                No recent sessions yet. Select any curriculum card above to synthesize a Knowledge Pack or launch the Quant Math Lab.
              </div>
            )}
          </div>
        </div>

        <div className="lg:col-span-6 glass rounded-2xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="flex items-center gap-2 text-sm font-semibold text-[#E5B84B]">
              <TrendingUp className="h-4 w-4" /> Quantitative Mastery &amp; Telemetry
            </h3>
            <div className="flex items-center gap-2">
              <Link to="/analytics" className="btn-ghost-gold rounded-lg px-2.5 py-1 text-xs font-medium">
                <BarChart3 className="inline h-3.5 w-3.5 mr-1" />
                Analytics
              </Link>
              <Link to="/telemetry" className="btn-ghost rounded-lg px-2.5 py-1 text-xs font-medium">
                <Activity className="inline h-3.5 w-3.5 mr-1 text-[#34d399]" />
                Telemetry
              </Link>
            </div>
          </div>

          {masteryOverview?.hasTrackingData ? (
            <div className="space-y-3">
              <div className="flex flex-wrap gap-2">
                <span className="pill pill-emerald stat-number">
                  Accuracy: {masteryOverview.accuracyPct}%
                </span>
                <span className="pill pill-amber stat-number">
                  Verified Attempts: {masteryOverview.totalAttempts}
                </span>
              </div>
              <div className="space-y-2">
                {masteryOverview.byDomain.slice(0, 4).map((d) => (
                  <div key={d.domain} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="truncate text-[#F5F5F7]/85">{d.domain}</span>
                      <span className="stat-number font-mono text-xs text-[#E5B84B]">
                        {d.mastery_score}% ({d.attempts_total})
                      </span>
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-[#E5B84B] to-[#38bdf8]"
                        style={{ width: `${Math.min(100, Math.max(0, d.mastery_score))}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="rounded-xl border border-white/10 bg-[#090A0F]/50 p-5 text-xs leading-relaxed text-[#F5F5F7]/70 space-y-2">
              <div className="flex items-center gap-2 font-semibold text-[#F5F5F7]">
                <Sparkles className="h-4 w-4 text-[#E5B84B]" />
                <span>3-Tier SymPy Verification &amp; Error Taxonomy Ready</span>
              </div>
              <p>
                Every problem submission in the Quant Math Lab is verified via AST-to-SymPy equivalence, dual symbolic witnesses, and the 5-vector zero-leak Socratic Hint Ladder.
              </p>
            </div>
          )}
        </div>
      </div>

      {!onStartJob && localActiveJob && (
        <RunProgressDrawer
          jobId={localActiveJob.jobId}
          sessionId={localActiveJob.sessionId}
          title={localActiveJob.title}
          track={localActiveJob.track}
          onClose={() => setLocalActiveJob(null)}
          onSucceeded={handleJobSucceeded}
        />
      )}
    </div>
  );
}
