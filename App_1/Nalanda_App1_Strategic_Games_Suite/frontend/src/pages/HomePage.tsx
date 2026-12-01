import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  Award,
  BarChart3,
  BookMarked,
  BookOpen,
  Briefcase,
  CheckCircle2,
  Circle,
  Compass,
  Cpu,
  Database,
  Dices,
  Eye,
  Flame,
  FlaskConical,
  Gauge,
  HelpCircle,
  History,
  KeyRound,
  Layers,
  Lightbulb,
  ListTree,
  Loader2,
  Lock,
  MessageSquareText,
  Play,
  Puzzle,
  RefreshCw,
  Search,
  Settings,
  Shield,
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
  generateRandomConundrum,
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
import {
  STRATEGY_GAME_LIST,
  TutorialDeckModal,
  type StrategyGameId,
} from "../components/TutorialDeckModal";
import { normalizeAnalyticsOverview } from "../utils/studyPackParser";

export interface HomePageProps {
  activeJob?: GlobalActiveJob | null;
  onStartJob?: (job: GlobalActiveJob | null) => void;
  onJobRunningChange?: (running: boolean) => void;
  onOpenSettings?: () => void;
  settingsVersion?: number;
}

const PAGE_SIZE = 90;

interface ArcadeGameCardDescriptor {
  game_id: StrategyGameId;
  roman: string;
  title: string;
  subtitle: string;
  badge: string;
  accent_hex: string;
  key_slot: string;
  model_id: string;
  mechanic_signature: string;
  skills_trained: Array<{ code: string; name: string }>;
  far_transfer_operators: string[];
}

const ARCADE_GAMES_SHOWCASE: ArcadeGameCardDescriptor[] = [
  {
    game_id: "mandala_mandate",
    roman: "I",
    title: "I. Mandala of the Shifting Mandate",
    subtitle: "7-Node Planar Topology, 5,760 Axiom Worlds & Level-k Polyhedra",
    badge: "GAME I • SPATIAL & CONSTITUTIONAL TORQUE",
    accent_hex: "#c084fc",
    key_slot: "NVIDIA_API_KEY (Key Slot 1)",
    model_id: "qwen/qwen3.5-397b-a17b",
    mechanic_signature:
      "7-Node Mandate SVG Tabletop with rotating 12-segment Constitutional Ring, 12 conductance arteries w_ij ∈ {+1, 0, -1}, Wei/Shu/Wu rival polyhedra, and 0-Action Obsidian Falsifier Amputation.",
    skills_trained: [
      { code: "TS-01", name: "Causal Law Identification (D1×D2×D3×D4)" },
      { code: "TS-04", name: "Level-k Theory of Mind & Coalition Preemption" },
      { code: "TS-09", name: "0-Action Sunk-Cost Zombie Amputation" },
      { code: "TS-13", name: "Non-Ergodic Regime Torque Adaptation" },
    ],
    far_transfer_operators: [
      "Network Choke-Point & Conductance Mapping",
      "Pre-Committed Kill-Switch / Stop-Loss Governance",
      "Bimodal Overextension vs. Pillar Consolidation",
    ],
  },
  {
    game_id: "sovereign_clearinghouse",
    roman: "II",
    title: "II. Sovereign Clearinghouse",
    subtitle: "3D Balance-Beam Interbank Contagion, Repo Haircuts & Tail-Risk",
    badge: "GAME II • ENDOGENOUS LIQUIDITY SPIRALS",
    accent_hex: "#f59e0b",
    key_slot: "NVIDIA_API_KEY_2 (Key Slot 2)",
    model_id: "deepseek-ai/deepseek-v3.2",
    mechanic_signature:
      "3D Balance-Beam clearing ring balancing Tier-1 Sovereign Gold HQLA against runnable Cobalt repo leverage under convex collateral haircut cascades and predatory dealer squeezes.",
    skills_trained: [
      { code: "TS-02", name: "Endogenous Liquidity & Haircut Spiral Modeling" },
      { code: "TS-06", name: "Convex Tail-Risk & Kelly Buffer Sizing" },
      { code: "TS-10", name: "Counterparty Re-Hypothecation Auditing" },
      { code: "TS-14", name: "Reverse Stress-Testing & Circuit Breakers" },
    ],
    far_transfer_operators: [
      "Correlation Breakdown & Fire-Sale Externality Pricing",
      "Asymmetric Margin Call Defense under Crowded Trades",
      "Automated De-Leveraging before Covenant Cliffs",
    ],
  },
  {
    game_id: "causal_panopticon",
    roman: "III",
    title: "III. Causal Panopticon",
    subtitle: "Pearl do(X) Surgical Clamps, Confounder Forks & Collider Bias",
    badge: "GAME III • BAYESIAN DAG & DO-CALCULUS",
    accent_hex: "#22d3ee",
    key_slot: "NVIDIA_API_KEY_3 (Key Slot 3)",
    model_id: "mistralai/mistral-large-3-675b-instruct-2512",
    mechanic_signature:
      "Structural Causal DAG crucible featuring Simpson's Paradox strata reversals, Berkson Collider traps, Goodhart proxy spoofing, and surgical do(X = x₀) edge clamps.",
    skills_trained: [
      { code: "TS-03", name: "Backdoor Confounder Blocking & d-Separation" },
      { code: "TS-07", name: "Simpson's Paradox & Collider De-Biasing" },
      { code: "TS-11", name: "Surgical do(X) Intervention vs. Passive Seeing" },
      { code: "TS-15", name: "Goodhart Proxy Spoofing Immunity" },
    ],
    far_transfer_operators: [
      "Pearl Rung-2 Surgical Intervention Design",
      "Survivorship & Selection Collider De-Confounding",
      "Rung-3 Twin-World Counterfactual Attribution",
    ],
  },
  {
    game_id: "chronos_reactor",
    roman: "IV",
    title: "IV. Chronos Reactor",
    subtitle: "4-Horizon Delay Tubes (T+0..T+3), Phase-Lag & PID Damping",
    badge: "GAME IV • TEMPORAL PHASE-LAG CONTROL",
    accent_hex: "#34d399",
    key_slot: "NVIDIA_API_KEY_4 (Key Slot 4)",
    model_id: "nvidia/llama-3.1-nemotron-ultra-253b-v1",
    mechanic_signature:
      "Multi-horizon system dynamics crucible where every schematic card queues delayed T+0..T+3 payloads onto the rotating Epoch Wheel, testing counter-phase damping against bullwhip oscillations.",
    skills_trained: [
      { code: "TS-05", name: "Multi-Horizon Pipeline Accounting (T+0..T+3)" },
      { code: "TS-08", name: "Bullwhip Oscillation & Phase-Lag Damping" },
      { code: "TS-12", name: "Brier Probabilistic Calibration under Delay" },
      { code: "TS-15", name: "Derivative Lead-Indicator Probing" },
    ],
    far_transfer_operators: [
      "Counter-Phase PID Damping in Delayed Supply/Macro Systems",
      "In-Transit Pipeline Summation before Capital Injection",
      "Hardware-Level SCRAM Trips against Runaway Positive Feedback",
    ],
  },
];

