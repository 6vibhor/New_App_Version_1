import { type ReactNode, useEffect, useMemo, useState } from "react";
import {
  BookOpen,
  CheckCircle2,
  Circle,
  Compass,
  Copy,
  HelpCircle,
  Plus,
  Sparkles,
  Trash2,
} from "lucide-react";

export interface CodexNoteItem {
  id: string;
  text: string;
  tag: "invariant" | "hypothesis" | "formula" | "boundary";
  checked: boolean;
}

export interface CodexWorkspacePanelProps {
  trackName: string;
  contextId: string;
  briefMarkdown?: string;
  trackSpecificNode?: ReactNode;
  onJumpToSection?: (headingText: string) => void;
}

function extractKeyFormulasAndHeadings(md: string): {
  headings: string[];
  formulas: string[];
} {
  if (!md) return { headings: [], formulas: [] };
  const headings: string[] = [];
  const formulas: string[] = [];

  for (const line of md.split(/\r?\n/)) {
    const hMatch = line.match(/^#{2,3}\s+(.+)$/);
    if (hMatch && hMatch[1]) {
      headings.push(hMatch[1].replace(/\*/g, "").trim());
    }
  }

  const blockMath = md.match(/\$\$[\s\S]{4,180}?\$\$/g) || [];
  for (const bm of blockMath.slice(0, 6)) {
    const cleaned = bm.replace(/^\$\$|\$\$$/g, "").trim();
    if (cleaned && !formulas.includes(cleaned)) {
      formulas.push(cleaned);
    }
  }
  return { headings: headings.slice(0, 10), formulas };
}

export function CodexWorkspacePanel({
  trackName,
  contextId,
  briefMarkdown = "",
  trackSpecificNode,
  onJumpToSection,
}: CodexWorkspacePanelProps) {
  const storageKey = `nalanda_codex_workbench_${contextId}`;
  const [showGuide, setShowGuide] = useState<boolean>(false);
  const [notes, setNotes] = useState<CodexNoteItem[]>([]);
  const [draftText, setDraftText] = useState<string>("");
  const [draftTag, setDraftTag] = useState<CodexNoteItem["tag"]>("invariant");
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem(storageKey);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) {
          setNotes(parsed);
          return;
        }
      }
    } catch {
      // ignore storage errors
    }
    setNotes([]);
  }, [storageKey]);

  const persistNotes = (next: CodexNoteItem[]) => {
    setNotes(next);
    try {
      window.localStorage.setItem(storageKey, JSON.stringify(next));
    } catch {
      // ignore quota error
    }
  };

  const handleAddNote = () => {
    const trimmed = draftText.trim();
    if (!trimmed) return;
    const item: CodexNoteItem = {
      id: `cx-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      text: trimmed,
      tag: draftTag,
      checked: false,
    };
    persistNotes([item, ...notes]);
    setDraftText("");
  };

  const handleToggleNote = (id: string) => {
    persistNotes(
      notes.map((n) => (n.id === id ? { ...n, checked: !n.checked } : n)),
    );
  };

  const handleDeleteNote = (id: string) => {
    persistNotes(notes.filter((n) => n.id !== id));
  };

  const { headings, formulas } = useMemo(
    () => extractKeyFormulasAndHeadings(briefMarkdown),
    [briefMarkdown],
  );

  return (
    <div className="space-y-4 text-xs">
      {/* Header & "What is the Codex?" Explainer */}
      <div className="rounded-xl border border-[#5eead4]/30 bg-[#5eead4]/8 p-3 space-y-2">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-1.5 font-semibold text-[#5eead4]">
            <Compass className="h-4 w-4" />
            <span>Sabha Codex Workbench · {trackName}</span>
          </div>
          <button
            type="button"
            onClick={() => setShowGuide((v) => !v)}
            className="inline-flex items-center gap-1 rounded-lg border border-[#5eead4]/30 bg-black/30 px-2 py-0.5 text-[10px] text-[#f6dfa0] hover:bg-black/50 cursor-pointer"
          >
            <HelpCircle className="h-3 w-3" />
            <span>{showGuide ? "Hide Guide" : "What is the Codex?"}</span>
          </button>
        </div>
        <p className="text-[11px] leading-relaxed text-[#f3efe4]/80">
          Your live epistemic ledger, analytical scratchpad, and state tracker for this session.
        </p>
        {showGuide && (
          <div className="rounded-lg border border-white/10 bg-black/40 p-2.5 space-y-1.5 text-[11px] text-[#f3efe4]/85">
            <div className="font-semibold text-[#e8b84b]">How to use your Codex in Krishna&apos;s Sabha:</div>
            <p>• <strong>1. Live State &amp; Locks:</strong> Inspect unlocked facts, closure gates, Obligationes locks, counterpart trust/arousal physics, and rubric scorecards.</p>
            <p>• <strong>2. Invariant &amp; Hypothesis Scratchpad:</strong> Pin your own mathematical invariants, causal hypotheses, or negotiation anchors below so you don&apos;t lose track mid-dialogue.</p>
            <p>• <strong>3. Formula &amp; Section Quick-Index:</strong> Auto-extracted formulas and chapter sections from the active text for instant reference.</p>
          </div>
        )}
      </div>

      {/* Track-Specific Live State Block */}
      {trackSpecificNode && <div className="space-y-3">{trackSpecificNode}</div>}

      {/* Interactive Invariant / Hypothesis Scratchpad */}
      <div className="rounded-xl border border-[#e8b84b]/25 bg-white/[0.02] p-3.5 space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">
            Active Reasoning Scratchpad ({notes.length})
          </span>
          <span className="text-[10px] text-[#f3efe4]/50">Auto-saved to session</span>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {(["invariant", "hypothesis", "formula", "boundary"] as const).map((t) => (
            <button
              key={t}
              type="button"
              onClick={() => setDraftTag(t)}
              className={`rounded-lg px-2 py-0.5 text-[10px] font-medium uppercase transition cursor-pointer ${
                draftTag === t
                  ? "border border-[#e8b84b]/50 bg-[#e8b84b]/20 text-[#f6dfa0]"
                  : "border border-white/10 bg-white/[0.03] text-[#f3efe4]/60"
              }`}
            >
              {t}
            </button>
          ))}
        </div>

        <div className="flex gap-1.5">
          <input
            type="text"
            value={draftText}
            onChange={(e) => setDraftText(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                e.preventDefault();
                handleAddNote();
              }
            }}
            placeholder={`Pin a ${draftTag} (e.g., conservation law, bottleneck math, BATNA)…`}
            className="glass-input flex-1 rounded-xl px-2.5 py-1.5 text-xs"
          />
          <button
            type="button"
            onClick={handleAddNote}
            disabled={!draftText.trim()}
            className="btn-gold inline-flex items-center gap-1 rounded-xl px-2.5 py-1.5 text-xs cursor-pointer disabled:opacity-40"
          >
            <Plus className="h-3.5 w-3.5" />
            <span>Pin</span>
          </button>
        </div>

        {notes.length === 0 ? (
          <p className="text-[11px] text-[#f3efe4]/45">
            No pinned invariants or hypotheses yet. Add one above as you work through the problem.
          </p>
        ) : (
          <div className="space-y-1.5 max-h-48 overflow-y-auto pr-1">
            {notes.map((n) => (
              <div
                key={n.id}
                className="flex items-start justify-between gap-2 rounded-lg border border-white/10 bg-black/30 px-2.5 py-2"
              >
                <button
                  type="button"
                  onClick={() => handleToggleNote(n.id)}
                  className="flex items-start gap-2 text-left flex-1 cursor-pointer"
                >
                  {n.checked ? (
                    <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-400" />
                  ) : (
                    <Circle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#e8b84b]/60" />
                  )}
                  <div className="min-w-0">
                    <span className="mr-1.5 rounded bg-white/10 px-1.5 py-0.5 font-mono text-[9px] uppercase text-[#5eead4]">
                      {n.tag}
                    </span>
                    <span className={n.checked ? "line-through text-[#f3efe4]/45" : "text-[#f3efe4]/90"}>
                      {n.text}
                    </span>
                  </div>
                </button>
                <button
                  type="button"
                  onClick={() => handleDeleteNote(n.id)}
                  className="text-[#f3efe4]/40 hover:text-rose-300 cursor-pointer"
                  title="Remove note"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Extracted Key Formulas from Active Chapter / Brief */}
      {formulas.length > 0 && (
        <div className="rounded-xl border border-white/10 bg-white/[0.02] p-3.5 space-y-2">
          <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-[#5eead4]">
            <Sparkles className="h-3.5 w-3.5" />
            <span>Extracted Chapter Equations ({formulas.length})</span>
          </div>
          <div className="space-y-1.5">
            {formulas.map((f, idx) => (
              <div
                key={idx}
                className="flex items-center justify-between gap-2 rounded-lg border border-white/10 bg-black/35 px-2.5 py-1.5 font-mono text-[11px] text-[#f6dfa0]"
              >
                <span className="truncate">{f}</span>
                <button
                  type="button"
                  onClick={() => {
                    void navigator.clipboard?.writeText(f);
                    setCopiedIdx(idx);
                    window.setTimeout(() => setCopiedIdx(null), 1500);
                  }}
                  className="shrink-0 text-[10px] text-[#5eead4] hover:underline cursor-pointer inline-flex items-center gap-1"
                >
                  <Copy className="h-3 w-3" />
                  <span>{copiedIdx === idx ? "Copied" : "Copy"}</span>
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Extracted Chapter Headings Outline */}
      {headings.length > 0 && (
        <div className="rounded-xl border border-white/10 bg-white/[0.02] p-3.5 space-y-2">
          <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">
            <BookOpen className="h-3.5 w-3.5" />
            <span>Active Manual Structure ({headings.length} Sections)</span>
          </div>
          <div className="space-y-1">
            {headings.map((h, i) => (
              <div
                key={i}
                onClick={() => onJumpToSection?.(h)}
                className={`rounded-lg px-2 py-1 text-[11px] text-[#f3efe4]/80 ${
                  onJumpToSection ? "hover:bg-white/[0.05] hover:text-[#f6dfa0] cursor-pointer" : ""
                }`}
              >
                {i + 1}. {h}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
