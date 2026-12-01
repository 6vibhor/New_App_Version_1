import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BarChart3,
  BookMarked,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Circle,
  Compass,
  Cpu,
  Database,
  Dices,
  Flame,
  Gauge,
  History,
  Layers,
  Loader2,
  Play,
  RefreshCw,
  Search,
  Settings,
  ShieldAlert,
  Sparkles,
  Target,
} from "lucide-react";
import {
  ApiError,
  createRun,
  fetchAnalyticsOverview,
  fetchCurriculumSequence,
  fetchHealth,
  fetchMasterConundrumCatalog,
  fetchSessions,
  generateRandomConundrum,
  newUuid,
  startMasterConundrumSession,
} from "../api/client";
import type {
  AnalyticsOverview,
  CurriculumUnit,
  HealthResponse,
  MasterConundrumCatalogItem,
  SessionListItem,
  SessionMode,
  UnitTrack,
} from "../api/types";
import type { GlobalActiveJob } from "../App";

export interface HomePageProps {
  initialView?: "hub" | "spar";
  activeJob?: GlobalActiveJob | null;
  onStartJob?: (job: GlobalActiveJob | null) => void;
  onJobRunningChange?: (running: boolean) => void;
  onOpenSettings?: () => void;
  settingsVersion?: number;
}

const PAGE_SIZE = 48;

const DIALECTICAL_NIM_COUNCIL = [
  {
    slot: "ULTRA (550B MoE)",
    model_id: "nvidia/nemotron-3-ultra-550b-a55b",
    engine_role: "Socratic Maieutic & Nyaya Vitanda Question Synthesizer + 5-Round Viva Voce Judge",
    accent: "#E5B84B",
  },
  {
    slot: "SUPER_TEXT (120B)",
    model_id: "nvidia/nemotron-3-super-120b-a12b",
    engine_role: "Tri-Vector Adversarial Challenger (Purvapaksa Steelman + Popperian Falsifier) & Stage-2 Pathology Auditor",
    accent: "#5EEAD4",
  },
  {
    slot: "LIGHTNING (30B)",
    model_id: "nvidia/nemotron-3.5-lightning-30b-a3b",
    engine_role: "Always-On 5-Part Semantic Answer Decomposer, 12-Axis Phase-Space Vector Scorer & Stage-1 Brick Crystallizer",
    accent: "#F3D47C",
  },
  {
    slot: "REWARD (70B)",
    model_id: "nvidia/llama-3.1-nemotron-70b-reward",
    engine_role: "Persona Fidelity, Anti-Sycophancy & Sealed Zero-Leak Reward Gatekeeper",
    accent: "#34D399",
  },
];

export function resolveUnitTrack(u: CurriculumUnit): UnitTrack {
  const uid = (u.unit_id || "").trim().toUpperCase();
  const dom = (u.domain || u.domain_l1 || "").trim().toLowerCase();
  if (uid.startsWith("MATH-")) return "math_drill";
  if (dom.includes("math")) return "math_drill";
  return "conundrum_spar";
}

