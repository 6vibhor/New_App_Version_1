import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Compass,
  ExternalLink,
  Eye,
  Flame,
  HelpCircle,
  Loader2,
  Lock,
  Puzzle,
  Search,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import {
  fetchPuzzleDetail,
  fetchPuzzles,
  newUuid,
  puzzleImageUrl,
  requestPuzzleClue,
  revealPuzzleSolution,
  sendPuzzleChat,
  submitPuzzleAnswer,
  transcribeNotesMulti,
} from "../api/client";
import type { ProgressionRampStatus, PuzzleDetail, PuzzleSummary } from "../api/types";
import { CodexWorkspacePanel } from "../components/CodexWorkspacePanel";
import { MarkdownMath } from "../components/MarkdownMath";
import { UnifiedChatBox, type UnifiedChatMessage, type UnifiedSideTab } from "../components/UnifiedChatBox";
import { buildObsidianHref } from "../utils/obsidian";

const SOURCE_FILTERS = [
  "All",
  "Jane Street",
  "Fiddler",
  "IBM Ponder This",
  "Quanta",
  "Project Euler",
] as const;

export type ProgressiveRampModeFilter =
  | "all"
  | "warmup_tier_1"
  | "tactical_tier_2"
  | "olympiad_tier_3"
  | "grandmaster_tier_4";

const PROGRESSIVE_RAMP_MODES: Array<{
  id: ProgressiveRampModeFilter;
  label: string;
  shortLabel: string;
  tierMatch: string[];
}> = [
  { id: "all", label: "All Ramp Tiers", shortLabel: "All Tiers", tierMatch: [] },
  {
    id: "warmup_tier_1",
    label: "Warmup Tier 1",
    shortLabel: "Warmup Tier 1",
    tierMatch: ["warmup", "tier_1"],
  },
  {
    id: "tactical_tier_2",
    label: "Tactical Tier 2",
    shortLabel: "Tactical Tier 2",
    tierMatch: ["analytical", "tactical", "tier_2"],
  },
  {
    id: "olympiad_tier_3",
    label: "Olympiad Tier 3",
    shortLabel: "Olympiad Tier 3",
    tierMatch: ["olympiad", "tier_3"],
  },
  {
    id: "grandmaster_tier_4",
    label: "Grandmaster Tier 4",
    shortLabel: "Grandmaster Tier 4",
    tierMatch: ["master", "grandmaster", "tier_4", "tier_5"],
  },
];

const EPISTEMIC_TAXONOMY_CARDS = [
  {
    code: "boundary_error",
    label: "Boundary Error",
    definition: "Fails at degenerate extremes (n=0, n=1, p=0, p=1) or off-by-one fencepost limits.",
    repair: "Test n=1 and n=2 explicitly before asserting a closed-form recurrence.",
  },
  {
    code: "invariant_miss",
    label: "Invariant Miss",
    definition: "Tracks local state transitions instead of isolating a conserved quantity, symmetry, or parity invariant.",
    repair: "Ask what quantity remains strictly constant (or changes monotonically) across every legal move.",
  },
  {
    code: "equivocation",
    label: "Equivocation",
    definition: "Conflates two distinct mathematical definitions mid-proof (e.g. independence vs. disjointness).",
    repair: "Write down the formal symbolic definition of both terms and check whether your step holds.",
  },
  {
    code: "base_rate_neglect",
    label: "Base-Rate Neglect",
    definition: "Conditions on an observation without weighting by prior measure or sample-space denominator.",
    repair: "Write out the full Bayes denominator P(E) across all disjoint partitions of the sample space.",
  },
  {
    code: "non_monotonic_jump",
    label: "Non-Monotonic Jump",
    definition: "Asserts a global optimum or universal theorem from small examples without proving necessity.",
    repair: "Prove why no adversarial counterexample can violate your claimed bound.",
  },
];

export function embedPuzzleImagesInline(
  challengeText: string,
  challengeImages: string[] | undefined,
  puzzleId?: string,
  title?: string,
): string {
  const imgs = Array.isArray(challengeImages) ? challengeImages.filter(Boolean) : [];
  const usedIndices = new Set<number>();

  const replaced = (challengeText || "").replace(
    /\[(?:Diagram|Figure|Image)\s*(\d+)\]/gi,
    (_fullMatch, numStr: string) => {
      const idx = Math.max(0, parseInt(numStr, 10) - 1);
      usedIndices.add(idx);
      const fileRef = imgs[idx] || `diagram_${idx + 1}.svg`;
      const url = puzzleImageUrl(fileRef, puzzleId, title);
      return `\n\n![Puzzle Diagram ${idx + 1}](${url})\n\n`;
    },
  );

  const remainingMarkdown: string[] = [];
  imgs.forEach((imgPath, idx) => {
    if (!usedIndices.has(idx)) {
      const url = puzzleImageUrl(imgPath, puzzleId, title);
      remainingMarkdown.push(`![Puzzle Figure ${idx + 1}](${url})`);
    }
  });

  if (remainingMarkdown.length > 0) {
    return `${replaced.trim()}\n\n${remainingMarkdown.join("\n\n")}`;
  }
  return replaced.trim();
}