const FIFTEEN_DELIBERATE_SKILLS = [
  { id: 1, code: "TS-01", name: "Hidden Axiom Induction", game: "I. Mandala Mandate", cluster: "Epistemic Probing" },
  { id: 2, code: "TS-02", name: "Endogenous Liquidity Spiral Modeling", game: "II. Sovereign Clearinghouse", cluster: "Systemic Risk" },
  { id: 3, code: "TS-03", name: "Pearl Backdoor Confounder Blocking", game: "III. Causal Panopticon", cluster: "Causal Inference" },
  { id: 4, code: "TS-04", name: "Level-k Theory of Mind (L1→L4)", game: "I. Mandala Mandate", cluster: "Strategic Adversaries" },
  { id: 5, code: "TS-05", name: "4-Horizon Pipeline Accounting (T+0..T+3)", game: "IV. Chronos Reactor", cluster: "Temporal Control" },
  { id: 6, code: "TS-06", name: "Convex Tail-Risk & Haircut Buffer Sizing", game: "II. Sovereign Clearinghouse", cluster: "Systemic Risk" },
  { id: 7, code: "TS-07", name: "Simpson's Paradox & Collider De-Biasing", game: "III. Causal Panopticon", cluster: "Causal Inference" },
  { id: 8, code: "TS-08", name: "Bullwhip Phase-Lag Oscillation Damping", game: "IV. Chronos Reactor", cluster: "Temporal Control" },
  { id: 9, code: "TS-09", name: "0-Action Sunk-Cost Zombie Amputation", game: "I. Mandala Mandate", cluster: "Falsification" },
  { id: 10, code: "TS-10", name: "Shadow Re-Hypothecation Chain Auditing", game: "II. Sovereign Clearinghouse", cluster: "Epistemic Probing" },
  { id: 11, code: "TS-11", name: "Surgical do(X) Clamp vs. Correlation", game: "III. Causal Panopticon", cluster: "Causal Inference" },
  { id: 12, code: "TS-12", name: "Ex-Ante Brier Calibration Discipline", game: "All 4 Crucibles", cluster: "Calibration" },
  { id: 13, code: "TS-13", name: "60° Constitutional Regime Torque Pivot", game: "I. Mandala Mandate", cluster: "Non-Ergodicity" },
  { id: 14, code: "TS-14", name: "Pre-Committed Popperian Falsifier Design", game: "All 4 Crucibles", cluster: "Falsification" },
  { id: 15, code: "TS-15", name: "Rung-3 Counterfactual DAG Twin Replay", game: "III & IV Crucibles", cluster: "Counterfactuals" },
];

const NIM_PARALLEL_ALLOCATION = [
  {
    slot: "Key Slot 1 (NVIDIA_API_KEY)",
    model_id: "qwen/qwen3.5-397b-a17b",
    assigned_game: "I. Mandala of the Shifting Mandate",
    role: "397B MoE Spatial & Constitutional Torque Socratic Arbiter",
    rpm_pool: "40 RPM Dedicated",
    accent: "#c084fc",
  },
  {
    slot: "Key Slot 2 (NVIDIA_API_KEY_2)",
    model_id: "deepseek-ai/deepseek-v3.2",
    assigned_game: "II. Sovereign Clearinghouse",
    role: "671B Quantitative Contagion, Haircut & Margin Spiral Engine",
    rpm_pool: "40 RPM Dedicated",
    accent: "#f59e0b",
  },
  {
    slot: "Key Slot 3 (NVIDIA_API_KEY_3)",
    model_id: "mistralai/mistral-large-3-675b-instruct-2512",
    assigned_game: "III. Causal Panopticon",
    role: "675B Pearl do(X) Surgery, Confounder & Goodhart Spoofing Auditor",
    rpm_pool: "40 RPM Dedicated",
    accent: "#22d3ee",
  },
  {
    slot: "Key Slot 4 (NVIDIA_API_KEY_4)",
    model_id: "nvidia/llama-3.1-nemotron-ultra-253b-v1",
    assigned_game: "IV. Chronos Reactor",
    role: "253B Multi-Horizon Delay Damping & Counterfactual DAG Synthesizer",
    rpm_pool: "40 RPM Dedicated",
    accent: "#34d399",
  },
];

