import { FormEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowLeft,
  Award,
  BookOpen,
  CheckCircle2,
  ChevronRight,
  Compass,
  Layers,
  Loader2,
  PlusCircle,
  Send,
  Sparkles,
  XCircle,
} from "lucide-react";
import {
  generateMoreMathExercises,
  requestMathExerciseHint,
  submitMathExercise,
  transcribeNotesMulti,
} from "../api/client";
import type {
  MathExercise,
  StudyPackCitation,
  StudyPackMeta,
  StudyPackQualityGate,
} from "../api/types";
import { useSessionLocalStorage } from "../hooks/useSessionLocalStorage";
import { extractStudyPackHeadings } from "../utils/studyPackParser";
import { CodexWorkspacePanel } from "./CodexWorkspacePanel";
import { KrishnaResponse } from "./KrishnaResponse";
import { MarkdownMath } from "./MarkdownMath";
import { NoteAttachment } from "./NoteAttachment";
import { ReadingRoomPane } from "./ReadingRoomPane";
import { CanonicalSolutionCard } from "./math-drill/CanonicalSolutionCard";
import {
  PROGRESSIVE_TIER_BANDS,
  classifyErrorCategory,
  normalizeMathExercises,
  type ErrorCategoryInfo,
  type NormalizedExercise,
  type ProgressiveDifficultyBand,
} from "./math-drill/exerciseAdapter";
import { LiveTelemetryBar } from "./math-drill/LiveTelemetryBar";
import { ProblemStepperBar } from "./math-drill/ProblemStepperBar";
import { SocraticHintLadder } from "./math-drill/SocraticHintLadder";

export interface MathDrillWorkspaceProps {
  sessionId: string;
  title: string;
  unitId?: string | null;
  briefMarkdown: string;
  briefVaultRelPath?: string;
  exercises: MathExercise[];
  sessionCompleted: boolean;
  onBack: () => void;
  onRefresh: () => Promise<void>;
  studyPack?: StudyPackMeta | null;
  packManifest?: string | null;
  qualityGate?: StudyPackQualityGate | null;
  citations?: StudyPackCitation[];
}

type LayoutPreset = "study" | "balanced" | "drill";
type MobileTab = "study" | "drill" | "codex";

interface DrillThreadMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  badge?: string;
  images?: string[];
}

const SYMPY_CHIPS = [
  { label: "sqrt()", insert: "sqrt()" },
  { label: "**", insert: "**" },
  { label: "pi", insert: "pi" },
  { label: "oo", insert: "oo" },
];

function threadStorageKey(sessionId: string, exerciseId: string): string {
  return `nalanda_math_thread_${sessionId}_${exerciseId}`;
}

function loadStoredThread(sessionId: string, exerciseId: string): DrillThreadMessage[] {
  try {
    const raw = window.localStorage.getItem(threadStorageKey(sessionId, exerciseId));
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.filter(
      (m): m is DrillThreadMessage =>
        Boolean(m) &&
        typeof m === "object" &&
        typeof (m as DrillThreadMessage).id === "string" &&
        ((m as DrillThreadMessage).role === "user" || (m as DrillThreadMessage).role === "assistant") &&
        typeof (m as DrillThreadMessage).content === "string",
    );
  } catch {
    return [];
  }
}

function saveStoredThread(sessionId: string, exerciseId: string, msgs: DrillThreadMessage[]): void {
  try {
    const lightweight: DrillThreadMessage[] = msgs.map((m) => ({
      id: m.id,
      role: m.role,
      content: m.content,
      ...(m.badge ? { badge: m.badge } : {}),
    }));
    window.localStorage.setItem(
      threadStorageKey(sessionId, exerciseId),
      JSON.stringify(lightweight),
    );
  } catch {
    // ignore storage quota errors
  }
}

function hydrateExerciseThread(
  sessionId: string,
  ex: NormalizedExercise,
): DrillThreadMessage[] {
  const stored = loadStoredThread(sessionId, ex.exercise_id);
  if (stored.length > 0) {
    return stored;
  }

  const hydrated: DrillThreadMessage[] = [];
  if (ex.last_student_answer && ex.last_student_answer.trim()) {
    hydrated.push({
      id: `hydrated-user-${ex.exercise_id}`,
      role: "user",
      content: `**Final Answer:** \`${ex.last_student_answer.trim()}\``,
      badge: `Attempt ${Math.max(1, ex.attempts)}`,
    });
  }
  if (ex.last_diagnosis && ex.last_diagnosis.trim()) {
    hydrated.push({
      id: `hydrated-krishna-${ex.exercise_id}`,
      role: "assistant",
      content: ex.last_diagnosis.trim(),
      badge: ex.solved ? "Verified · SymPy Pass" : `Attempt ${Math.max(1, ex.attempts)}`,
    });
  } else if (ex.solved) {
    hydrated.push({
      id: `hydrated-solved-${ex.exercise_id}`,
      role: "assistant",
      content: "Your derivation and final answer for this problem have been verified.",
      badge: "Verified · SymPy Pass",
    });
  }

  return hydrated;
}

function findNextUnsolvedIndex(
  list: NormalizedExercise[],
  currentIdx: number,
  justSolvedExerciseId?: string,
): number {
  if (list.length <= 1) return -1;
  for (let offset = 1; offset < list.length; offset++) {
    const candidateIdx = (currentIdx + offset) % list.length;
    const candidate = list[candidateIdx];
    if (candidate && !candidate.solved && candidate.exercise_id !== justSolvedExerciseId) {
      return candidateIdx;
    }
  }
  return -1;
}

