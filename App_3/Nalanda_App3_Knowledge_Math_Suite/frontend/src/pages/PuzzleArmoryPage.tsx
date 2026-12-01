import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  CheckCircle2,
  Compass,
  ExternalLink,
  Eye,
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
import type { PuzzleDetail, PuzzleSummary } from "../api/types";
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

/**
 * Replaces [Diagram N], [Figure N], [Image N] placeholders inline at their exact position
 * inside the puzzle markdown (above "YOUR FIRST STEP"), and appends any unreferenced
 * challenge_images at the end of the framing section so figures never float below "YOUR FIRST STEP".
 */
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

export function PuzzleArmoryPage() {
  const { puzzleId } = useParams<{ puzzleId?: string }>();
  const navigate = useNavigate();

  const [sourceFilter, setSourceFilter] = useState<string>("All");
  const [difficultyFilter, setDifficultyFilter] = useState<"all" | "tier_1" | "tier_2" | "tier_3">("all");
  const [unsolvedOnly, setUnsolvedOnly] = useState<boolean>(false);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [puzzles, setPuzzles] = useState<PuzzleSummary[]>([]);
  const [loadingList, setLoadingList] = useState<boolean>(true);

  const [selected, setSelected] = useState<PuzzleDetail | null>(null);
  const [loadingDetail, setLoadingDetail] = useState<boolean>(false);
  const [clues, setClues] = useState<string[]>([]);
  const [requestingClue, setRequestingClue] = useState<boolean>(false);
  const [confirmReveal, setConfirmReveal] = useState<boolean>(false);
  const [revealing, setRevealing] = useState<boolean>(false);
  const [lastSympyChecked, setLastSympyChecked] = useState<boolean>(false);
  const [obsidianLogPath, setObsidianLogPath] = useState<string | null>(null);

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
      limit: 80,
    })
      .then((res) => {
        if (!cancelled) setPuzzles(res.puzzles ?? []);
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
      return;
    }
    let cancelled = false;
    setLoadingDetail(true);
    setErrorMsg(null);
    setConfirmReveal(false);
    setLastSympyChecked(false);
    setObsidianLogPath(null);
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
              `**YOUR FIRST STEP:** Present your reasoning and final answer in the chat below (or attach handwritten proof photos).`,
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
    if (difficultyFilter === "all") return puzzles;
    return puzzles.filter((p) => p.difficulty_tier === difficultyFilter);
  }, [puzzles, difficultyFilter]);

  const handleRequestClue = async () => {
    if (!selected || requestingClue) return;
    setRequestingClue(true);
    setErrorMsg(null);
    try {
      const res = await requestPuzzleClue(selected.puzzle_id);
      setClues((prev) => [...prev, res.clue_text]);
      setChatMessages((prev) => [
        ...prev,
        {
          id: `clue-${newUuid()}`,
          role: "assistant",
          badge: `Clue ${res.clues_used}`,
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

        const extraChips = (
          <div className="mt-2.5 flex flex-wrap items-center gap-1.5 border-t border-white/10 pt-2">
            {res.sympy_checked && (
              <span className="pill pill-emerald">
                <ShieldCheck className="h-3 w-3" /> SymPy Verified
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
          <Loader2 className="h-7 w-7 animate-spin text-[#e8b84b]" />
          <p className="text-xs text-[#f3efe4]/60">Opening Puzzle Armory…</p>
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

    const unsealedSolutionCard = isUnsealed && (selected.solution_text || solutionImages.length > 0) ? (
      <div className="rounded-xl border border-emerald-400/25 bg-emerald-500/5 p-3.5 space-y-2.5">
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

    const sideTabs: UnifiedSideTab[] = [
      {
        id: "dossier",
        label: "Puzzle Dossier",
        icon: <Puzzle className="h-3.5 w-3.5 text-[#e8b84b]" />,
        content: (
          <div className="space-y-4">
            <MarkdownMath content={inlineDossierMarkdown} />
            {selected.url && (
              <a
                href={selected.url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 text-xs text-[#e8b84b] hover:underline"
              >
                <span>Original Source</span> <ExternalLink className="h-3 w-3" />
              </a>
            )}
            {clues.length > 0 && (
              <div className="space-y-2 border-t border-white/10 pt-3">
                <div className="text-[10px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">
                  Unlocked Clues ({clues.length})
                </div>
                {clues.map((c, i) => (
                  <div key={i} className="rounded-xl border border-[#e8b84b]/20 bg-[#e8b84b]/5 p-2.5 text-xs">
                    <MarkdownMath content={c} />
                  </div>
                ))}
              </div>
            )}
            {unsealedSolutionCard}
          </div>
        ),
      },
      {
        id: "codex",
        label: "Codex",
        icon: <Compass className="h-3.5 w-3.5 text-[#5eead4]" />,
        content: (
          <CodexWorkspacePanel
            trackName="Track 3 · Krishna Puzzle Armory"
            contextId={`puzzle_${selected.puzzle_id}`}
            briefMarkdown={inlineDossierMarkdown}
            trackSpecificNode={
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-2 text-center">
                  <div className="rounded-xl border border-white/10 bg-white/[0.02] p-2.5">
                    <div className="text-[10px] uppercase text-[#f3efe4]/50">Status</div>
                    <div className="text-sm font-semibold capitalize text-[#e8b84b]">{selected.status}</div>
                  </div>
                  <div className="rounded-xl border border-white/10 bg-white/[0.02] p-2.5">
                    <div className="text-[10px] uppercase text-[#f3efe4]/50">Attempts</div>
                    <div className="text-sm font-semibold stat-number text-[#cfc8ff]">
                      {selected.attempts ?? 0}
                    </div>
                  </div>
                  <div className="rounded-xl border border-white/10 bg-white/[0.02] p-2.5">
                    <div className="text-[10px] uppercase text-[#f3efe4]/50">Clues Used</div>
                    <div className="text-sm font-semibold stat-number text-[#5eead4]">
                      {clues.length} / 3
                    </div>
                  </div>
                  <div className="rounded-xl border border-white/10 bg-white/[0.02] p-2.5">
                    <div className="text-[10px] uppercase text-[#f3efe4]/50">Guard</div>
                    <div className="mt-0.5 flex items-center justify-center gap-1 text-xs font-semibold">
                      {lastSympyChecked ? (
                        <span className="text-emerald-300">SymPy Verified</span>
                      ) : !isUnsealed ? (
                        <span className="text-[#e8b84b]">Zero-Leak Active</span>
                      ) : (
                        <span className="text-emerald-300">Unsealed</span>
                      )}
                    </div>
                  </div>
                </div>

                {obsidianLogPath && (
                  <a
                    href={buildObsidianHref(obsidianLogPath)}
                    className="pill pill-emerald flex w-full items-center justify-center gap-1.5 py-2 text-xs font-medium hover:brightness-110 transition"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    <span>Saved to Obsidian Vault</span>
                    <ExternalLink className="h-3 w-3" />
                  </a>
                )}

                {unsealedSolutionCard}

                {!isUnsealed && (
                  <div className="rounded-xl border border-rose-400/25 bg-rose-400/5 p-3 space-y-2">
                    <div className="text-xs font-semibold text-rose-200">Solution Guard</div>
                    {!confirmReveal ? (
                      <button
                        type="button"
                        onClick={() => setConfirmReveal(true)}
                        className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs text-rose-300 cursor-pointer"
                      >
                        <Eye className="h-3.5 w-3.5" /> Reveal Official Solution
                      </button>
                    ) : (
                      <div className="flex items-center gap-2">
                        <button
                          type="button"
                          onClick={() => void handleRevealSolution()}
                          disabled={revealing}
                          className="rounded-xl bg-rose-500/80 px-3 py-1.5 text-xs font-semibold text-white cursor-pointer"
                        >
                          {revealing ? "Revealing…" : "Confirm Reveal"}
                        </button>
                        <button
                          type="button"
                          onClick={() => setConfirmReveal(false)}
                          className="btn-ghost rounded-xl px-2.5 py-1.5 text-xs cursor-pointer"
                        >
                          Cancel
                        </button>
                      </div>
                    )}
                  </div>
                )}
              </div>
            }
          />
        ),
      },
    ];

    const composerToolbar = (
      <div className="flex flex-wrap items-center gap-2 w-full">
        <div className="flex items-center gap-1 rounded-xl border border-[#e8b84b]/20 bg-white/[0.02] p-0.5">
          <button
            type="button"
            aria-pressed={sendMode === "grade"}
            onClick={() => setSendMode("grade")}
            className={`rounded-lg px-2.5 py-1 text-[11px] font-medium transition cursor-pointer ${
              sendMode === "grade" ? "nav-active" : "text-[#f3efe4]/60"
            }`}
          >
            Grade Answer
          </button>
          <button
            type="button"
            aria-pressed={sendMode === "chat"}
            onClick={() => setSendMode("chat")}
            className={`rounded-lg px-2.5 py-1 text-[11px] font-medium transition cursor-pointer ${
              sendMode === "chat" ? "nav-active" : "text-[#f3efe4]/60"
            }`}
          >
            Discuss with Krishna
          </button>
        </div>

        <button
          type="button"
          onClick={() => void handleRequestClue()}
          disabled={requestingClue || clues.length >= 3}
          className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-[11px] disabled:opacity-40 cursor-pointer"
        >
          <HelpCircle className="h-3.5 w-3.5 text-[#e8b84b]" />
          <span>Request Clue ({clues.length}/3)</span>
        </button>
      </div>
    );

    return (
      <UnifiedChatBox
        trackLabel="Track 3 · Puzzle Armory"
        title={selected.title}
        subtitle={`${selected.source_collection}${selected.topics ? ` · ${selected.topics}` : ""}`}
        badges={
          <>
            <span className="pill pill-amber">{selected.source_collection}</span>
            <span className={`pill ${selected.status === "solved" ? "pill-emerald" : "pill-violet"}`}>
              {selected.status === "solved" && <CheckCircle2 className="h-3 w-3" />}
              {selected.status}
            </span>
          </>
        }
        onBack={() => navigate("/puzzles")}
        backLabel="All Puzzles"
        messages={chatMessages}
        submitting={submitting}
        submittingLabel="Krishna is checking your proof…"
        error={errorMsg}
        placeholder={
          sendMode === "grade"
            ? "Explain your proof (put final expression on the last line) or attach handwritten photos…"
            : "Ask Krishna about an invariant, symmetry, or boundary case…"
        }
        onSend={handleUnifiedSend}
        composerToolbar={composerToolbar}
        sideTabs={sideTabs}
      />
    );
  }

  return (
    <div className="mx-auto max-w-7xl space-y-5 px-4 py-6 sm:px-6">
      <div className="liquid-glass p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-2xl space-y-2">
            <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.25em] text-[#e8b84b]">
              <Puzzle className="h-3.5 w-3.5" />
              <span>Track 3 · Puzzle Armory</span>
            </div>
            <h2 className="text-2xl font-semibold tracking-tight text-[#f6dfa0]">
              Jane Street, Fiddler, IBM Ponder This, Quanta &amp; Project Euler.
            </h2>
            <p className="text-sm text-[#f3efe4]/70">
              Solve in chat or attach handwritten proof pages. Diagrams render inline at their exact position, and Krishna never leaks the answer until you earn it.
            </p>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <div className="relative flex-1 min-w-[220px]">
            <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[#f3efe4]/45" />
            <input
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              aria-label="Search puzzles"
              placeholder="Search puzzles by title or topic…"
              className="glass-input w-full rounded-xl py-2 pl-10 pr-3 text-sm"
            />
          </div>
          <div className="flex flex-wrap items-center gap-1 rounded-xl border border-[#e8b84b]/15 bg-white/[0.02] p-1">
            {(["all", "tier_1", "tier_2", "tier_3"] as const).map((t) => (
              <button
                key={t}
                type="button"
                aria-pressed={difficultyFilter === t}
                onClick={() => setDifficultyFilter(t)}
                className={`rounded-lg px-2.5 py-1 text-[11px] font-medium transition cursor-pointer ${
                  difficultyFilter === t ? "nav-active" : "text-[#f3efe4]/60 hover:text-[#f3efe4]"
                }`}
              >
                {t === "all" ? "All Tiers" : t.replace("_", " ").toUpperCase()}
              </button>
            ))}
          </div>
          <button
            type="button"
            aria-pressed={unsolvedOnly}
            onClick={() => setUnsolvedOnly((v) => !v)}
            className={`rounded-xl px-3 py-1.5 text-xs font-medium transition cursor-pointer ${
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
              className={`rounded-full px-3 py-1 text-[11px] font-medium transition cursor-pointer ${
                sourceFilter === s ? "nav-active" : "btn-ghost text-[#f3efe4]/65"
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
          <Loader2 className="h-6 w-6 animate-spin text-[#e8b84b]" />
        </div>
      ) : (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {filteredPuzzles.map((p) => (
            <button
              key={p.puzzle_id}
              type="button"
              onClick={() => navigate(`/puzzles/${encodeURIComponent(p.puzzle_id)}`)}
              className="glass group flex flex-col gap-2 rounded-2xl p-4 text-left transition hover:border-[#e8b84b]/40 hover:-translate-y-0.5 cursor-pointer"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="pill pill-amber">{p.source_collection}</span>
                <span className={`pill ${p.status === "solved" ? "pill-emerald" : "pill-violet"}`}>
                  {p.status}
                </span>
              </div>
              <h3 className="text-sm font-semibold text-[#f6dfa0] group-hover:text-[#e8b84b]">
                {p.title}
              </h3>
              {p.topics && <p className="line-clamp-1 text-xs text-[#f3efe4]/55">{p.topics}</p>}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
