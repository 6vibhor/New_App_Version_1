import React, { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate, useParams, useSearchParams } from "react-router-dom";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronRight,
  Clock,
  Compass,
  Cpu,
  Dices,
  Flame,
  FlaskConical,
  Gauge,
  HelpCircle,
  Layers,
  Lightbulb,
  Loader2,
  Lock,
  Play,
  ShieldAlert,
  Sparkles,
  Target,
} from "lucide-react";
import {
  createStrategyCampaign,
  fetchGuidedCoachPreview,
  fetchStrategyTutorials,
  type GuidedCoachPreviewResponse,
} from "../api/client";
import {
  STRATEGY_GAME_LIST,
  normalizeStrategyGameId,
  type StrategyGameId,
} from "../components/TutorialDeckModal";

export function StrategyTutorialPage() {
  const navigate = useNavigate();
  const params = useParams<{ gameId?: string }>();
  const [searchParams, setSearchParams] = useSearchParams();

  const resolvedGameId: StrategyGameId = useMemo(() => {
    return normalizeStrategyGameId(params.gameId || searchParams.get("game"));
  }, [params.gameId, searchParams]);

  const [selectedGameId, setSelectedGameId] = useState<StrategyGameId>(resolvedGameId);
  const [selectedChapterIdx, setSelectedChapterIdx] = useState<number>(0);
  const [selectedTurnWalkthroughIdx, setSelectedTurnWalkthroughIdx] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);
  const [launching, setLaunching] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const [rampByGame, setRampByGame] = useState<Record<string, any>>({});
  const [academyByGame, setAcademyByGame] = useState<Record<string, any>>({});

  // Interactive Lever Sandbox State
  const [sandboxTurn, setSandboxTurn] = useState<number>(1);
  const [sandboxNode, setSandboxNode] = useState<string>("P2");
  const [sandboxColor, setSandboxColor] = useState<string>("amber");
  const [sandboxQt, setSandboxQt] = useState<number>(3);
  const [sandboxDt0, setSandboxDt0] = useState<number>(2);
  const [sandboxDt1, setSandboxDt1] = useState<number>(1);
  const [sandboxDflow, setSandboxDflow] = useState<number>(-1);
  const [sandboxPreview, setSandboxPreview] = useState<GuidedCoachPreviewResponse | null>(null);
  const [sandboxBusy, setSandboxBusy] = useState<boolean>(false);

  useEffect(() => {
    setSelectedGameId(resolvedGameId);
  }, [resolvedGameId]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    void fetchStrategyTutorials()
      .then((res) => {
        if (cancelled) return;
        if (res.progressive_30m_by_game && res.tutorial_academy_by_game) {
          setRampByGame(res.progressive_30m_by_game);
          setAcademyByGame(res.tutorial_academy_by_game);
        } else if (res.game_id && res.progressive_30m_ramp && res.tutorial_academy) {
          setRampByGame({ [res.game_id]: res.progressive_30m_ramp });
          setAcademyByGame({ [res.game_id]: res.tutorial_academy });
        }
        setError(null);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load Tutorial Academy data.");
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  // Update default sandbox node & color when switching games
  useEffect(() => {
    const defNode =
      selectedGameId === "mandala_mandate"
        ? "P2"
        : selectedGameId === "sovereign_clearinghouse"
          ? "S0"
          : selectedGameId === "causal_panopticon"
            ? "U1"
            : "F1";
    const defCol = selectedGameId === "chronos_reactor" ? "cyan" : "amber";
    setSandboxNode(defNode);
    setSandboxColor(defCol);
  }, [selectedGameId]);

  const runSandboxPreview = useCallback(async () => {
    setSandboxBusy(true);
    try {
      const res = await fetchGuidedCoachPreview({
        game_id: selectedGameId,
        turn_index: sandboxTurn,
        node_id: sandboxNode,
        cube_color: sandboxColor,
        q_t: sandboxQt,
        d_t0: sandboxDt0,
        d_t1: sandboxDt1,
        d_flow: sandboxDflow,
        d_fifo: selectedGameId === "chronos_reactor" ? 1 : 0,
      });
      setSandboxPreview(res);
    } catch {
      // ignore transient error
    } finally {
      setSandboxBusy(false);
    }
  }, [
    selectedGameId,
    sandboxTurn,
    sandboxNode,
    sandboxColor,
    sandboxQt,
    sandboxDt0,
    sandboxDt1,
    sandboxDflow,
  ]);

  useEffect(() => {
    void runSandboxPreview();
  }, [runSandboxPreview]);

  const handleSelectGameTab = (gid: StrategyGameId) => {
    setSelectedGameId(gid);
    setSelectedChapterIdx(0);
    setSelectedTurnWalkthroughIdx(0);
    if (params.gameId) {
      navigate(`/tutorials/${encodeURIComponent(gid)}`);
    } else {
      setSearchParams({ game: gid });
    }
  };

  const handleLaunchProgressiveCampaign = async () => {
    setLaunching(true);
    try {
      const camp = await createStrategyCampaign({
        game_id: selectedGameId,
        duration_preset: "progressive_30m",
        difficulty_tier: "progressive_30m",
        title: `${currentAcademy?.title || selectedGameId} · 30m Progressive Ramp`,
      });
      navigate(`/strategy/${encodeURIComponent(camp.campaign_id)}?game=${encodeURIComponent(selectedGameId)}&mode=progressive_30m`);
    } catch {
      navigate(`/strategy?game=${encodeURIComponent(selectedGameId)}&mode=progressive_30m`);
    } finally {
      setLaunching(false);
    }
  };

  const currentAcademy = academyByGame[selectedGameId];
  const currentRamp = rampByGame[selectedGameId];
  const chapters: any[] = currentAcademy?.chapters || [];
  const activeChapter = chapters[selectedChapterIdx] || chapters[0] || null;
  const phasesList: any[] = currentRamp?.phases ? Object.values(currentRamp.phases) : [];

  return (
    <main className="mx-auto w-full max-w-[1440px] px-4 pt-5 pb-20 sm:px-6 apple-fade-in">
      {/* ── Editorial Hero Header (Apple HIG Clarity, Deference, Depth) ── */}
      <section className="apple-glass-panel rounded-3xl p-6 sm:p-8">
        <div className="flex flex-wrap items-start justify-between gap-6">
          <div className="max-w-3xl space-y-2.5">
            <div className="inline-flex items-center gap-2 rounded-full border border-[#E5B84B]/40 bg-[#E5B84B]/12 px-3.5 py-1 text-xs font-semibold tracking-wide text-[#E5B84B]">
              <BookOpen className="h-3.5 w-3.5" />
              <span>NALANDA STRATEGIC CRUCIBLE · INTERACTIVE TUTORIAL ACADEMY</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[#F5F5F7]">
              {currentAcademy?.title || "6-Chapter Interactive Tutorial Academy & 30-Minute Progressive Ramp"}
            </h1>
            <p className="text-sm leading-relaxed text-[#F5F5F7]/75">
              {currentRamp?.subtitle ||
                "Master the topology, mathematical conservation laws, 3-mode schematic commands, and 4-phase progressive onboarding ramp before entering the Grandmaster Crucible."}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={() => navigate(`/strategy?game=${encodeURIComponent(selectedGameId)}`)}
              className="btn-ghost inline-flex items-center gap-2 rounded-2xl px-4 py-2.5 text-xs font-semibold text-[#F5F5F7] cursor-pointer"
            >
              <ArrowLeft className="h-4 w-4 text-[#0A84FF]" />
              <span>Return to Live Board</span>
            </button>

            <button
              type="button"
              onClick={() => void handleLaunchProgressiveCampaign()}
              disabled={launching}
              className="apple-btn-gold inline-flex items-center gap-2 rounded-2xl px-5 py-3 text-xs font-bold cursor-pointer"
            >
              {launching ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Play className="h-4 w-4 fill-current" />
              )}
              <span>Launch Campaign in Phase 1 Easy Ramp (progressive_30m)</span>
            </button>
          </div>
        </div>

        {/* ── 4-Game Segmented Switcher Tabs ── */}
        <div className="mt-6 grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-4">
          {STRATEGY_GAME_LIST.map((game) => {
            const active = game.game_id === selectedGameId;
            return (
              <button
                key={game.game_id}
                type="button"
                onClick={() => handleSelectGameTab(game.game_id)}
                className={`apple-glass-card flex flex-col justify-between rounded-2xl p-4 text-left transition cursor-pointer ${
                  active
                    ? "border-[#0A84FF] bg-[#0A84FF]/18 shadow-[0_0_28px_rgba(10,132,255,0.28)]"
                    : "hover:bg-white/5"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-[#E5B84B]">
                    <Dices className="h-3.5 w-3.5" style={{ color: game.accent_hex }} />
                    <span>Game {game.badge}</span>
                  </span>
                  {active && (
                    <span className="rounded-full bg-[#0A84FF]/25 px-2.5 py-0.5 text-[11px] font-semibold text-[#F5F5F7]">
                      Active Manual
                    </span>
                  )}
                </div>
                <div className="mt-2 text-sm font-bold text-[#F5F5F7]">{game.full_title}</div>
                <div className="mt-1 text-xs text-[#F5F5F7]/65">{game.domain_subtitle}</div>
              </button>
            );
          })}
        </div>
      </section>

      {/* ── 30-Minute 4-Phase Progressive Difficulty Ramp Timeline ── */}
      {phasesList.length > 0 && (
        <section className="mt-6 apple-glass-panel rounded-3xl p-6">
          <div className="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-white/10">
            <div className="flex items-center gap-2.5">
              <Clock className="h-5 w-5 text-[#E5B84B]" />
              <div>
                <h2 className="text-base font-bold text-[#F5F5F7]">
                  30-Minute Progressive Difficulty Ramp (`progressive_30m`)
                </h2>
                <p className="text-xs text-[#F5F5F7]/70">
                  Gradual complexity unlocking across 12 turns: starts with 0.35x shock variance &amp; zero fog, unlocking secondary levers at Turn 4 and adversarial counter-moves at Turn 7.
                </p>
              </div>
            </div>
            <span className="rounded-full border border-[#30D158]/40 bg-[#30D158]/15 px-3 py-1 font-mono text-xs font-semibold text-[#30D158]">
              Recommended First-Session Preset
            </span>
          </div>

          <div className="mt-4 grid grid-cols-1 gap-3.5 md:grid-cols-2 lg:grid-cols-4">
            {phasesList.map((ph: any) => {
              const damp = ph.complexity_dampeners || ph.full_tail_risk_regime_shocks || {};
              const gamma = damp.shock_multiplier_gamma ?? 1.0;
              const lk = damp.adversary_cognitive_depth_level_k ?? 0;
              return (
                <div
                  key={ph.phase_id}
                  onClick={() => setSandboxTurn(ph.turn_window?.[0] || 1)}
                  className={`apple-glass-card rounded-2xl p-4 cursor-pointer ${
                    sandboxPreview?.phase_index === ph.phase_index
                      ? "border-[#E5B84B] bg-[#E5B84B]/10"
                      : ""
                  }`}
                >
                  <div className="flex items-center justify-between text-xs font-mono">
                    <span className="font-bold text-[#E5B84B]">
                      PHASE {ph.phase_index} · {ph.time_window_minutes?.[0]}–{ph.time_window_minutes?.[1]} MIN
                    </span>
                    <span className="rounded-md bg-white/10 px-2 py-0.5 text-[#F5F5F7]">
                      Turns {ph.turn_window?.[0]}–{ph.turn_window?.[1]}
                    </span>
                  </div>
                  <h3 className="mt-2 text-sm font-bold text-[#F5F5F7] leading-snug">
                    {ph.phase_title}
                  </h3>
                  <div className="mt-3 flex flex-wrap gap-1.5 font-mono text-xs">
                    <span className="rounded-lg bg-[#0A84FF]/20 px-2 py-0.5 text-[#F5F5F7]">
                      Shock γ = {gamma}x
                    </span>
                    <span className="rounded-lg bg-white/10 px-2 py-0.5 text-[#F5F5F7]/85">
                      Rival L_{lk}
                    </span>
                    <span className="rounded-lg bg-white/10 px-2 py-0.5 text-[#30D158]">
                      {ph.phase_index <= 2 ? "Zero Fog" : "Partial Fog"}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* ── Main Two-Column Tutorial Academy Workspace ── */}
      {loading ? (
        <div className="mt-8 apple-glass-panel rounded-3xl p-12 text-center">
          <Loader2 className="mx-auto h-8 w-8 animate-spin text-[#0A84FF]" />
          <p className="mt-3 text-sm text-[#F5F5F7]/75">Loading 6-Chapter Tutorial Academy…</p>
        </div>
      ) : error ? (
        <div className="mt-8 apple-glass-panel rounded-3xl border border-rose-500/40 p-8 text-center">
          <AlertTriangle className="mx-auto h-8 w-8 text-rose-400" />
          <p className="mt-2 text-sm text-rose-200">{error}</p>
        </div>
      ) : (
        <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
          {/* Left Column (4 cols): 6 Progressive-Disclosure Chapter Tabs + Interactive Guided Coach Sandbox */}
          <aside className="space-y-6 lg:col-span-4">
            <div className="apple-glass-panel rounded-3xl p-5 space-y-2.5">
              <div className="px-1 text-xs font-bold uppercase tracking-wider text-[#E5B84B]">
                6-Chapter Progressive Curriculum
              </div>
              {chapters.map((ch: any, idx: number) => {
                const isSelected = idx === selectedChapterIdx;
                return (
                  <button
                    key={ch.chapter_id || idx}
                    type="button"
                    onClick={() => setSelectedChapterIdx(idx)}
                    className={`w-full flex items-center justify-between gap-3 rounded-2xl px-4 py-3 text-left transition cursor-pointer ${
                      isSelected
                        ? "apple-btn-blue font-semibold"
                        : "apple-glass-card text-[#F5F5F7]/80 hover:text-[#F5F5F7]"
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-black/30 font-mono text-xs font-bold text-[#E5B84B]">
                        {ch.chapter_number || idx + 1}
                      </span>
                      <span className="text-xs sm:text-sm leading-snug">{ch.title}</span>
                    </div>
                    <ChevronRight className="h-4 w-4 shrink-0 opacity-75" />
                  </button>
                );
              })}
            </div>

            {/* Interactive Lever & Guided Coach Sandbox Previewer */}
            <div className="apple-glass-panel rounded-3xl p-5 space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <FlaskConical className="h-4 w-4 text-[#0A84FF]" />
                  <h3 className="text-sm font-bold text-[#F5F5F7]">
                    Interactive Lever &amp; Coach Sandbox
                  </h3>
                </div>
                <span className="rounded-full bg-[#0A84FF]/20 px-2.5 py-0.5 font-mono text-[11px] font-semibold text-[#0A84FF]">
                  Live Causal Delta
                </span>
              </div>
              <p className="text-xs text-[#F5F5F7]/70">
                Test how Phase 1–4 shock dampening (γ) and card impulses affect your T+1 White Prediction Cube lock.
              </p>

              <div className="grid grid-cols-2 gap-2.5 text-xs">
                <div>
                  <label className="block text-[#F5F5F7]/70 mb-1">Turn (Phase)</label>
                  <select
                    value={sandboxTurn}
                    onChange={(e) => setSandboxTurn(Number(e.target.value))}
                    className="w-full rounded-xl border border-white/15 bg-[#0B0C10] px-2.5 py-2 text-[#F5F5F7]"
                  >
                    <option value={1}>Turn 1 (Phase 1 · 0.35x)</option>
                    <option value={4}>Turn 4 (Phase 2 · 0.65x)</option>
                    <option value={7}>Turn 7 (Phase 3 · 0.85x)</option>
                    <option value={10}>Turn 10 (Phase 4 · 1.00x)</option>
                  </select>
                </div>
                <div>
                  <label className="block text-[#F5F5F7]/70 mb-1">Target Node</label>
                  <input
                    type="text"
                    value={sandboxNode}
                    onChange={(e) => setSandboxNode(e.target.value)}
                    className="w-full rounded-xl border border-white/15 bg-[#0B0C10] px-2.5 py-2 font-mono text-[#F5F5F7]"
                  />
                </div>
                <div>
                  <label className="block text-[#F5F5F7]/70 mb-1">Start Stock Q(t)</label>
                  <input
                    type="number"
                    min={0}
                    max={9}
                    value={sandboxQt}
                    onChange={(e) => setSandboxQt(Number(e.target.value))}
                    className="w-full rounded-xl border border-white/15 bg-[#0B0C10] px-2.5 py-2 font-mono text-[#F5F5F7]"
                  />
                </div>
                <div>
                  <label className="block text-[#F5F5F7]/70 mb-1">Card Impulse Δ(T+0)</label>
                  <input
                    type="number"
                    min={-4}
                    max={5}
                    value={sandboxDt0}
                    onChange={(e) => setSandboxDt0(Number(e.target.value))}
                    className="w-full rounded-xl border border-white/15 bg-[#0B0C10] px-2.5 py-2 font-mono text-[#F5F5F7]"
                  />
                </div>
                <div>
                  <label className="block text-[#F5F5F7]/70 mb-1">Wheel Queue Δ(T+1)</label>
                  <input
                    type="number"
                    min={-4}
                    max={5}
                    value={sandboxDt1}
                    onChange={(e) => setSandboxDt1(Number(e.target.value))}
                    className="w-full rounded-xl border border-white/15 bg-[#0B0C10] px-2.5 py-2 font-mono text-[#F5F5F7]"
                  />
                </div>
                <div>
                  <label className="block text-[#F5F5F7]/70 mb-1">Conduit Flow Δ_D1</label>
                  <input
                    type="number"
                    min={-3}
                    max={3}
                    value={sandboxDflow}
                    onChange={(e) => setSandboxDflow(Number(e.target.value))}
                    className="w-full rounded-xl border border-white/15 bg-[#0B0C10] px-2.5 py-2 font-mono text-[#F5F5F7]"
                  />
                </div>
              </div>

              {sandboxPreview && (
                <div className="rounded-2xl border border-[#E5B84B]/40 bg-[#0B0C10]/90 p-3.5 space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-[#E5B84B]">
                      {sandboxPreview.phase_title.split("(")[0]}
                    </span>
                    <span className="font-mono font-bold text-[#30D158]">
                      T+1 Lock = {sandboxPreview.projected_value_t1}
                    </span>
                  </div>
                  <p className="font-mono text-xs leading-relaxed text-[#F5F5F7]/90">
                    {sandboxPreview.rendered_coach_banner}
                  </p>
                </div>
              )}
            </div>
          </aside>

          {/* Right Column (8 cols): Active Chapter Full-Page Apple Editorial View */}
          <section className="lg:col-span-8">
            {activeChapter && (
              <div key={activeChapter.chapter_id} className="apple-glass-panel rounded-3xl p-6 sm:p-8 space-y-6 apple-fade-in">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 pb-4">
                  <div>
                    <span className="font-mono text-xs font-bold uppercase tracking-wider text-[#0A84FF]">
                      CHAPTER {activeChapter.chapter_number} OF {chapters.length}
                    </span>
                    <h2 className="mt-1 text-xl sm:text-2xl font-bold text-[#F5F5F7]">
                      {activeChapter.title}
                    </h2>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      disabled={selectedChapterIdx === 0}
                      onClick={() => setSelectedChapterIdx((i) => Math.max(0, i - 1))}
                      className="btn-ghost rounded-xl px-3 py-1.5 text-xs disabled:opacity-40 cursor-pointer"
                    >
                      Previous
                    </button>
                    <button
                      type="button"
                      disabled={selectedChapterIdx >= chapters.length - 1}
                      onClick={() => setSelectedChapterIdx((i) => Math.min(chapters.length - 1, i + 1))}
                      className="apple-btn-blue rounded-xl px-3.5 py-1.5 text-xs font-semibold disabled:opacity-40 cursor-pointer"
                    >
                      Next Chapter
                    </button>
                  </div>
                </div>

                {/* Chapter 1: Strategic Premise, Epigraph & Win/Loss Invariants */}
                {activeChapter.strategic_premise && (
                  <div className="space-y-4">
                    {activeChapter.epigraph && (
                      <blockquote className="rounded-2xl border-l-4 border-[#E5B84B] bg-[#0B0C10]/70 px-4 py-3 text-xs italic text-[#F5F5F7]/80">
                        {activeChapter.epigraph}
                      </blockquote>
                    )}
                    <div className="apple-glass-card rounded-2xl p-5 space-y-2">
                      <h3 className="text-sm font-bold uppercase tracking-wider text-[#E5B84B]">
                        Strategic Premise &amp; Epistemic Crucible
                      </h3>
                      <p className="text-sm leading-relaxed text-[#F5F5F7]/90">
                        {activeChapter.strategic_premise}
                      </p>
                    </div>
                    {activeChapter.win_invariants && (
                      <div className="space-y-2.5">
                        <h3 className="text-xs font-bold uppercase tracking-wider text-[#30D158]">
                          Victory Invariants &amp; Quantitative Thresholds
                        </h3>
                        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
                          {activeChapter.win_invariants.map((inv: any) => (
                            <div key={inv.invariant_id} className="apple-glass-card rounded-2xl p-4 space-y-1.5 border border-[#30D158]/30">
                              <div className="text-xs font-bold text-[#30D158]">{inv.label}</div>
                              <pre className="overflow-x-auto rounded-xl bg-[#0B0C10]/90 p-2 font-mono text-[11px] text-[#E5B84B]">
                                {inv.mathematical_condition}
                              </pre>
                              <p className="text-xs leading-relaxed text-[#F5F5F7]/85">{inv.operational_meaning}</p>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                    {activeChapter.loss_invariants && (
                      <div className="space-y-2.5">
                        <h3 className="text-xs font-bold uppercase tracking-wider text-rose-400">
                          Collapse &amp; Failure Invariants
                        </h3>
                        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
                          {activeChapter.loss_invariants.map((inv: any) => (
                            <div key={inv.invariant_id} className="apple-glass-card rounded-2xl p-4 space-y-1.5 border border-rose-500/30">
                              <div className="text-xs font-bold text-rose-300">{inv.label}</div>
                              <pre className="overflow-x-auto rounded-xl bg-[#0B0C10]/90 p-2 font-mono text-[11px] text-rose-200">
                                {inv.mathematical_condition}
                              </pre>
                              <p className="text-xs leading-relaxed text-[#F5F5F7]/85">{inv.operational_meaning}</p>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {activeChapter.ascii_schematic_diagram && (
                      <details className="apple-disclosure-drawer p-4" open>
                        <summary className="cursor-pointer text-xs font-bold uppercase tracking-wider text-[#0A84FF]">
                          Topology &amp; Conduit Architecture Schematic (Click to Toggle)
                        </summary>
                        <pre className="mt-3 overflow-x-auto rounded-2xl bg-[#0B0C10] p-4 font-mono text-xs leading-relaxed text-[#F5F5F7]/90">
                          {activeChapter.ascii_schematic_diagram}
                        </pre>
                      </details>
                    )}

                    {activeChapter.victory_and_defeat_conditions && (
                      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                        {Object.entries(activeChapter.victory_and_defeat_conditions).map(([k, v]) => (
                          <div key={k} className="apple-glass-card rounded-2xl p-4 space-y-1.5">
                            <div className="font-mono text-xs font-bold uppercase text-[#E5B84B]">
                              {k.replace(/_/g, " ")}
                            </div>
                            <p className="text-xs leading-relaxed text-[#F5F5F7]/85">{String(v)}</p>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Chapter 2: State Vector & Concrete Mathematical Laws */}
                {activeChapter.state_vector_definition && (
                  <div className="space-y-5">
                    <div className="apple-glass-card rounded-2xl p-5 space-y-3">
                      <h3 className="text-sm font-bold uppercase tracking-wider text-[#E5B84B]">
                        Formal State-Vector Tuple
                      </h3>
                      <pre className="overflow-x-auto rounded-2xl bg-[#0B0C10] p-3.5 font-mono text-xs text-[#0A84FF]">
                        {activeChapter.state_vector_definition.latex_state_tuple}
                      </pre>
                      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                        {(activeChapter.state_vector_definition.components || []).map((comp: any, cIdx: number) => (
                          <div key={cIdx} className="rounded-2xl bg-[#0B0C10]/75 p-3.5 border border-white/10 space-y-1">
                            <div className="font-mono text-xs font-bold text-[#E5B84B]">{comp.symbol}</div>
                            <div className="font-mono text-[11px] text-[#0A84FF]">{comp.domain}</div>
                            <p className="text-xs text-[#F5F5F7]/85">{comp.description}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                    {activeChapter.governing_equations && (
                      <div className="space-y-3">
                        <h3 className="text-sm font-bold uppercase tracking-wider text-[#30D158]">
                          Concrete Mathematical Conservation &amp; Transition Laws
                        </h3>
                        {activeChapter.governing_equations.map((eq: any, eIdx: number) => (
                          <div key={eIdx} className="apple-glass-card rounded-2xl p-4 space-y-2">
                            <div className="font-mono text-xs font-bold text-[#E5B84B]">{eq.stage}</div>
                            <pre className="overflow-x-auto rounded-xl bg-[#0B0C10] p-3 font-mono text-xs text-[#30D158]">
                              {eq.latex}
                            </pre>
                            <p className="text-xs leading-relaxed text-[#F5F5F7]/85">{eq.explanation || eq.interpretation}</p>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Chapter 3: 30-Minute Progressive Ramp Roadmap Table */}
                {activeChapter.roadmap_table && (
                  <div className="space-y-3">
                    <h3 className="text-sm font-bold uppercase tracking-wider text-[#E5B84B]">
                      30-Minute Progressive Difficulty Ramp Roadmap
                    </h3>
                    {activeChapter.roadmap_table.map((row: any, rIdx: number) => (
                      <div key={rIdx} className="apple-glass-card rounded-2xl p-4 space-y-2">
                        <div className="font-mono text-xs font-bold text-[#0A84FF]">{row.phase}</div>
                        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 text-xs">
                          <div className="rounded-xl bg-black/30 p-2.5">
                            <span className="text-[#F5F5F7]/60">Active Levers: </span>
                            <strong className="text-[#F5F5F7]">{row.active_levers}</strong>
                          </div>
                          <div className="rounded-xl bg-black/30 p-2.5">
                            <span className="text-[#F5F5F7]/60">Shock &amp; Fog: </span>
                            <strong className="text-[#E5B84B]">{row.shock_and_fog}</strong>
                          </div>
                        </div>
                        <p className="text-xs text-[#30D158]">
                          <strong>Milestone: </strong>{row.pedagogical_milestone}
                        </p>
                      </div>
                    ))}
                  </div>
                )}

                {/* Chapter 2 Legacy: Anatomy of the Board (Nodes, Conduits, Cubes, Rivals) */}
                {activeChapter.nodes_table && (
                  <div className="space-y-5">
                    <div className="space-y-2.5">
                      <h3 className="text-sm font-bold uppercase tracking-wider text-[#E5B84B]">
                        Board Nodes &amp; Structural Roles
                      </h3>
                      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                        {activeChapter.nodes_table.map((n: any) => (
                          <div key={n.node_id} className="apple-glass-card rounded-2xl p-4 space-y-1">
                            <div className="flex items-center justify-between">
                              <span className="font-mono text-sm font-bold text-[#F5F5F7]">
                                {n.node_id} · {n.name}
                              </span>
                              <span className="rounded-md bg-white/10 px-2 py-0.5 font-mono text-[11px] text-[#E5B84B]">
                                {n.shape}
                              </span>
                            </div>
                            <p className="text-xs text-[#F5F5F7]/80">{n.strategic_role}</p>
                            {n.initial_cubes && (
                              <div className="pt-1 font-mono text-[11px] text-[#0A84FF]">
                                Init: {JSON.stringify(n.initial_cubes)}
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>

                    {activeChapter.cube_suits_table && (
                      <div className="space-y-2.5">
                        <h3 className="text-sm font-bold uppercase tracking-wider text-[#E5B84B]">
                          4 Resource Cube Suits &amp; Conservation Semantics
                        </h3>
                        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                          {activeChapter.cube_suits_table.map((c: any) => (
                            <div key={c.suit} className="apple-glass-card rounded-2xl p-4 space-y-1">
                              <div className="font-mono text-xs font-bold text-[#E5B84B]">
                                {c.suit} — {c.domain_name}
                              </div>
                              <p className="text-xs leading-relaxed text-[#F5F5F7]/85">{c.physical_meaning}</p>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {activeChapter.rival_polyhedra_table && (
                      <details className="apple-disclosure-drawer p-4" open>
                        <summary className="cursor-pointer text-xs font-bold uppercase tracking-wider text-[#0A84FF]">
                          3 Rival Faction Polyhedra &amp; Level-k Signatures
                        </summary>
                        <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-3">
                          {activeChapter.rival_polyhedra_table.map((r: any) => (
                            <div key={r.faction_id} className="rounded-2xl bg-[#0B0C10]/80 p-3.5 border border-white/10 space-y-1">
                              <div className="font-mono text-xs font-bold text-[#E5B84B]">
                                {r.name} ({r.polyhedron})
                              </div>
                              <div className="text-[11px] text-[#0A84FF]">
                                Preferred: {r.preferred_posture} · Home: {(r.home_nodes || []).join(", ")}
                              </div>
                              <p className="text-xs text-[#F5F5F7]/80">{r.strategic_signature}</p>
                            </div>
                          ))}
                        </div>
                      </details>
                    )}
                  </div>
                )}

                {/* Chapter 3: The 2-Phase Turn Loop */}
                {activeChapter.phase_1_ex_ante_model_lock && (
                  <div className="space-y-5">
                    <div className="apple-glass-card rounded-2xl p-5 space-y-3">
                      <h3 className="text-base font-bold text-[#E5B84B]">
                        Step 1 · Ex-Ante Causal Hypothesis &amp; Falsifier Lock
                      </h3>
                      <p className="text-xs leading-relaxed text-[#F5F5F7]/85">
                        {activeChapter.phase_1_ex_ante_model_lock.purpose}
                      </p>
                      <div className="space-y-2">
                        {(activeChapter.phase_1_ex_ante_model_lock.tray_components || []).map((tc: any, i: number) => (
                          <div key={i} className="rounded-xl bg-[#0B0C10]/70 p-3 border border-white/10">
                            <div className="font-mono text-xs font-bold text-[#0A84FF]">{tc.slot}</div>
                            <p className="mt-1 text-xs text-[#F5F5F7]/85">{tc.rule}</p>
                          </div>
                        ))}
                      </div>
                    </div>

                    {activeChapter.phase_2_command_commit && (
                      <div className="apple-glass-card rounded-2xl p-5 space-y-3">
                        <h3 className="text-base font-bold text-[#30D158]">
                          Step 2 · 3-Mode Schematic Command Execution
                        </h3>
                        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
                          {(activeChapter.phase_2_command_commit.execution_modes || []).map((em: any) => (
                            <div key={em.mode} className="rounded-xl bg-[#0B0C10]/70 p-3.5 border border-white/10 space-y-1.5">
                              <div className="font-mono text-xs font-bold text-[#E5B84B]">{em.mode}</div>
                              <p className="text-xs text-[#F5F5F7]/85">{em.mechanic}</p>
                              <p className="text-[11px] text-[#0A84FF]">{em.when_to_use}</p>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {/* Chapter 4: Guided 4-Turn Interactive Walkthrough */}
                {activeChapter.turns && (
                  <div className="space-y-4">
                    <div className="flex flex-wrap items-center gap-2">
                      {activeChapter.turns.map((tObj: any, tIdx: number) => (
                        <button
                          key={tObj.turn_number || tIdx}
                          type="button"
                          onClick={() => setSelectedTurnWalkthroughIdx(tIdx)}
                          className={`rounded-xl px-4 py-2 font-mono text-xs font-bold transition cursor-pointer ${
                            selectedTurnWalkthroughIdx === tIdx
                              ? "apple-btn-gold"
                              : "apple-glass-card text-[#F5F5F7]/80"
                          }`}
                        >
                          Turn {tObj.turn_number} Walkthrough
                        </button>
                      ))}
                    </div>

                    {(() => {
                      const turnObj = activeChapter.turns[selectedTurnWalkthroughIdx] || activeChapter.turns[0];
                      if (!turnObj) return null;
                      return (
                        <div className="apple-glass-card rounded-2xl p-5 space-y-4 apple-fade-in">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="rounded-full bg-[#E5B84B]/20 px-3 py-1 font-mono text-xs font-bold text-[#E5B84B]">
                              {turnObj.phase_badge}
                            </span>
                            <span className="font-mono text-xs text-[#0A84FF]">
                              Turn {turnObj.turn_number} of 4
                            </span>
                          </div>
                          <p className="text-xs leading-relaxed text-[#F5F5F7]/90">
                            {turnObj.initial_state_snapshot}
                          </p>
                          <div className="rounded-xl bg-[#0B0C10]/80 p-3.5 border border-[#0A84FF]/30">
                            <div className="font-mono text-xs font-bold text-[#0A84FF]">
                              Committed Command Action
                            </div>
                            <p className="mt-1 text-xs font-semibold text-[#F5F5F7]">
                              {turnObj.committed_action}
                            </p>
                          </div>
                          <div className="space-y-2">
                            <div className="font-mono text-xs font-bold uppercase text-[#30D158]">
                              Step-by-Step Numerical Resolution
                            </div>
                            {(turnObj.numerical_resolution || []).map((stepStr: string, sIdx: number) => (
                              <div key={sIdx} className="rounded-xl bg-black/30 p-3 text-xs leading-relaxed text-[#F5F5F7]/85 border border-white/5">
                                {stepStr}
                              </div>
                            ))}
                          </div>
                        </div>
                      );
                    })()}
                  </div>
                )}

                {/* Chapter 5: Lever & Card Synergy Matrix */}
                {activeChapter.synergy_matrix && (
                  <div className="space-y-3">
                    {activeChapter.synergy_matrix.map((syn: any) => (
                      <div key={syn.combination_id} className="apple-glass-card rounded-2xl p-4 space-y-2">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="font-mono text-xs font-bold text-[#E5B84B]">
                            {syn.combination_id} · {syn.active_axiom_synergy}
                          </span>
                        </div>
                        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 text-xs">
                          <div className="rounded-xl bg-black/30 p-2.5">
                            <span className="text-[#F5F5F7]/60">Primary Lever: </span>
                            <strong className="text-[#F5F5F7]">{syn.primary_card_or_lever}</strong>
                          </div>
                          <div className="rounded-xl bg-black/30 p-2.5">
                            <span className="text-[#F5F5F7]/60">Partner Lever: </span>
                            <strong className="text-[#0A84FF]">{syn.partner_card_or_lever}</strong>
                          </div>
                        </div>
                        <p className="text-xs leading-relaxed text-[#30D158]">
                          <strong>Net Yield:</strong> {syn.net_quantitative_yield}
                        </p>
                      </div>
                    ))}
                  </div>
                )}

                {/* Chapter 6: Grandmaster Failure Traps & Viva Voce Defense Prep */}
                {activeChapter.failure_traps && (
                  <div className="space-y-5">
                    <div className="space-y-3">
                      <h3 className="text-sm font-bold uppercase tracking-wider text-rose-400">
                        Classic Non-Ergodic Failure Traps
                      </h3>
                      {activeChapter.failure_traps.map((trap: any) => (
                        <div key={trap.trap_number} className="apple-glass-card rounded-2xl border-rose-500/30 p-4 space-y-2">
                          <div className="text-sm font-bold text-rose-300">
                            Trap #{trap.trap_number}: {trap.trap_name}
                          </div>
                          <p className="text-xs leading-relaxed text-[#F5F5F7]/85">
                            <strong>Mechanism:</strong> {trap.mechanism}
                          </p>
                          <p className="text-xs leading-relaxed text-[#30D158]">
                            <strong>Countermeasure:</strong> {trap.countermeasure}
                          </p>
                        </div>
                      ))}
                    </div>

                    {activeChapter.viva_voce_defense_prep && (
                      <div className="space-y-3">
                        <h3 className="text-sm font-bold uppercase tracking-wider text-[#E5B84B]">
                          Sabha Viva Voce Examiner Prompts &amp; Model Defenses
                        </h3>
                        {activeChapter.viva_voce_defense_prep.map((vp: any) => (
                          <details key={vp.question_id} className="apple-disclosure-drawer p-4" open>
                            <summary className="cursor-pointer text-xs font-bold text-[#0A84FF]">
                              {vp.question_id}: {vp.examiner_prompt}
                            </summary>
                            <p className="mt-3 text-xs leading-relaxed text-[#F5F5F7]/90 border-t border-white/10 pt-3">
                              {vp.model_defense_answer}
                            </p>
                          </details>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}
          </section>
        </div>
      )}
    </main>
  );
}

export default StrategyTutorialPage;
