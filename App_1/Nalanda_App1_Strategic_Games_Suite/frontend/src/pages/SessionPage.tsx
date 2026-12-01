import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  AlertTriangle,
  Award,
  BookOpen,
  CheckCircle2,
  Compass,
  FlaskConical,
  Loader2,
  Lock,
  Package,
  ShieldCheck,
  Skull,
} from "lucide-react";
import {
  ApiError,
  createRun,
  fetchRunStatus,
  fetchSession,
  newUuid,
  submitTurn,
  transcribeNotesMulti,
} from "../api/client";
import type { SessionView, SympyAudit } from "../api/types";
import { CodexWorkspacePanel } from "../components/CodexWorkspacePanel";
import { ColdGradingPanel } from "../components/ColdGradingPanel";
import { FinalThesisModal } from "../components/FinalThesisModal";
import { MathDrillWorkspace } from "../components/MathDrillWorkspace";
import { ReadingRoomPane } from "../components/ReadingRoomPane";
import { UnifiedChatBox, type UnifiedChatMessage, type UnifiedSideTab } from "../components/UnifiedChatBox";
import { useSessionLocalStorage } from "../hooks/useSessionLocalStorage";

interface SessionPageProps {
  onJobRunningChange?: (running: boolean) => void;
}

type Track2LayoutMode = "balanced" | "study" | "spar";

