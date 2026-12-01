import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  Award,
  BarChart3,
  Briefcase,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Compass,
  Cpu,
  Flame,
  Layers,
  Lock,
  MessageSquareText,
  Mic,
  Puzzle,
  Settings,
  Shield,
  ShieldCheck,
  Sparkles,
  Target,
} from "lucide-react";
import {
  fetchAnalyticsOverview,
  fetchCases,
  fetchHealth,
  fetchPuzzles,
  fetchWrittenCommCatalog,
  fetchWrittenComms,
} from "../api/client";
import type {
  AnalyticsOverview,
  CaseSummary,
  CurriculumUnit,
  HealthResponse,
  MasterclassScenarioSummary,
  ProgressionRampStatus,
  PuzzleSummary,
  UnitTrack,
  WrittenCommSummary,
} from "../api/types";
import type { GlobalActiveJob } from "../App";

export interface HomePageProps {
  activeJob?: GlobalActiveJob | null;
  onStartJob?: (job: GlobalActiveJob | null) => void;
  onJobRunningChange?: (running: boolean) => void;
  onOpenSettings?: () => void;
  settingsVersion?: number;
}

export function resolveUnitTrack(u: CurriculumUnit): UnitTrack {
  const uid = (u.unit_id || "").trim().toUpperCase();
  if (uid.startsWith("MATH-")) return "math_drill";
  return "conundrum_spar";
}

