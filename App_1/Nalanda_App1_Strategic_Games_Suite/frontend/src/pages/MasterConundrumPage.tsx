import { ChangeEvent, FormEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  Award,
  BookOpen,
  CheckCircle2,
  Compass,
  ExternalLink,
  FileText,
  Flame,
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
} from "lucide-react";
import {
  fetchMasterConundrumCatalog,
  fetchMasterConundrumSession,
  startMasterConundrumSession,
  stopAndUploadMasterThesis,
  submitMasterConundrumTurn,
  submitMasterVivaDefense,
} from "../api/client";
import type {
  CodexTaxonomyNode,
  MasterConundrumCatalogItem,
  MasterConundrumSessionView,
  MasterLockedPillar,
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

  const [view, setView] = useState<MasterConundrumSessionView | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [sending, setSending] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Left Pane tab: "pack" | "pointers" | "sources"
  const [leftTab, setLeftTab] = useState<"pack" | "pointers" | "sources">("pack");
  // Right Pane tab: "codex" | "pillars" | "bricks" | "pruned"
  const [rightTab, setRightTab] = useState<"codex" | "pillars" | "bricks" | "pruned">("pillars");

  // Center Pane Inquiry input
  const [turnInput, setTurnInput] = useState<string>("");
  const [prunedNoteInput, setPrunedNoteInput] = useState<string>("");

  // Stop & Upload Thesis Modal / Drawer state
  const [showThesisDrawer, setShowThesisDrawer] = useState<boolean>(false);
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
        setErrorMsg(err instanceof Error ? err.message : "Failed to load Master Conundrum catalog.");
      });
  }, [selectedConundrumId]);

  const loadSession = useCallback(async (sid: string) => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const s = await fetchMasterConundrumSession(sid);
      setView(s);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to load Master Conundrum session.");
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
      navigate(`/master-conundrum/${encodeURIComponent(s.session_id)}`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to start Master Conundrum session.");
    } finally {
      setSending(false);
    }
  };

  const handleSendInquiryTurn = async (e?: FormEvent) => {
    e?.preventDefault();
    if (!view || sending || !turnInput.trim()) return;
    setSending(true);
    setErrorMsg(null);
    try {
      const updated = await submitMasterConundrumTurn(view.session_id, {
        message: turnInput.trim(),
        locked_pillars: view.locked_pillars,
        thesis_bricks: view.thesis_bricks,
        pruned_branch_note: prunedNoteInput.trim() || undefined,
      });
      setView(updated);
      setTurnInput("");
      setPrunedNoteInput("");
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
      (lockedPillarsMd || "- Pillar 1: Primary structural driver isolated from 70/30 Knowledge Pack telemetry.\n") +
      `\n\n## II. Synthesized Codex Thesis Bricks\n` +
      (lockedBricksMd || "- Core ontological and dynamic stock-flow commitments verified across inquiry turns.\n") +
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
      setErrorMsg("Please upload a .md/.txt thesis file or enter at least 20 characters of thesis prose.");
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
      setShowThesisDrawer(false);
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
      setErrorMsg(err instanceof Error ? err.message : "Failed to submit Viva Voce rebuttal.");
    } finally {
      setSending(false);
    }
  };

  const handleUpdatePillarField = (slot: number, field: keyof MasterLockedPillar, value: string | boolean) => {
    if (!view) return;
    const nextPillars = view.locked_pillars.map((p) =>
      p.slot === slot ? { ...p, [field]: value } : p,
    );
    setView({ ...view, locked_pillars: nextPillars });
  };

  return (
    <div className="mx-auto max-w-[1680px] space-y-4 px-4 py-4 sm:px-6">
      {/* Top Studio Header Strip */}
      <div className="liquid-glass p-4 sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2 text-[11px] uppercase tracking-[0.24em] text-[#e8b84b]">
              <Flame className="h-3.5 w-3.5 text-[#e8b84b]" />
              <span>Unified Master Track (`master_conundrum_viva`)</span>
              <span className="pill pill-teal text-[10px]">
                Unbounded 1..200+ Turns · O(1) 5-Turn Compaction
              </span>
              <span className="pill pill-violet text-[10px]">
                35-Node Universal Codex · 5-Round Viva Voce
              </span>
            </div>
            <h2 className="text-xl font-semibold tracking-tight text-[#f6dfa0] sm:text-2xl">
              Master Guiding-Hand Conundrum &amp; Viva Voce Studio
            </h2>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {view && view.phase === "INQUIRY" && (
              <button
                type="button"
                onClick={() => {
                  if (!thesisDraft.trim()) handleAutoCompileThesisFromBricks();
                  setShowThesisDrawer((v) => !v);
                }}
                className="inline-flex items-center gap-2 rounded-xl border border-rose-400/50 bg-gradient-to-r from-rose-500/25 to-[#e8b84b]/25 px-4 py-2 text-xs font-bold text-[#f6dfa0] shadow-[0_0_20px_rgba(232,184,75,0.25)] hover:border-[#e8b84b] cursor-pointer"
              >
                <Square className="h-3.5 w-3.5 fill-rose-400 text-rose-400" />
                <span>[STOP &amp; UPLOAD / SUBMIT THESIS]</span>
              </button>
            )}
            {view && (
              <button
                type="button"
                onClick={() => {
                  setView(null);
                  navigate("/master-conundrum");
                }}
                className="btn-ghost rounded-xl px-3 py-2 text-xs cursor-pointer"
              >
                Switch / New Conundrum
              </button>
            )}
          </div>
        </div>
      </div>

      {errorMsg && (
        <div role="alert" className="glass rounded-xl border-rose-500/40 p-3 text-xs text-rose-200">
          {errorMsg}
        </div>
      )}

      {/* Conundrum Launcher View when no active session */}
      {!view && !loading && (
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Left 7 Cols: 18-Axis Goldmine Seed Conundrum Catalog */}
          <div className="lg:col-span-7 glass rounded-2xl p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-white/10 pb-3">
              <div className="flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-[#e8b84b]" />
                <h3 className="text-sm font-semibold text-[#f6dfa0]">
                  18-Axis Goldmine Conundrum Catalog (70/30 Dialectical-Anomaly Starter Packs)
                </h3>
              </div>
              <span className="pill pill-amber">{catalog.length} Goldmine Seeds</span>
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
                        ? "border-[#e8b84b]/60 bg-[#e8b84b]/10"
                        : "border-white/10 bg-white/[0.02] hover:border-[#e8b84b]/30"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-mono text-[11px] text-[#5eead4]">{item.conundrum_id}</span>
                      <span className="pill pill-emerald text-[10px]">
                        18-Axis Score: {item.eighteen_axis_score}/100
                      </span>
                    </div>
                    <h4 className="mt-1 text-sm font-semibold text-[#f6dfa0]">{item.title}</h4>
                    <div className="mt-1 text-[11px] text-[#e8b84b]/90">{item.angle}</div>
                    <p className="mt-2 text-xs leading-relaxed text-[#f3efe4]/75">{item.prompt}</p>
                    <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap gap-1">
                        {item.activated_codex_nodes.slice(0, 8).map((nid) => (
                          <span
                            key={nid}
                            className="rounded-md border border-white/10 bg-black/30 px-1.5 py-0.5 font-mono text-[10px] text-[#cfc8ff]"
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
                        className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 text-xs font-semibold cursor-pointer"
                      >
                        {sending && selectedConundrumId === item.conundrum_id ? (
                          <Loader2 className="h-3.5 w-3.5 animate-spin" />
                        ) : (
                          <Sparkles className="h-3.5 w-3.5" />
                        )}
                        <span>Launch 3-Pane Studio</span>
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Right 5 Cols: Custom Goldmine Conundrum Generator + 35-Node Codex Preview */}
          <div className="lg:col-span-5 space-y-5">
            <div className="glass-strong rounded-2xl border border-[#e8b84b]/30 p-5 space-y-3.5">
              <div className="flex items-center gap-2 border-b border-white/10 pb-2.5">
                <Plus className="h-4 w-4 text-[#5eead4]" />
                <h3 className="text-sm font-semibold text-[#f6dfa0]">
                  Or Forge a Custom Domain-Agnostic Conundrum
                </h3>
              </div>

              <div className="space-y-2.5 text-xs">
                <div>
                  <label className="block text-[11px] text-[#f3efe4]/70 mb-1">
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
                  <label className="block text-[11px] text-[#f3efe4]/70 mb-1">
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
                  <label className="block text-[11px] text-[#f3efe4]/70 mb-1">
                    Conundrum Paradox &amp; Empirical Tension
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
                  {sending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Flame className="h-4 w-4" />}
                  <span>
                    {customPrompt.trim()
                      ? "Generate Custom 70/30 Knowledge Pack & Start"
                      : `Launch Selected Conundrum (${selectedConundrumId})`}
                  </span>
                </button>
              </div>
            </div>

            <div className="glass rounded-2xl p-5 space-y-3">
              <div className="flex items-center justify-between border-b border-white/10 pb-2.5">
                <span className="text-xs font-semibold text-[#f6dfa0]">
                  7-Domain / 35-Node Universal Codex Taxonomy
                </span>
                <span className="pill pill-violet text-[10px]">{codexCatalog.length || 35} Primitives</span>
              </div>
              <div className="max-h-72 overflow-y-auto space-y-1.5 pr-1 text-xs">
                {codexCatalog.map((node) => (
                  <div
                    key={node.node_id}
                    className="rounded-xl border border-white/10 bg-black/25 p-2.5 space-y-0.5"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-mono font-semibold text-[#e8b84b]">{node.node_id}</span>
                      <span className="text-[10px] text-[#5eead4]">{node.domain_name}</span>
                    </div>
                    <div className="font-semibold text-[#f3efe4]">{node.primitive_name}</div>
                    <div className="text-[11px] text-[#f3efe4]/65">{node.formal_mechanism}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {loading && (
        <div className="glass rounded-2xl p-12 text-center text-sm text-[#f6dfa0]">
          <Loader2 className="mx-auto mb-2 h-6 w-6 animate-spin text-[#e8b84b]" />
          Loading 3-Pane Master Conundrum &amp; Viva Voce Studio…
        </div>
      )}

      {/* Active 3-Pane IDE Layout */}
      {view && !loading && (
        <div className="grid gap-4 lg:grid-cols-12">
          {/* LEFT PANE (4 Cols): 70/30 Knowledge Pack + Guiding-Hand Reading Pointers + Live Open-Box Delta-RAG Source Feed */}
          <section className="lg:col-span-4 glass flex flex-col overflow-hidden rounded-2xl h-[calc(100dvh-11rem)] min-h-[640px]">
            <div className="flex items-center justify-between border-b border-white/10 bg-black/30 px-3.5 py-2.5">
              <div className="flex items-center gap-1">
                <button
                  type="button"
                  onClick={() => setLeftTab("pack")}
                  className={`rounded-lg px-2.5 py-1 text-[11px] font-semibold cursor-pointer ${
                    leftTab === "pack" ? "nav-active" : "text-[#f3efe4]/65 hover:text-white"
                  }`}
                >
                  <BookOpen className="inline h-3 w-3 mr-1" />
                  70/30 Pack
                </button>
                <button
                  type="button"
                  onClick={() => setLeftTab("pointers")}
                  className={`rounded-lg px-2.5 py-1 text-[11px] font-semibold cursor-pointer ${
                    leftTab === "pointers" ? "nav-active" : "text-[#f3efe4]/65 hover:text-white"
                  }`}
                >
                  <Compass className="inline h-3 w-3 mr-1" />
                  Guiding Hand ({view.guiding_pointers.length})
                </button>
                <button
                  type="button"
                  onClick={() => setLeftTab("sources")}
                  className={`rounded-lg px-2.5 py-1 text-[11px] font-semibold cursor-pointer ${
                    leftTab === "sources" ? "nav-active" : "text-[#f3efe4]/65 hover:text-white"
                  }`}
                >
                  <Layers className="inline h-3 w-3 mr-1" />
                  Delta-RAG ({view.open_box_sources.length})
                </button>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-3 text-xs">
              {leftTab === "pack" && (
                <div className="prose-nalanda text-xs leading-relaxed">
                  <MarkdownMath content={view.knowledge_pack_md} />
                </div>
              )}

              {leftTab === "pointers" && (
                <div className="space-y-3">
                  <div className="rounded-xl border border-[#e8b84b]/30 bg-[#e8b84b]/10 p-3 text-[11px] text-[#f6dfa0]">
                    <strong>Guiding-Hand Reading Pointers:</strong> Whenever you ask a question or probe a new causal mechanism, Krishna points you to the exact primary text section and Codex node without spoiling the synthesis.
                  </div>
                  {view.guiding_pointers.map((ptr) => (
                    <div
                      key={ptr.pointer_id}
                      className="rounded-xl border border-white/10 bg-black/35 p-3.5 space-y-1.5"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-mono text-[10px] text-[#5eead4]">{ptr.pointer_id}</span>
                        <span className="pill pill-violet font-mono text-[10px]">
                          {ptr.codex_node_id}
                        </span>
                      </div>
                      <div className="text-[#f6dfa0] font-semibold">
                        Where to Look: {ptr.where_to_look}
                      </div>
                      <p className="text-[#f3efe4]/80 leading-relaxed">{ptr.what_to_read}</p>
                      <div className="rounded-lg border border-[#5eead4]/25 bg-[#5eead4]/10 p-2 text-[11px] text-[#5eead4]">
                        <strong>Diagnostic Question:</strong> {ptr.guiding_question}
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {leftTab === "sources" && (
                <div className="space-y-3">
                  <div className="rounded-xl border border-[#5eead4]/30 bg-[#5eead4]/10 p-3 text-[11px] text-[#5eead4]">
                    <strong>Live Open-Box Delta-RAG Feed:</strong> Books, empirical papers, regulatory disclosures, and transcripts scraped at Turn 0 and dynamically during inquiry turns.
                  </div>
                  {view.open_box_sources.map((src) => (
                    <div
                      key={src.source_id}
                      className="rounded-xl border border-white/10 bg-black/35 p-3 space-y-1.5"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-1">
                        <span className="pill pill-amber text-[10px]">
                          Turn {src.ingested_at_turn} · {src.source_type.toUpperCase()}
                        </span>
                        <span className="pill pill-violet font-mono text-[10px]">
                          {src.codex_node_id}
                        </span>
                      </div>
                      <a
                        href={src.url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 font-semibold text-[#f6dfa0] hover:underline"
                      >
                        <span>{src.title}</span>
                        <ExternalLink className="h-3 w-3 shrink-0" />
                      </a>
                      <div className="text-[10px] text-[#f3efe4]/55">
                        {src.author_or_channel} · Credibility: {src.credibility_score}%
                      </div>
                      <p className="text-[11px] text-[#f3efe4]/80">{src.excerpt_md}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </section>

          {/* CENTER PANE (5 Cols): Unbounded Bidirectional Inquiry Console + Archetype & 12-Axis Badge + Delta I_t + Stop & Upload Thesis + 5-Round Viva Voce */}
          <section className="lg:col-span-5 glass flex flex-col overflow-hidden rounded-2xl h-[calc(100dvh-11rem)] min-h-[640px]">
            {/* Telemetry & Archetype Bar */}
            <div className="border-b border-white/10 bg-black/40 px-4 py-2.5 space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-1.5">
                  <span className="pill pill-amber font-mono text-[10px]">
                    Turn {view.turn_index} / ∞
                  </span>
                  <span className="pill pill-violet text-[10px]">
                    {view.active_archetype.replace("ARCHETYPE_", "A")}
                  </span>
                  <span
                    className={`pill font-mono text-[10px] ${
                      view.reassurance_loop_warning ? "pill-rose" : "pill-emerald"
                    }`}
                    title="Marginal Information Gain (Delta I_t)"
                  >
                    ΔI_t = {view.marginal_info_gain.toFixed(2)}
                  </span>
                </div>

                {view.phase === "INQUIRY" && (
                  <button
                    type="button"
                    onClick={() => {
                      if (!thesisDraft.trim()) handleAutoCompileThesisFromBricks();
                      setShowThesisDrawer((v) => !v);
                    }}
                    className="rounded-lg border border-rose-400/50 bg-rose-500/20 px-2.5 py-1 text-[10px] font-bold text-rose-200 hover:bg-rose-500/35 cursor-pointer"
                  >
                    [STOP &amp; UPLOAD THESIS]
                  </button>
                )}
              </div>

              {view.reassurance_loop_warning && (
                <div className="flex items-center gap-1.5 rounded-lg border border-amber-400/40 bg-amber-500/15 px-2.5 py-1 text-[11px] text-amber-200">
                  <AlertTriangle className="h-3.5 w-3.5 shrink-0 text-amber-300" />
                  <span>
                    Diminishing Epistemic Returns (ΔI_t &lt; 0.12): Reassurance-loop risk detected. Consider pressing [STOP &amp; UPLOAD THESIS].
                  </span>
                </div>
              )}

              {/* 12-Axis Continuous Epistemic Gradient Mini-Strip */}
              <div className="grid grid-cols-6 gap-1 pt-0.5">
                {view.gradient_axes.map((ax) => (
                  <div
                    key={ax.key}
                    className="rounded bg-white/[0.04] px-1.5 py-0.5"
                    title={`${ax.label}: ${Math.round(ax.value * 100)}%`}
                  >
                    <div className="flex items-center justify-between text-[9px] text-[#f3efe4]/60">
                      <span className="truncate">{ax.label.split(".")[0]}</span>
                      <span className="font-mono text-[#5eead4]">{Math.round(ax.value * 100)}%</span>
                    </div>
                    <div className="mt-0.5 h-1 w-full overflow-hidden rounded-full bg-black/50">
                      <div
                        className="h-full bg-gradient-to-r from-[#e8b84b] to-[#5eead4]"
                        style={{ width: `${Math.min(100, Math.round(ax.value * 100))}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Thesis Upload & Editor Drawer (when [STOP & UPLOAD THESIS] is toggled) */}
            {showThesisDrawer && view.phase === "INQUIRY" && (
              <div className="border-b border-[#e8b84b]/40 bg-[#080814]/95 p-4 space-y-3 overflow-y-auto max-h-[65%]">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#e8b84b]">
                    <Upload className="h-4 w-4" />
                    <span>Stop Inquiry &amp; Upload / Submit 4-Pillar Master Thesis</span>
                  </div>
                  <button
                    type="button"
                    onClick={() => setShowThesisDrawer(false)}
                    className="text-xs text-[#f3efe4]/60 hover:text-white cursor-pointer"
                  >
                    Close
                  </button>
                </div>

                <div className="flex flex-wrap items-center gap-2 text-xs">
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
                    <Sparkles className="h-3.5 w-3.5 text-[#5eead4]" />
                    <span>Pre-Fill from Locked Pillars &amp; Bricks</span>
                  </button>
                  <span className="font-mono text-[11px] text-[#5eead4]">{thesisFilename}</span>
                </div>

                <textarea
                  rows={8}
                  value={thesisDraft}
                  onChange={(e) => setThesisDraft(e.target.value)}
                  placeholder="Write or upload your 4-Pillar Master Thesis (.md / .txt)..."
                  className="glass-input w-full rounded-xl p-3 font-mono text-xs"
                />

                <input
                  type="text"
                  value={falsifierDraft}
                  onChange={(e) => setFalsifierDraft(e.target.value)}
                  placeholder="4-Part Ex-Ante Hard Falsifier (Metric + Threshold + Horizon -> Model Revision)..."
                  className="glass-input w-full rounded-xl px-3 py-2 text-xs"
                />

                <button
                  type="button"
                  onClick={() => void handleStopAndSubmitThesis()}
                  disabled={sending}
                  className="btn-gold w-full inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold cursor-pointer"
                >
                  {sending ? <Loader2 className="h-4 w-4 animate-spin" /> : <ShieldAlert className="h-4 w-4" />}
                  <span>Lock Thesis &amp; Launch 5-Round Adversarial Viva Voce Defense (D01–D05)</span>
                </button>
              </div>
            )}

            {/* Main Scrollable Console: Inquiry Transcript + Viva Voce Arena + Final 100-Point Scorecard */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {/* Inquiry Turns */}
              {view.turns.map((t, idx) => {
                const isTutor = t.role === "tutor";
                return (
                  <div
                    key={`${t.turn_index}-${t.role}-${idx}`}
                    className={`flex flex-col gap-1 ${
                      isTutor ? "mr-auto max-w-[95%]" : "ml-auto max-w-[90%] items-end"
                    }`}
                  >
                    <div className="flex items-center gap-2 px-1">
                      <span
                        className={`text-[10px] font-semibold uppercase tracking-wider ${
                          isTutor ? "text-[#e8b84b]" : "text-[#5eead4]"
                        }`}
                      >
                        {isTutor ? "Krishna · Guiding Hand" : "You (Vibhor)"} · Turn {t.turn_index}
                      </span>
                      {t.move_selected && (
                        <span className="pill pill-violet text-[9px]">{t.move_selected}</span>
                      )}
                    </div>
                    <div className={`px-4 py-3 text-xs ${isTutor ? "bubble-ai" : "bubble-user"}`}>
                      {isTutor ? (
                        <KrishnaResponse text={t.raw_text} />
                      ) : (
                        <MarkdownMath content={t.raw_text} />
                      )}
                    </div>
                  </div>
                );
              })}

              {/* 5-Round Adversarial Viva Voce Defense Arena */}
              {(view.phase === "ADVERSARIAL_VIVA_DEFENSE" || view.phase === "COMPLETED") && (
                <div className="rounded-2xl border border-rose-400/35 bg-rose-500/5 p-4 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-2.5">
                    <div className="flex items-center gap-2">
                      <ShieldAlert className="h-4 w-4 text-rose-400" />
                      <h4 className="text-xs font-bold uppercase tracking-wider text-rose-200">
                        5-Round Quaestio Disputata / Viva Voce Cross-Examination (D01–D05)
                      </h4>
                    </div>
                    <span className="pill pill-rose text-[10px]">
                      {view.viva_rounds.filter((r) => r.learner_rebuttal).length} / 5 Rounds Defended
                    </span>
                  </div>

                  {view.thesis && (
                    <div className="rounded-xl border border-[#e8b84b]/30 bg-black/40 p-3 text-xs space-y-1">
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-[#f6dfa0]">
                          Locked Thesis ({view.thesis.filename} · Stopped at Turn {view.thesis.stopped_at_turn})
                        </span>
                        <span className="pill pill-amber text-[10px]">{view.thesis.status.toUpperCase()}</span>
                      </div>
                      <div className="max-h-32 overflow-y-auto text-[11px] text-[#f3efe4]/80">
                        <MarkdownMath content={view.thesis.thesis_markdown} />
                      </div>
                    </div>
                  )}

                  <div className="space-y-3">
                    {view.viva_rounds.map((r) => {
                      const isDone = Boolean(r.learner_rebuttal);
                      const isActive = r.verdict === "active";
                      return (
                        <div
                          key={r.round_code}
                          className={`rounded-xl border p-3.5 space-y-2 text-xs ${
                            isActive
                              ? "border-[#e8b84b]/60 bg-[#e8b84b]/10"
                              : isDone
                                ? "border-emerald-400/30 bg-emerald-500/5"
                                : "border-white/10 bg-black/25 opacity-65"
                          }`}
                        >
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="font-semibold text-[#f6dfa0]">{r.attack_title}</span>
                            <span
                              className={`pill text-[10px] ${
                                isDone ? "pill-emerald" : isActive ? "pill-amber" : "pill-violet"
                              }`}
                            >
                              {isDone ? `${r.verdict.toUpperCase()} (${r.round_score_20}/20)` : r.verdict.toUpperCase()}
                            </span>
                          </div>
                          <div className="text-[#f3efe4]/85">
                            <MarkdownMath content={r.examiner_challenge} />
                          </div>
                          {r.learner_rebuttal && (
                            <div className="rounded-lg border border-white/10 bg-black/40 p-2.5 space-y-1">
                              <div className="text-[10px] font-semibold uppercase text-[#5eead4]">
                                Your Viva Voce Rebuttal:
                              </div>
                              <p className="text-[#f3efe4]/90">{r.learner_rebuttal}</p>
                              {r.diagnostic_feedback && (
                                <p className="text-[11px] text-emerald-300 pt-1">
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
                      <Award className="h-5 w-5 text-[#e8b84b]" />
                      <div>
                        <h4 className="text-sm font-bold text-[#f6dfa0]">
                          100-Point Cold-Grader Diagnostic Rubric &amp; 5-Dimension Scorecard
                        </h4>
                        <p className="text-[11px] text-emerald-200">
                          {view.thesis.scorecard.grade_band}
                        </p>
                      </div>
                    </div>
                    <div className="text-2xl font-bold font-mono text-[#e8b84b]">
                      {view.thesis.scorecard.total_score_100} / 100
                    </div>
                  </div>

                  <p className="text-xs text-[#f3efe4]/90">
                    {view.thesis.scorecard.executive_verdict}
                  </p>

                  <div className="space-y-2">
                    {(view.thesis.scorecard.dimensions || []).map((d) => (
                      <div
                        key={d.id}
                        className="rounded-xl border border-white/10 bg-black/35 p-3 space-y-1 text-xs"
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-semibold text-[#f6dfa0]">{d.label}</span>
                          <span className="font-mono font-bold text-[#5eead4]">
                            {d.score} / {d.max_score}
                          </span>
                        </div>
                        <p className="text-[11px] text-[#f3efe4]/70">{d.note}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div ref={chatEndRef} />
            </div>

            {/* Bottom Input Console (Inquiry Mode vs. Viva Voce Defense Mode) */}
            {view.phase === "INQUIRY" && (
              <form onSubmit={handleSendInquiryTurn} className="border-t border-white/10 bg-black/45 p-3 space-y-2">
                <textarea
                  rows={3}
                  value={turnInput}
                  onChange={(e) => setTurnInput(e.target.value)}
                  placeholder="Ask Krishna any question (triggers Open-Box Delta-RAG + Guiding-Hand reading pointer) OR stake your next structural claim/framework/model..."
                  className="glass-input w-full rounded-xl p-2.5 text-xs"
                />
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <input
                    type="text"
                    value={prunedNoteInput}
                    onChange={(e) => setPrunedNoteInput(e.target.value)}
                    placeholder="Optional: log pruned branch / discarded hypothesis..."
                    className="glass-input flex-1 rounded-xl px-2.5 py-1.5 text-[11px]"
                  />
                  <button
                    type="submit"
                    disabled={sending || !turnInput.trim()}
                    className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-4 py-2 text-xs font-semibold cursor-pointer disabled:opacity-40"
                  >
                    {sending ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Send className="h-3.5 w-3.5" />}
                    <span>Send Inquiry / Argument Turn</span>
                  </button>
                </div>
              </form>
            )}

            {view.phase === "ADVERSARIAL_VIVA_DEFENSE" && (
              <div className="border-t border-rose-400/30 bg-black/50 p-3 space-y-2">
                <div className="text-[11px] font-semibold text-rose-200">
                  Defending {activeVivaRound?.attack_title || "Viva Voce Cross-Examination"}:
                </div>
                <textarea
                  rows={3}
                  value={vivaRebuttalInput}
                  onChange={(e) => setVivaRebuttalInput(e.target.value)}
                  placeholder="Deliver your quantitative & structural rebuttal to the examiner's attack..."
                  className="glass-input w-full rounded-xl p-2.5 text-xs"
                />
                <div className="flex flex-wrap items-center justify-end gap-2">
                  <button
                    type="button"
                    onClick={() => void handleSendVivaRebuttal(true)}
                    disabled={sending || !vivaRebuttalInput.trim()}
                    className="btn-ghost-gold rounded-xl px-3 py-1.5 text-xs font-semibold cursor-pointer disabled:opacity-40"
                  >
                    Submit &amp; Run Final 100-Pt Cold Grader Now
                  </button>
                  <button
                    type="button"
                    onClick={() => void handleSendVivaRebuttal(false)}
                    disabled={sending || !vivaRebuttalInput.trim()}
                    className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-4 py-1.5 text-xs font-semibold cursor-pointer disabled:opacity-40"
                  >
                    {sending ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Send className="h-3.5 w-3.5" />}
                    <span>Submit Round Rebuttal ({activeVivaRound?.round_code || "Viva"})</span>
                  </button>
                </div>
              </div>
            )}
          </section>

          {/* RIGHT PANE (3 Cols): Live Externalized Codex (35-Node Coverage Bar w/ 80% Sufficiency Marker, 4 Load-Bearing Pillars Canvas, 10 Thesis Bricks, Pruned Branches Drawer) */}
          <section className="lg:col-span-3 glass flex flex-col overflow-hidden rounded-2xl h-[calc(100dvh-11rem)] min-h-[640px]">
            {/* 35-Node Universal Codex Coverage Bar with 80% Sufficiency Marker */}
            <div className="border-b border-white/10 bg-black/35 p-3.5 space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-[#f6dfa0]">
                  35-Node Universal Codex Coverage
                </span>
                <span className="font-mono font-bold text-[#5eead4]">
                  {view.codex_coverage_pct}% ({view.activated_codex_nodes.length}/35)
                </span>
              </div>
              <div className="relative h-2.5 w-full overflow-hidden rounded-full bg-black/60">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-[#e8b84b] to-[#5eead4] transition-all duration-300"
                  style={{ width: `${Math.min(100, view.codex_coverage_pct)}%` }}
                />
                {/* 80% Sufficiency Marker */}
                <div
                  className="absolute top-0 bottom-0 w-0.5 bg-rose-400"
                  style={{ left: "80%" }}
                  title="80% Codex Sufficiency Marker"
                />
              </div>
              <div className="flex items-center justify-between text-[10px] text-[#f3efe4]/60">
                <span>O(1) 5-Turn Ledger Active</span>
                <span className="text-rose-300 font-semibold">80% Sufficiency Marker</span>
              </div>

              {/* Right Pane Sub-Navigation */}
              <div className="grid grid-cols-4 gap-1 pt-1">
                {(
                  [
                    { id: "pillars", label: "4 Pillars" },
                    { id: "bricks", label: "10 Bricks" },
                    { id: "codex", label: "35 Codex" },
                    { id: "pruned", label: `Pruned (${view.pruned_branches.length})` },
                  ] as const
                ).map((tab) => (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => setRightTab(tab.id)}
                    className={`rounded-lg py-1 text-[10px] font-semibold cursor-pointer ${
                      rightTab === tab.id ? "nav-active" : "text-[#f3efe4]/60 hover:text-white"
                    }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="flex-1 overflow-y-auto p-3.5 space-y-3 text-xs">
              {/* 4 Load-Bearing Pillars Canvas */}
              {rightTab === "pillars" && (
                <div className="space-y-3">
                  <div className="rounded-xl border border-[#e8b84b]/25 bg-[#e8b84b]/10 p-2.5 text-[11px] text-[#f6dfa0]">
                    <strong>4 Load-Bearing Pillars Canvas (Cowan 4±1 Working-Memory Limit):</strong> Restrict your thesis to at most 4 core causal pillars.
                  </div>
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
                        <span className="font-mono text-[11px] font-bold text-[#e8b84b]">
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
                        className="glass-input w-full rounded-lg p-2 text-[11px]"
                        placeholder="Causal mechanism (A -> M -> Y)..."
                      />
                    </div>
                  ))}
                </div>
              )}

              {/* 10 Codex Thesis Bricks */}
              {rightTab === "bricks" && (
                <div className="space-y-2.5">
                  <div className="rounded-xl border border-[#5eead4]/25 bg-[#5eead4]/10 p-2.5 text-[11px] text-[#5eead4]">
                    <strong>10 Codex Thesis Bricks:</strong> Micro-commitments crystallized during your inquiry turns.
                  </div>
                  {view.thesis_bricks.map((b) => (
                    <div
                      key={b.brick_id}
                      className={`rounded-xl border p-2.5 space-y-1 ${
                        b.status === "locked"
                          ? "border-emerald-400/30 bg-emerald-500/5"
                          : "border-white/10 bg-black/25"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-[#f6dfa0] text-[11px]">{b.label}</span>
                        <span
                          className={`pill text-[9px] ${
                            b.status === "locked" ? "pill-emerald" : "pill-amber"
                          }`}
                        >
                          {b.status === "locked" ? `T${b.updated_at_turn}` : "Pending"}
                        </span>
                      </div>
                      <p className="text-[11px] text-[#f3efe4]/80">
                        {b.content || "Awaiting commitment during inquiry..."}
                      </p>
                    </div>
                  ))}
                </div>
              )}

              {/* 35-Node Universal Codex Matrix */}
              {rightTab === "codex" && (
                <div className="space-y-2">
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
                        <span className="font-mono font-bold text-[#e8b84b]">{node.node_id}</span>
                        <span
                          className={`pill text-[9px] ${
                            node.activated ? "pill-emerald" : "pill-violet"
                          }`}
                        >
                          {node.activated ? "ACTIVATED" : node.domain_code}
                        </span>
                      </div>
                      <div className="font-semibold text-[#f3efe4]">{node.primitive_name}</div>
                      <p className="text-[10px] text-[#f3efe4]/70">{node.formal_mechanism}</p>
                    </div>
                  ))}
                </div>
              )}

              {/* Pruned Branches & Episodic Compaction Ledger Drawer */}
              {rightTab === "pruned" && (
                <div className="space-y-3">
                  <div className="rounded-xl border border-white/10 bg-black/35 p-3 space-y-1.5">
                    <div className="text-[11px] font-bold uppercase text-[#e8b84b]">
                      Compacted O(1) EpistemicStateLedger
                    </div>
                    <p className="text-[11px] text-[#f3efe4]/80 font-mono whitespace-pre-wrap">
                      {view.compacted_summary}
                    </p>
                  </div>

                  <div className="space-y-2">
                    <div className="text-[11px] font-bold uppercase text-[#5eead4]">
                      Pruned Causal Branches ({view.pruned_branches.length})
                    </div>
                    {view.pruned_branches.length === 0 ? (
                      <p className="text-[11px] text-[#f3efe4]/50">
                        No branches pruned yet. Use Archetype 3 (ToT Fork) or the pruned-branch field below the inquiry box to log discarded hypotheses.
                      </p>
                    ) : (
                      view.pruned_branches.map((pb, idx) => (
                        <div
                          key={idx}
                          className="rounded-xl border border-rose-400/25 bg-rose-500/5 p-2.5 text-[11px]"
                        >
                          <span className="font-mono text-rose-300">Turn {pb.turn}: </span>
                          <span className="text-[#f3efe4]/85">{pb.branch}</span>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}

export default MasterConundrumPage;