/**
 * Defensive frontend track classification:
 * Philosophy, Psychology, Negotiation, Power, Geopolitics, Law, History, and Political Economy
 * must NEVER be labeled as Math Drill, while MATH-* is ALWAYS Math Drill.
 */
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
  if (dom.includes("math")) return "math_drill";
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
  const rawTab = searchParams.get("tab");
  const activeTab: "overview" | "track1" | "track2" =
    rawTab === "track1" || rawTab === "track2" ? rawTab : "overview";

  const [tutorialModalGame, setTutorialModalGame] = useState<StrategyGameId | null>(null);

  const [units, setUnits] = useState<CurriculumUnit[]>([]);
  const [loadingUnits, setLoadingUnits] = useState(true);
  const [unitsError, setUnitsError] = useState<string | null>(null);
  const [seqFilter, setSeqFilter] = useState<"all" | "remaining" | "completed">("all");
  const [trackFilter, setTrackFilter] = useState<
    "all" | "class10_ncert" | "math_drill" | "conundrum_spar"
  >("all");
  const [search, setSearch] = useState("");
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);

  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthOffline, setHealthOffline] = useState(false);
  const [analytics, setAnalytics] = useState<AnalyticsOverview | null>(null);
  const [recentSessions, setRecentSessions] = useState<SessionListItem[]>([]);

  const [conundrum, setConundrum] = useState("");
  const [randomMeta, setRandomMeta] = useState<{ title: string; angle: string } | null>(null);
  const [generatingRandom, setGeneratingRandom] = useState(false);

  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null as string | null);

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
  }, [seqFilter, trackFilter, search]);

  const nextUnit = useMemo(
    () => units.find((u) => (u.status || "unread").toLowerCase() !== "completed") ?? null,
    [units],
  );

  const filteredSequence = useMemo(() => {
    const q = search.trim().toLowerCase();
    return units.filter((u) => {
      const done = (u.status || "unread").toLowerCase() === "completed";
      const resolvedTrack = resolveUnitTrack(u);
      const isClass10 =
        Boolean(u.is_class10_foundation) ||
        u.unit_id.toUpperCase().startsWith("MATH-C10-");

      if (seqFilter === "completed" && !done) return false;
      if (seqFilter === "remaining" && done) return false;
      if (trackFilter === "class10_ncert" && !isClass10) return false;
      if (trackFilter === "math_drill" && resolvedTrack !== "math_drill") return false;
      if (trackFilter === "conundrum_spar" && resolvedTrack === "math_drill") return false;
      if (q) {
        return (
          u.title.toLowerCase().includes(q) ||
          (u.domain || "").toLowerCase().includes(q) ||
          u.unit_id.toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [units, seqFilter, trackFilter, search]);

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

  const handleLaunchStrategyGame = useCallback(
    (gameId: StrategyGameId) => {
      navigate(`/strategy?game=${encodeURIComponent(gameId)}`);
      window.dispatchEvent(
        new CustomEvent("cortex:select-game", { detail: { gameId } }),
      );
    },
    [navigate],
  );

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
        setSubmitError("A background synthesis job is already running.");
      } else {
        setSubmitError(err instanceof Error ? err.message : "Failed to start unit.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleLaunchConundrum = async (e: FormEvent) => {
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
      setSubmitError(err instanceof Error ? err.message : "Failed to start conundrum.");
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

  const completedUnits = units.filter((u) => (u.status || "unread").toLowerCase() === "completed").length;
  const class10Count = units.filter(
    (u) => u.is_class10_foundation || u.unit_id.toUpperCase().startsWith("MATH-C10-"),
  ).length;
  const booksEmpty = health !== null && health.lancedb_books_rows === 0;
  const curriculumEmpty = !loadingUnits && units.length === 0;
  const showReadinessBanner = healthOffline || booksEmpty || curriculumEmpty;

  const shownUnits = filteredSequence.slice(0, visibleCount);
  const trackACompleted = analytics?.curriculum?.track_a_completed ?? 0;
  const trackATotal = analytics?.curriculum?.track_a_total ?? 0;
  const trackBCompleted = analytics?.curriculum?.track_b_completed ?? 0;
  const totalTurns = analytics?.sessions?.total_turns ?? 0;
  const openPredictions = analytics?.predictions?.open ?? 0;
  const puzzlesSolved = analytics?.puzzles?.solved ?? 0;
  const puzzlesTotal = analytics?.puzzles?.total ?? 0;

  return (
    <div className="mx-auto max-w-[1440px] space-y-6 px-4 py-6 sm:px-6">
      {/* Dark-Purple Liquid-Glass 3D Hero Showcase Banner */}
      <div className="liquid-purple-glass rounded-3xl p-6 sm:p-7">
        <div className="flex flex-wrap items-start justify-between gap-5">
          <div className="flex items-start gap-4 max-w-3xl">
            <img
              src="/assets/Krishna.png"
              alt="Krishna's Sabha"
              className="h-14 w-14 sm:h-16 sm:w-16 shrink-0 rounded-2xl object-cover border border-[#c084fc]/55 shadow-[0_0_28px_rgba(168,85,247,0.45)]"
            />
            <div className="space-y-2 min-w-0">
              <div className="flex flex-wrap items-center gap-2 text-xs uppercase tracking-[0.22em] text-[#c084fc] font-bold">
                <Compass className="h-3.5 w-3.5 shrink-0 text-[#f59e0b]" />
                <span>CORTEX ARCADIA • 4-GAME DELIBERATE THINKING CRUCIBLE</span>
                <span className="pill pill-amber text-[11px] normal-case tracking-normal">
                  5,760 Causal Worlds • 4-Key NVIDIA NIM Council
                </span>
              </div>
              <h2 className="text-2xl font-extrabold tracking-tight text-[#faf5ff] sm:text-3xl">
                {activeTab === "track1"
                  ? "Track 1 · Linear Curriculum & Comprehensive Textbook Study Manuals."
                  : activeTab === "track2"
                    ? "Track 2 · Framework-Building Conundrum Lab."
                    : "Four Orthogonal 3D Strategy Crucibles. 15 Deliberate Thinking Skills."}
              </h2>
              <p className="text-sm leading-relaxed text-[#e9d5ff]/85">
                {activeTab === "track1"
                  ? "Includes the 14 NCERT CBSE Class 10 Mathematics prerequisite chapters plus the 10-Year Interdisciplinary Curriculum. Every Study Book is generated once, cached permanently in SQLite, and re-opens instantaneously."
                  : activeTab === "track2"
                    ? "Collide competing schools of thought, defend causal chains, and survive Krishna's Obligationes locks and cold-grading."
                    : "Train non-ergodic spatial equilibrium, interbank liquidity contagion, Pearl do(X) causal surgery, and multi-horizon phase-lag control with an enforced Ex-Ante Hypothesis → Ghost Simulation → Falsifier Commit loop."}
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              onClick={() => setTutorialModalGame("mandala_mandate")}
              className="btn-amethyst inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold cursor-pointer"
            >
              <HelpCircle className="h-4 w-4 text-[#fde68a]" />
              <span>Open 6-Card Tutorial Deck</span>
            </button>

            <button
              type="button"
              onClick={() => handleLaunchStrategyGame("mandala_mandate")}
              className="btn-gold inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold cursor-pointer"
            >
              <Play className="h-3.5 w-3.5" />
              <span>Enter 3D Strategy Crucible</span>
            </button>

            {nextUnit && (
              <button
                type="button"
                onClick={() => void launchUnit(nextUnit)}
                disabled={submitting || Boolean(activeJob)}
                className="btn-ghost-gold inline-flex max-w-full sm:max-w-xs items-center gap-2 rounded-xl px-3.5 py-2.5 text-xs font-semibold cursor-pointer"
                title={`Continue: ${(nextUnit.seq_num ?? nextUnit.seq_order) != null ? `#${nextUnit.seq_num ?? nextUnit.seq_order} · ` : ""}${nextUnit.title}`}
              >
                <span className="truncate">
                  Continue: {(nextUnit.seq_num ?? nextUnit.seq_order) != null ? `#${nextUnit.seq_num ?? nextUnit.seq_order} · ` : ""}{nextUnit.title}
                </span>
                <ArrowRight className="h-3.5 w-3.5 shrink-0" />
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Conditional Database & RAG Readiness Banner */}
      {showReadinessBanner && (
        <div
          role="status"
          className={`glass flex flex-wrap items-center justify-between gap-3 rounded-2xl px-4 py-3 text-xs ${
            healthOffline ? "border-rose-500/35 bg-rose-500/5" : "border-[#c084fc]/35 bg-[#a855f7]/10"
          }`}
        >
          <div className="flex items-start gap-2.5 min-w-0 flex-1">
            {healthOffline ? (
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-rose-400" />
            ) : (
              <Database className="mt-0.5 h-4 w-4 shrink-0 text-[#f59e0b]" />
            )}
            <div className="space-y-0.5">
              <div className={`font-semibold ${healthOffline ? "text-rose-200" : "text-[#fde68a]"}`}>
                {healthOffline
                  ? "Studio backend is offline or unreachable"
                  : booksEmpty
                    ? "RAG Textbook Corpus is empty (0 LanceDB rows)"
                    : "Curriculum database has no loaded blocks"}
              </div>
              <p className="text-[#f5f0ff]/75">
                {healthOffline
                  ? "Start the local backend server or verify your database paths in the databases/ drop-in folder via Settings."
                  : "Place your LanceDB and SQLite files inside the repository's databases/ drop-in folder, or point to custom paths in Settings."}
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

      {/* Overview Tab: 4-Game Deliberate Thinking Arcade Hub */}
      {activeTab === "overview" && (
        <div className="space-y-7">
          {/* 4-Game 3D Liquid-Glass Arcade Showcase Grid */}
          <section className="space-y-4" aria-label="4-Game Deliberate Thinking Arcade Showcase">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h3 className="flex items-center gap-2 text-base font-bold text-[#faf5ff]">
                  <Dices className="h-4 w-4 text-[#c084fc]" />
                  <span>The 4 Orthogonal Deliberate Thinking Games</span>
                </h3>
                <p className="text-xs text-[#e9d5ff]/75">
                  Each game isolates a distinct failure mode of human strategic reasoning and pairs with a dedicated NVIDIA NIM flagship model.
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span className="pill pill-violet">
                  <Sparkles className="h-3.5 w-3.5" /> 15 Deliberate Thinking Skills
                </span>
                <span className="pill pill-emerald">
                  <Cpu className="h-3.5 w-3.5" /> 4-Key Parallel NIM Pool (160 RPM)
                </span>
              </div>
            </div>

            <div className="grid gap-5 lg:grid-cols-2">
              {ARCADE_GAMES_SHOWCASE.map((game) => (
                <div
                  key={game.game_id}
                  className="liquid-purple-glass liquid-card-3d flex flex-col justify-between rounded-3xl p-5 sm:p-6 space-y-4"
                >
                  <div className="space-y-3">
                    {/* Card Header Badges */}
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span
                        className="pill font-bold uppercase tracking-wider"
                        style={{
                          background: `${game.accent_hex}22`,
                          color: game.accent_hex,
                          border: `1px solid ${game.accent_hex}55`,
                        }}
                      >
                        <Dices className="h-3.5 w-3.5" />
                        <span>{game.badge}</span>
                      </span>
                      <span className="pill pill-violet font-mono text-[11px]">
                        <KeyRound className="h-3 w-3 text-[#fde68a]" />
                        <span>{game.model_id.split("/").pop()}</span>
                      </span>
                    </div>

                    {/* Title & Subtitle */}
                    <div>
                      <h4 className="text-xl font-extrabold tracking-tight text-[#faf5ff]">
                        {game.title}
                      </h4>
                      <p className="mt-0.5 text-xs font-semibold text-[#c084fc]">
                        {game.subtitle}
                      </p>
                      <p className="mt-2 text-xs leading-relaxed text-[#f5f0ff]/85">
                        {game.mechanic_signature}
                      </p>
                    </div>

                    {/* Deliberate Thinking Skills Trained */}
                    <div className="rounded-2xl border border-[#c084fc]/25 bg-[#06040d]/55 p-3.5 space-y-2">
                      <div className="flex items-center justify-between text-xs font-bold uppercase tracking-wider text-[#fde68a]">
                        <span className="flex items-center gap-1.5">
                          <Target className="h-3.5 w-3.5 text-[#f59e0b]" />
                          <span>Deliberate Thinking Skills Trained</span>
                        </span>
                        <span className="text-[11px] text-[#e9d5ff]/70">{game.key_slot}</span>
                      </div>
                      <div className="grid gap-1.5 sm:grid-cols-2">
                        {game.skills_trained.map((sk) => (
                          <div
                            key={sk.code}
                            className="flex items-center gap-2 rounded-xl border border-[#c084fc]/20 bg-[#150a2a]/70 px-2.5 py-1.5 text-xs"
                          >
                            <span className="font-mono font-bold text-[#22d3ee]">{sk.code}</span>
                            <span className="truncate text-[#faf5ff]/90">{sk.name}</span>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Far-Transfer Mindware Operators */}
                    <div className="space-y-1.5">
                      <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-[#e9d5ff]">
                        <Lightbulb className="h-3.5 w-3.5 text-[#22d3ee]" />
                        <span>Far-Transfer Mindware Operators</span>
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {game.far_transfer_operators.map((op) => (
                          <span
                            key={op}
                            className="rounded-xl border border-[#c084fc]/25 bg-[#a855f7]/12 px-2.5 py-1 text-xs text-[#f5f0ff]/90"
                          >
                            {op}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Card Footer CTAs: 6-Card Tutorial Deck + Launch Game */}
                  <div className="flex flex-wrap items-center justify-between gap-2.5 border-t border-[#c084fc]/20 pt-3.5">
                    <button
                      type="button"
                      onClick={() => setTutorialModalGame(game.game_id)}
                      className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-bold text-[#e9d5ff] hover:text-white cursor-pointer"
                    >
                      <HelpCircle className="h-3.5 w-3.5 text-[#c084fc]" />
                      <span>6-Card Tutorial Deck</span>
                    </button>

                    <button
                      type="button"
                      onClick={() => handleLaunchStrategyGame(game.game_id)}
                      className="btn-gold inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold cursor-pointer"
                    >
                      <Play className="h-3.5 w-3.5" />
                      <span>Launch {game.roman}. Crucible →</span>
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </section>

          {/* 4-Key Parallel NVIDIA NIM Model Allocation (Models.xlsx) & 15 Deliberate Skills Matrix */}
          <div className="grid gap-6 lg:grid-cols-12">
            {/* 4-Key NVIDIA NIM Council Table (5 cols) */}
            <div className="lg:col-span-5 liquid-purple-glass rounded-3xl p-5 space-y-3.5">
              <div className="flex items-center justify-between gap-2 border-b border-[#c084fc]/20 pb-3">
                <div>
                  <h3 className="flex items-center gap-2 text-sm font-bold text-[#fde68a]">
                    <Cpu className="h-4 w-4 text-[#22d3ee]" />
                    <span>4-Key Parallel NVIDIA NIM Council (Models.xlsx)</span>
                  </h3>
                  <p className="text-xs text-[#e9d5ff]/75">
                    Dedicated API key isolation delivers 160 RPM aggregate throughput with zero cross-game contention.
                  </p>
                </div>
                <Link
                  to="/telemetry"
                  className="btn-ghost-gold rounded-xl px-2.5 py-1.5 text-xs font-semibold"
                >
                  Live Telemetry →
                </Link>
              </div>

              <div className="space-y-2.5">
                {NIM_PARALLEL_ALLOCATION.map((row) => (
                  <div
                    key={row.slot}
                    className="rounded-2xl border border-[#c084fc]/25 bg-[#06040d]/60 p-3 space-y-1"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-1.5">
                      <span className="text-xs font-bold" style={{ color: row.accent }}>
                        {row.assigned_game}
                      </span>
                      <span className="pill pill-emerald text-[11px]">{row.rpm_pool}</span>
                    </div>
                    <div className="font-mono text-xs font-semibold text-[#faf5ff]">
                      {row.model_id}
                    </div>
                    <div className="flex flex-wrap items-center justify-between gap-1 text-xs text-[#e9d5ff]/75">
                      <span>{row.role}</span>
                      <span className="font-mono text-[11px] text-[#c084fc]">{row.slot}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* 15 Deliberate Thinking Skills & Far-Transfer Matrix (7 cols) */}
            <div className="lg:col-span-7 liquid-purple-glass rounded-3xl p-5 space-y-3.5">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#c084fc]/20 pb-3">
                <div>
                  <h3 className="flex items-center gap-2 text-sm font-bold text-[#faf5ff]">
                    <Gauge className="h-4 w-4 text-[#34d399]" />
                    <span>15 Deliberate Thinking Skills &amp; Far-Transfer Telemetry Matrix</span>
                  </h3>
                  <p className="text-xs text-[#e9d5ff]/75">
                    Tracked automatically on every turn via the 7-Axis Cognitive Gradient Tensor G(t, s).
                  </p>
                </div>
                <span className="pill pill-amber">Zero Memorized Pattern Play</span>
              </div>

              <div className="grid gap-2 sm:grid-cols-3">
                {FIFTEEN_DELIBERATE_SKILLS.map((sk) => (
                  <div
                    key={sk.code}
                    className="rounded-xl border border-[#c084fc]/20 bg-[#150a2a]/70 p-2.5 flex flex-col justify-between gap-1"
                  >
                    <div className="flex items-center justify-between gap-1">
                      <span className="font-mono text-xs font-bold text-[#22d3ee]">{sk.code}</span>
                      <span className="text-[11px] font-semibold text-[#fde68a]">{sk.cluster}</span>
                    </div>
                    <div className="text-xs font-bold leading-snug text-[#faf5ff]">
                      {sk.name}
                    </div>
                    <div className="text-[11px] text-[#e9d5ff]/70">{sk.game}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* KPI Strip */}
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div className="glass rounded-2xl p-4">
              <div className="mb-1 flex items-center justify-between text-xs uppercase tracking-widest text-[#e9d5ff]/70">
                <span>Track 1 Units</span>
                <BookOpen className="h-4 w-4 text-[#f59e0b]" />
              </div>
              <div className="text-2xl font-semibold stat-number text-[#fde68a]">
                {completedUnits} / {units.length || "—"}
              </div>
              <div className="mt-0.5 text-xs text-[#e9d5ff]/65">
                Blocks completed · {totalTurns} Sabha turns
              </div>
            </div>

            <div className="glass rounded-2xl p-4">
              <div className="mb-1 flex items-center justify-between text-xs uppercase tracking-widest text-[#e9d5ff]/70">
                <span>Math Drills</span>
                <Target className="h-4 w-4 text-[#22d3ee]" />
              </div>
              <div className="text-2xl font-semibold stat-number text-[#67e8f9]">
                {trackACompleted}
              </div>
              <div className="mt-0.5 text-xs text-[#e9d5ff]/65">
                {trackACompleted} / {trackATotal || "—"} verified drill blocks
              </div>
            </div>

            <div className="glass rounded-2xl p-4">
              <div className="mb-1 flex items-center justify-between text-xs uppercase tracking-widest text-[#e9d5ff]/70">
                <span>Conundrums</span>
                <Sparkles className="h-4 w-4 text-[#c084fc]" />
              </div>
              <div className="text-2xl font-semibold stat-number text-[#e9d5ff]">
                {trackBCompleted}
              </div>
              <div className="mt-0.5 text-xs text-[#e9d5ff]/65">
                Disputations closed · {openPredictions} open predictions
              </div>
            </div>

            <div className="glass rounded-2xl p-4">
              <div className="mb-1 flex items-center justify-between text-xs uppercase tracking-widest text-[#e9d5ff]/70">
                <span>Puzzles Solved</span>
                <Puzzle className="h-4 w-4 text-[#34d399]" />
              </div>
              <div className="text-2xl font-semibold stat-number text-[#6ee7b7]">
                {puzzlesSolved}
              </div>
              <div className="mt-0.5 text-xs text-[#e9d5ff]/65">
                {puzzlesSolved} / {puzzlesTotal || "—"} armory challenges
              </div>
            </div>
          </div>

          {/* Studio Labs Quick Launch & Recent Sessions */}
          <div className="grid gap-6 lg:grid-cols-12">
            <div className="lg:col-span-7 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="flex items-center gap-2 text-sm font-semibold text-[#fde68a]">
                  <Layers className="h-4 w-4 text-[#c084fc]" /> Studio Labs · Tracks 1–6 &amp; Diagnostics
                </h3>
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <Link
                  to="/master-conundrum"
                  className="glass rounded-2xl p-4 text-left transition hover:border-[#c084fc]/55 sm:col-span-2 border border-[#c084fc]/35"
                >
                  <div className="flex items-center justify-between gap-2 mb-1.5">
                    <span className="pill pill-amber">
                      <Compass className="h-3 w-3" /> Unified Master Track · Viva Voce Studio
                    </span>
                    <span className="pill pill-teal text-xs">70/30 Pack · 35-Node Codex · 5-Round Viva</span>
                  </div>
                  <div className="text-sm font-semibold text-[#fde68a]">
                    Master Guiding-Hand Conundrum &amp; Viva Voce Studio
                  </div>
                  <p className="mt-1 text-xs text-[#f5f0ff]/75">
                    Unbounded (1..200+ turns) Socratic inquiry with O(1) 5-turn EpistemicStateLedger compaction, live Open-Box Delta-RAG, 12-Axis Epistemic Gradient, [STOP &amp; UPLOAD THESIS], and 5-Round Adversarial Viva Voce Defense.
                  </p>
                </Link>

                <Link
                  to="/strategy"
                  className="glass rounded-2xl p-4 text-left transition hover:border-[#22d3ee]/55 sm:col-span-2 border border-[#22d3ee]/35"
                >
                  <div className="flex items-center justify-between gap-2 mb-1.5">
                    <span className="pill pill-teal">
                      <Dices className="h-3 w-3" /> Track 6 · Chaturanga-Mandala Strategy Crucible
                    </span>
                    <span className="pill pill-amber text-xs">5,760 Axiom Worlds · Ex-Ante Model Tray · SVG Tabletop</span>
                  </div>
                  <div className="text-sm font-semibold text-[#fde68a]">
                    Mandala of the Shifting Mandate · Non-Ergodic Strategy Game
                  </div>
                  <p className="mt-1 text-xs text-[#f5f0ff]/75">
                    Interactive 7-Node Mandate SVG Tabletop with rotating 12-segment Constitutional Ring, 3D Isometric Resource Cubes, Wei/Shu/Wu Rival Polyhedra, 5 Schematic Command Cards, Ex-Ante Model-Builder &amp; Falsifier Tray, and Counterfactual DAG Branching.
                  </p>
                </Link>

                <button
                  type="button"
                  onClick={() => setSearchParams({ tab: "track1" })}
                  className="glass rounded-2xl p-4 text-left transition hover:border-[#c084fc]/50 cursor-pointer"
                >
                  <span className="pill pill-amber mb-2">Track 1</span>
                  <div className="text-sm font-semibold text-[#fde68a]">Curriculum &amp; Math Drills</div>
                  <p className="mt-1 text-xs text-[#f5f0ff]/70">
                    Class 10 NCERT Math + 10-Year Study Books cached permanently + SymPy drills.
                  </p>
                </button>
                <button
                  type="button"
                  onClick={() => setSearchParams({ tab: "track2" })}
                  className="glass rounded-2xl p-4 text-left transition hover:border-[#c084fc]/50 cursor-pointer"
                >
                  <span className="pill pill-violet mb-2">Track 2</span>
                  <div className="text-sm font-semibold text-[#fde68a]">Conundrum Sparring</div>
                  <p className="mt-1 text-xs text-[#f5f0ff]/70">
                    Live research + Obligationes disputation with Krishna.
                  </p>
                </button>
                <Link
                  to="/puzzles"
                  className="glass rounded-2xl p-4 text-left transition hover:border-[#c084fc]/50"
                >
                  <span className="pill pill-emerald mb-2">Track 3</span>
                  <div className="text-sm font-semibold text-[#fde68a]">Puzzle Armory</div>
                  <p className="mt-1 text-xs text-[#f5f0ff]/70">
                    Jane Street, Fiddler, IBM Ponder This &amp; Project Euler with inline diagrams.
                  </p>
                </Link>
                <Link
                  to="/cases"
                  className="glass rounded-2xl p-4 text-left transition hover:border-[#c084fc]/50"
                >
                  <span className="pill pill-blue mb-2">
                    <Briefcase className="h-3 w-3" /> Track 4
                  </span>
                  <div className="text-sm font-semibold text-[#fde68a]">Unconventional Case Engine</div>
                  <p className="mt-1 text-xs text-[#f5f0ff]/70">
                    McKinsey-style natural disaster &amp; military command cases with zero domain jargon.
                  </p>
                </Link>
                <Link
                  to="/written-comm"
                  className="glass rounded-2xl p-4 text-left transition hover:border-[#c084fc]/50"
                >
                  <span className="pill pill-teal mb-2">
                    <MessageSquareText className="h-3 w-3" /> Track 5
                  </span>
                  <div className="text-sm font-semibold text-[#fde68a]">
                    Masterclass Communication Simulator
                  </div>
                  <p className="mt-1 text-xs text-[#f5f0ff]/70">
                    Personality-driven scenarios, Emotion/Move Tags guide, Chatterbox Voice TTS &amp; Mic recording.
                  </p>
                </Link>
                <div className="grid grid-cols-2 gap-2">
                  <Link
                    to="/analytics"
                    className="glass rounded-2xl p-3.5 text-left transition hover:border-[#c084fc]/50 flex flex-col justify-between"
                  >
                    <span className="pill pill-amber w-fit">
                      <BarChart3 className="h-3 w-3" /> Analytics
                    </span>
                    <div className="mt-2 text-xs font-semibold text-[#fde68a]">
                      Total Performance &amp; Improvement Charts
                    </div>
                  </Link>
                  <Link
                    to="/telemetry"
                    className="glass rounded-2xl p-3.5 text-left transition hover:border-[#22d3ee]/50 flex flex-col justify-between"
                  >
                    <span className="pill pill-teal w-fit">
                      <Activity className="h-3 w-3" /> Telemetry
                    </span>
                    <div className="mt-2 text-xs font-semibold text-[#67e8f9]">
                      Live API, 8-Model &amp; DB Page Monitor
                    </div>
                  </Link>
                </div>
              </div>
            </div>

            <div className="lg:col-span-5 space-y-3">
              <h3 className="flex items-center gap-2 text-sm font-semibold text-[#fde68a]">
                <History className="h-4 w-4 text-[#f59e0b]" /> Recent Sessions
              </h3>
              <div className="space-y-2">
                {recentSessions.slice(0, 6).map((s) => (
                  <Link
                    key={s.session_id}
                    to={`/session/${encodeURIComponent(s.session_id)}`}
                    className="glass flex items-center justify-between gap-3 rounded-xl px-4 py-3 transition hover:border-[#c084fc]/50"
                  >
                    <div className="min-w-0">
                      <div className="truncate text-xs font-semibold text-[#fde68a]">{s.title}</div>
                      <div className="text-xs text-[#f5f0ff]/65">
                        {s.track === "math_drill" ? "Track 1 · Math" : "Track 1/2 · Spar"} · {s.phase}
                      </div>
                    </div>
                    <span className={`pill ${s.state === "completed" ? "pill-emerald" : "pill-amber"}`}>
                      {s.state}
                    </span>
                  </Link>
                ))}
                {recentSessions.length === 0 && (
                  <div className="glass rounded-xl p-6 text-center text-xs text-[#f5f0ff]/60">
                    No recent sessions yet. Launch a Strategy Crucible campaign or Track 1 block!
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Answer Tracking & Mastery Analytics */}
          {masteryOverview?.hasTrackingData ? (
            <div className="glass rounded-2xl p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#c084fc]/20 pb-3">
                <h3 className="flex items-center gap-2 text-sm font-semibold text-[#fde68a]">
                  <TrendingUp className="h-4 w-4 text-[#f59e0b]" />
                  <span>Answer Tracking &amp; Mastery Analytics</span>
                </h3>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="pill pill-emerald stat-number">
                    Accuracy: {masteryOverview.accuracyPct}%
                  </span>
                  <span className="pill pill-amber stat-number">
                    Attempts: {masteryOverview.totalAttempts}
                  </span>
                  {masteryOverview.overallMasteryScore !== null && (
                    <span className="pill pill-violet stat-number">
                      Mastery: {masteryOverview.overallMasteryScore}%
                    </span>
                  )}
                  <Link to="/analytics" className="btn-ghost-gold rounded-lg px-2.5 py-1 text-xs">
                    Open Full Analytics Page →
                  </Link>
                </div>
              </div>

              <div className="grid gap-4 lg:grid-cols-3">
                {/* Domain Mastery Bars */}
                <div className="space-y-2.5">
                  <div className="text-xs font-semibold uppercase tracking-wider text-[#e9d5ff]/70">
                    Domain Mastery
                  </div>
                  {masteryOverview.byDomain.length > 0 ? (
                    <div className="space-y-2.5">
                      {masteryOverview.byDomain.slice(0, 6).map((d) => (
                        <div key={d.domain} className="space-y-1">
                          <div className="flex items-center justify-between text-xs">
                            <span className="truncate text-[#f5f0ff]/90">{d.domain}</span>
                            <span className="stat-number font-mono text-xs text-[#fde68a]">
                              {d.mastery_score}% ({d.attempts_total})
                            </span>
                          </div>
                          <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                            <div
                              className="h-full rounded-full bg-gradient-to-r from-[#c084fc] to-[#22d3ee]"
                              style={{ width: `${Math.min(100, Math.max(0, d.mastery_score))}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-[#f5f0ff]/55">No domain breakdown yet.</p>
                  )}
                </div>

                {/* Weak Spots */}
                <div className="space-y-2.5">
                  <div className="text-xs font-semibold uppercase tracking-wider text-[#e9d5ff]/70">
                    Weak Spots to Revisit
                  </div>
                  {masteryOverview.weakSpots.length > 0 ? (
                    <div className="space-y-2">
                      {masteryOverview.weakSpots.slice(0, 5).map((w) => (
                        <div
                          key={w.unit_id}
                          className="rounded-xl border border-rose-500/25 bg-rose-500/10 px-3 py-2 text-xs"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="truncate font-medium text-[#fde68a]">
                              {w.title || w.unit_id}
                            </span>
                            <span className="stat-number shrink-0 font-mono text-xs text-rose-300">
                              {w.accuracy_pct}%
                            </span>
                          </div>
                          <div className="mt-0.5 text-xs text-[#f5f0ff]/65">
                            {w.domain || "Curriculum"} · {w.attempts_total} attempts
                            {w.top_error_category ? ` · ${w.top_error_category}` : ""}
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-[#f5f0ff]/55">No weak spots flagged yet.</p>
                  )}
                </div>

                {/* Top Error Categories */}
                <div className="space-y-2.5">
                  <div className="text-xs font-semibold uppercase tracking-wider text-[#e9d5ff]/70">
                    Top Error Categories
                  </div>
                  {masteryOverview.errorTaxonomy.length > 0 ? (
                    <div className="flex flex-wrap gap-2">
                      {masteryOverview.errorTaxonomy.slice(0, 8).map((errItem) => (
                        <span
                          key={errItem.error_category}
                          className="pill pill-rose stat-number"
                        >
                          {errItem.error_category} · {errItem.count}
                        </span>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-[#f5f0ff]/55">No error categories logged yet.</p>
                  )}
                </div>
              </div>
            </div>
          ) : (
            <div className="glass-subtle rounded-xl px-4 py-2.5 text-xs text-[#e9d5ff]/75 flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <TrendingUp className="h-3.5 w-3.5 shrink-0 text-[#c084fc]" />
                <span>Complete a Strategy Crucible turn, math drill, or puzzle to populate mastery &amp; error-taxonomy analytics</span>
              </div>
              <Link to="/analytics" className="text-[#fde68a] hover:underline font-medium">
                View Analytics Dashboard →
              </Link>
            </div>
          )}
        </div>
      )}

      {/* Track 1 Curriculum Sequence */}
      {activeTab === "track1" && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-2">
            <div className="relative flex-1 min-w-[220px]">
              <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[#f5f0ff]/45" />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                aria-label="Search curriculum blocks"
                placeholder="Search blocks by ID (e.g. MATH-C10-01, PHIL-001), title, or domain…"
                className="glass-input w-full rounded-xl py-2 pl-10 pr-3 text-sm"
              />
            </div>

            <div className="flex items-center gap-1 rounded-xl border border-[#c084fc]/25 bg-white/[0.02] p-1">
              {(["all", "remaining", "completed"] as const).map((f) => (
                <button
                  key={f}
                  type="button"
                  aria-pressed={seqFilter === f}
                  onClick={() => setSeqFilter(f)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-medium capitalize transition cursor-pointer ${
                    seqFilter === f ? "nav-active" : "text-[#f5f0ff]/65 hover:text-[#f5f0ff]"
                  }`}
                >
                  {f}
                </button>
              ))}
            </div>

            <div className="flex flex-wrap items-center gap-1 rounded-xl border border-[#c084fc]/25 bg-white/[0.02] p-1">
              {(
                [
                  { id: "all", label: "All" },
                  { id: "class10_ncert", label: `Class 10 NCERT Math (${class10Count || 14})` },
                  { id: "math_drill", label: "Math Drill" },
                  { id: "conundrum_spar", label: "Spar" },
                ] as const
              ).map((t) => (
                <button
                  key={t.id}
                  type="button"
                  aria-pressed={trackFilter === t.id}
                  onClick={() => setTrackFilter(t.id)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-medium transition cursor-pointer ${
                    trackFilter === t.id ? "nav-active" : "text-[#f5f0ff]/65 hover:text-[#f5f0ff]"
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#f5f0ff]/65">
            <span>
              Showing {shownUnits.length} of {filteredSequence.length} blocks
            </span>
            <span className="text-[#67e8f9]">
              Study Books are saved permanently on first generation — re-opening a saved block is instant.
            </span>
          </div>

          {unitsError && (
            <div role="alert" className="glass rounded-xl border-rose-500/30 p-3 text-xs text-rose-300">
              {unitsError}
            </div>
          )}

          {loadingUnits ? (
            <div className="grid place-items-center py-16">
              <Loader2 className="h-6 w-6 animate-spin text-[#c084fc]" />
            </div>
          ) : (
            <>
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {shownUnits.map((u) => {
                  const done = (u.status || "unread").toLowerCase() === "completed";
                  const resolvedTrack = resolveUnitTrack(u);
                  const hasCachedPack = Boolean(u.has_study_pack || u.cached_session_id);
                  return (
                    <div
                      key={u.unit_id}
                      className="glass group flex flex-col justify-between gap-3 rounded-2xl p-4 text-left transition hover:border-[#c084fc]/50 hover:-translate-y-0.5"
                    >
                      <div className="space-y-2.5">
                        <div className="flex flex-wrap items-center justify-between gap-1.5">
                          <span className="pill pill-amber">
                            {(u.seq_num ?? u.seq_order) != null ? `#${u.seq_num ?? u.seq_order} · ` : ""}{u.unit_id}
                          </span>
                          <div className="flex items-center gap-1">
                            {hasCachedPack && (
                              <span
                                className="pill pill-emerald text-xs"
                                title="Study Book generated & cached permanently in SQLite"
                              >
                                <BookMarked className="h-3 w-3" /> Saved Book
                              </span>
                            )}
                            {done ? (
                              <span className="pill pill-emerald">
                                <CheckCircle2 className="h-3 w-3" /> Done
                              </span>
                            ) : (
                              <span
                                className={`pill ${
                                  resolvedTrack === "math_drill" ? "pill-teal" : "pill-violet"
                                }`}
                              >
                                <Circle className="h-3 w-3" />{" "}
                                {resolvedTrack === "math_drill" ? "Math Drill" : "Spar"}
                              </span>
                            )}
                          </div>
                        </div>
                        <div>
                          <h4 className="text-sm font-semibold text-[#fde68a] group-hover:text-[#faf5ff]">
                            {u.title}
                          </h4>
                          <p className="mt-1 text-xs text-[#f5f0ff]/65">{u.domain}</p>
                        </div>
                      </div>

                      <div className="flex items-center gap-1.5">
                        <button
                          type="button"
                          onClick={() => void launchUnit(u)}
                          disabled={submitting || (Boolean(activeJob) && !hasCachedPack)}
                          aria-label={u.title}
                          className="btn-ghost-gold inline-flex flex-1 items-center justify-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-medium disabled:opacity-50 cursor-pointer"
                        >
                          <span>{hasCachedPack ? "Open Saved Book" : "Start Block"}</span>
                          <ArrowRight className="h-3.5 w-3.5" />
                        </button>
                        {hasCachedPack && (
                          <button
                            type="button"
                            onClick={() => void launchUnit(u, { forceRegenerate: true })}
                            disabled={submitting || Boolean(activeJob)}
                            title="Force re-synthesize this Study Book from LanceDB & SQLite"
                            className="btn-ghost rounded-xl px-2.5 py-1.5 text-xs text-[#f5f0ff]/70 hover:text-[#fde68a] cursor-pointer disabled:opacity-40"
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
                    className="btn-ghost-gold rounded-xl px-4 py-2 text-xs font-medium cursor-pointer"
                  >
                    Show more ({filteredSequence.length - visibleCount} remaining)
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      )}

      {/* Track 2 Conundrum Lab */}
      {activeTab === "track2" && (
        <div className="glass rounded-2xl p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-base font-semibold text-[#fde68a]">
                Launch a Live Research Conundrum
              </h3>
              <p className="text-xs text-[#f5f0ff]/70">
                Enter any policy, strategy, or philosophical tension — or roll a random conundrum.
              </p>
            </div>
            <button
              type="button"
              onClick={() => void handleRandomConundrum()}
              disabled={generatingRandom}
              className="btn-ghost-gold inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-medium cursor-pointer"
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
            <div className="rounded-xl border border-[#c084fc]/35 bg-[#a855f7]/15 px-3.5 py-2 text-xs text-[#e9d5ff]">
              <span className="font-semibold">{randomMeta.title}</span> · {randomMeta.angle}
            </div>
          )}

          <form onSubmit={(e) => void handleLaunchConundrum(e)} className="space-y-3">
            <textarea
              value={conundrum}
              onChange={(e) => setConundrum(e.target.value)}
              rows={3}
              aria-label="Conundrum prompt"
              placeholder="e.g. Should a central bank prioritize inflation credibility over financial stability during a sovereign debt shock?"
              className="glass-input w-full rounded-xl p-3.5 text-sm"
            />
            <div className="flex justify-end">
              <button
                type="submit"
                disabled={submitting || !conundrum.trim() || Boolean(activeJob)}
                className="btn-gold inline-flex items-center gap-2 rounded-xl px-5 py-2.5 text-xs cursor-pointer"
              >
                <BarChart3 className="h-3.5 w-3.5" />
                <span>Synthesize &amp; Enter Sabha</span>
              </button>
            </div>
          </form>
        </div>
      )}

      {/* 6-Card Interactive Tutorial Deck Modal */}
      <TutorialDeckModal
        open={tutorialModalGame !== null}
        initialGameId={tutorialModalGame || "mandala_mandate"}
        onClose={() => setTutorialModalGame(null)}
        onLaunchGame={(gid) => {
          handleLaunchStrategyGame(gid);
        }}
      />

      {/* Render local drawer only when HomePage is mounted standalone in unit tests */}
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