export function HomePage({ onOpenSettings, settingsVersion }: HomePageProps = {}) {
  const navigate = useNavigate();

  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthOffline, setHealthOffline] = useState(false);
  const [analytics, setAnalytics] = useState<AnalyticsOverview | null>(null);

  const [puzzles, setPuzzles] = useState<PuzzleSummary[]>([]);
  const [ramp, setRamp] = useState<ProgressionRampStatus | null>(null);
  const [cases, setCases] = useState<CaseSummary[]>([]);
  const [commSessions, setCommSessions] = useState<WrittenCommSummary[]>([]);
  const [commScenarios, setCommScenarios] = useState<MasterclassScenarioSummary[]>([]);

  // Apple HIG Progressive Disclosure drawers on the Hub
  const [openArchitectureDrawer, setOpenArchitectureDrawer] = useState(false);
  const [openTaxonomyDrawer, setOpenTaxonomyDrawer] = useState(false);

  const loadHub = useCallback(async () => {
    try {
      const [hRes, pRes, cRes, wcRes, catRes, aRes] = await Promise.all([
        fetchHealth()
          .then((d) => ({ ok: true as const, data: d }))
          .catch(() => ({ ok: false as const, data: null })),
        fetchPuzzles({ limit: 24 }).catch(() => ({ puzzles: [] })),
        fetchCases().catch(() => ({ arenas: [], cases: [] })),
        fetchWrittenComms().catch(() => ({ sessions: [] })),
        fetchWrittenCommCatalog().catch(() => null),
        fetchAnalyticsOverview().catch(() => null),
      ]);

      if (hRes.ok) {
        setHealth(hRes.data);
        setHealthOffline(false);
      } else {
        setHealth(null);
        setHealthOffline(true);
      }

      setPuzzles(pRes.puzzles ?? []);
      if (pRes.progression_ramp) {
        setRamp(pRes.progression_ramp);
      }
      setCases(cRes.cases ?? []);
      setCommSessions(wcRes.sessions ?? []);
      if (catRes) {
        setCommScenarios(catRes.scenarios ?? []);
      }
      if (aRes) {
        setAnalytics(aRes);
      }
    } catch {
      setHealthOffline(true);
    }
  }, []);

  useEffect(() => {
    void loadHub();
  }, [loadHub, settingsVersion]);

  const puzzlesSolved = analytics?.puzzles?.solved ?? puzzles.filter((p) => p.status === "solved").length;
  const puzzlesTotal = analytics?.puzzles?.total ?? (puzzles.length || 1000);
  const nextRampPuzzle = ramp?.next_puzzle ?? puzzles.find((p) => p.status !== "solved") ?? puzzles[0] ?? null;

  return (
    <div className="mx-auto max-w-[1440px] space-y-6 px-4 py-6 sm:px-6">
      {/* Apple HIG Cupertino Translucent Hero Banner */}
      <section className="cupertino-glass rounded-3xl p-6 sm:p-8">
        <div className="flex flex-wrap items-start justify-between gap-6">
          <div className="flex items-start gap-4 max-w-3xl">
            <img
              src="/assets/Krishna.png"
              alt="Nalanda Arena"
              className="h-14 w-14 sm:h-16 sm:w-16 shrink-0 rounded-2xl object-cover border border-[#E5B84B]/50 shadow-[0_8px_24px_rgba(0,0,0,0.55)]"
            />
            <div className="space-y-2 min-w-0">
              <div className="flex flex-wrap items-center gap-2 text-xs uppercase tracking-[0.2em] text-[#E5B84B] font-bold">
                <Compass className="h-3.5 w-3.5 shrink-0" />
                <span>NALANDA ARENA • APP 4 STANDALONE SUITE (PORT 8784)</span>
                <span className="pill pill-emerald text-[11px] normal-case tracking-normal">
                  Apple HIG Progressive Disclosure
                </span>
              </div>
              <h2 className="text-2xl font-bold tracking-tight text-[#F5F5F7] sm:text-3xl">
                Epistemic Puzzle Armory, Unconventional Command Cases &amp; Executive Rhetoric Studio.
              </h2>
              <p className="text-sm leading-relaxed text-[#F5F5F7]/75">
                A distraction-free cognitive arena built around Clarity, Deference, and Progressive Disclosure. Ascend the non-repeating Warmup-to-Grandmaster puzzle ramp, command high-stakes crisis operations under stock-flow and second-order incentive audits, and sharpen executive communication with Minto Pyramid &amp; Aristotelian Logos/Ethos/Pathos cold-grading.
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {nextRampPuzzle ? (
              <button
                type="button"
                onClick={() => navigate(`/puzzles/${encodeURIComponent(nextRampPuzzle.puzzle_id)}`)}
                className="btn-gold inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold cursor-pointer"
              >
                <Puzzle className="h-4 w-4" />
                <span>Resume Ramp: {nextRampPuzzle.title.slice(0, 28)}</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            ) : (
              <Link
                to="/puzzles"
                className="btn-gold inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold"
              >
                <Puzzle className="h-4 w-4" />
                <span>Enter 1,000-Puzzle Armory</span>
              </Link>
            )}

            <Link
              to="/cases"
              className="btn-ghost-gold inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-semibold"
            >
              <Briefcase className="h-4 w-4" />
              <span>Launch Command Case</span>
            </Link>

            <Link
              to="/written-comm"
              className="btn-ghost inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-semibold"
            >
              <MessageSquareText className="h-4 w-4 text-[#5EEAD4]" />
              <span>Executive Rhetoric Studio</span>
            </Link>
          </div>
        </div>
      </section>

      {healthOffline && (
        <div
          role="status"
          className="glass flex flex-wrap items-center justify-between gap-3 rounded-2xl border-rose-500/35 bg-rose-500/5 px-4 py-3 text-xs"
        >
          <div className="flex items-center gap-2.5">
            <AlertTriangle className="h-4 w-4 shrink-0 text-rose-400" />
            <span className="text-rose-200 font-medium">
              Nalanda Arena backend on port 8784 is unreachable. Verify the server is running or inspect Settings.
            </span>
          </div>
          {onOpenSettings && (
            <button
              type="button"
              onClick={onOpenSettings}
              className="btn-ghost-gold inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs cursor-pointer"
            >
              <Settings className="h-3.5 w-3.5" />
              <span>Settings</span>
            </button>
          )}
        </div>
      )}

      {/* Clean Apple HIG 4-Card Telemetry Strip */}
      <section className="grid grid-cols-2 gap-3.5 sm:grid-cols-4" aria-label="Nalanda Arena Telemetry Strip">
        <div className="glass rounded-2xl p-4 space-y-1">
          <div className="flex items-center justify-between text-xs uppercase tracking-wider text-[#F5F5F7]/60">
            <span>Progression Ramp</span>
            <Flame className="h-4 w-4 text-[#E5B84B]" />
          </div>
          <div className="text-xl font-bold text-[#F5F5F7] capitalize">
            {ramp?.current_tier_label || "Tier 1 · Warmup"}
          </div>
          <div className="text-xs text-[#F5F5F7]/60">
            Streak: {ramp?.clean_solve_streak ?? 0} clean · {puzzlesSolved}/{puzzlesTotal} solved
          </div>
        </div>

        <div className="glass rounded-2xl p-4 space-y-1">
          <div className="flex items-center justify-between text-xs uppercase tracking-wider text-[#F5F5F7]/60">
            <span>Command Cases</span>
            <Briefcase className="h-4 w-4 text-[#60A5FA]" />
          </div>
          <div className="text-xl font-bold stat-number text-[#F5F5F7]">
            8 Arenas · {cases.length} Active
          </div>
          <div className="text-xs text-[#F5F5F7]/60">
            Stock-Flow &amp; 2nd-Order Incentive Crucible
          </div>
        </div>

        <div className="glass rounded-2xl p-4 space-y-1">
          <div className="flex items-center justify-between text-xs uppercase tracking-wider text-[#F5F5F7]/60">
            <span>Rhetoric Studio</span>
            <MessageSquareText className="h-4 w-4 text-[#5EEAD4]" />
          </div>
          <div className="text-xl font-bold stat-number text-[#F5F5F7]">
            {commScenarios.length || 10} Scenarios · {commSessions.length} Runs
          </div>
          <div className="text-xs text-[#F5F5F7]/60">
            Minto Pyramid + Aristotelian Triad Audit
          </div>
        </div>

        <div className="glass rounded-2xl p-4 space-y-1">
          <div className="flex items-center justify-between text-xs uppercase tracking-wider text-[#F5F5F7]/60">
            <span>Server Lifecycle</span>
            <Cpu className="h-4 w-4 text-[#34D399]" />
          </div>
          <div className="text-xl font-bold stat-number text-[#34D399]">
            Port {health ? "8784 Ready" : "8784"}
          </div>
          <div className="text-xs text-[#F5F5F7]/60">
            12s Auto-Close Grace · {health?.nim_rpm_ceiling ?? 32} RPM Pool
          </div>
        </div>
      </section>

      {/* The 3 Dedicated Pillars of App 4: Nalanda Arena */}
      <section className="grid gap-5 lg:grid-cols-3" aria-label="Nalanda Arena Core Suites">
        {/* Pillar 1: Track 3 Epistemic Puzzle Armory */}
        <div className="cupertino-glass liquid-card-3d flex flex-col justify-between rounded-3xl p-6 space-y-5">
          <div className="space-y-3.5">
            <div className="flex items-center justify-between gap-2">
              <span className="pill pill-emerald">
                <Puzzle className="h-3.5 w-3.5" /> Track 3 · Epistemic Armory
              </span>
              <span className="pill pill-amber font-mono text-[11px]">SymPy + Zero-Leak</span>
            </div>

            <div>
              <h3 className="text-xl font-bold tracking-tight text-[#F5F5F7]">
                1. 1,000-Puzzle Epistemic Armory
              </h3>
              <p className="mt-1 text-xs font-medium text-[#E5B84B]">
                Warmup Tier 1 → Tactical Tier 2 → Olympiad Tier 3 → Grandmaster Tier 4
              </p>
              <p className="mt-2 text-xs leading-relaxed text-[#F5F5F7]/75">
                Jane Street, Fiddler, IBM Ponder This, Quanta &amp; Project Euler. Features a clean distraction-free stem &amp; proof canvas by default, with collapsible Socratic Clue drawers and a 5-class Epistemic Error Taxonomy diagnostic drawer.
              </p>
            </div>

            <div className="rounded-2xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-3.5 space-y-2">
              <div className="text-[11px] font-bold uppercase tracking-wider text-[#E5B84B]">
                5-Class Epistemic Error Taxonomy
              </div>
              <div className="flex flex-wrap gap-1.5">
                {[
                  "Boundary Error",
                  "Invariant Miss",
                  "Equivocation",
                  "Base-Rate Neglect",
                  "Non-Monotonic Jump",
                ].map((cls) => (
                  <span
                    key={cls}
                    className="rounded-lg border border-[#F5F5F7]/12 bg-white/[0.03] px-2 py-1 text-[11px] text-[#F5F5F7]/85"
                  >
                    {cls}
                  </span>
                ))}
              </div>
            </div>
          </div>

          <div className="flex items-center justify-between gap-2 border-t border-[#F5F5F7]/10 pt-4">
            <span className="text-xs text-[#F5F5F7]/60">
              {ramp ? `${ramp.total_unseen_remaining} unseen challenges` : "Non-repeating ledger"}
            </span>
            <Link
              to="/puzzles"
              className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-4 py-2 text-xs font-bold"
            >
              <span>Open Puzzle Armory</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
        </div>

        {/* Pillar 2: Track 4 Unconventional Command Case Engine */}
        <div className="cupertino-glass liquid-card-3d flex flex-col justify-between rounded-3xl p-6 space-y-5">
          <div className="space-y-3.5">
            <div className="flex items-center justify-between gap-2">
              <span className="pill pill-blue">
                <Briefcase className="h-3.5 w-3.5" /> Track 4 · Command Crucible
              </span>
              <span className="pill pill-amber font-mono text-[11px]">8 Crisis Arenas</span>
            </div>

            <div>
              <h3 className="text-xl font-bold tracking-tight text-[#F5F5F7]">
                2. Unconventional Command Case Engine
              </h3>
              <p className="mt-1 text-xs font-medium text-[#E5B84B]">
                Natural Disaster &amp; Military Logistics · Zero Corporate Jargon
              </p>
              <p className="mt-2 text-xs leading-relaxed text-[#F5F5F7]/75">
                Command GLOF valley evacuations, high-altitude airlifts, and cyclone grid black-starts. Dossier Exhibits, Quantitative Invariants, and Board/Ministerial Persona Profiles reside inside progressive-disclosure drawers so your command workspace is never crowded.
              </p>
            </div>

            <div className="rounded-2xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-3.5 space-y-2">
              <div className="text-[11px] font-bold uppercase tracking-wider text-[#60A5FA]">
                Crucible Verification Gates
              </div>
              <div className="grid grid-cols-2 gap-1.5 text-[11px] text-[#F5F5F7]/85">
                <div className="rounded-lg border border-[#F5F5F7]/10 bg-white/[0.03] px-2.5 py-1.5">
                  • Stock-Flow Math Audit
                </div>
                <div className="rounded-lg border border-[#F5F5F7]/10 bg-white/[0.03] px-2.5 py-1.5">
                  • 2nd-Order Incentive Radar
                </div>
                <div className="rounded-lg border border-[#F5F5F7]/10 bg-white/[0.03] px-2.5 py-1.5">
                  • Zombie Premise Guard
                </div>
                <div className="rounded-lg border border-[#F5F5F7]/10 bg-white/[0.03] px-2.5 py-1.5">
                  • Ministerial Adversaries
                </div>
              </div>
            </div>
          </div>

          <div className="flex items-center justify-between gap-2 border-t border-[#F5F5F7]/10 pt-4">
            <span className="text-xs text-[#F5F5F7]/60">
              {cases.length} active or past command dossiers
            </span>
            <Link
              to="/cases"
              className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-4 py-2 text-xs font-bold"
            >
              <span>Take Command</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
        </div>

        {/* Pillar 3: Track 5 Written & Spoken Executive Rhetoric Studio */}
        <div className="cupertino-glass liquid-card-3d flex flex-col justify-between rounded-3xl p-6 space-y-5">
          <div className="space-y-3.5">
            <div className="flex items-center justify-between gap-2">
              <span className="pill pill-teal">
                <MessageSquareText className="h-3.5 w-3.5" /> Track 5 · Rhetoric Studio
              </span>
              <span className="pill pill-amber font-mono text-[11px]">
                <Mic className="h-3 w-3" /> Voice + Text
              </span>
            </div>

            <div>
              <h3 className="text-xl font-bold tracking-tight text-[#F5F5F7]">
                3. Written &amp; Spoken Executive Rhetoric
              </h3>
              <p className="mt-1 text-xs font-medium text-[#E5B84B]">
                Minto Pyramid • Aristotelian Triad • Surgical Line-by-Line Rewrites
              </p>
              <p className="mt-2 text-xs leading-relaxed text-[#F5F5F7]/75">
                Navigate personality-driven negotiations, trust repair, and board accountability with 22 Emotion &amp; Move Tags, Chatterbox Voice TTS, and WPM cadence tracking. Stakeholder Matrix, Minto/Aristotelian Rubric Guide, and Line-by-Line Critiques unfold in clean drawers.
              </p>
            </div>

            <div className="rounded-2xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-3.5 space-y-2">
              <div className="text-[11px] font-bold uppercase tracking-wider text-[#5EEAD4]">
                Cold-Grader Rhetoric Forensics
              </div>
              <div className="grid grid-cols-2 gap-1.5 text-[11px] text-[#F5F5F7]/85">
                <div className="rounded-lg border border-[#F5F5F7]/10 bg-white/[0.03] px-2.5 py-1.5">
                  • Minto SCQA &amp; Answer-First
                </div>
                <div className="rounded-lg border border-[#F5F5F7]/10 bg-white/[0.03] px-2.5 py-1.5">
                  • Logos / Ethos / Pathos Triad
                </div>
                <div className="rounded-lg border border-[#F5F5F7]/10 bg-white/[0.03] px-2.5 py-1.5">
                  • Epistemic Hedge Density
                </div>
                <div className="rounded-lg border border-[#F5F5F7]/10 bg-white/[0.03] px-2.5 py-1.5">
                  • Verbatim Surgical Rewrites
                </div>
              </div>
            </div>
          </div>

          <div className="flex items-center justify-between gap-2 border-t border-[#F5F5F7]/10 pt-4">
            <span className="text-xs text-[#F5F5F7]/60">
              {commSessions.length} communication sessions logged
            </span>
            <Link
              to="/written-comm"
              className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-4 py-2 text-xs font-bold"
            >
              <span>Enter Rhetoric Studio</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
        </div>
      </section>

      {/* Progressive Disclosure Drawers: Innermost Engine Architecture & Recent Activity */}
      <section className="grid gap-4 lg:grid-cols-2" aria-label="Progressive Disclosure Diagnostics">
        <div className="hig-disclosure-drawer p-4">
          <button
            type="button"
            onClick={() => setOpenTaxonomyDrawer((v) => !v)}
            aria-expanded={openTaxonomyDrawer}
            className="flex w-full items-center justify-between gap-3 text-left cursor-pointer"
          >
            <div className="flex items-center gap-2.5">
              <ShieldCheck className="h-4 w-4 text-[#E5B84B]" />
              <div>
                <div className="text-xs font-bold text-[#F5F5F7]">
                  Progressive Ramp &amp; 5-Class Epistemic Error Taxonomy Reference
                </div>
                <div className="text-[11px] text-[#F5F5F7]/60">
                  Click to inspect how clean solve streaks and deductive error classifications govern your puzzle ramp
                </div>
              </div>
            </div>
            {openTaxonomyDrawer ? (
              <ChevronUp className="h-4 w-4 text-[#E5B84B]" />
            ) : (
              <ChevronDown className="h-4 w-4 text-[#F5F5F7]/60" />
            )}
          </button>

          {openTaxonomyDrawer && (
            <div className="animate-hig-reveal mt-4 space-y-3 border-t border-[#F5F5F7]/10 pt-3.5 text-xs">
              <div className="grid gap-2 sm:grid-cols-2">
                <div className="rounded-xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-3">
                  <div className="font-semibold text-[#E5B84B]">1. Boundary Error</div>
                  <p className="mt-1 text-[11px] text-[#F5F5F7]/75">
                    Fails at degenerate extremes (n=0, n=1, empty/full set) or off-by-one fencepost limits.
                  </p>
                </div>
                <div className="rounded-xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-3">
                  <div className="font-semibold text-[#E5B84B]">2. Invariant Miss</div>
                  <p className="mt-1 text-[11px] text-[#F5F5F7]/75">
                    Tracks local state transitions manually instead of isolating a conserved quantity or parity invariant.
                  </p>
                </div>
                <div className="rounded-xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-3">
                  <div className="font-semibold text-[#E5B84B]">3. Equivocation</div>
                  <p className="mt-1 text-[11px] text-[#F5F5F7]/75">
                    Conflates two distinct mathematical or logical definitions mid-proof (e.g., independence vs. disjointness).
                  </p>
                </div>
                <div className="rounded-xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-3">
                  <div className="font-semibold text-[#E5B84B]">4. Base-Rate Neglect &amp; 5. Non-Monotonic Jump</div>
                  <p className="mt-1 text-[11px] text-[#F5F5F7]/75">
                    Omits prior measure weighting under conditioning, or asserts a global optimum from local examples without necessity proof.
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="hig-disclosure-drawer p-4">
          <button
            type="button"
            onClick={() => setOpenArchitectureDrawer((v) => !v)}
            aria-expanded={openArchitectureDrawer}
            className="flex w-full items-center justify-between gap-3 text-left cursor-pointer"
          >
            <div className="flex items-center gap-2.5">
              <Layers className="h-4 w-4 text-[#5EEAD4]" />
              <div>
                <div className="text-xs font-bold text-[#F5F5F7]">
                  Recent Command Dossiers, Rhetoric Runs &amp; Telemetry Shortcuts
                </div>
                <div className="text-[11px] text-[#F5F5F7]/60">
                  Click to view your latest active sessions or jump to Analytics &amp; NIM Telemetry
                </div>
              </div>
            </div>
            {openArchitectureDrawer ? (
              <ChevronUp className="h-4 w-4 text-[#5EEAD4]" />
            ) : (
              <ChevronDown className="h-4 w-4 text-[#F5F5F7]/60" />
            )}
          </button>

          {openArchitectureDrawer && (
            <div className="animate-hig-reveal mt-4 space-y-3 border-t border-[#F5F5F7]/10 pt-3.5 text-xs">
              <div className="grid gap-2 sm:grid-cols-2">
                {cases.slice(0, 2).map((c) => (
                  <Link
                    key={c.case_id}
                    to={`/cases/${encodeURIComponent(c.case_id)}`}
                    className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 hover:border-[#E5B84B]/45 transition"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="pill pill-blue text-[10px]">Command Case</span>
                      <span className="text-[11px] text-[#E5B84B]">{c.phase}</span>
                    </div>
                    <div className="mt-1.5 font-semibold text-[#F5F5F7] truncate">{c.title}</div>
                  </Link>
                ))}
                {commSessions.slice(0, 2).map((s) => (
                  <Link
                    key={s.comm_id}
                    to={`/written-comm/${encodeURIComponent(s.comm_id)}`}
                    className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 hover:border-[#E5B84B]/45 transition"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="pill pill-teal text-[10px]">Rhetoric</span>
                      <span className="text-[11px] text-[#E5B84B]">{s.phase}</span>
                    </div>
                    <div className="mt-1.5 font-semibold text-[#F5F5F7] truncate">
                      {s.game_family.replace(/_/g, " ")} ({s.medium})
                    </div>
                  </Link>
                ))}
              </div>
              <div className="flex flex-wrap items-center justify-end gap-2 pt-1">
                <Link to="/analytics" className="btn-ghost rounded-xl px-3 py-1.5 text-xs">
                  <BarChart3 className="inline h-3.5 w-3.5 mr-1 text-[#E5B84B]" />
                  Mastery Analytics
                </Link>
                <Link to="/telemetry" className="btn-ghost rounded-xl px-3 py-1.5 text-xs">
                  <Activity className="inline h-3.5 w-3.5 mr-1 text-[#5EEAD4]" />
                  NIM &amp; SQLite Telemetry
                </Link>
              </div>
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