function extractLastNonEmptyLine(text: string): string {
  const lines = text
    .split("\n")
    .map((l) => l.trim())
    .filter(Boolean);
  return lines.length > 0 ? lines[lines.length - 1] : "";
}

export function MathDrillWorkspace({
  sessionId,
  title,
  unitId,
  briefMarkdown,
  briefVaultRelPath,
  exercises,
  sessionCompleted,
  onBack,
  onRefresh,
  studyPack,
  packManifest,
  qualityGate,
  citations,
}: MathDrillWorkspaceProps) {
  const normalizedExercises = useMemo(
    () => normalizeMathExercises(exercises),
    [exercises],
  );
  const manualHeadings = useMemo(
    () => extractStudyPackHeadings(briefMarkdown),
    [briefMarkdown],
  );

  const [layoutPresetRaw, setLayoutPresetRaw] = useSessionLocalStorage(
    "nalanda_math_layout_preset",
    "balanced",
  );
  const layoutPreset: LayoutPreset =
    layoutPresetRaw === "study" || layoutPresetRaw === "drill" ? layoutPresetRaw : "balanced";

  const [mobileTab, setMobileTab] = useState<MobileTab>("drill");
  const [showCodexPanel, setShowCodexPanel] = useState(false);
  const [jumpHeadingId, setJumpHeadingId] = useState<string | null>(null);
  const [selectedBandFilter, setSelectedBandFilter] = useState<"all" | ProgressiveDifficultyBand>("all");

  const [activeIdx, setActiveIdx] = useState<number>(() => {
    const idx = normalizedExercises.findIndex((e) => !e.solved);
    return idx >= 0 ? idx : 0;
  });

  const prevSessionIdRef = useRef(sessionId);
  useEffect(() => {
    if (prevSessionIdRef.current !== sessionId) {
      prevSessionIdRef.current = sessionId;
      const idx = normalizedExercises.findIndex((e) => !e.solved);
      setActiveIdx(idx >= 0 ? idx : 0);
      setSelectedBandFilter("all");
      setJumpHeadingId(null);
      setErrorMsg(null);
      setThreadsByExercise({});
      setHintsByExercise({});
      setErrorCategoryByEx({});
      setMasteryDeltaByEx({});
      setAnswerDraft("");
      setStepsDraft("");
      setImages([]);
      setShowCodexPanel(false);
    }
  }, [sessionId, normalizedExercises]);

  useEffect(() => {
    if (normalizedExercises.length > 0 && activeIdx >= normalizedExercises.length) {
      setActiveIdx(0);
    }
  }, [normalizedExercises.length, activeIdx]);

  const handleSelectBandFilter = useCallback(
    (band: "all" | ProgressiveDifficultyBand) => {
      setSelectedBandFilter(band);
      if (band === "all") return;
      const firstInBand = normalizedExercises.findIndex((e) => e.difficultyBand === band && !e.solved);
      const anyInBand = normalizedExercises.findIndex((e) => e.difficultyBand === band);
      if (firstInBand >= 0) {
        setActiveIdx(firstInBand);
      } else if (anyInBand >= 0) {
        setActiveIdx(anyInBand);
      }
    },
    [normalizedExercises],
  );

  const bandCounts = useMemo(() => {
    const counts: Record<ProgressiveDifficultyBand, { total: number; solved: number }> = {
      tier1_foundation: { total: 0, solved: 0 },
      tier2_intermediate: { total: 0, solved: 0 },
      tier3_oxford: { total: 0, solved: 0 },
    };
    for (const ex of normalizedExercises) {
      counts[ex.difficultyBand].total += 1;
      if (ex.solved) counts[ex.difficultyBand].solved += 1;
    }
    return counts;
  }, [normalizedExercises]);

  const activeEx: NormalizedExercise | undefined =
    normalizedExercises[activeIdx] ?? normalizedExercises[0];

  const solvedCount = normalizedExercises.filter((e) => e.solved).length;
  const allSolved =
    normalizedExercises.length > 0 &&
    (sessionCompleted || solvedCount === normalizedExercises.length);
  const progressPct =
    normalizedExercises.length > 0
      ? Math.round((solvedCount / normalizedExercises.length) * 100)
      : 0;

  const [threadsByExercise, setThreadsByExercise] = useState<
    Record<string, DrillThreadMessage[]>
  >({});
  const [hintsByExercise, setHintsByExercise] = useState<Record<string, number>>({});
  const [errorCategoryByEx, setErrorCategoryByEx] = useState<
    Record<string, ErrorCategoryInfo | null>
  >({});
  const [masteryDeltaByEx, setMasteryDeltaByEx] = useState<
    Record<string, number | null>
  >({});

  const [answerDraft, setAnswerDraft] = useState("");
  const [stepsDraft, setStepsDraft] = useState("");
  const [images, setImages] = useState<string[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [generatingMore, setGeneratingMore] = useState(false);
  const [generatedNotice, setGeneratedNotice] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const threadEndRef = useRef<HTMLDivElement>(null);
  const answerInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!activeEx) return;
    setThreadsByExercise((prev) => {
      const existing = prev[activeEx.exercise_id];
      if (existing && existing.length > 0) return prev;
      const hydrated = hydrateExerciseThread(sessionId, activeEx);
      if (hydrated.length === 0 && existing) return prev;
      return {
        ...prev,
        [activeEx.exercise_id]: hydrated,
      };
    });
    setHintsByExercise((prev) => {
      if (typeof prev[activeEx.exercise_id] === "number") return prev;
      return {
        ...prev,
        [activeEx.exercise_id]: activeEx.hints_used ?? 0,
      };
    });
    if (!activeEx.solved && activeEx.attempts > 0) {
      setErrorCategoryByEx((prev) => {
        if (prev[activeEx.exercise_id] !== undefined) return prev;
        return {
          ...prev,
          [activeEx.exercise_id]: classifyErrorCategory(
            activeEx.error_category,
            undefined,
            activeEx.last_diagnosis,
          ),
        };
      });
    }
  }, [sessionId, activeEx]);

  const activeMessages = activeEx
    ? threadsByExercise[activeEx.exercise_id] ?? []
    : [];

  useEffect(() => {
    threadEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [activeMessages.length, submitting, activeEx?.exercise_id]);

  const insertIntoAnswer = useCallback((token: string) => {
    setAnswerDraft((prev) => {
      const next = prev ? `${prev}${token}` : token;
      return next;
    });
    answerInputRef.current?.focus();
  }, []);

  const handleJumpToManualSection = useCallback((headingId: string) => {
    setJumpHeadingId(headingId);
    setMobileTab("study");
  }, []);

  const nextUnsolvedIdx = useMemo(
    () => findNextUnsolvedIndex(normalizedExercises, activeIdx),
    [normalizedExercises, activeIdx],
  );

  const handleGoToNextUnsolved = useCallback(() => {
    if (nextUnsolvedIdx !== -1) {
      setActiveIdx(nextUnsolvedIdx);
      setErrorMsg(null);
    }
  }, [nextUnsolvedIdx]);

  const handleGenerateMoreQuestions = async () => {
    if (generatingMore || submitting) return;
    setGeneratingMore(true);
    setErrorMsg(null);
    setGeneratedNotice(null);
    const prevCount = normalizedExercises.length;
    try {
      const res = await generateMoreMathExercises(sessionId, 3);
      await onRefresh();
      setActiveIdx(prevCount);
      setGeneratedNotice(
        `Added ${res.added_count} new SymPy-verified problems across Foundation → Intermediate → Oxford Tutorial tiers (Total: ${res.total_exercises}).`,
      );
      window.setTimeout(() => setGeneratedNotice(null), 5000);
    } catch (err) {
      setErrorMsg(
        err instanceof Error ? err.message : "Failed to generate additional math questions.",
      );
    } finally {
      setGeneratingMore(false);
    }
  };

  const handleSubmit = async (e?: FormEvent) => {
    e?.preventDefault();
    if (!activeEx || submitting) return;

    const trimmedAnswer = answerDraft.trim();
    const trimmedSteps = stepsDraft.trim();
    if (!trimmedAnswer && !trimmedSteps && images.length === 0) return;

    const targetSessionId = sessionId;
    setErrorMsg(null);
    setSubmitting(true);

    try {
      let finalAnswerExpr = trimmedAnswer;
      let finalStepsText = trimmedSteps;
      let singleImageB64: string | undefined;

      if (images.length > 1) {
        const ocr = await transcribeNotesMulti(images);
        if (prevSessionIdRef.current !== targetSessionId) return;
        finalStepsText = [trimmedSteps, ocr.steps_text].filter(Boolean).join("\n\n");
        finalAnswerExpr = trimmedAnswer || (ocr.answer_expr || "").trim();
      } else if (images.length === 1) {
        singleImageB64 = images[0];
        finalAnswerExpr = trimmedAnswer;
      } else if (!finalAnswerExpr && trimmedSteps) {
        finalAnswerExpr = extractLastNonEmptyLine(trimmedSteps);
      }

      const res = await submitMathExercise(targetSessionId, {
        exercise_id: activeEx.exercise_id,
        answer_expr: finalAnswerExpr,
        steps_text: finalStepsText,
        handwritten_image_b64: singleImageB64,
      });

      if (prevSessionIdRef.current !== targetSessionId) return;

      const submittedSummaryParts: string[] = [];
      if (finalAnswerExpr) {
        submittedSummaryParts.push(`**Final Answer:** \`${finalAnswerExpr}\``);
      } else if (res.transcribed_answer_expr) {
        submittedSummaryParts.push(
          `**Transcribed Final Answer:** \`${res.transcribed_answer_expr}\``,
        );
      }
      if (finalStepsText) {
        submittedSummaryParts.push(finalStepsText);
      } else if (res.transcribed_steps_text) {
        submittedSummaryParts.push(`*Transcribed Steps:*\n${res.transcribed_steps_text}`);
      }
      if (submittedSummaryParts.length === 0 && images.length > 0) {
        submittedSummaryParts.push(
          `Submitted ${images.length} handwritten page${images.length > 1 ? "s" : ""} for Problem ${activeIdx + 1}.`,
        );
      }

      const userMsg: DrillThreadMessage = {
        id: `user-${Date.now()}`,
        role: "user",
        content: submittedSummaryParts.join("\n\n"),
        badge: `Attempt ${res.attempts}`,
        images: images.length > 0 ? [...images] : undefined,
      };

      const krishnaReply: DrillThreadMessage = {
        id: `krishna-${Date.now() + 1}`,
        role: "assistant",
        badge: res.passed ? "Verified · SymPy Pass" : `Attempt ${res.attempts}`,
        content: res.passed
          ? `That step holds. Your expression is **SymPy-verified** (${res.sympy_detail}).\n\n` +
            (res.all_solved
              ? "All exercises across Foundation, Intermediate, and Oxford Tutorial tiers are now verified. You can click '+ More Questions from Section' above for fresh non-repeating drills."
              : "Review the canonical solution card below or continue to the next unsolved problem.")
          : res.diagnosis ||
            `**DIAGNOSIS:** ${res.sympy_detail}\n\n**THE SHARP QUESTION:** Which step in your derivation needs repair?`,
      };

      setThreadsByExercise((prev) => {
        const existing = prev[activeEx.exercise_id] ?? [];
        const updated = [...existing, userMsg, krishnaReply];
        saveStoredThread(targetSessionId, activeEx.exercise_id, updated);
        return { ...prev, [activeEx.exercise_id]: updated };
      });

      if (!res.passed) {
        const errCat = classifyErrorCategory(
          res.error_category,
          res.sympy_detail,
          res.diagnosis,
        );
        setErrorCategoryByEx((prev) => ({
          ...prev,
          [activeEx.exercise_id]: errCat,
        }));
      } else {
        setErrorCategoryByEx((prev) => ({
          ...prev,
          [activeEx.exercise_id]: null,
        }));
        const computedDelta =
          typeof res.mastery_delta === "number" && Number.isFinite(res.mastery_delta)
            ? res.mastery_delta
            : normalizedExercises.length > 0
              ? Math.round(100 / normalizedExercises.length)
              : null;
        setMasteryDeltaByEx((prev) => ({
          ...prev,
          [activeEx.exercise_id]: computedDelta,
        }));
      }

      setAnswerDraft("");
      setStepsDraft("");
      setImages([]);

      await onRefresh();

      if (prevSessionIdRef.current !== targetSessionId) return;

      if (res.passed) {
        const nextIdx = findNextUnsolvedIndex(
          normalizedExercises,
          activeIdx,
          activeEx.exercise_id,
        );
        if (nextIdx !== -1) {
          setActiveIdx(nextIdx);
        }
      }
    } catch (err) {
      if (prevSessionIdRef.current === targetSessionId) {
        setErrorMsg(
          err instanceof Error ? err.message : "Failed to verify math submission.",
        );
      }
    } finally {
      if (prevSessionIdRef.current === targetSessionId) {
        setSubmitting(false);
      }
    }
  };

  const leftColSpan =
    layoutPreset === "study"
      ? "lg:col-span-8"
      : layoutPreset === "drill"
        ? "lg:col-span-4"
        : "lg:col-span-5 xl:col-span-6";

  const rightColSpan =
    layoutPreset === "study"
      ? "lg:col-span-4"
      : layoutPreset === "drill"
        ? "lg:col-span-8"
        : "lg:col-span-7 xl:col-span-6";

  const codexContent = (
    <CodexWorkspacePanel
      trackName="Track 1B · Quantitative Math & Logic Lab"
      contextId={sessionId}
      briefMarkdown={briefMarkdown}
      trackSpecificNode={
        <div className="space-y-4">
          <div className="flex items-center justify-between gap-3 rounded-xl border border-[#E5B84B]/20 bg-white/[0.02] p-3">
            <div className="flex items-center gap-3">
              <div className="relative grid h-12 w-12 shrink-0 place-items-center">
                <svg className="h-12 w-12 -rotate-90" viewBox="0 0 48 48">
                  <circle
                    cx="24"
                    cy="24"
                    r="20"
                    stroke="rgba(255,255,255,0.08)"
                    strokeWidth="4"
                    fill="transparent"
                  />
                  <circle
                    cx="24"
                    cy="24"
                    r="20"
                    stroke="#E5B84B"
                    strokeWidth="4"
                    fill="transparent"
                    strokeDasharray="125.6"
                    strokeDashoffset={125.6 - (125.6 * progressPct) / 100}
                    strokeLinecap="round"
                  />
                </svg>
                <span className="absolute text-xs font-bold stat-number text-[#E5B84B]">
                  {progressPct}%
                </span>
              </div>
              <div>
                <div className="text-[10px] uppercase tracking-wider text-[#F5F5F7]/50">
                  Quant Lab Mastery
                </div>
                <div className="text-sm font-semibold text-[#E5B84B]">
                  {solvedCount} / {normalizedExercises.length} Verified
                </div>
              </div>
            </div>
            <button
              type="button"
              onClick={() => void handleGenerateMoreQuestions()}
              disabled={generatingMore || submitting}
              className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs cursor-pointer disabled:opacity-40"
            >
              {generatingMore ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
              ) : (
                <PlusCircle className="h-3.5 w-3.5" />
              )}
              <span>+3 More Problems</span>
            </button>
          </div>

          <div className="space-y-2">
            <div className="text-[10px] font-bold uppercase tracking-[0.18em] text-[#E5B84B]">
              Escalating Problem Set ({normalizedExercises.length})
            </div>
            {normalizedExercises.map((ex, idx) => {
              const isSelected = idx === activeIdx;
              return (
                <button
                  key={ex.exercise_id}
                  type="button"
                  onClick={() => {
                    setActiveIdx(idx);
                    setMobileTab("drill");
                    setShowCodexPanel(false);
                  }}
                  className={`w-full rounded-xl border p-3 text-left transition cursor-pointer ${
                    isSelected
                      ? "border-[#E5B84B]/50 bg-[#E5B84B]/12"
                      : "border-white/10 bg-white/[0.02] hover:border-[#E5B84B]/25"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-[#E5B84B]">
                      P{idx + 1} · {ex.tierLabel}
                    </span>
                    {ex.solved ? (
                      <span className="pill pill-emerald">
                        <CheckCircle2 className="h-3 w-3" /> SOLVED
                      </span>
                    ) : ex.attempts > 0 ? (
                      <span className="pill pill-rose">
                        <XCircle className="h-3 w-3" /> {ex.attempts} try
                      </span>
                    ) : (
                      <span className="pill pill-neutral">Pending</span>
                    )}
                  </div>
                  <div className="mt-1 line-clamp-2 text-[11px] text-[#F5F5F7]/70">
                    {ex.title || ex.prompt_md.replace(/[#*`$]/g, "").slice(0, 120)}
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      }
    />
  );

  return (
    <div className="mx-auto flex w-full max-w-[1600px] flex-col gap-3 px-4 py-4 sm:px-6">
      {/* Breadcrumb */}
      <div className="flex flex-wrap items-center gap-1.5 text-[11px] text-[#F5F5F7]/60">
        <button
          type="button"
          onClick={onBack}
          className="flex items-center gap-1 hover:text-[#E5B84B] transition-colors cursor-pointer"
        >
          <ArrowLeft className="h-3 w-3" /> Knowledge Packs &amp; Quant Lab
        </button>
        <ChevronRight className="h-3 w-3 text-[#F5F5F7]/30" />
        <span className="font-medium text-[#E5B84B]">Track 1B · Quantitative Math &amp; Logic Lab</span>
        <ChevronRight className="h-3 w-3 text-[#F5F5F7]/30" />
        <span className="truncate font-semibold text-[#F5F5F7]">{title}</span>
      </div>

      {/* Compact Top Metadata & Layout Strip */}
      <div className="glass flex flex-wrap items-center justify-between gap-3 rounded-2xl px-4 py-3">
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="text-sm font-semibold tracking-tight text-[#F5F5F7]">
              {title}
            </h2>
            <span className="pill pill-amber">Track 1B · Quant Math Lab</span>
            <span className="pill pill-teal">
              {solvedCount}/{normalizedExercises.length} Verified
            </span>
            {(allSolved || activeEx?.solved) && (
              <span className="pill pill-emerald">
                <Award className="h-3 w-3" /> SOLVED
              </span>
            )}
          </div>
          {activeEx && (
            <p className="mt-0.5 truncate text-[11px] text-[#F5F5F7]/65">
              Active Problem {activeIdx + 1}: {activeEx.tierLabel} · Output Form: {activeEx.answer_type}
            </p>
          )}
        </div>

        {/* Desktop Split-Pane Preset Controls + More Questions Button + Codex Toggle */}
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={() => void handleGenerateMoreQuestions()}
            disabled={generatingMore || submitting}
            className="btn-ghost-gold inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-[11px] font-semibold cursor-pointer disabled:opacity-40"
            title="Synthesize 3 additional non-repeating SymPy-verified math problems from this section"
          >
            {generatingMore ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
            ) : (
              <PlusCircle className="h-3.5 w-3.5 text-[#E5B84B]" />
            )}
            <span>{generatingMore ? "Generating Questions…" : "+ More Questions from Section"}</span>
          </button>

          <div
            className="hidden lg:inline-flex items-center gap-1 rounded-xl border border-white/10 bg-white/[0.02] p-1"
            role="group"
            aria-label="Workspace split layout"
          >
            {(
              [
                { id: "study", label: "Reading Focus" },
                { id: "balanced", label: "Balanced Split" },
                { id: "drill", label: "Quant Lab Focus" },
              ] as const
            ).map((preset) => (
              <button
                key={preset.id}
                type="button"
                onClick={() => setLayoutPresetRaw(preset.id)}
                className={`rounded-lg px-2.5 py-1 text-[11px] font-medium transition cursor-pointer ${
                  layoutPreset === preset.id
                    ? "nav-active"
                    : "text-[#F5F5F7]/65 hover:text-[#F5F5F7]"
                }`}
              >
                {preset.label}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={() => setShowCodexPanel((v) => !v)}
            className={`hidden lg:inline-flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-[11px] font-medium transition cursor-pointer ${
              showCodexPanel ? "btn-ghost-gold" : "btn-ghost"
            }`}
          >
            <Compass className="h-3.5 w-3.5 text-[#38bdf8]" />
            <span>Problem Index ({solvedCount}/{normalizedExercises.length})</span>
          </button>
        </div>
      </div>

      {generatedNotice && (
        <div className="rounded-xl border border-emerald-400/30 bg-emerald-500/10 px-3.5 py-2 text-xs text-emerald-200 flex items-center justify-between">
          <span>{generatedNotice}</span>
          <button
            type="button"
            onClick={() => setGeneratedNotice(null)}
            className="text-[11px] underline opacity-80 hover:opacity-100 cursor-pointer"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Mobile 3-Tab Switcher */}
      <div
        role="tablist"
        aria-label="Mobile workspace view"
        className="flex items-center gap-1 rounded-xl border border-white/10 bg-white/[0.02] p-1 lg:hidden"
      >
        <button
          type="button"
          role="tab"
          aria-selected={mobileTab === "study"}
          onClick={() => setMobileTab("study")}
          className={`flex flex-1 items-center justify-center gap-1.5 rounded-lg py-1.5 text-xs font-medium transition cursor-pointer ${
            mobileTab === "study" ? "nav-active" : "text-[#F5F5F7]/65"
          }`}
        >
          <BookOpen className="h-3.5 w-3.5" /> Reading Room
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={mobileTab === "drill"}
          onClick={() => setMobileTab("drill")}
          className={`flex flex-1 items-center justify-center gap-1.5 rounded-lg py-1.5 text-xs font-medium transition cursor-pointer ${
            mobileTab === "drill" ? "nav-active" : "text-[#F5F5F7]/65"
          }`}
        >
          <Sparkles className="h-3.5 w-3.5" /> Quant Lab ({solvedCount}/{normalizedExercises.length})
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={mobileTab === "codex"}
          onClick={() => setMobileTab("codex")}
          className={`flex flex-1 items-center justify-center gap-1.5 rounded-lg py-1.5 text-xs font-medium transition cursor-pointer ${
            mobileTab === "codex" ? "nav-active" : "text-[#F5F5F7]/65"
          }`}
        >
          <Compass className="h-3.5 w-3.5" /> Index
        </button>
      </div>

      {/* Split-Pane Main Workspace */}
      <div className="grid gap-4 lg:grid-cols-12">
        {/* Left Pane: Apple-Editorial ReadingRoomPane */}
        <div
          className={`${leftColSpan} ${
            mobileTab === "study" ? "flex" : "hidden lg:flex"
          } min-w-0 flex-col h-[calc(100dvh-11.5rem)] min-h-[540px]`}
        >
          <ReadingRoomPane
            sessionId={sessionId}
            title={title}
            briefMarkdown={briefMarkdown}
            briefVaultRelPath={briefVaultRelPath}
            unitId={unitId}
            trackLabel="Track 1A · 70/30 Knowledge Pack"
            studyPack={studyPack}
            packManifest={packManifest}
            qualityGate={qualityGate}
            citations={citations}
            jumpToHeadingId={jumpHeadingId}
            onReadyForDrill={() => setMobileTab("drill")}
          />
        </div>

        {/* Right Pane: Quantitative Math & Logic Drill Workspace */}
        <section
          className={`${rightColSpan} ${
            mobileTab === "study" ? "hidden lg:flex" : "flex"
          } glass min-w-0 flex-col overflow-hidden rounded-2xl h-[calc(100dvh-11.5rem)] min-h-[540px]`}
        >
          {mobileTab === "codex" || showCodexPanel ? (
            <div className="min-w-0 flex-1 overflow-y-auto p-4">
              <div className="mb-3 flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-[0.18em] text-[#E5B84B]">
                  Problem Set Index &amp; Session Codex
                </span>
                {showCodexPanel && (
                  <button
                    type="button"
                    onClick={() => setShowCodexPanel(false)}
                    className="btn-ghost rounded-lg px-2.5 py-1 text-[11px] cursor-pointer"
                  >
                    Back to Quant Lab
                  </button>
                )}
              </div>
              {codexContent}
            </div>
          ) : (
            <>
              <div className="min-w-0 flex-1 space-y-3 overflow-y-auto p-4">
                {/* Progressive 3-Tier Difficulty Selector (Tier 1 -> Tier 2 -> Tier 3) */}
                <div className="rounded-xl border border-white/10 bg-[#090A0F]/65 p-2.5 space-y-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-[#E5B84B]">
                      <Layers className="h-3.5 w-3.5" />
                      <span>Progressive Difficulty Climb</span>
                    </span>
                    <button
                      type="button"
                      onClick={() => handleSelectBandFilter("all")}
                      className={`rounded-lg px-2 py-0.5 text-[10.5px] font-medium transition cursor-pointer ${
                        selectedBandFilter === "all"
                          ? "bg-[#E5B84B]/20 text-[#E5B84B] border border-[#E5B84B]/40"
                          : "text-[#F5F5F7]/65 hover:text-[#F5F5F7]"
                      }`}
                    >
                      All Tiers ({solvedCount}/{normalizedExercises.length})
                    </button>
                  </div>

                  <div className="grid gap-1.5 sm:grid-cols-3">
                    {PROGRESSIVE_TIER_BANDS.map((band) => {
                      const stats = bandCounts[band.id];
                      const isSelected =
                        selectedBandFilter === band.id ||
                        (selectedBandFilter === "all" && activeEx?.difficultyBand === band.id);
                      return (
                        <button
                          key={band.id}
                          type="button"
                          onClick={() => handleSelectBandFilter(band.id)}
                          title={band.description}
                          className={`flex flex-col justify-between rounded-xl border px-2.5 py-2 text-left transition cursor-pointer ${
                            isSelected
                              ? "border-[#E5B84B]/55 bg-[#E5B84B]/14 text-[#F5F5F7]"
                              : "border-white/10 bg-white/[0.02] text-[#F5F5F7]/75 hover:border-white/25"
                          }`}
                        >
                          <div className="flex items-center justify-between gap-1">
                            <span className="text-[11px] font-semibold text-[#E5B84B]">
                              {band.shortLabel}
                            </span>
                            <span className="font-mono text-[10.5px] text-[#F5F5F7]/70">
                              {stats.solved}/{stats.total}
                            </span>
                          </div>
                          <p className="mt-0.5 line-clamp-1 text-[10px] text-[#F5F5F7]/55">
                            {band.description}
                          </p>
                        </button>
                      );
                    })}
                  </div>
                </div>

                <ProblemStepperBar
                  exercises={normalizedExercises}
                  activeIdx={activeIdx}
                  onSelect={(idx) => {
                    setActiveIdx(idx);
                    setErrorMsg(null);
                  }}
                  solvedCount={solvedCount}
                  progressPct={progressPct}
                />

                {activeEx ? (
                  <>
                    <LiveTelemetryBar
                      sessionId={sessionId}
                      exercise={activeEx}
                      totalExercises={normalizedExercises.length}
                      lastErrorCategory={errorCategoryByEx[activeEx.exercise_id]}
                      lastMasteryDelta={masteryDeltaByEx[activeEx.exercise_id]}
                    />

                    {/* Active Problem Prompt Card */}
                    <div className="rounded-2xl border border-[#E5B84B]/22 bg-white/[0.025] p-4 min-w-0">
                      <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="text-xs font-bold uppercase tracking-[0.14em] text-[#E5B84B]">
                            Problem {activeIdx + 1}
                            {activeEx.title ? ` · ${activeEx.title}` : ""}
                          </span>
                          <span className={activeEx.tierBadgeClass}>
                            {activeEx.tierLabel}
                          </span>
                        </div>
                        {activeEx.solved && (
                          <span className="pill pill-emerald">
                            <CheckCircle2 className="h-3 w-3" /> SOLVED
                          </span>
                        )}
                      </div>
                      <div className="min-w-0 text-sm leading-relaxed text-[#F5F5F7]">
                        <MarkdownMath
                          content={activeEx.prompt_md}
                          enableHeadingIds={false}
                        />
                      </div>
                    </div>

                    {/* 4-Step Progressive Socratic Hint Ladder */}
                    <SocraticHintLadder
                      exercise={activeEx}
                      manualHeadings={manualHeadings}
                      hintsRevealed={hintsByExercise[activeEx.exercise_id] ?? 0}
                      onRevealNextHint={() => {
                        const nextLvl = (hintsByExercise[activeEx.exercise_id] ?? 0) + 1;
                        setHintsByExercise((prev) => ({
                          ...prev,
                          [activeEx.exercise_id]: nextLvl,
                        }));
                        void requestMathExerciseHint(sessionId, activeEx.exercise_id, nextLvl)
                          .then(() => onRefresh())
                          .catch(() => {});
                      }}
                      onJumpToManualSection={handleJumpToManualSection}
                    />

                    {/* Isolated Per-Problem Message Thread */}
                    {activeMessages.length > 0 && (
                      <div className="space-y-3 pt-1">
                        {activeMessages.map((m) => {
                          const isAssistant = m.role === "assistant";
                          return (
                            <div
                              key={m.id}
                              className={`flex min-w-0 flex-col gap-1 animate-fade-up ${
                                isAssistant
                                  ? "mr-auto max-w-[95%]"
                                  : "ml-auto max-w-[90%] items-end"
                              }`}
                            >
                              <div className="flex items-center gap-2 px-1">
                                {isAssistant && (
                                  <img
                                    src="/assets/Krishna.png"
                                    alt="Krishna"
                                    className="h-6 w-6 rounded-full border border-[#E5B84B]/40 object-cover"
                                  />
                                )}
                                <span
                                  className={`text-[10px] font-semibold uppercase tracking-wider ${
                                    isAssistant ? "text-[#E5B84B]" : "text-[#F5F5F7]/55"
                                  }`}
                                >
                                  {isAssistant ? "Krishna" : "You"}
                                </span>
                                {m.badge && (
                                  <span
                                    className="pill pill-amber text-[9px]"
                                    style={{ padding: "1px 7px" }}
                                  >
                                    {m.badge}
                                  </span>
                                )}
                              </div>
                              <div
                                className={`min-w-0 max-w-full px-4 py-3 ${
                                  isAssistant ? "bubble-ai" : "bubble-user"
                                }`}
                              >
                                {isAssistant ? (
                                  <KrishnaResponse text={m.content} />
                                ) : (
                                  <MarkdownMath
                                    content={m.content}
                                    enableHeadingIds={false}
                                  />
                                )}
                                {m.images && m.images.length > 0 && (
                                  <div className="mt-2.5 flex flex-wrap gap-2">
                                    {m.images.map((src, idx) => (
                                      <img
                                        key={`${m.id}-img-${idx}`}
                                        src={src}
                                        alt={`Submitted page ${idx + 1}`}
                                        className="h-20 w-20 rounded-lg border border-[#E5B84B]/30 object-cover"
                                      />
                                    ))}
                                  </div>
                                )}
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    )}

                    {/* Canonical Solution Card */}
                    <CanonicalSolutionCard
                      exercise={activeEx}
                      hasNextUnsolved={nextUnsolvedIdx !== -1}
                      onNextUnsolved={handleGoToNextUnsolved}
                      allSolved={allSolved}
                    />

                    {submitting && (
                      <div className="mr-auto flex items-center gap-2.5 rounded-2xl border border-[#E5B84B]/20 bg-[#E5B84B]/5 px-4 py-2.5 text-xs text-[#E5B84B]">
                        <Loader2 className="h-4 w-4 animate-spin text-[#E5B84B]" />
                        <span>Krishna &amp; SymPy are verifying your derivation…</span>
                      </div>
                    )}
                    <div ref={threadEndRef} />
                  </>
                ) : (
                  <div className="py-12 text-center text-xs text-[#F5F5F7]/55">
                    No math exercises found for this session.
                  </div>
                )}
              </div>

              {errorMsg && (
                <div
                  role="alert"
                  className="border-t border-rose-500/30 bg-rose-500/10 px-4 py-2 text-xs text-rose-200"
                >
                  {errorMsg}
                </div>
              )}

              {/* Dual-Field Answer Composer */}
              {activeEx && (
                <form
                  onSubmit={(e) => void handleSubmit(e)}
                  className="border-t border-white/10 bg-[#090A0F]/90 p-3 space-y-2.5"
                >
                  <div className="space-y-1.5">
                    <div className="flex flex-wrap items-center justify-between gap-1.5">
                      <label
                        htmlFor="math-final-answer-input"
                        className="text-[10px] font-bold uppercase tracking-wider text-[#E5B84B]"
                      >
                        Final Answer Expression ({activeEx.answer_type})
                      </label>
                      <div className="flex flex-wrap items-center gap-1">
                        {(activeEx.free_symbols ?? []).map((sym) => (
                          <button
                            key={sym}
                            type="button"
                            onClick={() => insertIntoAnswer(sym)}
                            disabled={submitting}
                            className="rounded-md border border-[#38bdf8]/30 bg-[#38bdf8]/10 px-1.5 py-0.5 font-mono text-[10px] text-[#38bdf8] hover:bg-[#38bdf8]/20 cursor-pointer disabled:opacity-40"
                            title={`Insert symbol ${sym}`}
                          >
                            {sym}
                          </button>
                        ))}
                        {SYMPY_CHIPS.map((chip) => (
                          <button
                            key={chip.label}
                            type="button"
                            onClick={() => insertIntoAnswer(chip.insert)}
                            disabled={submitting}
                            className="rounded-md border border-white/10 bg-white/[0.04] px-1.5 py-0.5 font-mono text-[10px] text-[#F5F5F7]/75 hover:border-[#E5B84B]/35 hover:text-[#E5B84B] cursor-pointer disabled:opacity-40"
                            title={`Insert ${chip.label}`}
                          >
                            {chip.label}
                          </button>
                        ))}
                      </div>
                    </div>

                    <input
                      id="math-final-answer-input"
                      ref={answerInputRef}
                      type="text"
                      value={answerDraft}
                      onChange={(e) => setAnswerDraft(e.target.value)}
                      disabled={submitting}
                      placeholder={
                        images.length > 0
                          ? "Optional: type final answer or leave blank for handwritten OCR…"
                          : "e.g., 6*x + 4, sqrt(34), 17/8, or leave blank if attaching photo…"
                      }
                      className="glass-input w-full rounded-xl px-3 py-2 font-mono text-xs disabled:opacity-50"
                    />

                    {answerDraft.trim() && (
                      <div className="flex items-center gap-2 rounded-lg border border-white/10 bg-white/[0.02] px-2.5 py-1 text-xs overflow-x-auto">
                        <span className="shrink-0 text-[9px] font-semibold uppercase tracking-wider text-[#F5F5F7]/45">
                          Preview
                        </span>
                        <MarkdownMath
                          content={`$${answerDraft.trim()}$`}
                          enableHeadingIds={false}
                        />
                      </div>
                    )}
                  </div>

                  {images.length > 0 && (
                    <div className="rounded-xl border border-[#E5B84B]/20 bg-white/[0.02] p-2">
                      <NoteAttachment
                        images={images}
                        onAttach={setImages}
                        disabled={submitting}
                      />
                    </div>
                  )}

                  <div className="flex items-end gap-2">
                    {images.length === 0 && (
                      <NoteAttachment
                        images={images}
                        onAttach={setImages}
                        disabled={submitting}
                        compact
                      />
                    )}
                    <textarea
                      value={stepsDraft}
                      onChange={(e) => setStepsDraft(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === "Enter" && !e.shiftKey && (e.ctrlKey || e.metaKey)) {
                          e.preventDefault();
                          void handleSubmit();
                        }
                      }}
                      rows={2}
                      disabled={submitting}
                      placeholder="Write your derivation steps (Ctrl/⌘+Enter to submit) or attach handwritten photos…"
                      className="glass-input flex-1 resize-none rounded-xl px-3 py-2 text-xs leading-relaxed disabled:opacity-50"
                    />
                    <button
                      type="submit"
                      disabled={
                        submitting ||
                        (!answerDraft.trim() && !stepsDraft.trim() && images.length === 0)
                      }
                      className="btn-gold grid h-[42px] w-[46px] shrink-0 place-items-center rounded-xl cursor-pointer"
                      title="Verify with SymPy & Krishna"
                      aria-label="Verify with SymPy & Krishna"
                    >
                      {submitting ? (
                        <Loader2 className="h-4 w-4 animate-spin" />
                      ) : (
                        <Send className="h-4 w-4" />
                      )}
                    </button>
                  </div>
                </form>
              )}
            </>
          )}
        </section>
      </div>
    </div>
  );
}
