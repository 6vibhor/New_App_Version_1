import { ChangeEvent, FormEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  Award,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  ChevronUp,
  Compass,
  ExternalLink,
  Eye,
  FileText,
  Flame,
  Gauge,
  Layers,
  Loader2,
  Lock,
  MessageSquare,
  Plus,
  Send,
  ShieldAlert,
  Sparkles,
  Square,
  Target,
  FolderOpen as Upload,
  X,
} from "lucide-react";
import {
  analyzeMasterConundrumAnswer,
  fetchMasterConundrumCatalog,
  fetchMasterConundrumSession,
  runMasterThesisForge,
  startMasterConundrumSession,
  stopAndUploadMasterThesis,
  submitMasterConundrumTurn,
  submitMasterVivaDefense,
} from "../api/client";
import type {
  CodexTaxonomyNode,
  MasterAnswerAnalysis5Part,
  MasterConundrumCatalogItem,
  MasterConundrumSessionView,
  MasterLockedPillar,
  MasterThesisForgeResult,
} from "../api/types";
import { KrishnaResponse } from "../components/KrishnaResponse";
import { MarkdownMath } from "../components/MarkdownMath";

export function MasterConundrumPage() {
  const { sessionId } = useParams<{ sessionId?: string }>();
  const navigate = useNavigate();

  const [catalog, setCatalog] = useState<MasterConundrumCatalogItem[]>([]);
  const [codexCatalog, setCodexCatalog] = useState<CodexTaxonomyNode[]>([]);
  const [selectedConundrumId, setSelectedConundrumId] = useState<string>("CON-2026-XBOX-001");
  const [customTitle, setCustomTitle] = useState<string>("");
  const [customPrompt, setCustomPrompt] = useState<string>("");
  const [customAngle, setCustomAngle] = useState<string>("");
  const [showCodexPreview, setShowCodexPreview] = useState<boolean>(false);

  const [view, setView] = useState<MasterConundrumSessionView | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [sending, setSending] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Apple HIG Progressive Disclosure Drawers
  // 1. 70/30 Collision Pack Reader Drawer
  const [showCollisionPackDrawer, setShowCollisionPackDrawer] = useState<boolean>(false);
  const [expandFullCollisionPack, setExpandFullCollisionPack] = useState<boolean>(false);
  const [collisionPackTab, setCollisionPackTab] = useState<"pack" | "pointers" | "sources">("pack");

  // 2. 3-Stage Thesis Forge & Popperian Critique Drawer
  const [showThesisForgeDrawer, setShowThesisForgeDrawer] = useState<boolean>(false);
  const [thesisForgeTab, setThesisForgeTab] = useState<
    "stage1_generation" | "stage2_analysis" | "stage3_critique" | "upload_submit"
  >("stage1_generation");
  const [thesisForgeResult, setThesisForgeResult] = useState<MasterThesisForgeResult | null>(null);
  const [runningThesisForge, setRunningThesisForge] = useState<boolean>(false);

  // 3. 12-Axis Epistemic Phase-Space Radar & Pillars Drawer (hidden behind clean toggle pill)
  const [showPhaseSpaceRadarDrawer, setShowPhaseSpaceRadarDrawer] = useState<boolean>(false);
  const [radarDrawerTab, setRadarDrawerTab] = useState<"radar" | "pillars" | "bricks" | "codex">("radar");

  // Per-Turn Expandable "Answer Analysis & Assumption Breakdown" dropdown pills
  const [expandedTurnAnalyses, setExpandedTurnAnalyses] = useState<Record<number, boolean>>({});
  const [turnAnalysesByIndex, setTurnAnalysesByIndex] = useState<
    Record<number, MasterAnswerAnalysis5Part>
  >({});
  const [analyzingTurnIndex, setAnalyzingTurnIndex] = useState<number | null>(null);

  // Center Pane Socratic Dialogue Stream input
  const [turnInput, setTurnInput] = useState<string>("");
  const [prunedNoteInput, setPrunedNoteInput] = useState<string>("");
  const [showPrunedInput, setShowPrunedInput] = useState<boolean>(false);

  // Thesis Upload / Submission State
  const [thesisDraft, setThesisDraft] = useState<string>("");
  const [thesisFilename, setThesisFilename] = useState<string>("master_thesis.md");
  const [falsifierDraft, setFalsifierDraft] = useState<string>("");

  // Viva Voce Defense input
  const [vivaRebuttalInput, setVivaRebuttalInput] = useState<string>("");

  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetchMasterConundrumCatalog()
      .then((res) => {
        setCatalog(res.conundrums || []);
        setCodexCatalog(res.codex_taxonomy || []);
        if (res.conundrums && res.conundrums.length > 0 && !selectedConundrumId) {
          setSelectedConundrumId(res.conundrums[0].conundrum_id);
        }
      })
      .catch((err) => {
        setErrorMsg(
          err instanceof Error ? err.message : "Failed to load Master Conundrum catalog.",
        );
      });
  }, [selectedConundrumId]);

  const loadSession = useCallback(async (sid: string) => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const s = await fetchMasterConundrumSession(sid);
      setView(s);
    } catch (err) {
      setErrorMsg(
        err instanceof Error ? err.message : "Failed to load Master Conundrum session.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (sessionId) {
      void loadSession(sessionId);
    }
  }, [sessionId, loadSession]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [view?.turns?.length, view?.viva_rounds?.length]);

  const handleLaunchConundrum = async (cid?: string) => {
    if (sending) return;
    setSending(true);
    setErrorMsg(null);
    try {
      const s = await startMasterConundrumSession({
        conundrum_id: cid || (customPrompt.trim() ? undefined : selectedConundrumId),
        custom_title: customTitle.trim() || undefined,
        custom_prompt: customPrompt.trim() || undefined,
        custom_angle: customAngle.trim() || undefined,
      });
      setView(s);
      setTurnAnalysesByIndex({});
      setExpandedTurnAnalyses({});
      setThesisForgeResult(null);
      navigate(`/master-conundrum/${encodeURIComponent(s.session_id)}`);
    } catch (err) {
      setErrorMsg(
        err instanceof Error ? err.message : "Failed to start Master Conundrum session.",
      );
    } finally {
      setSending(false);
    }
  };

  const handleToggleTurnAnalysis = async (turnIndex: number, rawText: string) => {
    if (!view) return;
    const isCurrentlyOpen = Boolean(expandedTurnAnalyses[turnIndex]);
    if (isCurrentlyOpen) {
      setExpandedTurnAnalyses((prev) => ({ ...prev, [turnIndex]: false }));
      return;
    }

    setExpandedTurnAnalyses((prev) => ({ ...prev, [turnIndex]: true }));
    if (turnAnalysesByIndex[turnIndex]) {
      return;
    }

    setAnalyzingTurnIndex(turnIndex);
    try {
      const res = await analyzeMasterConundrumAnswer(view.session_id, {
        message: rawText,
        turn_index: turnIndex,
      });
      setTurnAnalysesByIndex((prev) => ({ ...prev, [turnIndex]: res }));
    } catch (err) {
      setErrorMsg(
        err instanceof Error ? err.message : "Failed to analyze turn response.",
      );
    } finally {
      setAnalyzingTurnIndex(null);
    }
  };

  const handleRunThesisForgeAudit = async () => {
    if (!view || runningThesisForge) return;
    setRunningThesisForge(true);
    setErrorMsg(null);
    try {
      const res = await runMasterThesisForge(view.session_id, {
        thesis_markdown: thesisDraft.trim() || undefined,
        falsifier_statement: falsifierDraft.trim() || undefined,
        locked_pillars: view.locked_pillars,
        thesis_bricks: view.thesis_bricks,
        persist_updates: true,
      });
      setThesisForgeResult(res);
      if (!thesisDraft.trim() && res.synthesized_thesis_markdown) {
        setThesisDraft(res.synthesized_thesis_markdown);
      }
      if (!falsifierDraft.trim() && res.falsifier_statement) {
        setFalsifierDraft(res.falsifier_statement);
      }
    } catch (err) {
      setErrorMsg(
        err instanceof Error ? err.message : "Failed to execute 3-Stage Thesis Forge.",
      );
    } finally {
      setRunningThesisForge(false);
    }
  };

  const handleSendInquiryTurn = async (e?: FormEvent) => {
    e?.preventDefault();
    if (!view || sending || !turnInput.trim()) return;
    const msgToSend = turnInput.trim();
    setSending(true);
    setErrorMsg(null);
    try {
      const updated = await submitMasterConundrumTurn(view.session_id, {
        message: msgToSend,
        locked_pillars: view.locked_pillars,
        thesis_bricks: view.thesis_bricks,
        pruned_branch_note: prunedNoteInput.trim() || undefined,
      });
      setView(updated);
      setTurnInput("");
      setPrunedNoteInput("");
      setShowPrunedInput(false);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to process turn.");
    } finally {
      setSending(false);
    }
  };

  const handleFileUpload = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setThesisFilename(file.name);
    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result === "string") {
        setThesisDraft(reader.result);
      }
    };
    reader.readAsText(file);
  };

  const handleAutoCompileThesisFromBricks = () => {
    if (!view) return;
    const lockedPillarsMd = view.locked_pillars
      .filter((p) => p.locked || p.mechanism_claim)
      .map(
        (p) =>
          `### ${p.title} (${p.codex_node_id || "SYS-01"})\n- **Mechanism:** ${p.mechanism_claim}\n- **Empirical Anchor:** ${p.empirical_anchor}\n- **Falsifier:** ${p.falsifier}`,
      )
      .join("\n\n");
    const lockedBricksMd = view.thesis_bricks
      .filter((b) => b.content.trim())
      .map((b) => `- **${b.label}:** ${b.content}`)
      .join("\n");
    const compiled =
      `# Master Thesis: ${view.title}\n\n` +
      `## I. Executive 4-Pillar Causal Architecture\n` +
      (lockedPillarsMd ||
        "- Pillar 1: Primary structural driver isolated from 70/30 Knowledge Pack telemetry.\n") +
      `\n\n## II. Synthesized Codex Thesis Bricks\n` +
      (lockedBricksMd ||
        "- Core ontological and dynamic stock-flow commitments verified across inquiry turns.\n") +
      `\n\n## III. 4-Part Popperian Hard Falsifier\n` +
      (falsifierDraft ||
        "If the primary outcome metric deviates by >25% over an 8-quarter post-shock window without the mediating variable shifting, the model is falsified.");
    setThesisDraft(compiled);
  };

  const handleStopAndSubmitThesis = async (e?: FormEvent) => {
    e?.preventDefault();
    if (!view || sending) return;
    const finalMd = thesisDraft.trim();
    if (finalMd.length < 20) {
      setErrorMsg(
        "Please upload a .md/.txt thesis file or enter at least 20 characters of thesis prose.",
      );
      return;
    }
    setSending(true);
    setErrorMsg(null);
    try {
      const updated = await stopAndUploadMasterThesis(view.session_id, {
        thesis_markdown: finalMd,
        filename: thesisFilename || "master_thesis.md",
        falsifier_statement: falsifierDraft.trim(),
        locked_pillars: view.locked_pillars,
        thesis_bricks: view.thesis_bricks,
      });
      setView(updated);
      setShowThesisForgeDrawer(false);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to submit thesis.");
    } finally {
      setSending(false);
    }
  };

  const activeVivaRound = useMemo(() => {
    if (!view?.viva_rounds?.length) return null;
    return (
      view.viva_rounds.find((r) => r.verdict === "active") ||
      view.viva_rounds.find((r) => r.verdict === "queued" || r.verdict === "pending") ||
      null
    );
  }, [view]);

  const handleSendVivaRebuttal = async (finalizeNow = false) => {
    if (!view || sending || !vivaRebuttalInput.trim()) return;
    setSending(true);
    setErrorMsg(null);
    try {
      const updated = await submitMasterVivaDefense(view.session_id, {
        rebuttal_message: vivaRebuttalInput.trim(),
        round_code: activeVivaRound?.round_code,
        finalize_now: finalizeNow,
      });
      setView(updated);
      setVivaRebuttalInput("");
    } catch (err) {
      setErrorMsg(
        err instanceof Error ? err.message : "Failed to submit Viva Voce rebuttal.",
      );
    } finally {
      setSending(false);
    }
  };

  const handleUpdatePillarField = (
    slot: number,
    field: keyof MasterLockedPillar,
    value: string | boolean,
  ) => {
    if (!view) return;
    const nextPillars = view.locked_pillars.map((p) =>
      p.slot === slot ? { ...p, [field]: value } : p,
    );
    setView({ ...view, locked_pillars: nextPillars });
  };

  const lockedPillarsCount = useMemo(
    () => (view?.locked_pillars || []).filter((p) => p.locked).length,
    [view?.locked_pillars],
  );
  const lockedBricksCount = useMemo(
    () => (view?.thesis_bricks || []).filter((b) => b.status === "locked").length,
    [view?.thesis_bricks],
  );

  return (
    <div className="mx-auto max-w-[1480px] space-y-4 px-4 py-4 sm:px-6">
      {/* Apple HIG Cupertino Translucent Header Bar */}
      <div className="cupertino-glass rounded-2xl p-4 sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2 text-xs uppercase tracking-[0.20em] text-[#E5B84B] font-semibold">
              <Flame className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Track 6 · Master Guiding-Hand Conundrum &amp; 5-Round Viva Voce</span>
              <span className="pill pill-teal text-[11px] normal-case tracking-normal">
                Unbounded 1..200+ Turns · O(1) 5-Turn Compaction
              </span>
            </div>
            <h2 className="text-xl font-bold tracking-tight text-[#F5F5F7] sm:text-2xl">
              {view ? view.title : "Master Conundrum & Viva Voce Disputation Studio"}
            </h2>
          </div>

          {/* Progressive Disclosure Pill Controls when a session is active */}
          {view && (
            <div className="flex flex-wrap items-center gap-2">
              {/* Toggle Pill 1: 70/30 Collision Pack Reader */}
              <button
                type="button"
                onClick={() => setShowCollisionPackDrawer((v) => !v)}
                aria-expanded={showCollisionPackDrawer}
                className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold transition cursor-pointer ${
                  showCollisionPackDrawer
                    ? "nav-active text-[#F5F5F7]"
                    : "btn-ghost text-[#F5F5F7]/85"
                }`}
              >
                <BookOpen className="h-3.5 w-3.5 text-[#E5B84B]" />
                <span>70/30 Collision Pack Reader</span>
                <span className="pill pill-amber text-[10px] px-1.5 py-0">
                  {view.open_box_sources.length} Sources
                </span>
              </button>

              {/* Toggle Pill 2: 3-Stage Thesis Forge & Popperian Critique Drawer */}
              <button
                type="button"
                onClick={() => {
                  const nextOpen = !showThesisForgeDrawer;
                  setShowThesisForgeDrawer(nextOpen);
                  if (nextOpen && !thesisDraft.trim()) {
                    handleAutoCompileThesisFromBricks();
                  }
                  if (nextOpen && !thesisForgeResult && !runningThesisForge) {
                    void handleRunThesisForgeAudit();
                  }
                }}
                aria-expanded={showThesisForgeDrawer}
                className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold transition cursor-pointer ${
                  showThesisForgeDrawer
                    ? "nav-active text-[#F5F5F7]"
                    : "btn-ghost-gold text-[#F3D47C]"
                }`}
              >
                <Sparkles className="h-3.5 w-3.5 text-[#E5B84B]" />
                <span>3-Stage Thesis Forge &amp; Critique</span>
                <span className="pill pill-teal text-[10px] px-1.5 py-0">
                  {lockedBricksCount}/10 Bricks
                </span>
              </button>

              {/* Toggle Pill 3: 12-Axis Epistemic Phase-Space Radar & Pillars */}
              <button
                type="button"
                onClick={() => setShowPhaseSpaceRadarDrawer((v) => !v)}
                aria-expanded={showPhaseSpaceRadarDrawer}
                className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold transition cursor-pointer ${
                  showPhaseSpaceRadarDrawer
                    ? "nav-active text-[#F5F5F7]"
                    : "btn-ghost text-[#F5F5F7]/85"
                }`}
              >
                <Gauge className="h-3.5 w-3.5 text-[#5EEAD4]" />
                <span>12-Axis Epistemic Phase-Space Radar &amp; Pillars</span>
                <span className="pill pill-emerald text-[10px] px-1.5 py-0">
                  {lockedPillarsCount}/4 Pillars · {view.codex_coverage_pct}%
                </span>
              </button>

              {view.phase === "INQUIRY" && (
                <button
                  type="button"
                  onClick={() => {
                    if (!thesisDraft.trim()) handleAutoCompileThesisFromBricks();
                    setShowThesisForgeDrawer(true);
                    setThesisForgeTab("upload_submit");
                  }}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-rose-400/50 bg-rose-500/15 px-3.5 py-2 text-xs font-bold text-rose-200 hover:bg-rose-500/25 cursor-pointer"
                >
                  <Square className="h-3 w-3 fill-rose-400 text-rose-400" />
                  <span>Stop &amp; Defend Thesis</span>
                </button>
              )}

              <button
                type="button"
                onClick={() => {
                  setView(null);
                  navigate("/master-conundrum");
                }}
                className="btn-ghost rounded-xl px-3 py-2 text-xs cursor-pointer"
              >
                Switch Conundrum
              </button>
            </div>
          )}
        </div>
      </div>

      {errorMsg && (
        <div
          role="alert"
          className="glass rounded-xl border-rose-500/40 p-3 text-xs text-rose-200 flex items-center justify-between"
        >
          <span>{errorMsg}</span>
          <button
            type="button"
            onClick={() => setErrorMsg(null)}
            className="text-rose-300 hover:text-white cursor-pointer"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        </div>
      )}

      {/* Conundrum Launcher View when no active session */}
      {!view && !loading && (
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Left 7 Cols: 18-Axis Goldmine Seed Conundrum Catalog */}
          <div className="lg:col-span-7 glass rounded-2xl p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-white/10 pb-3">
              <div className="flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-[#E5B84B]" />
                <h3 className="text-sm font-semibold text-[#F5F5F7]">
                  18-Axis Goldmine Conundrum Catalog (70/30 Dialectical-Anomaly Starter Packs)
                </h3>
              </div>
              <span className="pill pill-amber">{catalog.length} Goldmine Conundrums</span>
            </div>

            <div className="space-y-3">
              {catalog.map((item) => {
                const isSelected = selectedConundrumId === item.conundrum_id;
                return (
                  <div
                    key={item.conundrum_id}
                    onClick={() => setSelectedConundrumId(item.conundrum_id)}
                    className={`rounded-2xl border p-4 transition cursor-pointer ${
                      isSelected
                        ? "border-[#E5B84B]/65 bg-[#E5B84B]/10"
                        : "border-white/10 bg-white/[0.02] hover:border-[#E5B84B]/35"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-mono text-xs text-[#5EEAD4]">{item.conundrum_id}</span>
                      <span className="pill pill-emerald text-[11px]">
                        18-Axis Filter: {item.eighteen_axis_score}/100
                      </span>
                    </div>
                    <h4 className="mt-1 text-base font-semibold text-[#F5F5F7]">{item.title}</h4>
                    <div className="mt-0.5 text-xs text-[#E5B84B]">{item.angle}</div>
                    <p className="mt-2 text-xs leading-relaxed text-[#F5F5F7]/75 line-clamp-3">
                      {item.prompt}
                    </p>
                    <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap gap-1.5">
                        {item.activated_codex_nodes.slice(0, 6).map((nid) => (
                          <span
                            key={nid}
                            className="rounded-md border border-white/12 bg-black/35 px-2 py-0.5 font-mono text-[11px] text-[#F3D47C]"
                          >
                            {nid}
                          </span>
                        ))}
                      </div>
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          void handleLaunchConundrum(item.conundrum_id);
                        }}
                        disabled={sending}
                        className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-4 py-1.5 text-xs font-semibold cursor-pointer"
                      >
                        {sending && selectedConundrumId === item.conundrum_id ? (
                          <Loader2 className="h-3.5 w-3.5 animate-spin" />
                        ) : (
                          <Sparkles className="h-3.5 w-3.5" />
                        )}
                        <span>Enter Socratic Disputation</span>
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Right 5 Cols: Custom Domain-Agnostic Conundrum Forge + Progressive Disclosure 35-Node Codex */}
          <div className="lg:col-span-5 space-y-5">
            <div className="glass-strong rounded-2xl p-5 space-y-3.5">
              <div className="flex items-center gap-2 border-b border-white/10 pb-2.5">
                <Plus className="h-4 w-4 text-[#E5B84B]" />
                <h3 className="text-sm font-semibold text-[#F5F5F7]">
                  Forge a Custom Domain-Agnostic Conundrum
                </h3>
              </div>

              <div className="space-y-3 text-xs">
                <div>
                  <label className="block text-xs text-[#F5F5F7]/75 mb-1">
                    Custom Conundrum Title
                  </label>
                  <input
                    type="text"
                    value={customTitle}
                    onChange={(e) => setCustomTitle(e.target.value)}
                    placeholder="e.g., Why Do Hyper-Growth Firms Collapse After Acquiring Their Rivals?"
                    className="glass-input w-full rounded-xl px-3 py-2 text-xs"
                  />
                </div>
                <div>
                  <label className="block text-xs text-[#F5F5F7]/75 mb-1">
                    Cross-Disciplinary Lenses
                  </label>
                  <input
                    type="text"
                    value={customAngle}
                    onChange={(e) => setCustomAngle(e.target.value)}
                    placeholder="e.g., Systems Dynamics · Corporate Finance · Game Theory · Epistemology"
                    className="glass-input w-full rounded-xl px-3 py-2 text-xs"
                  />
                </div>
                <div>
                  <label className="block text-xs text-[#F5F5F7]/75 mb-1">
                    Conundrum Paradox &amp; Empirical Collision
                  </label>
                  <textarea
                    rows={4}
                    value={customPrompt}
                    onChange={(e) => setCustomPrompt(e.target.value)}
                    placeholder="Describe the real-world or philosophical paradox with colliding value rulers..."
                    className="glass-input w-full rounded-xl p-2.5 text-xs"
                  />
                </div>
                <button
                  type="button"
                  onClick={() => void handleLaunchConundrum()}
                  disabled={sending}
                  className="btn-gold w-full inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-xs font-semibold cursor-pointer"
                >
                  {sending ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Flame className="h-4 w-4" />
                  )}
                  <span>
                    {customPrompt.trim()
                      ? "Synthesize Custom 70/30 Collision Pack & Start"
                      : `Launch Selected Conundrum (${selectedConundrumId})`}
                  </span>
                </button>
              </div>
            </div>

            {/* Progressive Disclosure: 35-Node Universal Codex Taxonomy Drawer */}
            <div className="glass rounded-2xl p-4 space-y-3">
              <button
                type="button"
                onClick={() => setShowCodexPreview((v) => !v)}
                className="flex w-full items-center justify-between text-left cursor-pointer"
              >
                <div className="flex items-center gap-2">
                  <Compass className="h-4 w-4 text-[#E5B84B]" />
                  <span className="text-xs font-semibold text-[#F5F5F7]">
                    35-Node Universal Codex Taxonomy (7 Domains)
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="pill pill-amber text-[11px]">
                    {codexCatalog.length || 35} Primitives
                  </span>
                  {showCodexPreview ? (
                    <ChevronUp className="h-4 w-4 text-[#F5F5F7]/70" />
                  ) : (
                    <ChevronDown className="h-4 w-4 text-[#F5F5F7]/70" />
                  )}
                </div>
              </button>

              {showCodexPreview && (
                <div className="max-h-72 overflow-y-auto space-y-1.5 pt-2 border-t border-white/10 pr-1 text-xs animate-fade-up">
                  {codexCatalog.map((node) => (
                    <div
                      key={node.node_id}
                      className="rounded-xl border border-white/10 bg-black/25 p-2.5 space-y-0.5"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-mono font-semibold text-[#E5B84B]">
                          {node.node_id}
                        </span>
                        <span className="text-[11px] text-[#5EEAD4]">{node.domain_name}</span>
                      </div>
                      <div className="font-semibold text-[#F5F5F7]">{node.primitive_name}</div>
                      <div className="text-xs text-[#F5F5F7]/65">{node.formal_mechanism}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {loading && (
        <div className="glass rounded-2xl p-12 text-center text-sm text-[#F5F5F7]">
          <Loader2 className="mx-auto mb-2 h-6 w-6 animate-spin text-[#E5B84B]" />
          Loading Master Conundrum &amp; Viva Voce Studio…
        </div>
      )}

      {/* Active Session Workspace with Progressive Disclosure Drawers & Distraction-Free Center Dialogue Stream */}
      {view && !loading && (
        <div className="space-y-4">
          {/* PROGRESSIVE DISCLOSURE DRAWER 1: 70/30 Collision Pack Reader (with gradient fade-out preview and full reader toggle) */}
          {showCollisionPackDrawer && (
            <section className="glass-strong rounded-2xl p-5 space-y-4 animate-fade-up">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 pb-3">
                <div className="flex flex-wrap items-center gap-2">
                  <BookOpen className="h-4 w-4 text-[#E5B84B]" />
                  <h3 className="text-sm font-bold text-[#F5F5F7]">
                    70/30 Dialectical-Anomaly Collision Pack Reader
                  </h3>
                  <div className="flex items-center gap-1 rounded-xl border border-white/12 bg-black/35 p-1">
                    <button
                      type="button"
                      onClick={() => setCollisionPackTab("pack")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        collisionPackTab === "pack"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      70/30 Collision Pack
                    </button>
                    <button
                      type="button"
                      onClick={() => setCollisionPackTab("pointers")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        collisionPackTab === "pointers"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      Guiding-Hand Pointers ({view.guiding_pointers.length})
                    </button>
                    <button
                      type="button"
                      onClick={() => setCollisionPackTab("sources")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        collisionPackTab === "sources"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      Open-Box Delta-RAG ({view.open_box_sources.length})
                    </button>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  {collisionPackTab === "pack" && (
                    <button
                      type="button"
                      onClick={() => setExpandFullCollisionPack((v) => !v)}
                      className="btn-ghost-gold inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold cursor-pointer"
                    >
                      <Eye className="h-3.5 w-3.5" />
                      <span>
                        {expandFullCollisionPack
                          ? "Collapse to Preview"
                          : "Expand Full Collision Pack Reader"}
                      </span>
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() => setShowCollisionPackDrawer(false)}
                    className="btn-ghost rounded-xl px-2.5 py-1.5 text-xs cursor-pointer"
                  >
                    Hide Reader
                  </button>
                </div>
              </div>

              {collisionPackTab === "pack" && (
                <div className="space-y-3">
                  <div
                    className={`relative overflow-hidden transition-all ${
                      expandFullCollisionPack
                        ? "max-h-[620px] overflow-y-auto pr-2"
                        : "max-h-56 collision-pack-fade-mask"
                    }`}
                  >
                    <div className="reading-prose text-xs leading-relaxed">
                      <MarkdownMath content={view.knowledge_pack_md} />
                    </div>
                  </div>
                  {!expandFullCollisionPack && (
                    <div className="flex justify-center pt-1">
                      <button
                        type="button"
                        onClick={() => setExpandFullCollisionPack(true)}
                        className="btn-ghost-gold inline-flex items-center gap-1.5 rounded-xl px-4 py-1.5 text-xs font-semibold cursor-pointer"
                      >
                        <span>Read Complete 70/30 Collision Dossier</span>
                        <ChevronDown className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  )}
                </div>
              )}

              {collisionPackTab === "pointers" && (
                <div className="grid gap-3 sm:grid-cols-2">
                  {view.guiding_pointers.map((ptr) => (
                    <div
                      key={ptr.pointer_id}
                      className="rounded-xl border border-white/12 bg-black/35 p-3.5 space-y-1.5 text-xs"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-mono text-xs text-[#5EEAD4]">{ptr.pointer_id}</span>
                        <span className="pill pill-amber font-mono text-[11px]">
                          {ptr.codex_node_id}
                        </span>
                      </div>
                      <div className="text-[#F3D47C] font-semibold">
                        Where to Look: {ptr.where_to_look}
                      </div>
                      <p className="text-[#F5F5F7]/80 leading-relaxed">{ptr.what_to_read}</p>
                      <div className="rounded-lg border border-[#5EEAD4]/25 bg-[#5EEAD4]/10 p-2 text-xs text-[#5EEAD4]">
                        <strong>Diagnostic Question:</strong> {ptr.guiding_question}
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {collisionPackTab === "sources" && (
                <div className="grid gap-3 sm:grid-cols-2">
                  {view.open_box_sources.map((src) => (
                    <div
                      key={src.source_id}
                      className="rounded-xl border border-white/12 bg-black/35 p-3.5 space-y-1.5 text-xs"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-1">
                        <span className="pill pill-amber text-[11px]">
                          Turn {src.ingested_at_turn} · {src.source_type.toUpperCase()}
                        </span>
                        <span className="pill pill-teal font-mono text-[11px]">
                          {src.codex_node_id}
                        </span>
                      </div>
                      <a
                        href={src.url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 font-semibold text-[#F3D47C] hover:underline"
                      >
                        <span>{src.title}</span>
                        <ExternalLink className="h-3 w-3 shrink-0" />
                      </a>
                      <div className="text-xs text-[#F5F5F7]/60">
                        {src.author_or_channel} · Credibility: {src.credibility_score}%
                      </div>
                      <p className="text-xs text-[#F5F5F7]/85">{src.excerpt_md}</p>
                    </div>
                  ))}
                </div>
              )}
            </section>
          )}

          {/* PROGRESSIVE DISCLOSURE DRAWER 2: 3-Stage Thesis Forge & Popperian Critique Drawer */}
          {showThesisForgeDrawer && (
            <section className="glass-strong rounded-2xl p-5 space-y-4 animate-fade-up">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 pb-3">
                <div className="flex flex-wrap items-center gap-2">
                  <Sparkles className="h-4 w-4 text-[#E5B84B]" />
                  <h3 className="text-sm font-bold text-[#F5F5F7]">
                    3-Stage Thesis Forge &amp; Popperian Critique Engine
                  </h3>
                  <div className="flex flex-wrap items-center gap-1 rounded-xl border border-white/12 bg-black/35 p-1">
                    <button
                      type="button"
                      onClick={() => setThesisForgeTab("stage1_generation")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        thesisForgeTab === "stage1_generation"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      1. Thesis Generation
                    </button>
                    <button
                      type="button"
                      onClick={() => setThesisForgeTab("stage2_analysis")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        thesisForgeTab === "stage2_analysis"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      2. Pathology Analysis
                    </button>
                    <button
                      type="button"
                      onClick={() => setThesisForgeTab("stage3_critique")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        thesisForgeTab === "stage3_critique"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      3. Popperian &amp; Steelman Critique
                    </button>
                    <button
                      type="button"
                      onClick={() => setThesisForgeTab("upload_submit")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        thesisForgeTab === "upload_submit"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      Submit &amp; Launch 5-Round Viva
                    </button>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => void handleRunThesisForgeAudit()}
                    disabled={runningThesisForge}
                    className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 text-xs font-semibold cursor-pointer"
                  >
                    {runningThesisForge ? (
                      <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    ) : (
                      <Sparkles className="h-3.5 w-3.5" />
                    )}
                    <span>Run 3-Stage Thesis Forge</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => setShowThesisForgeDrawer(false)}
                    className="btn-ghost rounded-xl px-2.5 py-1.5 text-xs cursor-pointer"
                  >
                    Hide Forge
                  </button>
                </div>
              </div>

              {thesisForgeTab === "stage1_generation" && (
                <div className="grid gap-4 lg:grid-cols-12 text-xs">
                  <div className="lg:col-span-7 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-[#F3D47C]">
                        Stage 1 · Crystallized 4-Pillar &amp; 10-Brick Thesis Draft (`LIGHTNING` 30B)
                      </span>
                      <button
                        type="button"
                        onClick={handleAutoCompileThesisFromBricks}
                        className="btn-ghost-gold rounded-lg px-2.5 py-1 text-xs cursor-pointer"
                      >
                        Synthesize from Pillars &amp; Bricks
                      </button>
                    </div>
                    <textarea
                      rows={8}
                      value={thesisDraft}
                      onChange={(e) => setThesisDraft(e.target.value)}
                      placeholder="Draft or auto-synthesize your 4-Pillar Master Thesis..."
                      className="glass-input w-full rounded-xl p-3 font-mono text-xs"
                    />
                  </div>
                  <div className="lg:col-span-5 space-y-3">
                    <div className="rounded-xl border border-[#E5B84B]/30 bg-black/35 p-3.5 space-y-2">
                      <div className="font-semibold text-[#F3D47C]">
                        Crystallized Candidate Pillar &amp; Brick Slot
                      </div>
                      {thesisForgeResult?.stage1_thesis_generation ? (
                        <>
                          <div className="flex items-center justify-between">
                            <span className="text-[#F5F5F7]/70">Target Brick Slot:</span>
                            <span className="pill pill-amber font-mono">
                              {thesisForgeResult.stage1_thesis_generation.target_brick_slot_id}
                            </span>
                          </div>
                          <p className="text-[#F5F5F7]/85">
                            {thesisForgeResult.stage1_thesis_generation.crystallized_brick_statement}
                          </p>
                          {thesisForgeResult.stage1_thesis_generation.candidate_pillar && (
                            <div className="rounded-lg border border-white/10 bg-black/40 p-2.5 space-y-1">
                              <div className="font-semibold text-[#5EEAD4]">
                                {thesisForgeResult.stage1_thesis_generation.candidate_pillar.title}
                              </div>
                              <div className="text-[#F5F5F7]/75">
                                {
                                  thesisForgeResult.stage1_thesis_generation.candidate_pillar
                                    .mechanism_claim
                                }
                              </div>
                            </div>
                          )}
                        </>
                      ) : (
                        <p className="text-[#F5F5F7]/65">
                          Click &ldquo;Run 3-Stage Thesis Forge&rdquo; to crystallize your active Codex bricks and candidate pillar.
                        </p>
                      )}
                    </div>
                  </div>
                </div>
              )}

              {thesisForgeTab === "stage2_analysis" && (
                <div className="space-y-3 text-xs">
                  {thesisForgeResult?.stage2_thesis_analysis ? (
                    <>
                      <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#E5B84B]/35 bg-[#E5B84B]/10 p-3">
                        <div>
                          <span className="font-bold text-[#F3D47C]">
                            Stage 2 · Four-Pathology Structural Audit (`SUPER_TEXT` 120B)
                          </span>
                          <p className="text-[#F5F5F7]/85 mt-0.5">
                            <strong>Highest-Priority Repair Directive:</strong>{" "}
                            {
                              thesisForgeResult.stage2_thesis_analysis
                                .highest_priority_repair_directive
                            }
                          </p>
                        </div>
                        <span className="pill pill-emerald text-xs font-mono">
                          Forge Readiness:{" "}
                          {thesisForgeResult.stage2_thesis_analysis.forge_readiness_score_100}/100
                        </span>
                      </div>

                      <div className="grid gap-3 sm:grid-cols-2">
                        <div className="rounded-xl border border-white/12 bg-black/35 p-3.5 space-y-1">
                          <div className="font-semibold text-[#F3D47C]">
                            1. Internal Contradiction Audit
                          </div>
                          <p className="text-[#F5F5F7]/80">
                            {
                              thesisForgeResult.stage2_thesis_analysis.internal_contradiction_audit
                                ?.conflicting_elements
                            }
                          </p>
                          <p className="text-[#5EEAD4]">
                            {
                              thesisForgeResult.stage2_thesis_analysis.internal_contradiction_audit
                                ?.logical_joint_rupture
                            }
                          </p>
                        </div>

                        <div className="rounded-xl border border-white/12 bg-black/35 p-3.5 space-y-1">
                          <div className="font-semibold text-[#F3D47C]">
                            2. Scope Overreach Audit
                          </div>
                          <p className="text-[#F5F5F7]/80">
                            {
                              thesisForgeResult.stage2_thesis_analysis.scope_overreach_audit
                                ?.unbounded_universal_claim
                            }
                          </p>
                          <p className="text-[#5EEAD4]">
                            {
                              thesisForgeResult.stage2_thesis_analysis.scope_overreach_audit
                                ?.missing_regime_partition
                            }
                          </p>
                        </div>

                        <div className="rounded-xl border border-white/12 bg-black/35 p-3.5 space-y-1">
                          <div className="font-semibold text-[#F3D47C]">
                            3. Unfalsifiable Tautology Audit
                          </div>
                          <p className="text-[#F5F5F7]/80">
                            {
                              thesisForgeResult.stage2_thesis_analysis
                                .unfalsifiable_tautology_audit?.circular_definition_or_elastic_hedge
                            }
                          </p>
                        </div>

                        <div className="rounded-xl border border-white/12 bg-black/35 p-3.5 space-y-1">
                          <div className="font-semibold text-[#F3D47C]">
                            4. Missing Counterfactual Bounds Audit
                          </div>
                          <p className="text-[#F5F5F7]/80">
                            {
                              thesisForgeResult.stage2_thesis_analysis
                                .missing_counterfactual_bounds_audit?.unpriced_parameter_threshold
                            }
                          </p>
                          <p className="text-[#5EEAD4]">
                            {
                              thesisForgeResult.stage2_thesis_analysis
                                .missing_counterfactual_bounds_audit?.counterfactual_inversion_point
                            }
                          </p>
                        </div>
                      </div>
                    </>
                  ) : (
                    <div className="rounded-xl border border-white/10 bg-black/30 p-4 text-center text-[#F5F5F7]/70">
                      Click &ldquo;Run 3-Stage Thesis Forge&rdquo; to inspect the 4-Pathology Structural Audit.
                    </div>
                  )}
                </div>
              )}

              {thesisForgeTab === "stage3_critique" && (
                <div className="space-y-3 text-xs">
                  {thesisForgeResult?.stage3_popperian_steelman_critique ? (
                    <div className="grid gap-3 sm:grid-cols-3">
                      <div className="rounded-xl border border-[#E5B84B]/30 bg-black/35 p-3.5 space-y-1.5">
                        <div className="font-bold text-[#F3D47C]">
                          I. Purvapaksa Steelman Counter-Model
                        </div>
                        <p className="text-[#F5F5F7]/85">
                          {
                            thesisForgeResult.stage3_popperian_steelman_critique
                              .steelman_counter_model?.purvapaksa_thesis
                          }
                        </p>
                        <div className="font-mono text-[11px] text-[#5EEAD4]">
                          {
                            thesisForgeResult.stage3_popperian_steelman_critique
                              .steelman_counter_model?.governing_causal_equation_or_dag
                          }
                        </div>
                      </div>

                      <div className="rounded-xl border border-rose-400/30 bg-black/35 p-3.5 space-y-1.5">
                        <div className="font-bold text-rose-300">
                          II. Popperian Falsificationist Challenger
                        </div>
                        <p className="text-[#F5F5F7]/85">
                          {
                            thesisForgeResult.stage3_popperian_steelman_critique
                              .popperian_falsificationist_challenger?.crucial_experiment_design
                          }
                        </p>
                        <p className="text-[#F3D47C]">
                          {
                            thesisForgeResult.stage3_popperian_steelman_critique
                              .popperian_falsificationist_challenger?.boundary_parameter_inversion
                          }
                        </p>
                      </div>

                      <div className="rounded-xl border border-[#5EEAD4]/30 bg-black/35 p-3.5 space-y-1.5">
                        <div className="font-bold text-[#5EEAD4]">
                          III. Historical / Institutional Counter-Example
                        </div>
                        <p className="font-semibold text-[#F5F5F7]">
                          {
                            thesisForgeResult.stage3_popperian_steelman_critique
                              .empirical_historical_counter_example
                              ?.historical_or_institutional_case
                          }
                        </p>
                        <p className="text-[#F5F5F7]/80">
                          {
                            thesisForgeResult.stage3_popperian_steelman_critique
                              .empirical_historical_counter_example?.collision_hinge
                          }
                        </p>
                      </div>
                    </div>
                  ) : (
                    <div className="rounded-xl border border-white/10 bg-black/30 p-4 text-center text-[#F5F5F7]/70">
                      Click &ldquo;Run 3-Stage Thesis Forge&rdquo; to generate the Popperian &amp; Steelman Critique.
                    </div>
                  )}
                </div>
              )}

              {thesisForgeTab === "upload_submit" && (
                <div className="space-y-3 text-xs">
                  <div className="flex flex-wrap items-center gap-2">
                    <label className="btn-ghost-gold inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs cursor-pointer">
                      <Upload className="h-3.5 w-3.5" />
                      <span>Upload .md / .txt Thesis File</span>
                      <input
                        type="file"
                        accept=".md,.txt,text/markdown,text/plain"
                        onChange={handleFileUpload}
                        className="hidden"
                      />
                    </label>
                    <button
                      type="button"
                      onClick={handleAutoCompileThesisFromBricks}
                      className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs cursor-pointer"
                    >
                      <Sparkles className="h-3.5 w-3.5 text-[#5EEAD4]" />
                      <span>Pre-Fill from Locked Pillars &amp; Bricks</span>
                    </button>
                    <span className="font-mono text-xs text-[#5EEAD4]">{thesisFilename}</span>
                  </div>

                  <textarea
                    rows={7}
                    value={thesisDraft}
                    onChange={(e) => setThesisDraft(e.target.value)}
                    placeholder="Write or upload your 4-Pillar Master Thesis (.md / .txt)..."
                    className="glass-input w-full rounded-xl p-3 font-mono text-xs"
                  />

                  <input
                    type="text"
                    value={falsifierDraft}
                    onChange={(e) => setFalsifierDraft(e.target.value)}
                    placeholder="4-Part Ex-Ante Hard Falsifier (Metric + Threshold + Horizon -> Mandatory Model Revision)..."
                    className="glass-input w-full rounded-xl px-3 py-2 text-xs"
                  />

                  <button
                    type="button"
                    onClick={() => void handleStopAndSubmitThesis()}
                    disabled={sending}
                    className="btn-gold w-full inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold cursor-pointer"
                  >
                    {sending ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <ShieldAlert className="h-4 w-4" />
                    )}
                    <span>
                      Lock Thesis &amp; Launch 5-Round Adversarial Viva Voce Defense (D01–D05)
                    </span>
                  </button>
                </div>
              )}
            </section>
          )}

          {/* PROGRESSIVE DISCLOSURE DRAWER 3: 12-Axis Epistemic Phase-Space Radar & Pillars */}
          {showPhaseSpaceRadarDrawer && (
            <section className="glass-strong rounded-2xl p-5 space-y-4 animate-fade-up">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 pb-3">
                <div className="flex flex-wrap items-center gap-2">
                  <Gauge className="h-4 w-4 text-[#5EEAD4]" />
                  <h3 className="text-sm font-bold text-[#F5F5F7]">
                    12-Axis Epistemic Phase-Space Radar, 4 Load-Bearing Pillars &amp; 35-Node Codex
                  </h3>
                  <div className="flex flex-wrap items-center gap-1 rounded-xl border border-white/12 bg-black/35 p-1">
                    <button
                      type="button"
                      onClick={() => setRadarDrawerTab("radar")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        radarDrawerTab === "radar"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      12-Axis Phase-Space Radar
                    </button>
                    <button
                      type="button"
                      onClick={() => setRadarDrawerTab("pillars")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        radarDrawerTab === "pillars"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      4 Pillars ({lockedPillarsCount}/4)
                    </button>
                    <button
                      type="button"
                      onClick={() => setRadarDrawerTab("bricks")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        radarDrawerTab === "bricks"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      10 Codex Bricks ({lockedBricksCount}/10)
                    </button>
                    <button
                      type="button"
                      onClick={() => setRadarDrawerTab("codex")}
                      className={`rounded-lg px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                        radarDrawerTab === "codex"
                          ? "nav-active"
                          : "text-[#F5F5F7]/65 hover:text-white"
                      }`}
                    >
                      35-Node Codex ({view.codex_coverage_pct}%)
                    </button>
                  </div>
                </div>

                <button
                  type="button"
                  onClick={() => setShowPhaseSpaceRadarDrawer(false)}
                  className="btn-ghost rounded-xl px-2.5 py-1.5 text-xs cursor-pointer"
                >
                  Hide Radar &amp; Pillars
                </button>
              </div>

              {radarDrawerTab === "radar" && (
                <div className="grid gap-2.5 sm:grid-cols-3 lg:grid-cols-4 text-xs">
                  {view.gradient_axes.map((ax) => (
                    <div
                      key={ax.key}
                      className="rounded-xl border border-white/10 bg-black/35 p-3 space-y-1.5"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-[#F5F5F7] truncate">{ax.label}</span>
                        <span className="font-mono font-bold text-[#5EEAD4]">
                          {Math.round(ax.value * 100)}%
                        </span>
                      </div>
                      <div className="h-1.5 w-full overflow-hidden rounded-full bg-black/60">
                        <div
                          className="h-full bg-gradient-to-r from-[#E5B84B] to-[#5EEAD4]"
                          style={{ width: `${Math.min(100, Math.round(ax.value * 100))}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {radarDrawerTab === "pillars" && (
                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4 text-xs">
                  {view.locked_pillars.map((p) => (
                    <div
                      key={p.pillar_id}
                      className={`rounded-xl border p-3 space-y-2 ${
                        p.locked
                          ? "border-emerald-400/35 bg-emerald-500/5"
                          : "border-white/10 bg-black/30"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono text-xs font-bold text-[#E5B84B]">
                          Slot {p.slot} · {p.codex_node_id || "SYS-01"}
                        </span>
                        <button
                          type="button"
                          onClick={() => handleUpdatePillarField(p.slot, "locked", !p.locked)}
                          className={`pill text-[10px] cursor-pointer ${
                            p.locked ? "pill-emerald" : "pill-amber"
                          }`}
                        >
                          <Lock className="h-2.5 w-2.5 mr-1 inline" />
                          {p.locked ? "LOCKED" : "UNLOCKED"}
                        </button>
                      </div>
                      <input
                        type="text"
                        value={p.title}
                        onChange={(e) => handleUpdatePillarField(p.slot, "title", e.target.value)}
                        className="glass-input w-full rounded-lg px-2 py-1 text-xs font-semibold"
                        placeholder="Pillar Title..."
                      />
                      <textarea
                        rows={2}
                        value={p.mechanism_claim}
                        onChange={(e) =>
                          handleUpdatePillarField(p.slot, "mechanism_claim", e.target.value)
                        }
                        className="glass-input w-full rounded-lg p-2 text-xs"
                        placeholder="Causal mechanism (A -> M -> Y)..."
                      />
                    </div>
                  ))}
                </div>
              )}

              {radarDrawerTab === "bricks" && (
                <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-5 text-xs">
                  {view.thesis_bricks.map((b) => (
                    <div
                      key={b.brick_id}
                      className={`rounded-xl border p-3 space-y-1 ${
                        b.status === "locked"
                          ? "border-emerald-400/30 bg-emerald-500/5"
                          : "border-white/10 bg-black/25"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-[#F3D47C] text-xs">{b.label}</span>
                        <span
                          className={`pill text-[10px] ${
                            b.status === "locked" ? "pill-emerald" : "pill-amber"
                          }`}
                        >
                          {b.status === "locked" ? `T${b.updated_at_turn}` : "Pending"}
                        </span>
                      </div>
                      <p className="text-xs text-[#F5F5F7]/80">
                        {b.content || "Awaiting commitment during inquiry..."}
                      </p>
                    </div>
                  ))}
                </div>
              )}

              {radarDrawerTab === "codex" && (
                <div className="grid gap-2 sm:grid-cols-3 lg:grid-cols-5 max-h-80 overflow-y-auto pr-1 text-xs">
                  {view.codex_taxonomy.map((node) => (
                    <div
                      key={node.node_id}
                      className={`rounded-xl border p-2.5 space-y-1 ${
                        node.activated
                          ? "border-emerald-400/40 bg-emerald-500/10"
                          : "border-white/10 bg-black/25 opacity-70"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-mono font-bold text-[#E5B84B]">{node.node_id}</span>
                        <span
                          className={`pill text-[10px] ${
                            node.activated ? "pill-emerald" : "pill-violet"
                          }`}
                        >
                          {node.activated ? "ACTIVE" : node.domain_code}
                        </span>
                      </div>
                      <div className="font-semibold text-[#F5F5F7]">{node.primitive_name}</div>
                      <p className="text-[11px] text-[#F5F5F7]/70">{node.formal_mechanism}</p>
                    </div>
                  ))}
                </div>
              )}
            </section>
          )}

          {/* CENTER STAGE: Clean, Distraction-Free Socratic Dialogue Stream with Expandable "Answer Analysis & Assumption Breakdown" Dropdown Pills */}
          <section className="mx-auto max-w-[1040px] glass flex flex-col overflow-hidden rounded-3xl min-h-[660px] h-[calc(100dvh-12.5rem)]">
            {/* Compact Status Strip */}
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 bg-black/40 px-5 py-3">
              <div className="flex flex-wrap items-center gap-2">
                <span className="pill pill-amber font-mono text-xs">
                  Turn {view.turn_index} / ∞
                </span>
                <span className="pill pill-violet text-xs">
                  {view.active_archetype.replace("ARCHETYPE_", "Archetype ")}
                </span>
                <span
                  className={`pill font-mono text-xs ${
                    view.reassurance_loop_warning ? "pill-rose" : "pill-emerald"
                  }`}
                  title="Marginal Information Gain (Delta I_t)"
                >
                  ΔI_t = {view.marginal_info_gain.toFixed(2)}
                </span>
              </div>

              <div className="flex items-center gap-2 text-xs text-[#F5F5F7]/70">
                <span>
                  Codex Sufficiency: <strong className="text-[#5EEAD4]">{view.codex_coverage_pct}%</strong>
                </span>
              </div>
            </div>

            {/* Scrollable Socratic Dialogue Stream */}
            <div className="flex-1 overflow-y-auto px-5 py-5 space-y-5">
              {view.turns.map((t, idx) => {
                const isTutor = t.role === "tutor";
                const turnAnalysis = turnAnalysesByIndex[t.turn_index];
                const isAnalysisOpen = Boolean(expandedTurnAnalyses[t.turn_index]);
                const isAnalyzingThis = analyzingTurnIndex === t.turn_index;

                return (
                  <div
                    key={`${t.turn_index}-${t.role}-${idx}`}
                    className={`flex flex-col gap-1.5 ${
                      isTutor ? "mr-auto max-w-[92%]" : "ml-auto max-w-[88%] items-end"
                    }`}
                  >
                    <div className="flex flex-wrap items-center gap-2 px-1">
                      <span
                        className={`text-xs font-semibold uppercase tracking-wider ${
                          isTutor ? "text-[#E5B84B]" : "text-[#5EEAD4]"
                        }`}
                      >
                        {isTutor ? "Krishna · Socratic & Vitanda Guide" : "You (Vibhor)"} · Turn{" "}
                        {t.turn_index}
                      </span>
                      {t.move_selected && (
                        <span className="pill pill-violet text-[11px]">{t.move_selected}</span>
                      )}

                      {/* Expandable "Answer Analysis & Assumption Breakdown" Dropdown Pill on each turn */}
                      {!isTutor && (
                        <button
                          type="button"
                          onClick={() => void handleToggleTurnAnalysis(t.turn_index, t.raw_text)}
                          className="pill pill-amber cursor-pointer hover:brightness-110 transition"
                        >
                          {isAnalyzingThis ? (
                            <Loader2 className="h-3 w-3 animate-spin" />
                          ) : isAnalysisOpen ? (
                            <ChevronUp className="h-3 w-3" />
                          ) : (
                            <ChevronDown className="h-3 w-3" />
                          )}
                          <span>Answer Analysis &amp; Assumption Breakdown</span>
                        </button>
                      )}
                    </div>

                    <div className={`px-5 py-3.5 text-sm ${isTutor ? "bubble-ai" : "bubble-user"}`}>
                      {isTutor ? (
                        <KrishnaResponse text={t.raw_text} />
                      ) : (
                        <MarkdownMath content={t.raw_text} />
                      )}
                    </div>

                    {/* 5-Part Semantic Answer Analysis Dropdown Drawer for this turn */}
                    {!isTutor && isAnalysisOpen && (
                      <div className="w-full rounded-2xl border border-[#E5B84B]/35 bg-[#090A0F]/95 p-4 text-xs space-y-3 animate-fade-up">
                        <div className="flex items-center justify-between border-b border-white/10 pb-2">
                          <span className="font-bold uppercase tracking-wider text-[#E5B84B]">
                            5-Part Semantic Answer Decomposition (Turn {t.turn_index})
                          </span>
                          {turnAnalysis?.epistemic_blind_spot?.weakest_epistemic_axis && (
                            <span className="pill pill-rose font-mono text-[11px]">
                              Weakest Axis:{" "}
                              {turnAnalysis.epistemic_blind_spot.weakest_epistemic_axis}
                            </span>
                          )}
                        </div>

                        {isAnalyzingThis && !turnAnalysis ? (
                          <div className="flex items-center gap-2 py-3 text-[#F3D47C]">
                            <Loader2 className="h-4 w-4 animate-spin" />
                            <span>Running 5-Part Semantic Decomposition (`LIGHTNING` 30B)…</span>
                          </div>
                        ) : turnAnalysis ? (
                          <div className="grid gap-2.5 sm:grid-cols-2">
                            <div className="rounded-xl border border-white/10 bg-white/[0.02] p-3 space-y-1">
                              <div className="font-semibold text-[#F3D47C]">
                                (a) Explicit Claim
                              </div>
                              <p className="text-[#F5F5F7]/85">
                                {turnAnalysis.explicit_claim
                                  ?.proposition_verbatim_or_paraphrase || "—"}
                              </p>
                              <div className="text-[11px] text-[#5EEAD4]">
                                Scope: {turnAnalysis.explicit_claim?.scope_quantifier || "bounded"}
                              </div>
                            </div>

                            <div className="rounded-xl border border-white/10 bg-white/[0.02] p-3 space-y-1">
                              <div className="font-semibold text-[#F3D47C]">
                                (b) Deductive / Inductive Warrant
                              </div>
                              <p className="text-[#F5F5F7]/85">
                                {turnAnalysis.deductive_inductive_warrant
                                  ?.warrant_rule_statement || "—"}
                              </p>
                              <div className="text-[11px] text-[#5EEAD4]">
                                Mode:{" "}
                                {turnAnalysis.deductive_inductive_warrant?.inference_mode || "—"}{" "}
                                · Hetvabhasa:{" "}
                                {turnAnalysis.deductive_inductive_warrant
                                  ?.nyaya_hetvabhasa_fallacy || "none"}
                              </div>
                            </div>

                            <div className="rounded-xl border border-white/10 bg-white/[0.02] p-3 space-y-1">
                              <div className="font-semibold text-[#F3D47C]">
                                (c) Unstated Assumption &amp; Lucas Critique
                              </div>
                              <p className="text-[#F5F5F7]/85">
                                {turnAnalysis.hidden_premise_unstated_assumption
                                  ?.smuggled_co_premise || "—"}
                              </p>
                              <div className="text-[11px] text-rose-300">
                                Fragility:{" "}
                                {turnAnalysis.hidden_premise_unstated_assumption
                                  ?.ceteris_paribus_fragility || "—"}
                              </div>
                            </div>

                            <div className="rounded-xl border border-white/10 bg-white/[0.02] p-3 space-y-1">
                              <div className="font-semibold text-[#F3D47C]">
                                (d) Causal / Quantitative Mechanism
                              </div>
                              <p className="font-mono text-[11px] text-[#5EEAD4]">
                                {turnAnalysis.quantitative_causal_mechanism
                                  ?.stock_flow_or_equilibrium_relation || "—"}
                              </p>
                              <div className="text-[11px] text-[#F5F5F7]/75">
                                Omitted Base Rate:{" "}
                                {turnAnalysis.quantitative_causal_mechanism
                                  ?.omitted_denominator_or_base_rate || "—"}
                              </div>
                            </div>

                            <div className="sm:col-span-2 rounded-xl border border-rose-400/30 bg-rose-500/10 p-3 space-y-1">
                              <div className="font-semibold text-rose-200">
                                (e) Epistemic Blind Spot &amp; Target Probe
                              </div>
                              <p className="text-[#F5F5F7]/90">
                                {turnAnalysis.epistemic_blind_spot?.primary_blind_spot || "—"}
                              </p>
                              <p className="text-[#F3D47C] font-medium">
                                Probe:{" "}
                                {turnAnalysis.epistemic_blind_spot?.answer_asking_probe || "—"}
                              </p>
                            </div>
                          </div>
                        ) : null}
                      </div>
                    )}
                  </div>
                );
              })}

              {/* 5-Round Adversarial Viva Voce Cross-Examination Arena */}
              {(view.phase === "ADVERSARIAL_VIVA_DEFENSE" || view.phase === "COMPLETED") && (
                <div className="rounded-2xl border border-rose-400/35 bg-rose-500/5 p-5 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
                    <div className="flex items-center gap-2">
                      <ShieldAlert className="h-4 w-4 text-rose-400" />
                      <h4 className="text-xs font-bold uppercase tracking-wider text-rose-200">
                        5-Round Quaestio Disputata / Viva Voce Cross-Examination (D01–D05)
                      </h4>
                    </div>
                    <span className="pill pill-rose text-xs">
                      {view.viva_rounds.filter((r) => r.learner_rebuttal).length} / 5 Rounds
                      Defended
                    </span>
                  </div>

                  <div className="space-y-3">
                    {view.viva_rounds.map((r) => {
                      const isDone = Boolean(r.learner_rebuttal);
                      const isActive = r.verdict === "active";
                      return (
                        <div
                          key={r.round_code}
                          className={`rounded-xl border p-4 space-y-2 text-xs ${
                            isActive
                              ? "border-[#E5B84B]/65 bg-[#E5B84B]/10"
                              : isDone
                                ? "border-emerald-400/30 bg-emerald-500/5"
                                : "border-white/10 bg-black/25 opacity-65"
                          }`}
                        >
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="font-semibold text-[#F3D47C]">{r.attack_title}</span>
                            <span
                              className={`pill text-[11px] ${
                                isDone
                                  ? "pill-emerald"
                                  : isActive
                                    ? "pill-amber"
                                    : "pill-violet"
                              }`}
                            >
                              {isDone
                                ? `${r.verdict.toUpperCase()} (${r.round_score_20}/20)`
                                : r.verdict.toUpperCase()}
                            </span>
                          </div>
                          <div className="text-[#F5F5F7]/90">
                            <MarkdownMath content={r.examiner_challenge} />
                          </div>
                          {r.learner_rebuttal && (
                            <div className="rounded-lg border border-white/10 bg-black/40 p-3 space-y-1">
                              <div className="text-xs font-semibold uppercase text-[#5EEAD4]">
                                Your Viva Voce Rebuttal:
                              </div>
                              <p className="text-[#F5F5F7]/90">{r.learner_rebuttal}</p>
                              {r.diagnostic_feedback && (
                                <p className="text-xs text-emerald-300 pt-1">
                                  {r.diagnostic_feedback}
                                </p>
                              )}
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Final 100-Point Cold-Grader Diagnostic Rubric & 5-Dimension Scorecard */}
              {view.thesis?.scorecard && view.thesis.scorecard.total_score_100 !== undefined && (
                <div className="rounded-2xl border border-emerald-400/40 bg-emerald-500/10 p-5 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
                    <div className="flex items-center gap-2">
                      <Award className="h-5 w-5 text-[#E5B84B]" />
                      <div>
                        <h4 className="text-sm font-bold text-[#F3D47C]">
                          100-Point Cold-Grader Diagnostic Rubric &amp; 5-Dimension Scorecard
                        </h4>
                        <p className="text-xs text-emerald-200">
                          {view.thesis.scorecard.grade_band}
                        </p>
                      </div>
                    </div>
                    <div className="text-2xl font-bold font-mono text-[#E5B84B]">
                      {view.thesis.scorecard.total_score_100} / 100
                    </div>
                  </div>

                  <p className="text-xs text-[#F5F5F7]/90">
                    {view.thesis.scorecard.executive_verdict}
                  </p>

                  <div className="space-y-2">
                    {(view.thesis.scorecard.dimensions || []).map((d) => (
                      <div
                        key={d.id}
                        className="rounded-xl border border-white/10 bg-black/35 p-3 space-y-1 text-xs"
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-semibold text-[#F3D47C]">{d.label}</span>
                          <span className="font-mono font-bold text-[#5EEAD4]">
                            {d.score} / {d.max_score}
                          </span>
                        </div>
                        <p className="text-xs text-[#F5F5F7]/75">{d.note}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div ref={chatEndRef} />
            </div>

            {/* Bottom Input Console */}
            {view.phase === "INQUIRY" && (
              <form
                onSubmit={handleSendInquiryTurn}
                className="border-t border-white/10 bg-black/45 p-4 space-y-2.5"
              >
                <textarea
                  rows={3}
                  value={turnInput}
                  onChange={(e) => setTurnInput(e.target.value)}
                  placeholder="Stake your structural claim, causal DAG, or counterfactual falsifier — or ask Krishna an inquiry question..."
                  className="glass-input w-full rounded-2xl p-3 text-sm"
                />
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => setShowPrunedInput((v) => !v)}
                      className="btn-ghost rounded-xl px-2.5 py-1.5 text-xs text-[#F5F5F7]/75 cursor-pointer"
                    >
                      {showPrunedInput ? "Hide Pruned Branch Note" : "+ Log Pruned Branch"}
                    </button>
                    {showPrunedInput && (
                      <input
                        type="text"
                        value={prunedNoteInput}
                        onChange={(e) => setPrunedNoteInput(e.target.value)}
                        placeholder="Discarded hypothesis..."
                        className="glass-input rounded-xl px-3 py-1.5 text-xs w-64"
                      />
                    )}
                  </div>
                  <button
                    type="submit"
                    disabled={sending || !turnInput.trim()}
                    className="btn-gold inline-flex items-center gap-2 rounded-xl px-5 py-2 text-xs font-bold cursor-pointer disabled:opacity-40"
                  >
                    {sending ? (
                      <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    ) : (
                      <Send className="h-3.5 w-3.5" />
                    )}
                    <span>Transmit Dialectical Turn</span>
                  </button>
                </div>
              </form>
            )}

            {view.phase === "ADVERSARIAL_VIVA_DEFENSE" && (
              <div className="border-t border-rose-400/30 bg-black/50 p-4 space-y-2.5">
                <div className="text-xs font-semibold text-rose-200">
                  Defending {activeVivaRound?.attack_title || "Viva Voce Cross-Examination"}:
                </div>
                <textarea
                  rows={3}
                  value={vivaRebuttalInput}
                  onChange={(e) => setVivaRebuttalInput(e.target.value)}
                  placeholder="Deliver your quantitative & structural rebuttal to the examiner's attack..."
                  className="glass-input w-full rounded-2xl p-3 text-sm"
                />
                <div className="flex flex-wrap items-center justify-end gap-2">
                  <button
                    type="button"
                    onClick={() => void handleSendVivaRebuttal(true)}
                    disabled={sending || !vivaRebuttalInput.trim()}
                    className="btn-ghost-gold rounded-xl px-3.5 py-2 text-xs font-semibold cursor-pointer disabled:opacity-40"
                  >
                    Submit &amp; Run Final 100-Pt Cold Grader Now
                  </button>
                  <button
                    type="button"
                    onClick={() => void handleSendVivaRebuttal(false)}
                    disabled={sending || !vivaRebuttalInput.trim()}
                    className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-4 py-2 text-xs font-bold cursor-pointer disabled:opacity-40"
                  >
                    {sending ? (
                      <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    ) : (
                      <Send className="h-3.5 w-3.5" />
                    )}
                    <span>
                      Submit Round Rebuttal ({activeVivaRound?.round_code || "Viva"})
                    </span>
                  </button>
                </div>
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
}

export default MasterConundrumPage;
