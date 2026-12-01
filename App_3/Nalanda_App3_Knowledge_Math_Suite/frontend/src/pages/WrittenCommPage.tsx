import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  AlertTriangle,
  Award,
  CheckCircle2,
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
    void fetchWrittenCommView(commId)
      .then((view) => {
        if (!cancelled) setActive(view);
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
      // Graceful fallback when browser SpeechRecognition isn't exposed: marks turn as spoken cadence mode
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
                  className="inline-flex items-center gap-1.5 rounded-lg border border-[#5eead4]/35 bg-[#5eead4]/10 px-2.5 py-1 text-[11px] font-medium text-[#5eead4] hover:bg-[#5eead4]/20 cursor-pointer"
                >
                  <Volume2 className="h-3.5 w-3.5" />
                  <span>
                    {playingTurn === t.turn
                      ? "Playing Expressive Voice…"
                      : `Listen to ${active.counterpart_name}`}
                  </span>
                </button>
                {active.voice_profile && (
                  <span className="text-[10px] text-[#f3efe4]/55 font-mono">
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
              <div className="rounded-lg border border-[#e8b84b]/25 bg-black/30 px-2.5 py-1.5 text-[11px] text-[#f6dfa0] flex flex-wrap items-center gap-3">
                <span>🎙️ <strong>{spoken.speaking_rate_wpm} WPM</strong> ({spoken.duration_sec}s)</span>
                <span>Fillers: {spoken.filler_count} ({spoken.filler_pct}%)</span>
                <span className="text-[#5eead4]">{spoken.pace_verdict}</span>
              </div>
            )}

            {whisper && (
              <div className="rounded-xl border border-[#e8b84b]/40 bg-[#e8b84b]/10 p-2.5 text-xs text-[#f6dfa0]">
                <div className="font-semibold text-[#e8b84b] mb-0.5">
                  Krishna&apos;s Whisper:
                </div>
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
          <Loader2 className="h-7 w-7 animate-spin text-[#e8b84b]" />
          <p className="text-xs text-[#f3efe4]/60">Opening Masterclass Communication Sabha…</p>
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

    const forensicDebriefBlock = active.debrief ? (
      <div className="glass-strong rounded-xl border border-emerald-400/25 p-3.5 text-xs space-y-3">
        <div className="flex items-center gap-1.5 font-semibold text-emerald-300">
          <Award className="h-4 w-4" />
          <span>7-Band Forensic Debrief, Masterclass Exemplar &amp; Hidden Card</span>
        </div>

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
          <div className="text-[#f3efe4]/85">
            <MarkdownMath content={active.debrief.forensic_summary} />
          </div>
        )}

        {active.debrief.sample_masterclass_response && (
          <div className="rounded-xl border border-[#e8b84b]/35 bg-[#e8b84b]/10 p-3 space-y-1">
            <div className="text-[10px] font-bold uppercase tracking-wider text-[#e8b84b]">
              Masterclass Gold-Standard Exemplar Response
            </div>
            <p className="text-xs leading-relaxed text-[#f6dfa0]">
              {active.debrief.sample_masterclass_response}
            </p>
          </div>
        )}

        {debriefBands.length > 0 && (
          <div className="space-y-2 border-t border-white/10 pt-2.5">
            {debriefBands.map((b) => {
              const clamped = Math.max(0, Math.min(5, Number(b.score) || 0));
              const pct = Math.round((clamped / 5) * 100);
              return (
                <div key={b.band} className="space-y-1">
                  <div className="flex items-center justify-between gap-2 text-[11px]">
                    <span className="text-[#f6dfa0]">{b.band}</span>
                    <span className="font-mono font-bold stat-number text-[#e8b84b]">
                      {b.score} / 5
                    </span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                    <div
                      className={`h-full rounded-full ${
                        clamped >= 4
                          ? "bg-emerald-400"
                          : clamped >= 3
                            ? "bg-[#e8b84b]"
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

        {isCompleted && hiddenCardEntries.length > 0 && (
          <div className="space-y-1.5 border-t border-white/10 pt-2.5">
            <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-[#e8b84b]">
              <Eye className="h-3.5 w-3.5" />
              <span>Unsealed Counterpart Hidden Card</span>
            </div>
            <div className="space-y-1.5">
              {hiddenCardEntries.map(([k, v]) => (
                <div
                  key={k}
                  className="rounded-lg border border-[#e8b84b]/20 bg-[#e8b84b]/5 px-2.5 py-1.5"
                >
                  <div className="text-[10px] uppercase tracking-wider text-[#e8b84b]/80">
                    {k.replace(/_/g, " ")}
                  </div>
                  <div className="text-[11px] text-[#f3efe4]/90">
                    {typeof v === "string" ? v : formatTrajectoryValue(v)}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {isCompleted && trajectory.length > 0 && (
          <div className="space-y-1.5 border-t border-white/10 pt-2.5">
            <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-[#5eead4]">
              <Sparkles className="h-3.5 w-3.5" />
              <span>Counterpart Physics Trajectory</span>
            </div>
            <div className="space-y-1.5">
              {trajectory.map((step, idx) => {
                const turnLabel = readTrajectoryField(step, ["turn", "turn_index"]);
                return (
                  <div
                    key={idx}
                    className="rounded-lg border border-white/10 bg-black/25 px-2.5 py-2 text-[11px] space-y-1"
                  >
                    <div className="font-mono text-[10px] text-[#f3efe4]/55">
                      Turn {turnLabel !== "—" ? turnLabel : idx + 1}
                    </div>
                    <div className="grid grid-cols-2 gap-1.5">
                      <div>
                        <span className="text-[#f3efe4]/55">Trust: </span>
                        <span className="font-mono text-emerald-300">
                          {readTrajectoryField(step, ["trust", "Trust"])}
                        </span>
                      </div>
                      <div>
                        <span className="text-[#f3efe4]/55">Arousal: </span>
                        <span className="font-mono text-[#e8b84b]">
                          {readTrajectoryField(step, ["arousal", "Arousal"])}
                        </span>
                      </div>
                      <div>
                        <span className="text-[#f3efe4]/55">Face Threat: </span>
                        <span className="font-mono text-rose-300">
                          {readTrajectoryField(step, ["face_threat", "faceThreat", "Face Threat"])}
                        </span>
                      </div>
                      <div>
                        <span className="text-[#f3efe4]/55">Hidden-Interest Unlock: </span>
                        <span className="font-mono text-[#5eead4]">
                          {readTrajectoryField(step, [
                            "hidden_interest_unlock",
                            "hidden_interest_unlocked",
                            "hiddenInterestUnlock",
                          ])}
                        </span>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    ) : null;

    const sideTabs: UnifiedSideTab[] = [
      {
        id: "tags",
        label: `Emotion & Move Tags (${tagDictionary.length || 22})`,
        icon: <Tag className="h-3.5 w-3.5 text-[#5eead4]" />,
        content: (
          <div className="space-y-3.5 text-xs">
            <div className="rounded-xl border border-[#e8b84b]/30 bg-[#e8b84b]/8 p-3 space-y-1.5">
              <div className="font-semibold text-[#f6dfa0]">
                Emotion, Vocal Tone &amp; Tactical Move Tags Guide
              </div>
              <p className="text-[11px] text-[#f3efe4]/80 leading-relaxed">
                Click any tag below to insert it directly into your response. Each tag signals your vocal delivery tone or tactical move and shifts the counterpart&apos;s emotional arousal, trust reserve, and face-threat physics.
              </p>
            </div>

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
                      : "border border-white/10 bg-white/[0.02] text-[#f3efe4]/60"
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
                        : "border-white/10 bg-white/[0.025] hover:border-[#e8b84b]/35"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-1.5">
                        <span
                          className={`font-mono font-bold text-xs ${
                            isTrap ? "text-rose-300" : "text-[#5eead4]"
                          }`}
                        >
                          {item.tag}
                        </span>
                        <span className="font-semibold text-[#f6dfa0]">{item.label}</span>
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

                    <p className="text-[11px] text-[#f3efe4]/85">{item.meaning}</p>
                    <p className="text-[11px] text-[#e8b84b]/90">
                      <strong>When to use:</strong> {item.when_to_use}
                    </p>

                    <div className="flex flex-wrap items-center gap-2 pt-0.5 font-mono text-[10px]">
                      <span className="rounded bg-black/40 px-1.5 py-0.5 text-[#e8b84b]">
                        Arousal: {item.physics_effect.arousal}
                      </span>
                      <span className="rounded bg-black/40 px-1.5 py-0.5 text-emerald-300">
                        Trust: {item.physics_effect.trust}
                      </span>
                      <span className="rounded bg-black/40 px-1.5 py-0.5 text-[#5eead4]">
                        Face Threat: {item.physics_effect.face_threat}
                      </span>
                    </div>

                    <div className="rounded-lg bg-black/35 px-2.5 py-1.5 text-[11px] italic text-[#f3efe4]/75">
                      {item.example_phrasing}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ),
      },
      {
        id: "prompt",
        label: "Scenario & Personality",
        icon: <FileText className="h-3.5 w-3.5 text-[#e8b84b]" />,
        content: (
          <div className="space-y-4">
            {isCompleted && forensicDebriefBlock}
            <div>
              <div className="mb-1 text-[10px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">
                Situation Brief · {active.category || active.game_family} · {active.medium}
              </div>
              <MarkdownMath content={active.scene_setter} />
            </div>
            <div className="rounded-xl border border-[#8b7fff]/25 bg-[#8b7fff]/10 p-3 text-xs space-y-1.5">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-[#cfc8ff]">
                  Counterpart: {active.counterpart_name} ({active.counterpart_role})
                </span>
                <button
                  type="button"
                  onClick={() => void handlePlayCounterpartVoice()}
                  className="inline-flex items-center gap-1 rounded-lg border border-[#5eead4]/35 bg-[#5eead4]/15 px-2 py-0.5 text-[10px] text-[#5eead4] cursor-pointer"
                >
                  <Volume2 className="h-3 w-3" /> Hear Voice
                </button>
              </div>
              {active.counterpart_personality && (
                <p className="text-[#f3efe4]/85 leading-relaxed">
                  <strong>Personality Profile:</strong> {active.counterpart_personality}
                </p>
              )}
            </div>
          </div>
        ),
      },
      {
        id: "codex",
        label: "Codex",
        icon: <Compass className="h-3.5 w-3.5 text-[#5eead4]" />,
        content: (
          <CodexWorkspacePanel
            trackName="Track 5 · Masterclass Communication Simulator"
            contextId={`comm_${active.comm_id}`}
            briefMarkdown={active.scene_setter}
            trackSpecificNode={
              <div className="space-y-4">
                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="rounded-xl border border-white/10 bg-white/[0.02] p-2.5">
                    <div className="text-[10px] uppercase text-[#f3efe4]/50">Turn</div>
                    <div className="text-sm font-semibold stat-number text-[#cfc8ff]">
                      Turn {turnCount}/6
                    </div>
                  </div>
                  <div className="rounded-xl border border-white/10 bg-white/[0.02] p-2.5">
                    <div className="text-[10px] uppercase text-[#f3efe4]/50">Mode</div>
                    <div className="text-sm font-semibold text-[#e8b84b]">
                      {active.medium}
                    </div>
                  </div>
                  <div className="rounded-xl border border-white/10 bg-white/[0.02] p-2.5">
                    <div className="text-[10px] uppercase text-[#f3efe4]/50">Status</div>
                    <div className="text-sm font-semibold text-[#5eead4]">{active.status}</div>
                  </div>
                </div>

                {forensicDebriefBlock}
              </div>
            }
          />
        ),
      },
    ];

    const composerToolbar = (
      <div className="w-full space-y-2.5">
        {/* Quick Tag Insertion Strip + Microphone Spoken Recorder + Chatterbox Voice */}
        {!isCompleted && (
          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              onClick={handleToggleMicRecording}
              disabled={sending}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-[11px] font-semibold transition cursor-pointer ${
                isRecordingMic
                  ? "border border-rose-400 bg-rose-500/25 text-rose-200 animate-pulse"
                  : "border border-[#5eead4]/35 bg-[#5eead4]/10 text-[#5eead4] hover:bg-[#5eead4]/20"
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
              className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-[11px] text-[#f6dfa0] cursor-pointer"
            >
              <Volume2 className="h-3.5 w-3.5 text-[#e8b84b]" />
              <span>Play Counterpart Voice</span>
            </button>

            {/* Quick 1-click Top Tags */}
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
                className="rounded-lg border border-white/10 bg-white/[0.03] px-2 py-1 font-mono text-[10px] text-[#5eead4] hover:border-[#e8b84b]/40 hover:text-[#f6dfa0] cursor-pointer"
                title="Click to insert tag into response"
              >
                +{quickTag}
              </button>
            ))}
          </div>
        )}

        {ttsNotice && (
          <div className="text-[11px] text-[#5eead4] flex items-center justify-between">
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
              <RotateCcw className="h-3 w-3 text-[#e8b84b]" /> Rewind Last Turn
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
              <span>Enter Reflection &amp; Debrief</span>
            </button>
          )}
        </div>

        {isReflectionOpen && (
          <form
            onSubmit={(e) => void handleSubmitReflect(e)}
            className="glass-strong rounded-xl border border-[#e8b84b]/30 p-3.5 space-y-3"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="text-xs font-semibold text-[#f6dfa0]">
                Phase 3.5 · Blind Reflection (Unlocks Band 7 up to 5/5)
              </div>
              <span className="pill pill-amber">Zero-Leak Metacognition</span>
            </div>

            <div className="grid gap-2.5 sm:grid-cols-3">
              <div>
                <label
                  htmlFor="wc-counterpart-read"
                  className="block text-[11px] font-medium text-[#f3efe4]/75 mb-1"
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
                  className="block text-[11px] font-medium text-[#f3efe4]/75 mb-1"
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
                  className="block text-[11px] font-medium text-[#f3efe4]/75 mb-1"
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
                Skip Reflection
              </button>
              <button
                type="submit"
                disabled={
                  sending ||
                  (!counterpartRead.trim() && !resolutionRead.trim() && !ownIntent.trim())
                }
                className="btn-gold rounded-xl px-3.5 py-1.5 text-[11px] font-semibold disabled:opacity-40 cursor-pointer"
              >
                Submit Reflection &amp; Grade
              </button>
            </div>
          </form>
        )}
      </div>
    );

    return (
      <UnifiedChatBox
        trackLabel="Track 5 · Masterclass Communication Simulator"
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
        externalDraftAppend={externalDraft}
        messages={chatMessages}
        submitting={sending}
        submittingLabel={`${active.counterpart_name} & Krishna are evaluating your tone, tags, and move…`}
        error={errorMsg}
        placeholder="Speak via 'Record Spoken Answer' or write your response (click any [emotion/move] tag on the right to insert)…"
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
      <div className="liquid-glass p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-3xl space-y-2">
            <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.25em] text-[#e8b84b]">
              <MessageSquareText className="h-3.5 w-3.5" />
              <span>Track 5 · Masterclass Spoken &amp; Written Communication Simulator</span>
            </div>
            <h2 className="text-2xl font-semibold tracking-tight text-[#f6dfa0]">
              Personality-Driven Real-Life Situations, 22 Emotion &amp; Move Tags, Chatterbox Expressive Voice &amp; Spoken Recording.
            </h2>
            <p className="text-sm text-[#f3efe4]/70">
              Step into high-tension interpersonal, family boundary, friendship accountability, crisis de-escalation, and everyday negotiation scenarios requiring zero technical domain jargon. Speak or write your response, tag your vocal tone, and receive Krishna&apos;s 7-band + 5-dimension forensic debrief.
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
          <h3 className="text-sm font-semibold text-[#f6dfa0]">
            Choose a Personality-Driven Situation ({filteredScenarios.length})
          </h3>
          <div className="flex flex-wrap gap-1">
            {categories.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCategoryFilter(cat)}
                className={`rounded-lg px-2.5 py-1 text-[11px] font-medium transition cursor-pointer ${
                  categoryFilter === cat ? "nav-active" : "btn-ghost text-[#f3efe4]/65"
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {filteredScenarios.map((sc) => (
            <div
              key={sc.scenario_key}
              className="glass group flex flex-col justify-between gap-3 rounded-2xl p-4 text-left transition hover:border-[#e8b84b]/45"
            >
              <div className="space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-1.5">
                  <span className="pill pill-teal text-[10px]">{sc.category}</span>
                  <span className="pill pill-amber text-[10px]">
                    Voice: {sc.voice_profile?.emotion_style || "expressive"}
                  </span>
                </div>
                <h4 className="text-sm font-semibold text-[#f6dfa0] group-hover:text-[#e8b84b]">
                  {sc.title}
                </h4>
                <div className="text-xs font-medium text-[#cfc8ff]">
                  {sc.counterpart_name} · {sc.counterpart_role}
                </div>
                <p className="text-[11px] text-[#f3efe4]/75 line-clamp-2">
                  <strong>Personality:</strong> {sc.counterpart_personality}
                </p>
                <p className="text-[11px] text-[#f3efe4]/60 line-clamp-3">{sc.scene_preview}</p>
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
        <h3 className="text-sm font-semibold text-[#f6dfa0]">
          Your Active &amp; Completed Communication Sessions ({sessions.length})
        </h3>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {sessions.map((s) => (
            <button
              key={s.comm_id}
              type="button"
              onClick={() => navigate(`/written-comm/${encodeURIComponent(s.comm_id)}`)}
              className="glass group flex flex-col gap-2 rounded-2xl p-4 text-left transition hover:border-[#e8b84b]/40 hover:-translate-y-0.5 cursor-pointer"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="pill pill-amber">{s.tier}</span>
                <span className={`pill ${s.phase === "COMPLETED" ? "pill-emerald" : "pill-violet"}`}>
                  {s.phase}
                </span>
              </div>
              <h3 className="text-sm font-semibold text-[#f6dfa0] group-hover:text-[#e8b84b]">
                {s.game_family.replace(/_/g, " ")}
              </h3>
              <p className="text-xs text-[#f3efe4]/55">
                {s.medium} · {s.topology}
              </p>
            </button>
          ))}
          {sessions.length === 0 && (
            <div className="glass col-span-full rounded-2xl p-8 text-center text-xs text-[#f3efe4]/50">
              No communication sessions yet. Click any situation card above to begin.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
