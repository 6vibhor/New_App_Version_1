import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  AlertTriangle,
  Award,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Compass,
  Eye,
  FileText,
  Loader2,
  MessageSquareText,
  Mic,
  MicOff,
  Plus,
  RotateCcw,
  Sparkles,
  Tag,
  Users,
  Volume2,
} from "lucide-react";
import {
  createWrittenComm,
  fetchWrittenCommCatalog,
  fetchWrittenComms,
  fetchWrittenCommView,
  reflectWrittenComm,
  rewindWrittenComm,
  stepWrittenComm,
  synthesizeWrittenCommTTS,
  transcribeNotesMulti,
} from "../api/client";
import type {
  CommunicationTagItem,
  MasterclassScenarioSummary,
  WrittenCommSummary,
  WrittenCommView,
} from "../api/types";
import { CodexWorkspacePanel } from "../components/CodexWorkspacePanel";
import { MarkdownMath } from "../components/MarkdownMath";
import { UnifiedChatBox, type UnifiedChatMessage, type UnifiedSideTab } from "../components/UnifiedChatBox";

function formatTrajectoryValue(val: unknown): string {
  if (typeof val === "number") {
    return Number.isInteger(val) ? String(val) : val.toFixed(2);
  }
  if (typeof val === "boolean") {
    return val ? "Yes" : "No";
  }
  if (val === null || val === undefined) {
    return "—";
  }
  return String(val);
}

function readTrajectoryField(entry: Record<string, unknown>, keys: string[]): string {
  for (const k of keys) {
    if (k in entry && entry[k] !== undefined && entry[k] !== null) {
      return formatTrajectoryValue(entry[k]);
    }
  }
  return "—";
}