function resolveRampBadgeLabel(p: PuzzleSummary): string {
  const prog = (p.progression_tier || "").toLowerCase();
  if (prog === "warmup") return "Warmup Tier 1";
  if (prog === "analytical") return "Tactical Tier 2";
  if (prog === "olympiad") return "Olympiad Tier 3";
  if (prog === "master" || prog === "grandmaster") return "Grandmaster Tier 4";
  if (p.difficulty_tier === "tier_1") return "Warmup Tier 1";
  if (p.difficulty_tier === "tier_2") return "Tactical Tier 2";
  return "Olympiad Tier 3";
}

export function PuzzleArmoryPage() {
  const { puzzleId } = useParams<{ puzzleId?: string }>();
  const navigate = useNavigate();

  const [sourceFilter, setSourceFilter] = useState<string>("All");
  const [rampModeFilter, setRampModeFilter] = useState<ProgressiveRampModeFilter>("all");
  const [unsolvedOnly, setUnsolvedOnly] = useState<boolean>(false);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [puzzles, setPuzzles] = useState<PuzzleSummary[]>([]);
  const [progressionRamp, setProgressionRamp] = useState<ProgressionRampStatus | null>(null);
  const [loadingList, setLoadingList] = useState<boolean>(true);

  const [selected, setSelected] = useState<PuzzleDetail | null>(null);
  const [loadingDetail, setLoadingDetail] = useState<boolean>(false);
  const [clues, setClues] = useState<string[]>([]);
  const [requestingClue, setRequestingClue] = useState<boolean>(false);
  const [confirmReveal, setConfirmReveal] = useState<boolean>(false);
  const [revealing, setRevealing] = useState<boolean>(false);
  const [lastSympyChecked, setLastSympyChecked] = useState<boolean>(false);
  const [obsidianLogPath, setObsidianLogPath] = useState<string | null>(null);
  const [lastErrorDiagnosis, setLastErrorDiagnosis] = useState<{
    error_category: string;
    epistemic_error_class: string;
    definition: string;
    socratic_repair_focus: string;
  } | null>(null);

  // Apple HIG Progressive Disclosure drawers — collapsed by default so only the active puzzle stem & clean proof workspace are visible
  const [showSocraticClueDrawer, setShowSocraticClueDrawer] = useState<boolean>(false);
  const [showProofDiagnosticsDrawer, setShowProofDiagnosticsDrawer] = useState<boolean>(false);
  const [showCodexSupportDrawer, setShowCodexSupportDrawer] = useState<boolean>(false);

  const [sendMode, setSendMode] = useState<"grade" | "chat">("grade");
  const [chatMessages, setChatMessages] = useState<UnifiedChatMessage[]>([]);
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoadingList(true);
    setErrorMsg(null);
    void fetchPuzzles({
      source_collection: sourceFilter,
      status: unsolvedOnly ? "incomplete" : "all",
      q: searchQuery,
      limit: 120,
    })
      .then((res) => {
        if (!cancelled) {
          setPuzzles(res.puzzles ?? []);
          if (res.progression_ramp) {
            setProgressionRamp(res.progression_ramp);
          }
        }
      })
      .catch((err) => {
        if (!cancelled) setErrorMsg(err instanceof Error ? err.message : "Failed to load puzzles");
      })
      .finally(() => {
        if (!cancelled) setLoadingList(false);
      });
    return () => {
      cancelled = true;
    };
  }, [sourceFilter, unsolvedOnly, searchQuery]);

  useEffect(() => {
    if (!puzzleId) {
      setSelected(null);
      setChatMessages([]);
      setLastSympyChecked(false);
      setObsidianLogPath(null);
      setLastErrorDiagnosis(null);
      setShowSocraticClueDrawer(false);
      setShowProofDiagnosticsDrawer(false);
      setShowCodexSupportDrawer(false);
      return;
    }
    let cancelled = false;
    setLoadingDetail(true);
    setErrorMsg(null);
    setConfirmReveal(false);
    setLastSympyChecked(false);
    setObsidianLogPath(null);
    setLastErrorDiagnosis(null);
    setShowSocraticClueDrawer(false);
    setShowProofDiagnosticsDrawer(false);
    setShowCodexSupportDrawer(false);

    void fetchPuzzleDetail(puzzleId)
      .then((detail) => {
        if (cancelled) return;
        setSelected(detail);
        setClues(detail.clues || []);
        const inlineChallengeMarkdown = embedPuzzleImagesInline(
          detail.challenge_text,
          detail.challenge_images,
          detail.puzzle_id,
          detail.title,
        );
        const msgs: UnifiedChatMessage[] = [
          {
            id: `puzzle-open-${detail.puzzle_id}`,
            role: "assistant",
            badge: detail.source_collection,
            content:
              `**FRAMING THE INQUIRY:** ${detail.title}\n\n` +
              `${inlineChallengeMarkdown}\n\n` +
              `**YOUR FIRST STEP:** Present your deductive proof and final expression in the clean workspace below (or attach handwritten proof pages).`,
          },
        ];
        if (detail.chat_history && detail.chat_history.length > 0) {
          detail.chat_history.forEach((t, idx) => {
            msgs.push({
              id: `hist-${idx}-${t.role}`,
              role: t.role,
              content: t.content,
            });
          });
        }
        setChatMessages(msgs);
      })
      .catch((err) => {
        if (!cancelled) setErrorMsg(err instanceof Error ? err.message : "Failed to load puzzle");
      })
      .finally(() => {
        if (!cancelled) setLoadingDetail(false);
      });
    return () => {
      cancelled = true;
    };
  }, [puzzleId]);

  const filteredPuzzles = useMemo(() => {
    if (rampModeFilter === "all") return puzzles;
    const modeSpec = PROGRESSIVE_RAMP_MODES.find((m) => m.id === rampModeFilter);
    if (!modeSpec || modeSpec.tierMatch.length === 0) return puzzles;
    return puzzles.filter((p) => {
      const prog = (p.progression_tier || "").toLowerCase();
      const diff = (p.difficulty_tier || "").toLowerCase();
      if (rampModeFilter === "warmup_tier_1") {
        return prog === "warmup" || (!prog && diff === "tier_1");
      }
      if (rampModeFilter === "tactical_tier_2") {
        return prog === "analytical" || (!prog && diff === "tier_2");
      }
      if (rampModeFilter === "olympiad_tier_3") {
        return prog === "olympiad" || (!prog && diff === "tier_3");
      }
      if (rampModeFilter === "grandmaster_tier_4") {
        return prog === "master" || prog === "grandmaster" || diff === "tier_3";
      }
      return true;
    });
  }, [puzzles, rampModeFilter]);

  const handleRequestClue = async () => {
    if (!selected || requestingClue) return;
    setRequestingClue(true);
    setErrorMsg(null);
    try {
      const res = await requestPuzzleClue(selected.puzzle_id);
      setClues((prev) => [...prev, res.clue_text]);
      setShowSocraticClueDrawer(true);
      setChatMessages((prev) => [
        ...prev,
        {
          id: `clue-${newUuid()}`,
          role: "assistant",
          badge: `Socratic Clue ${res.clues_used}/3`,
          content: res.clue_text,
        },
      ]);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to get clue");
    } finally {
      setRequestingClue(false);
    }
  };

  const handleRevealSolution = async () => {
    if (!selected || revealing) return;
    setRevealing(true);
    setErrorMsg(null);
    try {
      const res = await revealPuzzleSolution(selected.puzzle_id);
      setSelected((prev) =>
        prev
          ? {
              ...prev,
              status: "revealed",
              solution_text: res.solution_text,
              solution_images: res.solution_images ?? prev.solution_images,
            }
          : prev,
      );
      setConfirmReveal(false);
      const inlineSolutionMd = embedPuzzleImagesInline(
        res.solution_text || "Solution revealed.",
        res.solution_images,
        selected.puzzle_id,
        `${selected.title} Solution`,
      );
      setChatMessages((prev) => [
        ...prev,
        {
          id: `reveal-${newUuid()}`,
          role: "assistant",
          badge: "Official Solution",
          content: inlineSolutionMd,
        },
      ]);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to reveal solution");
    } finally {
      setRevealing(false);
    }
  };

  const handleUnifiedSend = async (text: string, imagesBase64: string[]): Promise<boolean> => {
    if (!selected || submitting) return false;
    setErrorMsg(null);

    const userMsgId = `user-${newUuid()}`;
    const userMsg: UnifiedChatMessage = {
      id: userMsgId,
      role: "user",
      content:
        text.trim() ||
        `Submitted ${imagesBase64.length} handwritten page${imagesBase64.length > 1 ? "s" : ""}.`,
      images: imagesBase64,
    };
    setChatMessages((prev) => [...prev, userMsg]);
    setSubmitting(true);

    try {
      let combinedText = text.trim();
      let singleImage: string | undefined;

      if (imagesBase64.length > 1) {
        const ocr = await transcribeNotesMulti(imagesBase64);
        combinedText = [combinedText, ocr.transcribed_text].filter(Boolean).join("\n\n");
      } else if (imagesBase64.length === 1) {
        singleImage = imagesBase64[0];
      }

      if (sendMode === "grade") {
        let answerExpr = combinedText;
        if (combinedText.includes("\n")) {
          const lines = combinedText
            .split("\n")
            .map((l) => l.trim())
            .filter(Boolean);
          if (lines.length > 0) answerExpr = lines[lines.length - 1];
        }
        const res = await submitPuzzleAnswer(selected.puzzle_id, {
          answer_expr: answerExpr,
          reasoning_text: combinedText,
          handwritten_image_b64: singleImage,
        });
        setSelected((prev) => {
          if (res.puzzle) {
            return {
              ...prev,
              ...res.puzzle,
              status: res.puzzle.status ?? res.status,
              attempts: res.puzzle.attempts ?? res.attempts,
              solved_at: res.puzzle.solved_at ?? res.solved_at,
            };
          }
          return prev
            ? {
                ...prev,
                status: res.status,
                attempts: res.attempts,
                solved_at: res.solved_at,
              }
            : prev;
        });
        if (res.sympy_checked) {
          setLastSympyChecked(true);
        }
        if (res.obsidian_log_path) {
          setObsidianLogPath(res.obsidian_log_path);
        }
        if (res.epistemic_error_diagnosis) {
          setLastErrorDiagnosis(res.epistemic_error_diagnosis);
        }
        if (res.progression_ramp) {
          setProgressionRamp(res.progression_ramp);
        }

        const extraChips = (
          <div className="mt-2.5 flex flex-wrap items-center gap-1.5 border-t border-white/10 pt-2">
            {res.sympy_checked && (
              <span className="pill pill-emerald">
                <ShieldCheck className="h-3 w-3" /> SymPy Verified
              </span>
            )}
            {res.epistemic_error_class && res.epistemic_error_class !== "None" && (
              <span className="pill pill-rose">
                <AlertTriangle className="h-3 w-3" /> {res.epistemic_error_class}
              </span>
            )}
            {!res.solved && (
              <span className="pill pill-amber">
                <Lock className="h-3 w-3" /> Zero-Leak Active
              </span>
            )}
            {res.obsidian_log_path && (
              <a
                href={buildObsidianHref(res.obsidian_log_path)}
                className="pill pill-teal hover:brightness-110 transition"
              >
                <span>Saved to Obsidian Vault</span>
                <ExternalLink className="h-2.5 w-2.5" />
              </a>
            )}
          </div>
        );

        setChatMessages((prev) => [
          ...prev,
          {
            id: `krishna-${newUuid()}`,
            role: "assistant",
            badge: res.verdict === "pass" ? "Solved" : `Socratic Check · #${res.attempts}`,
            content: res.feedback,
            extraNode: extraChips,
          },
        ]);
      } else {
        if (!combinedText && singleImage) {
          const ocr = await transcribeNotesMulti([singleImage]);
          combinedText = ocr.transcribed_text.trim();
        }
        if (!combinedText) {
          setChatMessages((prev) => prev.filter((m) => m.id !== userMsgId));
          setErrorMsg("Could not extract text from the attached image. Please add a message and retry.");
          return false;
        }
        const res = await sendPuzzleChat(selected.puzzle_id, combinedText, []);
        setChatMessages((prev) => [
          ...prev,
          {
            id: `krishna-${newUuid()}`,
            role: "assistant",
            badge: "Dialogue",
            content: res.reply,
          },
        ]);
      }
      return true;
    } catch (err) {
      setChatMessages((prev) => prev.filter((m) => m.id !== userMsgId));
      setErrorMsg(err instanceof Error ? err.message : "Failed to process puzzle turn.");
      return false;
    } finally {
      setSubmitting(false);
    }
  };

  if (puzzleId && loadingDetail) {
    return (
      <div className="grid place-items-center py-24" role="status" aria-live="polite">
        <div className="flex flex-col items-center gap-3">
          <Loader2 className="h-7 w-7 animate-spin text-[#E5B84B]" />
          <p className="text-xs text-[#F5F5F7]/65">Opening Epistemic Puzzle Armory…</p>
        </div>
      </div>
    );
  }

  if (selected) {
    const isUnsealed = selected.status === "solved" || selected.status === "revealed";
    const solutionImages = selected.solution_images ?? [];
    const inlineDossierMarkdown = embedPuzzleImagesInline(
      selected.challenge_text,
      selected.challenge_images,
      selected.puzzle_id,
      selected.title,
    );

    const unsealedSolutionCard =
      isUnsealed && (selected.solution_text || solutionImages.length > 0) ? (
        <div className="rounded-xl border border-emerald-400/25 bg-emerald-500/5 p-3.5 space-y-2.5 animate-hig-reveal">
          <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-emerald-300">
            <Sparkles className="h-3.5 w-3.5" />
            <span>Unsealed Official Solution</span>
          </div>
          {selected.solution_text && (
            <div className="text-xs">
              <MarkdownMath
                content={embedPuzzleImagesInline(
                  selected.solution_text,
                  solutionImages,
                  selected.puzzle_id,
                  `${selected.title} Solution`,
                )}
              />
            </div>
          )}
        </div>
      ) : null;

    // Collapsible Socratic Clue & Proof Diagnostics Drawers placed directly above the clean proof workspace
    const progressiveDisclosureDrawers = (
      <div className="mt-3 space-y-2.5">
        {/* Drawer 1: Socratic Clue Ladder Drawer */}
        <div className="hig-disclosure-drawer p-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <button
              type="button"
              onClick={() => setShowSocraticClueDrawer((v) => !v)}
              aria-expanded={showSocraticClueDrawer}
              className="flex flex-1 items-center gap-2 text-left text-xs font-semibold text-[#F5F5F7] cursor-pointer"
            >
              <HelpCircle className="h-4 w-4 text-[#E5B84B]" />
              <span>Socratic Clue Drawer ({clues.length} / 3 Unlocked)</span>
              {showSocraticClueDrawer ? (
                <ChevronUp className="h-3.5 w-3.5 text-[#E5B84B]" />
              ) : (
                <ChevronDown className="h-3.5 w-3.5 text-[#F5F5F7]/60" />
              )}
            </button>
            <button
              type="button"
              onClick={() => void handleRequestClue()}
              disabled={requestingClue || clues.length >= 3}
              className="btn-ghost-gold rounded-xl px-2.5 py-1 text-[11px] font-semibold disabled:opacity-40 cursor-pointer"
            >
              {requestingClue ? "Summoning…" : `+ Unlock Socratic Clue (${clues.length}/3)`}
            </button>
          </div>

          {showSocraticClueDrawer && (
            <div className="animate-hig-reveal mt-3 space-y-2 border-t border-[#F5F5F7]/10 pt-2.5 text-xs">
              {clues.length === 0 ? (
                <p className="text-[#F5F5F7]/65">
                  No clues unlocked yet. Attempt a small base-case (n=1, 2, 3) or parity check first, or click &ldquo;+ Unlock Socratic Clue&rdquo; above.
                </p>
              ) : (
                clues.map((c, i) => (
                  <div
                    key={i}
                    className="rounded-xl border border-[#E5B84B]/25 bg-[#E5B84B]/8 p-2.5 text-xs"
                  >
                    <div className="mb-1 text-[10px] font-bold uppercase tracking-wider text-[#E5B84B]">
                      Socratic Clue #{i + 1}
                    </div>
                    <MarkdownMath content={c} />
                  </div>
                ))
              )}
            </div>
          )}
        </div>

        {/* Drawer 2: Proof Diagnostics & 5-Class Epistemic Error Taxonomy Drawer */}
        <div className="hig-disclosure-drawer p-3">
          <button
            type="button"
            onClick={() => setShowProofDiagnosticsDrawer((v) => !v)}
            aria-expanded={showProofDiagnosticsDrawer}
            className="flex w-full items-center justify-between gap-2 text-left text-xs font-semibold text-[#F5F5F7] cursor-pointer"
          >
            <div className="flex items-center gap-2">
              <ShieldCheck className="h-4 w-4 text-[#5EEAD4]" />
              <span>
                Proof Diagnostics &amp; Epistemic Error Taxonomy Drawer (Attempts: {selected.attempts ?? 0})
              </span>
              {lastErrorDiagnosis && lastErrorDiagnosis.epistemic_error_class !== "None" && (
                <span className="pill pill-rose text-[10px]">
                  {lastErrorDiagnosis.epistemic_error_class}
                </span>
              )}
            </div>
            {showProofDiagnosticsDrawer ? (
              <ChevronUp className="h-3.5 w-3.5 text-[#5EEAD4]" />
            ) : (
              <ChevronDown className="h-3.5 w-3.5 text-[#F5F5F7]/60" />
            )}
          </button>

          {showProofDiagnosticsDrawer && (
            <div className="animate-hig-reveal mt-3 space-y-3 border-t border-[#F5F5F7]/10 pt-3 text-xs">
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-4 text-center">
                <div className="rounded-xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-2">
                  <div className="text-[10px] uppercase text-[#F5F5F7]/50">Status</div>
                  <div className="text-xs font-bold capitalize text-[#E5B84B]">{selected.status}</div>
                </div>
                <div className="rounded-xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-2">
                  <div className="text-[10px] uppercase text-[#F5F5F7]/50">Ramp Tier</div>
                  <div className="text-xs font-bold text-[#F5F5F7]">{resolveRampBadgeLabel(selected)}</div>
                </div>
                <div className="rounded-xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-2">
                  <div className="text-[10px] uppercase text-[#F5F5F7]/50">Attempts</div>
                  <div className="text-xs font-bold stat-number text-[#5EEAD4]">{selected.attempts ?? 0}</div>
                </div>
                <div className="rounded-xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 p-2">
                  <div className="text-[10px] uppercase text-[#F5F5F7]/50">Verification</div>
                  <div className="text-xs font-bold text-emerald-300">
                    {lastSympyChecked ? "SymPy Verified" : !isUnsealed ? "Zero-Leak Guard" : "Unsealed"}
                  </div>
                </div>
              </div>

              {lastErrorDiagnosis && (
                <div className="rounded-xl border border-rose-400/30 bg-rose-500/10 p-3 space-y-1">
                  <div className="font-bold text-rose-200">
                    Active Epistemic Diagnosis: {lastErrorDiagnosis.epistemic_error_class}
                  </div>
                  <p className="text-[11px] text-[#F5F5F7]/85">{lastErrorDiagnosis.definition}</p>
                  <p className="text-[11px] text-[#E5B84B]">
                    <strong>Socratic Repair Focus:</strong> {lastErrorDiagnosis.socratic_repair_focus}
                  </p>
                </div>
              )}

              <div className="grid gap-2 sm:grid-cols-2">
                {EPISTEMIC_TAXONOMY_CARDS.map((item) => (
                  <div
                    key={item.code}
                    className="rounded-xl border border-[#F5F5F7]/10 bg-[#090A0F]/55 p-2.5 space-y-0.5"
                  >
                    <div className="font-semibold text-[#E5B84B]">{item.label}</div>
                    <p className="text-[11px] text-[#F5F5F7]/75">{item.definition}</p>
                  </div>
                ))}
              </div>

              {unsealedSolutionCard}

              {!isUnsealed && (
                <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-rose-400/25 bg-rose-400/5 p-2.5">
                  <span className="text-[11px] font-medium text-rose-200">
                    Official Solution is sealed under the Zero-Leak Spoiler Firewall
                  </span>
                  {!confirmReveal ? (
                    <button
                      type="button"
                      onClick={() => setConfirmReveal(true)}
                      className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-3 py-1 text-xs text-rose-300 cursor-pointer"
                    >
                      <Eye className="h-3.5 w-3.5" /> Reveal Official Solution
                    </button>
                  ) : (
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => void handleRevealSolution()}
                        disabled={revealing}
                        className="rounded-xl bg-rose-500/80 px-3 py-1 text-xs font-semibold text-white cursor-pointer"
                      >
                        {revealing ? "Revealing…" : "Confirm Reveal"}
                      </button>
                      <button
                        type="button"
                        onClick={() => setConfirmReveal(false)}
                        className="btn-ghost rounded-xl px-2.5 py-1 text-xs cursor-pointer"
                      >
                        Cancel
                      </button>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    );

    const sideTabs: UnifiedSideTab[] = showCodexSupportDrawer
      ? [
          {
            id: "dossier",
            label: "Puzzle Stem & Clues",
            icon: <Puzzle className="h-3.5 w-3.5 text-[#E5B84B]" />,
            content: (
              <div className="space-y-4">
                <MarkdownMath content={inlineDossierMarkdown} />
                {selected.url && (
                  <a
                    href={selected.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1.5 text-xs text-[#E5B84B] hover:underline"
                  >
                    <span>Original Source</span> <ExternalLink className="h-3 w-3" />
                  </a>
                )}
                {unsealedSolutionCard}
              </div>
            ),
          },
          {
            id: "codex",
            label: "Scratchpad & Codex",
            icon: <Compass className="h-3.5 w-3.5 text-[#5EEAD4]" />,
            content: (
              <CodexWorkspacePanel
                trackName="Track 3 · Krishna Puzzle Armory"
                contextId={`puzzle_${selected.puzzle_id}`}
                briefMarkdown={inlineDossierMarkdown}
              />
            ),
          },
        ]
      : [];

    const composerToolbar = (
      <div className="flex flex-wrap items-center justify-between gap-2 w-full">
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-1 rounded-xl border border-[#E5B84B]/25 bg-white/[0.03] p-0.5">
            <button
              type="button"
              aria-pressed={sendMode === "grade"}
              onClick={() => setSendMode("grade")}
              className={`rounded-lg px-2.5 py-1 text-[11px] font-semibold transition cursor-pointer ${
                sendMode === "grade" ? "nav-active" : "text-[#F5F5F7]/65"
              }`}
            >
              Grade Proof &amp; Answer
            </button>
            <button
              type="button"
              aria-pressed={sendMode === "chat"}
              onClick={() => setSendMode("chat")}
              className={`rounded-lg px-2.5 py-1 text-[11px] font-semibold transition cursor-pointer ${
                sendMode === "chat" ? "nav-active" : "text-[#F5F5F7]/65"
              }`}
            >
              Socratic Dialogue
            </button>
          </div>

          <button
            type="button"
            onClick={() => setShowSocraticClueDrawer((v) => !v)}
            className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-2.5 py-1 text-[11px] cursor-pointer"
          >
            <HelpCircle className="h-3.5 w-3.5 text-[#E5B84B]" />
            <span>Clues ({clues.length}/3)</span>
          </button>

          <button
            type="button"
            onClick={() => setShowProofDiagnosticsDrawer((v) => !v)}
            className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-2.5 py-1 text-[11px] cursor-pointer"
          >
            <ShieldCheck className="h-3.5 w-3.5 text-[#5EEAD4]" />
            <span>Proof Diagnostics</span>
          </button>
        </div>

        <button
          type="button"
          onClick={() => setShowCodexSupportDrawer((v) => !v)}
          className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-2.5 py-1 text-[11px] text-[#E5B84B] cursor-pointer"
        >
          <Compass className="h-3.5 w-3.5" />
          <span>{showCodexSupportDrawer ? "Hide Side Codex" : "Open Side Codex"}</span>
        </button>
      </div>
    );

    return (
      <UnifiedChatBox
        trackLabel="Track 3 · 1,000-Puzzle Epistemic Armory"
        title={selected.title}
        subtitle={`${selected.source_collection} · ${resolveRampBadgeLabel(selected)}${
          selected.topics ? ` · ${selected.topics}` : ""
        }`}
        badges={
          <>
            <span className="pill pill-amber">{selected.source_collection}</span>
            <span className="pill pill-teal">{resolveRampBadgeLabel(selected)}</span>
            <span className={`pill ${selected.status === "solved" ? "pill-emerald" : "pill-violet"}`}>
              {selected.status === "solved" && <CheckCircle2 className="h-3 w-3" />}
              {selected.status}
            </span>
          </>
        }
        onBack={() => navigate("/puzzles")}
        backLabel="All Puzzles"
        briefTitle="Active Puzzle Stem"
        briefMarkdown={inlineDossierMarkdown}
        briefExtra={progressiveDisclosureDrawers}
        messages={chatMessages}
        submitting={submitting}
        submittingLabel="Krishna is auditing your deductive steps & SymPy equivalence…"
        error={errorMsg}
        placeholder={
          sendMode === "grade"
            ? "Write your deductive proof (place final symbolic/numeric expression on the last line) or attach handwritten photos…"
            : "Ask Krishna about an invariant, symmetry, or base case…"
        }
        onSend={handleUnifiedSend}
        composerToolbar={composerToolbar}
        sideTabs={sideTabs}
      />
    );
  }

  return (
    <div className="mx-auto max-w-7xl space-y-5 px-4 py-6 sm:px-6">
      {/* Apple HIG Header & Non-Repeating Progression Ramp Banner */}
      <div className="cupertino-glass p-6 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-2xl space-y-1.5">
            <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-[#E5B84B] font-bold">
              <Puzzle className="h-3.5 w-3.5" />
              <span>Track 3 · 1,000-Puzzle Epistemic Armory</span>
            </div>
            <h2 className="text-2xl font-bold tracking-tight text-[#F5F5F7]">
              Progressive Ramp: Warmup Tier 1 → Tactical Tier 2 → Olympiad Tier 3 → Grandmaster Tier 4.
            </h2>
            <p className="text-sm text-[#F5F5F7]/72">
              Only the active puzzle stem and clean proof workspace appear by default. Socratic clues and 5-class Epistemic Error Diagnostics stay tucked inside progressive-disclosure drawers until you summon them.
            </p>
          </div>

          {progressionRamp?.next_puzzle && (
            <button
              type="button"
              onClick={() =>
                navigate(`/puzzles/${encodeURIComponent(progressionRamp.next_puzzle!.puzzle_id)}`)
              }
              className="btn-gold inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold cursor-pointer"
            >
              <Flame className="h-4 w-4" />
              <span>
                Next on Ramp ({progressionRamp.current_tier_label}):{" "}
                {progressionRamp.next_puzzle.title.slice(0, 30)}
              </span>
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          )}
        </div>

        {/* Progressive Ramp Mode Filter Bar (Warmup Tier 1 -> Tactical Tier 2 -> Olympiad Tier 3 -> Grandmaster Tier 4) */}
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-2.5">
          <div className="flex items-center gap-2 px-2">
            <Flame className="h-4 w-4 text-[#E5B84B]" />
            <span className="text-xs font-bold uppercase tracking-wider text-[#E5B84B]">
              Progressive Ramp Mode
            </span>
          </div>
          <div className="flex flex-wrap items-center gap-1.5">
            {PROGRESSIVE_RAMP_MODES.map((m, idx) => (
              <div key={m.id} className="flex items-center gap-1.5">
                <button
                  type="button"
                  aria-pressed={rampModeFilter === m.id}
                  onClick={() => setRampModeFilter(m.id)}
                  className={`rounded-xl px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                    rampModeFilter === m.id
                      ? "nav-active text-[#F5F5F7]"
                      : "text-[#F5F5F7]/68 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
                  }`}
                >
                  {m.label}
                </button>
                {idx > 0 && idx < PROGRESSIVE_RAMP_MODES.length - 1 && (
                  <span className="text-xs text-[#F5F5F7]/30 select-none">→</span>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Search & Collection Filters */}
      <div className="space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <div className="relative flex-1 min-w-[220px]">
            <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[#F5F5F7]/45" />
            <input
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              aria-label="Search puzzles"
              placeholder="Search puzzles by title, invariant, or topic…"
              className="glass-input w-full rounded-xl py-2 pl-10 pr-3 text-sm"
            />
          </div>
          <button
            type="button"
            aria-pressed={unsolvedOnly}
            onClick={() => setUnsolvedOnly((v) => !v)}
            className={`rounded-xl px-3.5 py-2 text-xs font-semibold transition cursor-pointer ${
              unsolvedOnly ? "nav-active" : "btn-ghost"
            }`}
          >
            Unsolved Only
          </button>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {SOURCE_FILTERS.map((s) => (
            <button
              key={s}
              type="button"
              aria-pressed={sourceFilter === s}
              onClick={() => setSourceFilter(s)}
              className={`rounded-full px-3.5 py-1 text-xs font-semibold transition cursor-pointer ${
                sourceFilter === s ? "nav-active" : "btn-ghost text-[#F5F5F7]/70"
              }`}
            >
              {s}
            </button>
          ))}
        </div>
      </div>

      {errorMsg && (
        <div role="alert" className="glass rounded-xl border-rose-500/30 p-3 text-xs text-rose-300">
          {errorMsg}
        </div>
      )}

      {loadingList ? (
        <div className="grid place-items-center py-16">
          <Loader2 className="h-6 w-6 animate-spin text-[#E5B84B]" />
        </div>
      ) : (
        <div className="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
          {filteredPuzzles.map((p) => (
            <button
              key={p.puzzle_id}
              type="button"
              onClick={() => navigate(`/puzzles/${encodeURIComponent(p.puzzle_id)}`)}
              className="glass liquid-card-3d group flex flex-col justify-between gap-2.5 rounded-2xl p-4 text-left cursor-pointer"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="pill pill-amber">{p.source_collection}</span>
                  <div className="flex items-center gap-1.5">
                    <span className="pill pill-teal text-[10px]">{resolveRampBadgeLabel(p)}</span>
                    <span className={`pill ${p.status === "solved" ? "pill-emerald" : "pill-violet"}`}>
                      {p.status}
                    </span>
                  </div>
                </div>
                <h3 className="text-sm font-bold text-[#F5F5F7] group-hover:text-[#E5B84B] transition-colors">
                  {p.title}
                </h3>
                {p.topics && <p className="line-clamp-1 text-xs text-[#F5F5F7]/60">{p.topics}</p>}
              </div>
              {p.topic_tags && p.topic_tags.length > 0 && (
                <div className="flex flex-wrap gap-1 pt-1">
                  {p.topic_tags.map((tg) => (
                    <span
                      key={tg}
                      className="rounded-md border border-[#F5F5F7]/10 bg-white/[0.03] px-2 py-0.5 text-[10px] text-[#F5F5F7]/70"
                    >
                      {tg}
                    </span>
                  ))}
                </div>
              )}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