export function HomePage({
  initialView,
  activeJob: externalActiveJob,
  onStartJob,
  onJobRunningChange,
  onOpenSettings,
  settingsVersion,
}: HomePageProps = {}) {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const rawTab = searchParams.get("tab");
  const activeTab: "hub" | "spar" =
    initialView === "spar" || rawTab === "track2" || rawTab === "spar" ? "spar" : "hub";

  const [masterCatalog, setMasterCatalog] = useState<MasterConundrumCatalogItem[]>([]);
  const [units, setUnits] = useState<CurriculumUnit[]>([]);
  const [loadingUnits, setLoadingUnits] = useState(true);
  const [unitsError, setUnitsError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);

  // Progressive disclosure toggles
  const [showPipelineDrawer, setShowPipelineDrawer] = useState(false);
  const [showCorpusBlocksDrawer, setShowCorpusBlocksDrawer] = useState(false);

  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthOffline, setHealthOffline] = useState(false);
  const [analytics, setAnalytics] = useState<AnalyticsOverview | null>(null);
  const [recentSessions, setRecentSessions] = useState<SessionListItem[]>([]);

  const [conundrum, setConundrum] = useState("");
  const [randomMeta, setRandomMeta] = useState<{ title: string; angle: string } | null>(null);
  const [generatingRandom, setGeneratingRandom] = useState(false);
  const [launchingMasterId, setLaunchingMasterId] = useState<string | null>(null);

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
      const [healthRes, catalogRes, seqRes, statsRes, sessRes] = await Promise.all([
        fetchHealth()
          .then((h) => ({ ok: true as const, data: h }))
          .catch(() => ({ ok: false as const, data: null })),
        fetchMasterConundrumCatalog().catch(() => ({ conundrums: [], codex_taxonomy: [] })),
        fetchCurriculumSequence(600).catch(() => ({ units: [], count: 0 })),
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

      setMasterCatalog(catalogRes.conundrums || []);
      // Filter strictly to dialectical conundrum sparring units (exclude pure math drills)
      const sparOnlyUnits = (seqRes.units ?? []).filter(
        (u) => resolveUnitTrack(u) === "conundrum_spar",
      );
      setUnits(sparOnlyUnits);
      if (statsRes) setAnalytics(statsRes);
      setRecentSessions(
        (sessRes.sessions ?? []).filter((s) => s.track !== "math_drill"),
      );
    } catch (err) {
      setUnitsError(err instanceof Error ? err.message : "Failed to load Conundrum Studio data.");
      setHealthOffline(true);
    } finally {
      setLoadingUnits(false);
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll, settingsVersion]);

  const filteredConundrumUnits = useMemo(() => {
    const q = search.trim().toLowerCase();
    return units.filter((u) => {
      if (!q) return true;
      return (
        u.title.toLowerCase().includes(q) ||
        (u.domain || "").toLowerCase().includes(q) ||
        u.unit_id.toLowerCase().includes(q)
      );
    });
  }, [units, search]);

  const handleQuickStartMasterConundrum = async (conundrumId: string) => {
    if (launchingMasterId) return;
    setLaunchingMasterId(conundrumId);
    setSubmitError(null);
    try {
      const s = await startMasterConundrumSession({ conundrum_id: conundrumId });
      navigate(`/master-conundrum/${encodeURIComponent(s.session_id)}`);
    } catch (err) {
      setSubmitError(
        err instanceof Error ? err.message : "Failed to start Master Conundrum session.",
      );
    } finally {
      setLaunchingMasterId(null);
    }
  };

  const launchConundrumUnit = async (unit: CurriculumUnit, opts?: { forceRegenerate?: boolean }) => {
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
        track: "conundrum_spar",
      });
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        setSubmitError("A background synthesis job is already running.");
      } else {
        setSubmitError(err instanceof Error ? err.message : "Failed to start conundrum block.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleLaunchLiveConundrum = async (e: FormEvent) => {
    e.preventDefault();
    const text = conundrum.trim();
    if (!text || submitting || activeJob) return;
    setSubmitting(true);
    setSubmitError(null);
    try {
      const res = await createRun({
        run_type: "turn0_start",
        idempotency_key: newUuid(),
        mode: "live_research",
        conundrum_prompt: text,
      });
      setActiveJob({
        jobId: res.job_id,
        sessionId: res.session_id,
        title: text.slice(0, 64),
        track: "conundrum_spar",
      });
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : "Failed to start live conundrum.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleRandomConundrum = async () => {
    if (generatingRandom) return;
    setGeneratingRandom(true);
    setSubmitError(null);
    try {
      const res = await generateRandomConundrum();
      setConundrum(res.prompt);
      setRandomMeta({ title: res.title, angle: res.angle });
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : "Failed to generate conundrum.");
    } finally {
      setGeneratingRandom(false);
    }
  };

  const shownUnits = filteredConundrumUnits.slice(0, visibleCount);
  const trackBCompleted = analytics?.curriculum?.track_b_completed ?? 0;
  const totalTurns = analytics?.sessions?.total_turns ?? 0;
  const openPredictions = analytics?.predictions?.open ?? 0;

  return (
    <div className="mx-auto max-w-[1480px] space-y-6 px-4 py-6 sm:px-6">
      {/* Apple HIG Hero Showcase Banner — App 2: Nalanda Conundrum & Viva Voce Studio */}
      <div className="cupertino-glass rounded-3xl p-6 sm:p-7">
        <div className="flex flex-wrap items-start justify-between gap-5">
          <div className="flex items-start gap-4 max-w-3xl">
            <img
              src="/assets/Krishna.png"
              alt="Krishna in the Sabha"
              className="h-14 w-14 sm:h-16 sm:w-16 shrink-0 rounded-2xl object-cover border border-[#E5B84B]/50 shadow-[0_0_24px_rgba(229,184,75,0.28)]"
            />
            <div className="space-y-2 min-w-0">
              <div className="flex flex-wrap items-center gap-2 text-xs uppercase tracking-[0.20em] text-[#E5B84B] font-bold">
                <Flame className="h-3.5 w-3.5 shrink-0 text-[#E5B84B]" />
                <span>APP 2 • NALANDA CONUNDRUM &amp; VIVA VOCE STUDIO (PORT 8782)</span>
                <span className="pill pill-teal text-[11px] normal-case tracking-normal">
                  35-Node Universal Codex • 5-Part Answer Analysis • 3-Stage Thesis Forge
                </span>
              </div>
              <h2 className="text-2xl font-bold tracking-tight text-[#F5F5F7] sm:text-3xl">
                {activeTab === "spar"
                  ? "Track 2 · Live RAG Dialectical Conundrum Sparring & Obligationes Lab"
                  : "Socratic Maieutic Inquiry, 70/30 Collision Packs & 5-Round Viva Voce Defense"}
              </h2>
              <p className="text-sm leading-relaxed text-[#F5F5F7]/80">
                {activeTab === "spar"
                  ? "Collide competing schools of thought from your RAG textbook corpus or live web research, survive Krishna's Nyaya Vitanda and Obligationes locks, and defend your 4-part Popperian falsifier."
                  : "Dedicated exclusively to Track 6 Master Guiding-Hand Conundrum & 5-Round Viva Voce Studio and Track 2 Live RAG Dialectical Conundrum Sparring—powered by the 5-Engine NVIDIA NIM Dialectical Pipeline."}
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <Link
              to="/master-conundrum"
              className="btn-gold inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold"
            >
              <Flame className="h-4 w-4" />
              <span>Enter Master Conundrum &amp; Viva Studio</span>
            </Link>

            <button
              type="button"
              onClick={() =>
                setSearchParams(activeTab === "spar" ? {} : { tab: "spar" })
              }
              className="btn-ghost-gold inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-semibold cursor-pointer"
            >
              <Sparkles className="h-4 w-4 text-[#5EEAD4]" />
              <span>
                {activeTab === "spar"
                  ? "Back to Conundrum & Viva Hub"
                  : "Open Live RAG Conundrum Sparring"}
              </span>
            </button>

            <button
              type="button"
              onClick={() => setShowPipelineDrawer((v) => !v)}
              className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2.5 text-xs font-semibold cursor-pointer"
            >
              <Cpu className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>5-Engine NIM Pipeline</span>
              {showPipelineDrawer ? (
                <ChevronUp className="h-3.5 w-3.5" />
              ) : (
                <ChevronDown className="h-3.5 w-3.5" />
              )}
            </button>
          </div>
        </div>

        {/* Progressive Disclosure Drawer: 5-Engine Multi-Agent NVIDIA NIM Pipeline */}
        {showPipelineDrawer && (
          <div className="mt-5 border-t border-white/10 pt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4 animate-fade-up">
            {DIALECTICAL_NIM_COUNCIL.map((item) => (
              <div
                key={item.slot}
                className="rounded-2xl border border-white/12 bg-black/40 p-3.5 space-y-1 text-xs"
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold" style={{ color: item.accent }}>
                    {item.slot}
                  </span>
                  <span className="pill pill-emerald text-[10px]">4-Key Pool</span>
                </div>
                <div className="font-mono text-[11px] text-[#F5F5F7]">{item.model_id}</div>
                <p className="text-xs text-[#F5F5F7]/75 leading-relaxed">{item.engine_role}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {submitError && (
        <div role="alert" className="glass rounded-xl border-rose-500/35 p-3 text-xs text-rose-200">
          {submitError}
        </div>
      )}

      {/* HUB VIEW: Two Core Tracks (Track 6 Master Conundrum & Viva + Track 2 Live RAG Sparring) */}
      {activeTab === "hub" && (
        <div className="space-y-6">
          {/* Dual Track Architecture Cards */}
          <div className="grid gap-5 lg:grid-cols-2">
            {/* Card 1: Track 6 Master Guiding-Hand Conundrum & 5-Round Viva Voce Studio */}
            <div className="glass-strong rounded-3xl p-6 flex flex-col justify-between space-y-4">
              <div className="space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="pill pill-amber">
                    <Flame className="h-3.5 w-3.5" />
                    <span>TRACK 6 • MASTER CONUNDRUM &amp; 5-ROUND VIVA VOCE</span>
                  </span>
                  <span className="pill pill-teal font-mono text-[11px]">
                    /master-conundrum
                  </span>
                </div>
                <h3 className="text-xl font-bold text-[#F5F5F7]">
                  Master Guiding-Hand Conundrum &amp; Quaestio Disputata Studio
                </h3>
                <p className="text-xs leading-relaxed text-[#F5F5F7]/80">
                  Unbounded (1..200+ turns) Socratic Maieutic &amp; Nyaya Vitanda inquiry with O(1) 5-turn EpistemicStateLedger compaction. Includes progressive-disclosure drawers for the <strong>70/30 Collision Pack Reader</strong>, the <strong>3-Stage Thesis Forge &amp; Popperian Critique Drawer</strong>, and the <strong>12-Axis Epistemic Phase-Space Radar &amp; 4 Pillars</strong>.
                </p>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  <span className="pill pill-violet">5-Part Answer Analysis</span>
                  <span className="pill pill-violet">3-Stage Thesis Forge</span>
                  <span className="pill pill-violet">12-Axis Phase-Space Radar</span>
                  <span className="pill pill-violet">5-Round Viva Voce (D01–D05)</span>
                </div>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-white/10 pt-4">
                <span className="text-xs text-[#F3D47C]">
                  {masterCatalog.length} Goldmine Seed Conundrums + Custom Forge
                </span>
                <Link
                  to="/master-conundrum"
                  className="btn-gold inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold"
                >
                  <Play className="h-3.5 w-3.5" />
                  <span>Open Master Viva Voce Studio →</span>
                </Link>
              </div>
            </div>

            {/* Card 2: Track 2 Live RAG Dialectical Conundrum Sparring */}
            <div className="glass rounded-3xl p-6 flex flex-col justify-between space-y-4">
              <div className="space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="pill pill-teal">
                    <Sparkles className="h-3.5 w-3.5" />
                    <span>TRACK 2 • LIVE RAG DIALECTICAL CONUNDRUM SPARRING</span>
                  </span>
                  <span className="pill pill-amber font-mono text-[11px]">
                    /conundrum-spar &amp; /session/:id
                  </span>
                </div>
                <h3 className="text-xl font-bold text-[#F5F5F7]">
                  Live Research &amp; Textbook Corpus Obligationes Sparring
                </h3>
                <p className="text-xs leading-relaxed text-[#F5F5F7]/80">
                  Synthesize a live dialectical dossier on any policy, economic, philosophical, or strategic paradox—or select a corpus conundrum block. Defend your thesis against Krishna&apos;s Steelman Purvapaksa, tombstoned Zombie tracking, and 5-gate Cold-Grader audit.
                </p>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  <span className="pill pill-violet">Obligationes Positio Locks</span>
                  <span className="pill pill-violet">Tombstoned Zombie Detector</span>
                  <span className="pill pill-violet">4-Part Falsifier Audit</span>
                  <span className="pill pill-violet">Obsidian Vault Sync</span>
                </div>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-white/10 pt-4">
                <span className="text-xs text-[#5EEAD4]">
                  {units.length} Dialectical Corpus Blocks · {trackBCompleted} Closed
                </span>
                <button
                  type="button"
                  onClick={() => setSearchParams({ tab: "spar" })}
                  className="btn-ghost-gold inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold cursor-pointer"
                >
                  <Sparkles className="h-3.5 w-3.5" />
                  <span>Launch Live RAG Conundrum Lab →</span>
                </button>
              </div>
            </div>
          </div>

          {/* Quick-Launch 18-Axis Goldmine Seed Conundrums & Recent Dialectical Sessions */}
          <div className="grid gap-6 lg:grid-cols-12">
            {/* Left 8 Cols: Goldmine Conundrums Quick-Launch */}
            <div className="lg:col-span-8 glass rounded-2xl p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
                <div className="flex items-center gap-2">
                  <Compass className="h-4 w-4 text-[#E5B84B]" />
                  <h3 className="text-sm font-bold text-[#F5F5F7]">
                    18-Axis Goldmine Conundrums (70/30 Collision Packs)
                  </h3>
                </div>
                <Link
                  to="/master-conundrum"
                  className="text-xs font-semibold text-[#E5B84B] hover:underline"
                >
                  Full Catalog &amp; Custom Forge →
                </Link>
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                {masterCatalog.map((c) => (
                  <div
                    key={c.conundrum_id}
                    className="rounded-2xl border border-white/10 bg-black/30 p-4 flex flex-col justify-between gap-3 hover:border-[#E5B84B]/45 transition"
                  >
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono text-xs text-[#5EEAD4]">{c.conundrum_id}</span>
                        <span className="pill pill-emerald text-[10px]">
                          18-Axis: {c.eighteen_axis_score}/100
                        </span>
                      </div>
                      <h4 className="text-sm font-bold text-[#F5F5F7]">{c.title}</h4>
                      <div className="text-xs text-[#E5B84B]">{c.angle}</div>
                      <p className="text-xs text-[#F5F5F7]/75 line-clamp-3">{c.prompt}</p>
                    </div>

                    <div className="flex items-center justify-between gap-2 pt-2 border-t border-white/10">
                      <div className="flex flex-wrap gap-1">
                        {c.activated_codex_nodes.slice(0, 4).map((nid) => (
                          <span
                            key={nid}
                            className="rounded border border-white/10 bg-black/40 px-1.5 py-0.5 font-mono text-[10px] text-[#F3D47C]"
                          >
                            {nid}
                          </span>
                        ))}
                      </div>
                      <button
                        type="button"
                        onClick={() => void handleQuickStartMasterConundrum(c.conundrum_id)}
                        disabled={Boolean(launchingMasterId)}
                        className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold cursor-pointer"
                      >
                        {launchingMasterId === c.conundrum_id ? (
                          <Loader2 className="h-3.5 w-3.5 animate-spin" />
                        ) : (
                          <Play className="h-3.5 w-3.5" />
                        )}
                        <span>Launch</span>
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Right 4 Cols: Recent Dialectical Sessions & Telemetry Summary */}
            <div className="lg:col-span-4 space-y-4">
              <div className="glass rounded-2xl p-5 space-y-3">
                <div className="flex items-center justify-between border-b border-white/10 pb-2.5">
                  <h3 className="flex items-center gap-2 text-sm font-bold text-[#F5F5F7]">
                    <History className="h-4 w-4 text-[#E5B84B]" />
                    <span>Recent Disputation Sessions</span>
                  </h3>
                  <span className="pill pill-amber text-[11px]">{totalTurns} Turns</span>
                </div>

                <div className="space-y-2">
                  {recentSessions.slice(0, 6).map((s) => {
                    const isMaster =
                      s.track === "master_conundrum_viva" || s.session_id.startsWith("mcv_");
                    const targetHref = isMaster
                      ? `/master-conundrum/${encodeURIComponent(s.session_id)}`
                      : `/session/${encodeURIComponent(s.session_id)}`;
                    return (
                      <Link
                        key={s.session_id}
                        to={targetHref}
                        className="flex items-center justify-between gap-3 rounded-xl border border-white/10 bg-black/30 px-3.5 py-2.5 transition hover:border-[#E5B84B]/45"
                      >
                        <div className="min-w-0">
                          <div className="truncate text-xs font-semibold text-[#F5F5F7]">
                            {s.title}
                          </div>
                          <div className="text-xs text-[#F5F5F7]/60">
                            {isMaster ? "Track 6 · Master Viva" : "Track 2 · Live RAG Spar"} ·{" "}
                            {s.phase}
                          </div>
                        </div>
                        <span
                          className={`pill ${
                            s.state === "completed" ? "pill-emerald" : "pill-amber"
                          }`}
                        >
                          {s.state}
                        </span>
                      </Link>
                    );
                  })}
                  {recentSessions.length === 0 && (
                    <div className="rounded-xl border border-white/10 bg-black/25 p-5 text-center text-xs text-[#F5F5F7]/60">
                      No recent disputation sessions yet. Launch a Goldmine Conundrum or Live RAG Sparring session!
                    </div>
                  )}
                </div>
              </div>

              <div className="glass rounded-2xl p-4 grid grid-cols-2 gap-3 text-xs">
                <div className="rounded-xl border border-white/10 bg-black/30 p-3">
                  <div className="text-[#F5F5F7]/60">Disputations Closed</div>
                  <div className="mt-1 text-xl font-bold font-mono text-[#E5B84B]">
                    {trackBCompleted}
                  </div>
                </div>
                <div className="rounded-xl border border-white/10 bg-black/30 p-3">
                  <div className="text-[#F5F5F7]/60">Open Predictions</div>
                  <div className="mt-1 text-xl font-bold font-mono text-[#5EEAD4]">
                    {openPredictions}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TRACK 2 VIEW: Live RAG Dialectical Conundrum Sparring (/conundrum-spar) */}
      {activeTab === "spar" && (
        <div className="space-y-6">
          <div className="glass-strong rounded-2xl p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="text-base font-bold text-[#F5F5F7]">
                  Track 2 · Launch a Live Research Dialectical Conundrum
                </h3>
                <p className="text-xs text-[#F5F5F7]/75">
                  Enter any policy, macroeconomic, financial, or philosophical collision — or roll a calibrated conundrum from the generator.
                </p>
              </div>
              <button
                type="button"
                onClick={() => void handleRandomConundrum()}
                disabled={generatingRandom}
                className="btn-ghost-gold inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold cursor-pointer"
              >
                {generatingRandom ? (
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <Dices className="h-3.5 w-3.5" />
                )}
                <span>Roll Random Conundrum</span>
              </button>
            </div>

            {randomMeta && (
              <div className="rounded-xl border border-[#E5B84B]/35 bg-[#E5B84B]/10 px-3.5 py-2 text-xs text-[#F3D47C]">
                <span className="font-semibold">{randomMeta.title}</span> · {randomMeta.angle}
              </div>
            )}

            <form onSubmit={handleLaunchLiveConundrum} className="space-y-3">
              <textarea
                value={conundrum}
                onChange={(e) => setConundrum(e.target.value)}
                rows={4}
                aria-label="Conundrum prompt"
                placeholder="e.g. Under what capital-structure and elasticity conditions does a dominant incumbent's subscription transition cannibalize high-margin unit sales without expanding total addressable ROIC?"
                className="glass-input w-full rounded-xl p-3 text-sm"
              />
              <div className="flex justify-end">
                <button
                  type="submit"
                  disabled={!conundrum.trim() || submitting || Boolean(activeJob)}
                  className="btn-gold inline-flex items-center gap-2 rounded-xl px-5 py-2.5 text-xs font-bold cursor-pointer"
                >
                  {submitting ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Sparkles className="h-4 w-4" />
                  )}
                  <span>Synthesize Dossier &amp; Enter Obligationes Sparring</span>
                </button>
              </div>
            </form>
          </div>

          {/* Progressive Disclosure Drawer for Corpus Conundrum Blocks */}
          <div className="glass rounded-2xl p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <button
                type="button"
                onClick={() => setShowCorpusBlocksDrawer((v) => !v)}
                className="flex items-center gap-2 text-left cursor-pointer"
              >
                <BookOpen className="h-4 w-4 text-[#E5B84B]" />
                <span className="text-sm font-bold text-[#F5F5F7]">
                  Corpus Dialectical Conundrum Blocks ({filteredConundrumUnits.length})
                </span>
                {showCorpusBlocksDrawer ? (
                  <ChevronUp className="h-4 w-4 text-[#F5F5F7]/70" />
                ) : (
                  <ChevronDown className="h-4 w-4 text-[#F5F5F7]/70" />
                )}
              </button>

              <div className="relative w-72 max-w-full">
                <Search className="absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-[#F5F5F7]/45" />
                <input
                  value={search}
                  onChange={(e) => {
                    setSearch(e.target.value);
                    if (!showCorpusBlocksDrawer) setShowCorpusBlocksDrawer(true);
                  }}
                  placeholder="Filter dialectical blocks..."
                  className="glass-input w-full rounded-xl py-1.5 pl-9 pr-3 text-xs"
                />
              </div>
            </div>

            {showCorpusBlocksDrawer && (
              <div className="space-y-4 pt-2 border-t border-white/10 animate-fade-up">
                {unitsError && (
                  <div className="rounded-xl border border-rose-500/35 p-3 text-xs text-rose-200">
                    {unitsError}
                  </div>
                )}

                {loadingUnits ? (
                  <div className="grid place-items-center py-10">
                    <Loader2 className="h-5 w-5 animate-spin text-[#E5B84B]" />
                  </div>
                ) : (
                  <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                    {shownUnits.map((u) => {
                      const hasCachedPack = Boolean(u.has_study_pack || u.cached_session_id);
                      const done = (u.status || "unread").toLowerCase() === "completed";
                      return (
                        <div
                          key={u.unit_id}
                          className="rounded-2xl border border-white/10 bg-black/30 p-4 flex flex-col justify-between gap-3 hover:border-[#E5B84B]/45 transition"
                        >
                          <div className="space-y-2">
                            <div className="flex items-center justify-between gap-1.5">
                              <span className="pill pill-amber text-[11px]">{u.unit_id}</span>
                              {hasCachedPack ? (
                                <span className="pill pill-emerald text-[11px]">
                                  <BookMarked className="h-3 w-3" /> Cached Dossier
                                </span>
                              ) : done ? (
                                <span className="pill pill-emerald text-[11px]">
                                  <CheckCircle2 className="h-3 w-3" /> Completed
                                </span>
                              ) : (
                                <span className="pill pill-teal text-[11px]">
                                  <Circle className="h-3 w-3" /> Conundrum Spar
                                </span>
                              )}
                            </div>
                            <h4 className="text-sm font-semibold text-[#F5F5F7]">{u.title}</h4>
                            <p className="text-xs text-[#F5F5F7]/65">{u.domain}</p>
                          </div>

                          <div className="flex items-center gap-1.5">
                            <button
                              type="button"
                              onClick={() => void launchConundrumUnit(u)}
                              disabled={submitting || (Boolean(activeJob) && !hasCachedPack)}
                              className="btn-ghost-gold inline-flex flex-1 items-center justify-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold cursor-pointer"
                            >
                              <span>{hasCachedPack ? "Open Disputation" : "Synthesize & Spar"}</span>
                              <ArrowRight className="h-3.5 w-3.5" />
                            </button>
                            {hasCachedPack && (
                              <button
                                type="button"
                                onClick={() =>
                                  void launchConundrumUnit(u, { forceRegenerate: true })
                                }
                                disabled={submitting || Boolean(activeJob)}
                                title="Re-synthesize dossier"
                                className="btn-ghost rounded-xl px-2.5 py-1.5 text-xs cursor-pointer"
                              >
                                <RefreshCw className="h-3.5 w-3.5" />
                              </button>
                            )}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}

                {filteredConundrumUnits.length > visibleCount && (
                  <div className="flex justify-center">
                    <button
                      type="button"
                      onClick={() => setVisibleCount((prev) => prev + PAGE_SIZE)}
                      className="btn-ghost-gold rounded-xl px-4 py-2 text-xs font-semibold cursor-pointer"
                    >
                      Show more ({filteredConundrumUnits.length - visibleCount} remaining)
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default HomePage;