export function WrittenCommPage() {
  const { commId } = useParams<{ commId?: string }>();
  const navigate = useNavigate();

  const [sessions, setSessions] = useState<WrittenCommSummary[]>([]);
  const [scenarios, setScenarios] = useState<MasterclassScenarioSummary[]>([]);
  const [tagDictionary, setTagDictionary] = useState<CommunicationTagItem[]>([]);
  const [nvidiaArchNote, setNvidiaArchNote] = useState<string>("");
  const [categoryFilter, setCategoryFilter] = useState<string>("All");
  const [tagCategoryFilter, setTagCategoryFilter] = useState<string>("All");

  const [creating, setCreating] = useState<boolean>(false);
  const [active, setActive] = useState<WrittenCommView | null>(null);
  const [loadingView, setLoadingView] = useState<boolean>(false);
  const [sending, setSending] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const [showReflection, setShowReflection] = useState<boolean>(false);
  const [counterpartRead, setCounterpartRead] = useState<string>("");
  const [resolutionRead, setResolutionRead] = useState<string>("");
  const [ownIntent, setOwnIntent] = useState<string>("");

  // Apple HIG Progressive Disclosure Drawers: Stakeholder Matrix, Minto/Aristotelian Rubric Guide, Cold-Grading Line-by-Line Critique
  const [activeRhetoricDrawer, setActiveRhetoricDrawer] = useState<
    "none" | "stakeholder" | "rubric" | "critique"
  >("none");
  const [showSideTagDrawer, setShowSideTagDrawer] = useState<boolean>(false);

  // External draft append for 1-click Emotion/Move tag insertion & microphone speech recording
  const [externalDraft, setExternalDraft] = useState<{ token: string; text: string } | null>(null);
  const [lastDeliveryMode, setLastDeliveryMode] = useState<"written" | "spoken">("written");
  const [lastAudioDurationSec, setLastAudioDurationSec] = useState<number | undefined>(undefined);

  // Expressive Voice TTS Playback state
  const [playingTurn, setPlayingTurn] = useState<number | null>(null);
  const [ttsNotice, setTtsNotice] = useState<string | null>(null);

  // Microphone Spoken Answer Recording state (Web Speech API / MediaRecorder)
  const [isRecordingMic, setIsRecordingMic] = useState<boolean>(false);
  const [micSeconds, setMicSeconds] = useState<number>(0);
  const recognitionRef = useRef<any>(null);
  const micStartRef = useRef<number>(0);
  const micTimerRef = useRef<number | undefined>(undefined);

  const refreshList = async () => {
    try {
      const [sessRes, catRes] = await Promise.all([
        fetchWrittenComms(),
        fetchWrittenCommCatalog().catch(() => null),
      ]);
      setSessions(sessRes.sessions ?? []);
      if (catRes) {
        setScenarios(catRes.scenarios ?? []);
        setTagDictionary(catRes.tag_dictionary ?? []);
        setNvidiaArchNote(catRes.capabilities?.nvidia_evaluation_architecture || "");
      }
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to load sessions");
    }
  };

  useEffect(() => {
    void refreshList();
    return () => {
      if (micTimerRef.current) window.clearInterval(micTimerRef.current);
      try {
        recognitionRef.current?.stop?.();
      } catch {
        // ignore
      }
    };
  }, []);

  useEffect(() => {
    if (!commId) {
      setActive(null);
      setShowReflection(false);
      setActiveRhetoricDrawer("none");
      setShowSideTagDrawer(false);
      return;
    }
    let cancelled = false;
    setLoadingView(true);
    setErrorMsg(null);
    setShowReflection(false);
    setCounterpartRead("");
    setResolutionRead("");
    setOwnIntent("");
    setLastDeliveryMode("written");
    setLastAudioDurationSec(undefined);
    setActiveRhetoricDrawer("none");
    setShowSideTagDrawer(false);
    void fetchWrittenCommView(commId)
      .then((view) => {
        if (!cancelled) {
          setActive(view);
          if (view.phase === "COMPLETED") {
            setActiveRhetoricDrawer("critique");
          }
        }
      })
      .catch((err) => {
        if (!cancelled) setErrorMsg(err instanceof Error ? err.message : "Failed to load session");
      })
      .finally(() => {
        if (!cancelled) setLoadingView(false);
      });
    return () => {
      cancelled = true;
    };
  }, [commId]);

  const handleCreate = async (scenarioKey?: string) => {
    if (creating) return;
    setCreating(true);
    setErrorMsg(null);
    try {
      const created = await createWrittenComm(
        scenarioKey ? { scenario_key: scenarioKey } : undefined,
      );
      await refreshList();
      navigate(`/written-comm/${encodeURIComponent(created.comm_id)}`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to launch scenario");
    } finally {
      setCreating(false);
    }
  };

  const handlePlayCounterpartVoice = async (turn?: number, textOverride?: string) => {
    if (!active || playingTurn !== null) return;
    const turnKey = turn ?? active.turn ?? 0;
    setPlayingTurn(turnKey);
    setTtsNotice(null);
    try {
      const res = await synthesizeWrittenCommTTS(active.comm_id, {
        turn,
        text: textOverride,
      });
      if (res.mode === "chatterbox_audio" && res.audio_data_url) {
        const audio = new Audio(res.audio_data_url);
        audio.onended = () => setPlayingTurn(null);
        audio.onerror = () => setPlayingTurn(null);
        await audio.play();
        setTtsNotice(`Chatterbox Neural Voice · ${Math.round(res.latency_ms || 0)} ms`);
      } else if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
        const utter = new SpeechSynthesisUtterance(
          res.text || textOverride || "Let us look at this clearly.",
        );
        utter.pitch = res.voice_profile?.pitch ?? 1.0;
        utter.rate = res.voice_profile?.rate ?? 1.0;
        utter.onend = () => setPlayingTurn(null);
        utter.onerror = () => setPlayingTurn(null);
        window.speechSynthesis.speak(utter);
        setTtsNotice(
          `Expressive Voice (${res.voice_profile?.emotion_style || "measured"}, pitch ${utter.pitch}, rate ${utter.rate})`,
        );
      } else {
        setPlayingTurn(null);
        setTtsNotice(res.note || "Voice synthesis ready.");
      }
    } catch (err) {
      setPlayingTurn(null);
      setTtsNotice(err instanceof Error ? err.message : "Voice playback unavailable.");
    }
  };

  const handleToggleMicRecording = () => {
    if (isRecordingMic) {
      try {
        recognitionRef.current?.stop?.();
      } catch {
        // ignore
      }
      if (micTimerRef.current) window.clearInterval(micTimerRef.current);
      const dur = Math.max(2, Math.round((Date.now() - micStartRef.current) / 1000));
      setLastDeliveryMode("spoken");
      setLastAudioDurationSec(dur);
      setIsRecordingMic(false);
      return;
    }

    const SpeechRec =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    micStartRef.current = Date.now();
    setMicSeconds(0);
    setLastDeliveryMode("spoken");
    setIsRecordingMic(true);

    micTimerRef.current = window.setInterval(() => {
      setMicSeconds(Math.round((Date.now() - micStartRef.current) / 1000));
    }, 500);

    if (!SpeechRec) {
      setTtsNotice(
        "Spoken Cadence Mode active: speak aloud while typing/dictating, then click Stop Mic to attach your speaking duration & WPM cadence.",
      );
      return;
    }

    try {
      const rec = new SpeechRec();
      rec.continuous = true;
      rec.interimResults = false;
      rec.lang = "en-IN";
      rec.onresult = (event: any) => {
        const chunks: string[] = [];
        for (let i = event.resultIndex; i < event.results.length; i++) {
          if (event.results[i].isFinal) {
            chunks.push(event.results[i][0].transcript);
          }
        }
        const transcriptChunk = chunks.join(" ").trim();
        if (transcriptChunk) {
          setExternalDraft({
            token: `mic-${Date.now()}-${Math.random()}`,
            text: transcriptChunk,
          });
        }
      };
      rec.onerror = () => {
        if (micTimerRef.current) window.clearInterval(micTimerRef.current);
        setIsRecordingMic(false);
      };
      rec.onend = () => {
        if (micTimerRef.current) window.clearInterval(micTimerRef.current);
        const dur = Math.max(2, Math.round((Date.now() - micStartRef.current) / 1000));
        setLastAudioDurationSec(dur);
        setIsRecordingMic(false);
      };
      recognitionRef.current = rec;
      rec.start();
    } catch {
      if (micTimerRef.current) window.clearInterval(micTimerRef.current);
      setIsRecordingMic(false);
    }
  };

  const handleInsertTag = (tag: string) => {
    setExternalDraft({
      token: `tag-${tag}-${Date.now()}`,
      text: tag,
    });
  };

  const handleUnifiedSend = async (text: string, imagesBase64: string[]): Promise<boolean> => {
    if (!active || sending) return false;
    if (isRecordingMic) {
      handleToggleMicRecording();
    }
    setSending(true);
    setErrorMsg(null);
    try {
      let finalMsg = text.trim();
      if (imagesBase64.length > 0) {
        const ocr = await transcribeNotesMulti(imagesBase64);
        finalMsg = [finalMsg, ocr.transcribed_text].filter(Boolean).join("\n\n");
      }
      if (!finalMsg) {
        if (imagesBase64.length > 0) {
          setErrorMsg("Could not extract text from the attached draft. Please add text and retry.");
        }
        return false;
      }
      const updated = await stepWrittenComm(active.comm_id, finalMsg, {
        delivery_mode: lastDeliveryMode,
        audio_duration_sec: lastAudioDurationSec,
      });
      setActive(updated);
      setLastDeliveryMode("written");
      setLastAudioDurationSec(undefined);
      void refreshList();
      return true;
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to submit response");
      return false;
    } finally {
      setSending(false);
    }
  };

  const handleRewind = async (toTurn: number) => {
    if (!active || sending) return;
    setSending(true);
    setErrorMsg(null);
    try {
      const updated = await rewindWrittenComm(active.comm_id, toTurn);
      setActive(updated);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to rewind");
    } finally {
      setSending(false);
    }
  };

  const handleSubmitReflect = async (e: FormEvent) => {
    e.preventDefault();
    if (!active || sending) return;
    setSending(true);
    setErrorMsg(null);
    try {
      const updated = await reflectWrittenComm(active.comm_id, {
        counterpart_read: counterpartRead.trim(),
        resolution_read: resolutionRead.trim(),
        own_intent: ownIntent.trim(),
        skip: false,
      });
      setActive(updated);
      setShowReflection(false);
      setActiveRhetoricDrawer("critique");
      void refreshList();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to submit reflection");
    } finally {
      setSending(false);
    }
  };

  const handleSkipReflect = async () => {
    if (!active || sending) return;
    setSending(true);
    setErrorMsg(null);
    try {
      const updated = await reflectWrittenComm(active.comm_id, {
        counterpart_read: "",
        resolution_read: "",
        own_intent: "",
        skip: true,
      });
      setActive(updated);
      setShowReflection(false);
      setActiveRhetoricDrawer("critique");
      void refreshList();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to finish evaluation");
    } finally {
      setSending(false);
    }
  };

  const chatMessages: UnifiedChatMessage[] = useMemo(() => {
    if (!active) return [];
    const transcript = active.transcript ?? [];
    return transcript.map((t, idx) => {
      const isAssistant = t.role === "assistant";
      const tags = t.tags_used ?? [];
      const spoken = t.spoken_metrics;
      const whisper = t.krishna_whisper;
      return {
        id: `wc-${idx}-${t.role}`,
        role: t.role,
        content: t.content,
        badge:
          t.role === "user"
            ? `${t.delivery_mode === "spoken" ? "🎙️ Spoken" : "✍️ Written"} · Turn #${t.turn}`
            : `${active.counterpart_name} · Turn #${t.turn}`,
        extraNode: (
          <div className="mt-2 space-y-1.5">
            {isAssistant && (
              <div className="flex flex-wrap items-center gap-2 border-t border-white/10 pt-2">
                <button
                  type="button"
                  onClick={() => void handlePlayCounterpartVoice(t.turn, t.content)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-[#5EEAD4]/35 bg-[#5EEAD4]/10 px-2.5 py-1 text-[11px] font-medium text-[#5EEAD4] hover:bg-[#5EEAD4]/20 cursor-pointer"
                >
                  <Volume2 className="h-3.5 w-3.5" />
                  <span>
                    {playingTurn === t.turn
                      ? "Playing Expressive Voice…"
                      : `Listen to ${active.counterpart_name}`}
                  </span>
                </button>
                {active.voice_profile && (
                  <span className="text-[10px] text-[#F5F5F7]/55 font-mono">
                    Tone: {active.voice_profile.emotion_style}
                  </span>
                )}
              </div>
            )}

            {tags.length > 0 && (
              <div className="flex flex-wrap items-center gap-1 pt-1">
                {tags.map((tg) => (
                  <span key={tg} className="pill pill-teal font-mono text-[10px]">
                    {tg}
                  </span>
                ))}
              </div>
            )}

            {spoken && (
              <div className="rounded-lg border border-[#E5B84B]/25 bg-black/30 px-2.5 py-1.5 text-[11px] text-[#F3D78B] flex flex-wrap items-center gap-3">
                <span>
                  🎙️ <strong>{spoken.speaking_rate_wpm} WPM</strong> ({spoken.duration_sec}s)
                </span>
                <span>
                  Fillers: {spoken.filler_count} ({spoken.filler_pct}%)
                </span>
                <span className="text-[#5EEAD4]">{spoken.pace_verdict}</span>
              </div>
            )}

            {whisper && (
              <div className="rounded-xl border border-[#E5B84B]/40 bg-[#E5B84B]/10 p-2.5 text-xs text-[#F3D78B]">
                <div className="font-semibold text-[#E5B84B] mb-0.5">Krishna&apos;s Whisper:</div>
                <p>{whisper}</p>
              </div>
            )}
          </div>
        ),
      };
    });
  }, [active, playingTurn]);

  const filteredScenarios = useMemo(() => {
    if (categoryFilter === "All") return scenarios;
    return scenarios.filter((s) => s.category === categoryFilter);
  }, [scenarios, categoryFilter]);

  const filteredTags = useMemo(() => {
    if (tagCategoryFilter === "All") return tagDictionary;
    return tagDictionary.filter((t) => t.category === tagCategoryFilter);
  }, [tagDictionary, tagCategoryFilter]);

  if (commId && loadingView) {
    return (
      <div className="grid place-items-center py-24" role="status" aria-live="polite">
        <div className="flex flex-col items-center gap-3">
          <Loader2 className="h-7 w-7 animate-spin text-[#E5B84B]" />
          <p className="text-xs text-[#F5F5F7]/65">Opening Executive Rhetoric Studio…</p>
        </div>
      </div>
    );
  }

  if (active) {
    const transcript = active.transcript ?? [];
    const turnCount = active.turn ?? 0;
    const isCompleted = active.phase === "COMPLETED";
    const isReflectionOpen = (showReflection || active.phase === "REFLECTION_GATE") && !isCompleted;
    const canEnterReflection = turnCount >= 1 && active.phase === "LIVE_EXCHANGE";
    const progressPct = isCompleted ? 100 : Math.min(90, Math.round((transcript.length / 6) * 100));

    const debriefBands = active.debrief?.bands ?? [];
    const hardCaps = active.debrief?.hard_caps_triggered ?? [];
    const hiddenCardEntries =
      isCompleted && active.hidden_card ? Object.entries(active.hidden_card) : [];
    const trajectory = isCompleted && Array.isArray(active.trajectory) ? active.trajectory : [];

    const mintoAudit = active.debrief?.minto_pyramid_audit;
    const aristotelianAudit = active.debrief?.aristotelian_triad_audit;
    const hedgingAudit = active.debrief?.epistemic_hedging_calibration;
    const surgicalRewrites = active.debrief?.surgical_line_rewrites ?? [];

    const toggleDrawer = (drawer: "stakeholder" | "rubric" | "critique") => {
      setActiveRhetoricDrawer((prev) => (prev === drawer ? "none" : drawer));
    };

    // Apple HIG Progressive Disclosure Drawers: Stakeholder Matrix, Minto/Aristotelian Rubric Guide, Cold-Grading Line-by-Line Critique
    const rhetoricProgressiveDisclosureDrawers = (
      <div className="mt-3 space-y-2.5">
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 px-3.5 py-2.5 text-xs">
          <div className="flex items-center gap-2 min-w-0">
            <Users className="h-4 w-4 shrink-0 text-[#E5B84B]" />
            <span className="font-semibold text-[#F5F5F7] truncate">
              {active.counterpart_name} ({active.counterpart_role}) · {active.medium}
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              onClick={() => toggleDrawer("stakeholder")}
              aria-expanded={activeRhetoricDrawer === "stakeholder"}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                activeRhetoricDrawer === "stakeholder" ? "nav-active" : "btn-ghost"
              }`}
            >
              <Users className="h-3.5 w-3.5 text-[#5EEAD4]" />
              <span>Stakeholder Matrix</span>
              {activeRhetoricDrawer === "stakeholder" ? (
                <ChevronUp className="h-3.5 w-3.5" />
              ) : (
                <ChevronDown className="h-3.5 w-3.5" />
              )}
            </button>

            <button
              type="button"
              onClick={() => toggleDrawer("rubric")}
              aria-expanded={activeRhetoricDrawer === "rubric"}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                activeRhetoricDrawer === "rubric" ? "nav-active" : "btn-ghost"
              }`}
            >
              <BookOpen className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Minto &amp; Aristotelian Rubric Guide</span>
              {activeRhetoricDrawer === "rubric" ? (
                <ChevronUp className="h-3.5 w-3.5" />
              ) : (
                <ChevronDown className="h-3.5 w-3.5" />
              )}
            </button>

            <button
              type="button"
              onClick={() => toggleDrawer("critique")}
              aria-expanded={activeRhetoricDrawer === "critique"}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                activeRhetoricDrawer === "critique" ? "nav-active" : "btn-ghost"
              }`}
            >
              <Award className="h-3.5 w-3.5 text-[#34D399]" />
              <span>
                Cold-Grading Line-by-Line Critique{" "}
                {surgicalRewrites.length > 0 ? `(${surgicalRewrites.length})` : ""}
              </span>
              {activeRhetoricDrawer === "critique" ? (
                <ChevronUp className="h-3.5 w-3.5" />
              ) : (
                <ChevronDown className="h-3.5 w-3.5" />
              )}
            </button>
          </div>
        </div>

        {/* Drawer 1: Stakeholder Matrix & Physics Trajectory */}
        {activeRhetoricDrawer === "stakeholder" && (
          <div className="hig-disclosure-drawer animate-hig-reveal p-4 space-y-3 text-xs">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold uppercase tracking-wider text-[#5EEAD4]">
                Stakeholder Matrix &amp; Counterpart Personality Profile
              </span>
              <button
                type="button"
                onClick={() => void handlePlayCounterpartVoice()}
                className="btn-ghost-gold inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-[11px] cursor-pointer"
              >
                <Volume2 className="h-3.5 w-3.5" />
                <span>Hear Counterpart Voice</span>
              </button>
            </div>

            <div className="grid gap-2.5 sm:grid-cols-3">
              <div className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 space-y-1">
                <div className="text-[10px] uppercase tracking-wider text-[#E5B84B]">Counterpart</div>
                <div className="font-bold text-[#F5F5F7]">{active.counterpart_name}</div>
                <div className="text-[11px] text-[#F5F5F7]/70">{active.counterpart_role}</div>
              </div>
              <div className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 space-y-1 sm:col-span-2">
                <div className="text-[10px] uppercase tracking-wider text-[#5EEAD4]">
                  Behavioral Posture &amp; Surface Tension
                </div>
                <p className="text-[#F5F5F7]/85 leading-relaxed">
                  {active.counterpart_personality ||
                    "High-stakes stakeholder protecting institutional face, downside risk, and schedule commitments."}
                </p>
              </div>
            </div>

            {isCompleted && hiddenCardEntries.length > 0 && (
              <div className="space-y-1.5 border-t border-[#F5F5F7]/10 pt-2.5">
                <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-[#E5B84B]">
                  <Eye className="h-3.5 w-3.5" />
                  <span>Unsealed Counterpart Hidden Card</span>
                </div>
                <div className="grid gap-2 sm:grid-cols-2">
                  {hiddenCardEntries.map(([k, v]) => (
                    <div
                      key={k}
                      className="rounded-lg border border-[#E5B84B]/20 bg-[#E5B84B]/8 px-2.5 py-1.5"
                    >
                      <div className="text-[10px] uppercase tracking-wider text-[#E5B84B]">
                        {k.replace(/_/g, " ")}
                      </div>
                      <div className="text-[11px] text-[#F5F5F7]/90">
                        {typeof v === "string" ? v : formatTrajectoryValue(v)}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {isCompleted && trajectory.length > 0 && (
              <div className="space-y-1.5 border-t border-[#F5F5F7]/10 pt-2.5">
                <div className="text-[10px] font-bold uppercase tracking-wider text-[#5EEAD4]">
                  Counterpart Physics Trajectory (Trust · Arousal · Face Threat)
                </div>
                <div className="grid gap-2 sm:grid-cols-3">
                  {trajectory.map((step, idx) => (
                    <div
                      key={idx}
                      className="rounded-lg border border-[#F5F5F7]/10 bg-[#090A0F]/65 px-2.5 py-2 text-[11px] space-y-1"
                    >
                      <div className="font-mono text-[10px] text-[#E5B84B]">
                        Turn {readTrajectoryField(step, ["turn", "turn_index"])}
                      </div>
                      <div className="flex flex-wrap gap-2">
                        <span>Trust: {readTrajectoryField(step, ["trust", "Trust"])}</span>
                        <span>Arousal: {readTrajectoryField(step, ["arousal", "Arousal"])}</span>
                        <span>Face: {readTrajectoryField(step, ["face_threat", "faceThreat"])}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Drawer 2: Minto Pyramid & Aristotelian Triad Rubric Guide */}
        {activeRhetoricDrawer === "rubric" && (
          <div className="hig-disclosure-drawer animate-hig-reveal p-4 space-y-3 text-xs">
            <div className="text-[11px] font-bold uppercase tracking-wider text-[#E5B84B]">
              Minto Pyramid (SCQA), Aristotelian Triad (Logos / Ethos / Pathos) &amp; Epistemic Hedging Guide
            </div>
            <div className="grid gap-2.5 sm:grid-cols-3">
              <div className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 space-y-1">
                <div className="font-bold text-[#F3D78B]">1. Minto Pyramid (Answer-First)</div>
                <p className="text-[11px] text-[#F5F5F7]/80">
                  Lead with your governing commitment or boundary in sentence one (&ldquo;We commit to…&rdquo;), followed by 2–3 MECE supporting conditions and a calibrated question.
                </p>
              </div>
              <div className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 space-y-1">
                <div className="font-bold text-[#5EEAD4]">2. Aristotelian Logos · Ethos · Pathos</div>
                <p className="text-[11px] text-[#F5F5F7]/80">
                  Balance <strong>Pathos</strong> (affective empathy label), <strong>Ethos</strong> (non-defensive ownership &amp; integrity), and <strong>Logos</strong> (explicit trade-off or reality anchor).
                </p>
              </div>
              <div className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 space-y-1">
                <div className="font-bold text-rose-300">3. Eliminate Weak Epistemic Hedges</div>
                <p className="text-[11px] text-[#F5F5F7]/80">
                  Avoid authority-eroding qualifiers (&ldquo;maybe&rdquo;, &ldquo;sort of&rdquo;, &ldquo;hopefully&rdquo;, &ldquo;if that&apos;s okay&rdquo;). State crisp conditional commitments (`if X, then we lock Y`).
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Drawer 3: Cold-Grading Line-by-Line Critique & 7-Band Forensic Scorecard */}
        {activeRhetoricDrawer === "critique" && (
          <div className="hig-disclosure-drawer animate-hig-reveal p-4 space-y-4 text-xs">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-1.5 font-bold text-[#34D399]">
                <Award className="h-4 w-4" />
                <span>Cold-Grading Line-by-Line Critique, Minto/Aristotelian Audit &amp; 7-Band Debrief</span>
              </div>
              {!isCompleted && canEnterReflection && (
                <button
                  type="button"
                  onClick={() => setShowReflection(true)}
                  className="btn-gold rounded-xl px-3 py-1 text-[11px] cursor-pointer"
                >
                  Trigger Cold-Grader Evaluation Now
                </button>
              )}
            </div>

            {!active.debrief ? (
              <p className="text-[#F5F5F7]/65">
                Complete at least 1 exchange turn and click &ldquo;Enter Reflection &amp; Debrief&rdquo; below to run the Cold-Grader Minto Pyramid, Aristotelian Triad, Epistemic Hedging, and Surgical Line-by-Line Rewrite audit.
              </p>
            ) : (
              <div className="space-y-4">
                {hardCaps.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {hardCaps.map((cap, idx) => (
                      <span key={idx} className="pill pill-rose">
                        <AlertTriangle className="h-3 w-3" /> {cap}
                      </span>
                    ))}
                  </div>
                )}

                {active.debrief.forensic_summary && (
                  <div className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3">
                    <MarkdownMath content={active.debrief.forensic_summary} />
                  </div>
                )}

                {/* Minto Pyramid + Aristotelian Triad + Hedging Calibration Telemetry Cards */}
                {(mintoAudit || aristotelianAudit || hedgingAudit) && (
                  <div className="grid gap-2.5 sm:grid-cols-3">
                    {mintoAudit && (
                      <div className="rounded-xl border border-[#E5B84B]/30 bg-[#E5B84B]/8 p-3 space-y-1">
                        <div className="text-[10px] font-bold uppercase tracking-wider text-[#E5B84B]">
                          Minto Pyramid Audit
                        </div>
                        <div className="font-bold text-[#F5F5F7]">
                          Clarity Score: {mintoAudit.governing_thought_clarity_score ?? "—"}/5
                        </div>
                        <div className="text-[11px] text-[#F5F5F7]/80">
                          Answer-First: {mintoAudit.answer_first_detected ? "Yes" : "No"} ·{" "}
                          {mintoAudit.diagnosis}
                        </div>
                      </div>
                    )}

                    {aristotelianAudit && (
                      <div className="rounded-xl border border-[#5EEAD4]/30 bg-[#5EEAD4]/8 p-3 space-y-1">
                        <div className="text-[10px] font-bold uppercase tracking-wider text-[#5EEAD4]">
                          Aristotelian Triad
                        </div>
                        <div className="font-bold text-[#F5F5F7]">
                          Logos {aristotelianAudit.logos_score ?? 0}/5 · Ethos{" "}
                          {aristotelianAudit.ethos_score ?? 0}/5 · Pathos{" "}
                          {aristotelianAudit.pathos_score ?? 0}/5
                        </div>
                        <div className="text-[11px] text-[#F5F5F7]/80">
                          {aristotelianAudit.triad_balance_verdict}
                        </div>
                      </div>
                    )}

                    {hedgingAudit && (
                      <div className="rounded-xl border border-rose-400/30 bg-rose-500/8 p-3 space-y-1">
                        <div className="text-[10px] font-bold uppercase tracking-wider text-rose-300">
                          Epistemic Hedging Calibration
                        </div>
                        <div className="font-bold text-[#F5F5F7]">
                          Hedges Detected: {(hedgingAudit.detected_hedges || []).length}
                        </div>
                        <div className="text-[11px] text-[#F5F5F7]/80">
                          {(hedgingAudit.detected_hedges || []).length > 0
                            ? `Flagged: ${(hedgingAudit.detected_hedges || []).join(", ")}`
                            : "Clean executive authority — zero weak hedges."}
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {/* Surgical Line-by-Line Rewrites */}
                {surgicalRewrites.length > 0 && (
                  <div className="space-y-2 border-t border-[#F5F5F7]/10 pt-3">
                    <div className="text-[10px] font-bold uppercase tracking-wider text-[#E5B84B]">
                      Verbatim Line-by-Line Surgical Rewrites ({surgicalRewrites.length})
                    </div>
                    {surgicalRewrites.map((rw, idx) => (
                      <div
                        key={idx}
                        className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 space-y-1.5"
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="pill pill-amber text-[10px]">Turn #{rw.turn}</span>
                          <span className="pill pill-rose text-[10px]">{rw.rhetorical_defect}</span>
                        </div>
                        <div className="text-[11px] text-[#F5F5F7]/70">
                          <strong>Your Verbatim Line:</strong> &ldquo;{rw.original_quote}&rdquo;
                        </div>
                        <div className="text-[11px] text-[#34D399]">
                          <strong>Executive Rewrite:</strong> {rw.executive_rewrite}
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                {active.debrief.sample_masterclass_response && (
                  <div className="rounded-xl border border-[#E5B84B]/35 bg-[#E5B84B]/10 p-3 space-y-1">
                    <div className="text-[10px] font-bold uppercase tracking-wider text-[#E5B84B]">
                      Masterclass Gold-Standard Exemplar Response
                    </div>
                    <p className="text-xs leading-relaxed text-[#F3D78B]">
                      {active.debrief.sample_masterclass_response}
                    </p>
                  </div>
                )}

                {debriefBands.length > 0 && (
                  <div className="grid gap-2 sm:grid-cols-2 border-t border-[#F5F5F7]/10 pt-3">
                    {debriefBands.map((b) => {
                      const clamped = Math.max(0, Math.min(5, Number(b.score) || 0));
                      const pct = Math.round((clamped / 5) * 100);
                      return (
                        <div key={b.band} className="space-y-1">
                          <div className="flex items-center justify-between gap-2 text-[11px]">
                            <span className="text-[#F5F5F7]">{b.band}</span>
                            <span className="font-mono font-bold stat-number text-[#E5B84B]">
                              {b.score} / 5
                            </span>
                          </div>
                          <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                            <div
                              className={`h-full rounded-full ${
                                clamped >= 4
                                  ? "bg-emerald-400"
                                  : clamped >= 3
                                    ? "bg-[#E5B84B]"
                                    : "bg-rose-400"
                              }`}
                              style={{ width: `${pct}%` }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    );

    const sideTabs: UnifiedSideTab[] = showSideTagDrawer
      ? [
          {
            id: "tags",
            label: `Emotion & Move Tags (${tagDictionary.length || 22})`,
            icon: <Tag className="h-3.5 w-3.5 text-[#5EEAD4]" />,
            content: (
              <div className="space-y-3.5 text-xs">
                <div className="flex flex-wrap gap-1">
                  {[
                    "All",
                    "Vocal & Emotional Tone",
                    "Constructive Tactical Move",
                    "Escalation / Trap to Avoid",
                  ].map((cat) => (
                    <button
                      key={cat}
                      type="button"
                      onClick={() => setTagCategoryFilter(cat)}
                      className={`rounded-lg px-2 py-1 text-[10px] font-medium transition cursor-pointer ${
                        tagCategoryFilter === cat
                          ? "nav-active"
                          : "border border-white/10 bg-white/[0.02] text-[#F5F5F7]/65"
                      }`}
                    >
                      {cat === "All" ? "All 22 Tags" : cat}
                    </button>
                  ))}
                </div>

                <div className="space-y-2.5">
                  {filteredTags.map((item) => {
                    const isTrap = item.category.toLowerCase().includes("trap");
                    return (
                      <div
                        key={item.tag}
                        className={`rounded-xl border p-3 space-y-1.5 ${
                          isTrap
                            ? "border-rose-400/30 bg-rose-500/8"
                            : "border-white/10 bg-white/[0.025] hover:border-[#E5B84B]/35"
                        }`}
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex items-center gap-1.5">
                            <span
                              className={`font-mono font-bold text-xs ${
                                isTrap ? "text-rose-300" : "text-[#5EEAD4]"
                              }`}
                            >
                              {item.tag}
                            </span>
                            <span className="font-semibold text-[#F3D78B]">{item.label}</span>
                          </div>
                          {!isTrap ? (
                            <button
                              type="button"
                              onClick={() => handleInsertTag(item.tag)}
                              className="btn-ghost-gold rounded-lg px-2 py-0.5 text-[10px] font-semibold cursor-pointer"
                            >
                              + Insert Tag
                            </button>
                          ) : (
                            <span className="pill pill-rose text-[9px]">AVOID TRAP</span>
                          )}
                        </div>
                        <p className="text-[11px] text-[#F5F5F7]/85">{item.meaning}</p>
                      </div>
                    );
                  })}
                </div>
              </div>
            ),
          },
          {
            id: "codex",
            label: "Rhetoric Codex",
            icon: <Compass className="h-3.5 w-3.5 text-[#5EEAD4]" />,
            content: (
              <CodexWorkspacePanel
                trackName="Track 5 · Written & Spoken Executive Rhetoric Studio"
                contextId={`comm_${active.comm_id}`}
                briefMarkdown={active.scene_setter}
              />
            ),
          },
        ]
      : [];

    const composerToolbar = (
      <div className="w-full space-y-2.5">
        {!isCompleted && (
          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              onClick={handleToggleMicRecording}
              disabled={sending}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-[11px] font-semibold transition cursor-pointer ${
                isRecordingMic
                  ? "border border-rose-400 bg-rose-500/25 text-rose-200 animate-pulse"
                  : "border border-[#5EEAD4]/35 bg-[#5EEAD4]/10 text-[#5EEAD4] hover:bg-[#5EEAD4]/20"
              }`}
            >
              {isRecordingMic ? (
                <>
                  <MicOff className="h-3.5 w-3.5" />
                  <span>Stop Speaking ({micSeconds}s)</span>
                </>
              ) : (
                <>
                  <Mic className="h-3.5 w-3.5" />
                  <span>Record Spoken Answer</span>
                </>
              )}
            </button>

            <button
              type="button"
              onClick={() => void handlePlayCounterpartVoice()}
              className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-[11px] text-[#F3D78B] cursor-pointer"
            >
              <Volume2 className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Play Counterpart Voice</span>
            </button>

            {[
              "[calm_grounded]",
              "[warm_empathetic]",
              "[affective_label]",
              "[contrite_ownership]",
              "[firm_boundary]",
              "[reality_anchor]",
              "[calibrated_how]",
            ].map((quickTag) => (
              <button
                key={quickTag}
                type="button"
                onClick={() => handleInsertTag(quickTag)}
                className="rounded-lg border border-white/10 bg-white/[0.03] px-2 py-1 font-mono text-[10px] text-[#5EEAD4] hover:border-[#E5B84B]/40 hover:text-[#F3D78B] cursor-pointer"
                title="Click to insert tag into response"
              >
                +{quickTag}
              </button>
            ))}

            <button
              type="button"
              onClick={() => setShowSideTagDrawer((v) => !v)}
              className="btn-ghost ml-auto rounded-xl px-2.5 py-1 text-[11px] text-[#E5B84B] cursor-pointer"
            >
              <Tag className="inline h-3.5 w-3.5 mr-1" />
              {showSideTagDrawer ? "Hide 22-Tag Dictionary" : "Open 22-Tag Dictionary"}
            </button>
          </div>
        )}

        {ttsNotice && (
          <div className="text-[11px] text-[#5EEAD4] flex items-center justify-between">
            <span>🔊 {ttsNotice}</span>
            <button
              type="button"
              onClick={() => setTtsNotice(null)}
              className="underline opacity-70 hover:opacity-100 cursor-pointer"
            >
              Dismiss
            </button>
          </div>
        )}

        <div className="flex flex-wrap items-center gap-2">
          {transcript.length >= 2 && !isCompleted && (
            <button
              type="button"
              onClick={() => void handleRewind(Math.max(0, turnCount - 1))}
              disabled={sending}
              className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-[11px] disabled:opacity-40 cursor-pointer"
            >
              <RotateCcw className="h-3 w-3 text-[#E5B84B]" /> Rewind Last Turn
            </button>
          )}

          {canEnterReflection && (
            <button
              type="button"
              onClick={() => setShowReflection((v) => !v)}
              disabled={sending}
              className="btn-ghost-gold ml-auto inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-[11px] font-semibold disabled:opacity-40 cursor-pointer"
            >
              <Award className="h-3.5 w-3.5" />
              <span>Enter Reflection &amp; Cold-Grader Critique</span>
            </button>
          )}
        </div>

        {isReflectionOpen && (
          <form
            onSubmit={(e) => void handleSubmitReflect(e)}
            className="glass-strong rounded-xl border border-[#E5B84B]/30 p-3.5 space-y-3 animate-hig-reveal"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="text-xs font-semibold text-[#F3D78B]">
                Phase 3.5 · Blind Reflection (Unlocks Band 7 &amp; Full Line-by-Line Cold-Grader Critique)
              </div>
              <span className="pill pill-amber">Zero-Leak Metacognition</span>
            </div>

            <div className="grid gap-2.5 sm:grid-cols-3">
              <div>
                <label
                  htmlFor="wc-counterpart-read"
                  className="block text-[11px] font-medium text-[#F5F5F7]/75 mb-1"
                >
                  Counterpart Read
                </label>
                <textarea
                  id="wc-counterpart-read"
                  rows={2}
                  value={counterpartRead}
                  onChange={(e) => setCounterpartRead(e.target.value)}
                  disabled={sending}
                  placeholder="What hidden fear, financial bind, or pride threat drove them?"
                  className="glass-input w-full rounded-lg px-2.5 py-1.5 text-xs"
                />
              </div>

              <div>
                <label
                  htmlFor="wc-resolution-read"
                  className="block text-[11px] font-medium text-[#F5F5F7]/75 mb-1"
                >
                  Resolution Read
                </label>
                <textarea
                  id="wc-resolution-read"
                  rows={2}
                  value={resolutionRead}
                  onChange={(e) => setResolutionRead(e.target.value)}
                  disabled={sending}
                  placeholder="Where did the exchange land (deal, boundary, or clean R3 walk-away)?"
                  className="glass-input w-full rounded-lg px-2.5 py-1.5 text-xs"
                />
              </div>

              <div>
                <label
                  htmlFor="wc-own-intent"
                  className="block text-[11px] font-medium text-[#F5F5F7]/75 mb-1"
                >
                  Own Intent &amp; Tone Tags
                </label>
                <textarea
                  id="wc-own-intent"
                  rows={2}
                  value={ownIntent}
                  onChange={(e) => setOwnIntent(e.target.value)}
                  disabled={sending}
                  placeholder="Which vocal tone and tactical moves were you executing?"
                  className="glass-input w-full rounded-lg px-2.5 py-1.5 text-xs"
                />
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-end gap-2">
              <button
                type="button"
                onClick={() => void handleSkipReflect()}
                disabled={sending}
                className="btn-ghost rounded-xl px-3 py-1.5 text-[11px] font-medium disabled:opacity-40 cursor-pointer"
              >
                Skip Reflection &amp; Grade
              </button>
              <button
                type="submit"
                disabled={
                  sending ||
                  (!counterpartRead.trim() && !resolutionRead.trim() && !ownIntent.trim())
                }
                className="btn-gold rounded-xl px-3.5 py-1.5 text-[11px] font-semibold disabled:opacity-40 cursor-pointer"
              >
                Submit Reflection &amp; Run Cold-Grader
              </button>
            </div>
          </form>
        )}
      </div>
    );

    return (
      <UnifiedChatBox
        trackLabel="Track 5 · Written & Spoken Executive Rhetoric Studio"
        title={active.title || `${active.game_family} (${active.medium})`}
        subtitle={`Counterpart: ${active.counterpart_name} (${active.counterpart_role}) · Medium: ${active.medium} · Phase: ${active.phase}`}
        assistantDisplayName={active.counterpart_name}
        badges={
          <>
            <span className="pill pill-blue stat-number">Turn {turnCount}/6</span>
            <span className="pill pill-amber">{active.category || active.medium}</span>
            <span className="pill pill-violet">{active.phase}</span>
          </>
        }
        progressPct={progressPct}
        onBack={() => navigate("/written-comm")}
        backLabel="All Scenarios"
        briefTitle={`Situation Brief · ${active.counterpart_name} (${active.counterpart_role})`}
        briefMarkdown={active.scene_setter}
        briefExtra={rhetoricProgressiveDisclosureDrawers}
        externalDraftAppend={externalDraft}
        messages={chatMessages}
        submitting={sending}
        submittingLabel={`${active.counterpart_name} & Krishna are auditing your Minto structure, Aristotelian triad, and tone…`}
        error={errorMsg}
        placeholder="Speak via 'Record Spoken Answer' or write your executive response below…"
        onSend={handleUnifiedSend}
        composerToolbar={composerToolbar}
        sideTabs={sideTabs}
      />
    );
  }

  const categories = [
    "All",
    "Interpersonal & Friendship",
    "Family & Personal Boundaries",
    "Leadership & Accountability",
    "Trust Repair",
    "Crisis De-escalation",
    "Everyday High-Stakes Negotiation",
  ];

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6">
      <div className="cupertino-glass p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-3xl space-y-2">
            <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-[#E5B84B] font-bold">
              <MessageSquareText className="h-3.5 w-3.5" />
              <span>Track 5 · Written &amp; Spoken Executive Rhetoric Studio</span>
            </div>
            <h2 className="text-2xl font-bold tracking-tight text-[#F5F5F7]">
              Minto Pyramid Structure, Aristotelian Triad, 22 Emotion &amp; Move Tags, and Verbatim Surgical Line Rewrites.
            </h2>
            <p className="text-sm text-[#F5F5F7]/72">
              Practice high-stakes interpersonal, leadership accountability, and negotiation scenarios. The Stakeholder Matrix, Minto/Aristotelian Rubric Guide, and Cold-Grading Line-by-Line Critique reside inside clean progressive-disclosure drawers.
            </p>
          </div>
          <button
            type="button"
            onClick={() => void handleCreate()}
            disabled={creating}
            className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-4 py-2.5 text-xs cursor-pointer"
          >
            {creating ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Plus className="h-3.5 w-3.5" />}
            <span>Roll Random Situation</span>
          </button>
        </div>

        {nvidiaArchNote && (
          <div className="mt-4 rounded-xl border border-emerald-400/30 bg-emerald-500/8 px-3.5 py-2.5 text-xs text-emerald-200 flex items-start gap-2">
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
            <span>{nvidiaArchNote}</span>
          </div>
        )}
      </div>

      {errorMsg && (
        <div role="alert" className="glass rounded-xl border-rose-500/30 p-3 text-xs text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* Masterclass Curated Personality-Driven Scenarios Grid */}
      <div className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-sm font-bold text-[#F5F5F7]">
            Choose a Personality-Driven Rhetoric Situation ({filteredScenarios.length})
          </h3>
          <div className="flex flex-wrap gap-1">
            {categories.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCategoryFilter(cat)}
                className={`rounded-lg px-2.5 py-1 text-[11px] font-semibold transition cursor-pointer ${
                  categoryFilter === cat ? "nav-active" : "btn-ghost text-[#F5F5F7]/68"
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        <div className="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
          {filteredScenarios.map((sc) => (
            <div
              key={sc.scenario_key}
              className="glass liquid-card-3d group flex flex-col justify-between gap-3 rounded-2xl p-4 text-left"
            >
              <div className="space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-1.5">
                  <span className="pill pill-teal text-[10px]">{sc.category}</span>
                  <span className="pill pill-amber text-[10px]">
                    Voice: {sc.voice_profile?.emotion_style || "expressive"}
                  </span>
                </div>
                <h4 className="text-sm font-bold text-[#F5F5F7] group-hover:text-[#E5B84B] transition-colors">
                  {sc.title}
                </h4>
                <div className="text-xs font-medium text-[#E5B84B]">
                  {sc.counterpart_name} · {sc.counterpart_role}
                </div>
                <p className="text-[11px] text-[#F5F5F7]/75 line-clamp-2">
                  <strong>Personality:</strong> {sc.counterpart_personality}
                </p>
                <p className="text-[11px] text-[#F5F5F7]/60 line-clamp-3">{sc.scene_preview}</p>
              </div>

              <button
                type="button"
                disabled={creating}
                onClick={() => void handleCreate(sc.scenario_key)}
                className="btn-ghost-gold inline-flex w-full items-center justify-center gap-1.5 rounded-xl px-3 py-2 text-xs font-semibold cursor-pointer disabled:opacity-50"
              >
                <span>Enter Situation with {sc.counterpart_name.split(" ")[0]}</span>
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Previous Sessions */}
      <div className="space-y-3">
        <h3 className="text-sm font-bold text-[#F5F5F7]">
          Your Active &amp; Completed Executive Rhetoric Sessions ({sessions.length})
        </h3>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {sessions.map((s) => (
            <button
              key={s.comm_id}
              type="button"
              onClick={() => navigate(`/written-comm/${encodeURIComponent(s.comm_id)}`)}
              className="glass liquid-card-3d group flex flex-col gap-2 rounded-2xl p-4 text-left cursor-pointer"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="pill pill-amber">{s.tier}</span>
                <span className={`pill ${s.phase === "COMPLETED" ? "pill-emerald" : "pill-violet"}`}>
                  {s.phase}
                </span>
              </div>
              <h3 className="text-sm font-bold text-[#F5F5F7] group-hover:text-[#E5B84B]">
                {s.game_family.replace(/_/g, " ")}
              </h3>
              <p className="text-xs text-[#F5F5F7]/60">
                {s.medium} · {s.topology}
              </p>
            </button>
          ))}
          {sessions.length === 0 && (
            <div className="glass col-span-full rounded-2xl p-8 text-center text-xs text-[#F5F5F7]/55">
              No communication sessions yet. Click any situation card above to begin.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