export function SessionPage({ onJobRunningChange }: SessionPageProps) {
  const { id: sessionId = "" } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [session, setSession] = useState<SessionView | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [awaitingTurn, setAwaitingTurn] = useState(false);
  const [turnError, setTurnError] = useState<string | null>(null);
  const [activeMove, setActiveMove] = useState<string>("SOCRATIC_PROBE");
  const [sympyByTurn, setSympyByTurn] = useState<Record<number, SympyAudit>>({});

  const [forfeitPendingMessage, setForfeitPendingMessage] = useState<string | null>(null);
  const [showThesisModal, setShowThesisModal] = useState(false);
  const [lastThesisPayload, setLastThesisPayload] = useState<{
    thesis: string;
    falsifier: string;
  }>({ thesis: "", falsifier: "" });
  const [runningBackgroundJob, setRunningBackgroundJob] = useState(false);
  const [phaseGateNotice, setPhaseGateNotice] = useState<{
    passed: boolean;
    message: string;
  } | null>(null);

  const [track2LayoutRaw, setTrack2LayoutRaw] = useSessionLocalStorage(
    `nalanda_track2_layout_${sessionId}`,
    "balanced",
  );
  const track2Layout: Track2LayoutMode =
    track2LayoutRaw === "study" || track2LayoutRaw === "spar" ? track2LayoutRaw : "balanced";

  const mountedRef = useRef(true);
  const currentSessionIdRef = useRef(sessionId);
  const pollingJobRef = useRef<string | null>(null);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  useEffect(() => {
    currentSessionIdRef.current = sessionId;
    setSession(null);
    setLoading(true);
    setLoadError(null);
    setAwaitingTurn(false);
    setTurnError(null);
    setActiveMove("SOCRATIC_PROBE");
    setSympyByTurn({});
    setForfeitPendingMessage(null);
    setShowThesisModal(false);
    setPhaseGateNotice(null);
    setLastThesisPayload({ thesis: "", falsifier: "" });
    setRunningBackgroundJob(false);
    pollingJobRef.current = null;
  }, [sessionId]);

  useEffect(() => {
    onJobRunningChange?.(runningBackgroundJob);
  }, [runningBackgroundJob, onJobRunningChange]);

  useEffect(() => {
    return () => {
      onJobRunningChange?.(false);
    };
  }, [onJobRunningChange]);

  const loadSession = useCallback(async () => {
    if (!sessionId) return;
    try {
      const data = await fetchSession(sessionId);
      if (!mountedRef.current || currentSessionIdRef.current !== sessionId) return;
      setSession(data);
      setLoadError(null);
      const lastTutor = [...data.turns].reverse().find((t) => t.role === "tutor");
      if (lastTutor?.move_selected) {
        setActiveMove(lastTutor.move_selected);
      }
      const hydratedSympy: Record<number, SympyAudit> = {};
      for (const t of data.turns) {
        if (t.sympy_audit?.ran) {
          hydratedSympy[t.turn_index] = t.sympy_audit;
        }
      }
      if (Object.keys(hydratedSympy).length > 0) {
        setSympyByTurn((prev) => ({ ...prev, ...hydratedSympy }));
      }
    } catch (err) {
      if (mountedRef.current && currentSessionIdRef.current === sessionId) {
        setLoadError(err instanceof Error ? err.message : "Failed to load session.");
      }
    } finally {
      if (mountedRef.current && currentSessionIdRef.current === sessionId) {
        setLoading(false);
      }
    }
  }, [sessionId]);

  useEffect(() => {
    void loadSession();
  }, [loadSession]);

  const pollJobUntilDone = useCallback(
    async (jobId: string) => {
      if (pollingJobRef.current === jobId) return;
      const targetSessionId = currentSessionIdRef.current;
      pollingJobRef.current = jobId;
      setRunningBackgroundJob(true);
      let consecutiveErrors = 0;
      try {
        while (
          mountedRef.current &&
          pollingJobRef.current === jobId &&
          currentSessionIdRef.current === targetSessionId
        ) {
          try {
            const st = await fetchRunStatus(jobId);
            consecutiveErrors = 0;
            if (
              !mountedRef.current ||
              pollingJobRef.current !== jobId ||
              currentSessionIdRef.current !== targetSessionId
            ) {
              break;
            }
            if (st.status === "succeeded" || st.status === "failed" || st.status === "interrupted") {
              if (st.status !== "succeeded") {
                setTurnError(`Background job ${st.status}${st.error_code ? `: ${st.error_code}` : ""}`);
              } else if (st.run_type === "phase_gate") {
                const passed = Boolean(st.result_summary?.overall_pass);
                setPhaseGateNotice({
                  passed,
                  message: passed
                    ? "Phase-Gate Audit passed — you are ready to submit your Final Thesis."
                    : "Phase-Gate Audit flagged unresolved gaps — continue sparring before Final Thesis.",
                });
              }
              if (currentSessionIdRef.current === targetSessionId) {
                await loadSession();
              }
              break;
            }
          } catch (err) {
            if (err instanceof ApiError && err.status === 401) {
              if (
                mountedRef.current &&
                pollingJobRef.current === jobId &&
                currentSessionIdRef.current === targetSessionId
              ) {
                setTurnError("Authentication required (401). Please re-open via Start_Studio.");
              }
              break;
            }
            consecutiveErrors += 1;
            if (consecutiveErrors >= 5) {
              if (
                mountedRef.current &&
                pollingJobRef.current === jobId &&
                currentSessionIdRef.current === targetSessionId
              ) {
                setTurnError(
                  err instanceof Error ? err.message : "Lost connection while polling background job.",
                );
              }
              break;
            }
          }
          await new Promise((r) => setTimeout(r, 1200));
        }
      } finally {
        if (pollingJobRef.current === jobId) {
          pollingJobRef.current = null;
          if (mountedRef.current) {
            setRunningBackgroundJob(false);
          }
        }
      }
    },
    [loadSession],
  );

  useEffect(() => {
    if (
      session?.session_id === sessionId &&
      session.active_job_id &&
      pollingJobRef.current !== session.active_job_id
    ) {
      void pollJobUntilDone(session.active_job_id);
    }
  }, [session?.session_id, session?.active_job_id, sessionId, pollJobUntilDone]);

  const sendTurn = async (
    text: string,
    opts?: { requestPacket?: boolean; confirmForfeit?: boolean; alreadyLocked?: boolean },
  ): Promise<boolean> => {
    if (!sessionId || (!opts?.alreadyLocked && awaitingTurn)) return false;
    const targetSessionId = sessionId;
    if (!opts?.alreadyLocked) {
      setAwaitingTurn(true);
    }
    setTurnError(null);

    try {
      const resp = await submitTurn(targetSessionId, {
        client_turn_id: newUuid(),
        message: text,
        request_packet: opts?.requestPacket ?? false,
        confirm_forfeit: opts?.confirmForfeit ?? false,
      });

      if (!mountedRef.current || currentSessionIdRef.current !== targetSessionId) {
        return false;
      }

      setActiveMove(resp.move_selected);
      if (resp.sympy_audit?.ran) {
        setSympyByTurn((prev) => ({ ...prev, [resp.turn_index]: resp.sympy_audit }));
      }
      if (resp.hud.requires_forfeit_confirm && !opts?.confirmForfeit) {
        setForfeitPendingMessage(text);
      } else {
        setForfeitPendingMessage(null);
      }
      await loadSession();
      return true;
    } catch (err) {
      if (!mountedRef.current || currentSessionIdRef.current !== targetSessionId) {
        return false;
      }
      if (err instanceof ApiError && err.status === 409) {
        setTurnError(`${err.errorCode}: ${err.message}`);
        await loadSession();
      } else if (err instanceof ApiError && err.status === 401) {
        setTurnError("Session authentication required (401). Please re-open via Start_Studio.");
      } else {
        setTurnError(err instanceof Error ? err.message : "Failed to submit turn.");
      }
      return false;
    } finally {
      if (
        !opts?.alreadyLocked &&
        mountedRef.current &&
        currentSessionIdRef.current === targetSessionId
      ) {
        setAwaitingTurn(false);
      }
    }
  };

  const handleUnifiedSend = async (text: string, imagesBase64: string[]): Promise<boolean> => {
    if (awaitingTurn || runningBackgroundJob) return false;
    const targetSessionId = sessionId;
    setAwaitingTurn(true);
    setTurnError(null);
    try {
      let finalMessage = text.trim();
      if (imagesBase64.length > 0) {
        const ocr = await transcribeNotesMulti(imagesBase64);
        if (!mountedRef.current || currentSessionIdRef.current !== targetSessionId) {
          return false;
        }
        finalMessage = [finalMessage, ocr.transcribed_text].filter(Boolean).join("\n\n");
      }
      if (!finalMessage) {
        if (imagesBase64.length > 0) {
          setTurnError("Could not extract text from the attached notes. Please add a message and retry.");
        }
        return false;
      }
      return await sendTurn(finalMessage, { alreadyLocked: true });
    } catch (err) {
      if (mountedRef.current && currentSessionIdRef.current === targetSessionId) {
        setTurnError(
          err instanceof Error ? err.message : "Failed to transcribe handwritten notes.",
        );
      }
      return false;
    } finally {
      if (mountedRef.current && currentSessionIdRef.current === targetSessionId) {
        setAwaitingTurn(false);
      }
    }
  };

  const handleRequestPacket = async () => {
    if (!session || session.hud.packets_used >= 2) return;
    await sendTurn("Requesting targeted Knowledge Packet on the active empirical gap.", {
      requestPacket: true,
    });
  };

  const handlePhaseGateAudit = async () => {
    if (!session || runningBackgroundJob) return;
    const targetSessionId = session.session_id;
    setTurnError(null);
    try {
      const res = await createRun({
        run_type: "phase_gate",
        idempotency_key: newUuid(),
        session_id: targetSessionId,
      });
      if (!mountedRef.current || currentSessionIdRef.current !== targetSessionId) return;
      await pollJobUntilDone(res.job_id);
    } catch (err) {
      if (mountedRef.current && currentSessionIdRef.current === targetSessionId) {
        setTurnError(err instanceof Error ? err.message : "Failed to launch Phase-Gate Audit.");
      }
    }
  };

  const handleSubmitFinalThesis = async (thesis: string, falsifier: string) => {
    if (!session || runningBackgroundJob) return;
    const targetSessionId = session.session_id;
    setLastThesisPayload({ thesis, falsifier });
    setShowThesisModal(false);
    setTurnError(null);
    try {
      const res = await createRun({
        run_type: "final_grade",
        idempotency_key: newUuid(),
        session_id: targetSessionId,
        final_thesis: thesis,
        falsifier,
      });
      if (!mountedRef.current || currentSessionIdRef.current !== targetSessionId) return;
      await pollJobUntilDone(res.job_id);
    } catch (err) {
      if (mountedRef.current && currentSessionIdRef.current === targetSessionId) {
        setTurnError(err instanceof Error ? err.message : "Failed to launch Cold Grading.");
      }
    }
  };

  const handleCloseUnresolvedGap = async () => {
    if (!session || runningBackgroundJob) return;
    const targetSessionId = session.session_id;
    setTurnError(null);
    try {
      const res = await createRun({
        run_type: "final_grade",
        idempotency_key: newUuid(),
        session_id: targetSessionId,
        final_thesis: lastThesisPayload.thesis || "Closing session with unresolved gap logged.",
        falsifier: lastThesisPayload.falsifier || "Unresolved gap logged in post-mortem.",
        allow_unresolved_gap: true,
      });
      if (!mountedRef.current || currentSessionIdRef.current !== targetSessionId) return;
      await pollJobUntilDone(res.job_id);
    } catch (err) {
      if (mountedRef.current && currentSessionIdRef.current === targetSessionId) {
        setTurnError(err instanceof Error ? err.message : "Failed to close session.");
      }
    }
  };

  const chatMessages: UnifiedChatMessage[] = useMemo(() => {
    if (!session) return [];
    return session.turns.map((t, idx) => {
      const sympy = sympyByTurn[t.turn_index] ?? t.sympy_audit;
      return {
        id: `${t.id ?? idx}-${t.turn_index}`,
        role: t.role === "learner" ? "user" : t.role === "tutor" ? "assistant" : "system",
        content: t.raw_text,
        badge: t.move_selected ?? undefined,
        extraNode:
          sympy?.ran && sympy.computed_summary ? (
            <div className="mt-2 flex items-center gap-1.5 border-t border-white/10 pt-1.5 text-[11px] text-[#5eead4]">
              <FlaskConical className="h-3 w-3 shrink-0" />
              <span className="font-mono">{sympy.computed_summary}</span>
            </div>
          ) : undefined,
      };
    });
  }, [session, sympyByTurn]);

  if (loading) {
    return (
      <div className="grid place-items-center py-24" role="status" aria-live="polite">
        <div className="flex flex-col items-center gap-3">
          <Loader2 className="h-7 w-7 animate-spin text-[#e8b84b]" />
          <p className="text-xs text-[#f3efe4]/60">Opening Krishna&apos;s Sabha…</p>
        </div>
      </div>
    );
  }

  if (loadError || !session) {
    return (
      <div className="mx-auto max-w-xl px-4 py-16">
        <div role="alert" className="glass rounded-2xl border-rose-500/35 p-6 text-center space-y-4">
          <p className="text-sm text-rose-300">{loadError || "Session not found."}</p>
          <button
            type="button"
            onClick={() => navigate("/")}
            className="btn-gold rounded-xl px-4 py-2 text-xs cursor-pointer"
          >
            Return to Academy
          </button>
        </div>
      </div>
    );
  }

  if (session.track === "math_drill") {
    return (
      <MathDrillWorkspace
        sessionId={session.session_id}
        title={session.title}
        unitId={session.unit_id}
        briefMarkdown={session.brief_markdown}
        briefVaultRelPath={session.brief_vault_rel_path}
        exercises={session.math_exercises || []}
        sessionCompleted={session.state === "completed"}
        onBack={() => navigate("/?tab=track1")}
        onRefresh={loadSession}
        studyPack={session.study_pack}
        packManifest={session.pack_manifest}
        qualityGate={session.quality_gate}
        citations={session.citations}
      />
    );
  }

  const gates = session.hud.closure_gates;
  const gateItems = [
    { key: "lint", label: "Lint", ok: gates.lint_passed },
    { key: "purvapaksa", label: "Purvapaksa", ok: gates.purvapaksa_steelman },
    { key: "empirical", label: "Empirical", ok: gates.empirical_collision },
    { key: "obligationes", label: "Obligationes", ok: gates.obligationes_bounded },
    { key: "falsifier", label: "Falsifier", ok: gates.falsifier_4part_valid },
  ];
  const gatesPassed = gateItems.filter((g) => g.ok).length;
  const progressPct = Math.round((gatesPassed / gateItems.length) * 100);
  const isLocked = session.state !== "active" || runningBackgroundJob;
  const track2Label =
    session.mode === "live_research"
      ? "Track 2 · Live Conundrum"
      : "Track 1B/2 · Conundrum Spar";

  const readingRoomElement = (
    <ReadingRoomPane
      sessionId={session.session_id}
      title={session.title}
      briefMarkdown={session.brief_markdown}
      briefVaultRelPath={session.brief_vault_rel_path ?? undefined}
      unitId={session.unit_id}
      trackLabel={track2Label}
      studyPack={session.study_pack}
      packManifest={session.pack_manifest}
      qualityGate={session.quality_gate}
      citations={session.citations}
      onReadyForDrill={() => setTrack2LayoutRaw("balanced")}
    />
  );

  const sideTabs: UnifiedSideTab[] =
    track2Layout === "spar"
      ? []
      : [
          {
            id: "reading",
            label: "Reading Room",
            icon: <BookOpen className="h-3.5 w-3.5 text-[#e8b84b]" />,
            content: <div className="h-full min-h-[420px]">{readingRoomElement}</div>,
          },
          {
            id: "codex",
            label: `Codex (${gatesPassed}/5)`,
            icon: <Compass className="h-3.5 w-3.5 text-[#5eead4]" />,
            content: (
              <CodexWorkspacePanel
                trackName={track2Label}
                contextId={session.session_id}
                briefMarkdown={session.brief_markdown}
                trackSpecificNode={
                  <div className="space-y-4">
                    {/* Closure Gates */}
                    <div>
                      <div className="mb-2 text-[10px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">
                        Closure Gates ({gatesPassed}/{gateItems.length})
                      </div>
                      <div className="grid grid-cols-2 gap-1.5">
                        {gateItems.map((g) => (
                          <div
                            key={g.key}
                            className={`flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-[11px] ${
                              g.ok
                                ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-300"
                                : "border-white/10 bg-white/[0.02] text-[#f3efe4]/55"
                            }`}
                          >
                            <CheckCircle2 className="h-3 w-3 shrink-0" />
                            <span>{g.label}</span>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Active Obligationes Locks */}
                    <div>
                      <div className="mb-2 flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">
                        <Lock className="h-3 w-3" /> Obligationes Locks (
                        {session.hud.active_obligationes_count})
                      </div>
                      {session.hud.active_obligationes_count === 0 ? (
                        <p className="text-xs text-[#f3efe4]/45">No active positional locks.</p>
                      ) : (
                        <p className="rounded-lg border border-amber-400/30 bg-amber-400/10 p-2 text-xs text-[#f6dfa0]">
                          {session.hud.active_obligationes_count} active positional lock(s) enforced.
                        </p>
                      )}
                    </div>

                    {/* Zombie Premises */}
                    <div>
                      <div className="mb-2 flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-rose-300">
                        <Skull className="h-3 w-3" /> Zombie Premises ({session.hud.active_zombies_count})
                      </div>
                      {session.hud.active_zombies_count === 0 ? (
                        <p className="text-xs text-[#f3efe4]/45">No refuted premises tombstoned.</p>
                      ) : (
                        <p className="rounded-lg border border-rose-400/30 bg-rose-400/10 p-2 text-xs text-rose-200">
                          {session.hud.active_zombies_count} refuted premise(s) tombstoned.
                        </p>
                      )}
                    </div>
                  </div>
                }
              />
            ),
          },
        ];

  const desktopSplitToggle = (
    <div
      className="hidden lg:inline-flex items-center gap-1 rounded-xl border border-[#e8b84b]/15 bg-white/[0.02] p-1"
      role="group"
      aria-label="Track 2 split-pane mode"
    >
      {(
        [
          { id: "balanced", label: "Balanced Split" },
          { id: "study", label: "Full Study Pack" },
          { id: "spar", label: "Spar Focus" },
        ] as const
      ).map((mode) => (
        <button
          key={mode.id}
          type="button"
          onClick={() => setTrack2LayoutRaw(mode.id)}
          className={`rounded-lg px-2.5 py-1 text-[11px] font-medium transition cursor-pointer ${
            track2Layout === mode.id
              ? "nav-active"
              : "text-[#f3efe4]/60 hover:text-[#f3efe4]"
          }`}
        >
          {mode.label}
        </button>
      ))}
    </div>
  );

  const composerToolbar = (
    <div className="w-full space-y-2">
      {forfeitPendingMessage && (
        <div className="flex items-center justify-between gap-2 rounded-xl border border-amber-400/35 bg-amber-400/10 px-3 py-2 text-xs text-[#f6dfa0]">
          <span className="inline-flex items-center gap-1.5">
            <AlertTriangle className="h-3.5 w-3.5 text-[#e8b84b]" />
            Active Obligationes lock detected. Confirm forfeit to pivot?
          </span>
          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => setForfeitPendingMessage(null)}
              className="btn-ghost rounded-lg px-2 py-1 text-[11px] cursor-pointer"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={() => void sendTurn(forfeitPendingMessage, { confirmForfeit: true })}
              className="btn-gold rounded-lg px-2.5 py-1 text-[11px] cursor-pointer"
            >
              Confirm Forfeit
            </button>
          </div>
        </div>
      )}

      {phaseGateNotice && (
        <div
          className={`flex items-center justify-between gap-2 rounded-xl border px-3 py-1.5 text-xs ${
            phaseGateNotice.passed
              ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-200"
              : "border-amber-400/30 bg-amber-400/10 text-[#f6dfa0]"
          }`}
        >
          <span>{phaseGateNotice.message}</span>
          <button
            type="button"
            onClick={() => setPhaseGateNotice(null)}
            className="text-[11px] underline opacity-75 hover:opacity-100 cursor-pointer"
          >
            Dismiss
          </button>
        </div>
      )}

      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => void handleRequestPacket()}
          disabled={awaitingTurn || isLocked || session.hud.packets_used >= 2}
          className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-[11px] font-medium disabled:opacity-40 cursor-pointer"
        >
          <Package className="h-3.5 w-3.5 text-[#e8b84b]" />
          <span>Knowledge Packet ({session.hud.packets_used}/2)</span>
        </button>
        <button
          type="button"
          onClick={() => void handlePhaseGateAudit()}
          disabled={awaitingTurn || isLocked}
          className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-[11px] font-medium disabled:opacity-40 cursor-pointer"
        >
          <ShieldCheck className="h-3.5 w-3.5 text-[#5eead4]" />
          <span>Phase-Gate Audit</span>
        </button>
        <button
          type="button"
          onClick={() => setShowThesisModal(true)}
          disabled={awaitingTurn || isLocked}
          className="btn-gold ml-auto inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-[11px] cursor-pointer"
        >
          <Award className="h-3.5 w-3.5" />
          <span>Submit Final Thesis</span>
        </button>
      </div>
    </div>
  );

  return (
    <>
      {track2Layout === "study" ? (
        <div className="mx-auto flex w-full max-w-7xl flex-col gap-3 px-4 py-4 sm:px-6">
          <div className="glass flex flex-wrap items-center justify-between gap-3 rounded-2xl px-4 py-3">
            <div className="min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="text-sm font-semibold text-[#f6dfa0]">{session.title}</h2>
                <span className="pill pill-violet">{session.phase}</span>
              </div>
              <p className="mt-0.5 text-[11px] text-[#f3efe4]/60">
                Full Study Pack Reading Mode · Switch back to Balanced Split or Spar Focus to debate Krishna.
              </p>
            </div>
            {desktopSplitToggle}
          </div>
          <div className="h-[calc(100dvh-11rem)] min-h-[540px]">{readingRoomElement}</div>
        </div>
      ) : (
        <UnifiedChatBox
          trackLabel={track2Label}
          title={session.title}
          subtitle={`Phase: ${session.phase} · Move: ${activeMove} · Turn ${session.turn_index}`}
          badges={
            <>
              <span className="pill pill-violet">{session.phase}</span>
              <span className="pill pill-amber">Stuck Rung {session.hud.stuck_rung}</span>
              {session.state === "completed" && <span className="pill pill-emerald">Completed</span>}
            </>
          }
          headerActions={desktopSplitToggle}
          progressPct={progressPct}
          onBack={() => navigate("/?tab=track2")}
          backLabel="Conundrums"
          messages={chatMessages}
          submitting={awaitingTurn || runningBackgroundJob}
          submittingLabel={
            runningBackgroundJob
              ? "Running Phase-Gate Audit / Cold Grading…"
              : "Krishna is examining your argument…"
          }
          error={turnError}
          placeholder="Defend your causal chain, state your 4-part falsifier, or attach handwritten notes…"
          onSend={handleUnifiedSend}
          composerToolbar={composerToolbar}
          sideTabs={sideTabs}
        />
      )}

      {(session.state === "completed" ||
        session.state === "grading" ||
        session.phase === "MICRO_REPAIR") && (
        <div className="mx-auto max-w-7xl px-4 pb-8 sm:px-6">
          <ColdGradingPanel
            session={session}
            submitting={awaitingTurn || runningBackgroundJob}
            onSubmitRepairTurn={async (repairText) => {
              await sendTurn(repairText);
            }}
            onOpenThesisModal={() => setShowThesisModal(true)}
            onCloseUnresolvedGap={handleCloseUnresolvedGap}
          />
        </div>
      )}

      <FinalThesisModal
        open={showThesisModal}
        submitting={runningBackgroundJob}
        initialThesis={lastThesisPayload.thesis}
        onClose={() => setShowThesisModal(false)}
        onSubmit={handleSubmitFinalThesis}
      />
    </>
  );
}
