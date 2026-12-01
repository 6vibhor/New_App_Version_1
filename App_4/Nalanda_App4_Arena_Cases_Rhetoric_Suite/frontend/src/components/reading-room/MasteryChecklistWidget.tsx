import { useEffect, useMemo, useState } from "react";
import {
  SquareCheckBig as CheckSquare,
  Eye,
  EyeOff,
  RotateCcw,
  Sparkles,
  Square,
} from "lucide-react";
import { useSessionLocalStorage } from "../../hooks/useSessionLocalStorage";
import type { MasteryChecklistItem } from "../../utils/studyPackParser";

export interface MasteryChecklistWidgetProps {
  sessionId?: string;
  items: MasteryChecklistItem[];
  onReadyForDrill?: () => void;
  surface?: "obsidian" | "parchment";
}

function parseCheckedIds(raw: string): Set<string> {
  if (!raw) return new Set();
  try {
    const parsed: unknown = JSON.parse(raw);
    if (Array.isArray(parsed)) {
      return new Set(parsed.filter((v): v is string => typeof v === "string"));
    }
  } catch {
    // Ignore corrupt localStorage payload
  }
  return new Set();
}

function splitPromptAndHint(text: string): { stem: string; hint: string | null } {
  const colonIdx = text.indexOf(":");
  if (colonIdx > 8 && colonIdx < text.length - 6) {
    return {
      stem: text.slice(0, colonIdx + 1).trim(),
      hint: text.slice(colonIdx + 1).trim(),
    };
  }

  const dashMatch = text.match(/^(.{10,}?)\s+(?:—|–|-)\s+(.{6,})$/);
  if (dashMatch) {
    return { stem: dashMatch[1].trim(), hint: dashMatch[2].trim() };
  }

  const parenMatch = text.match(/^(.{8,}?)\s+(\([^)]{6,}\))$/);
  if (parenMatch) {
    return { stem: parenMatch[1].trim(), hint: parenMatch[2].trim() };
  }

  // Fallback for single-clause items: keep first ~40% visible as cue, blur remainder in Closed-Book Mode
  const words = text.split(/\s+/);
  if (words.length >= 6) {
    const splitAt = Math.max(3, Math.floor(words.length * 0.42));
    return {
      stem: words.slice(0, splitAt).join(" "),
      hint: words.slice(splitAt).join(" "),
    };
  }

  return { stem: text, hint: null };
}

export function MasteryChecklistWidget({
  sessionId,
  items,
  onReadyForDrill,
  surface = "obsidian",
}: MasteryChecklistWidgetProps) {
  const storageKey = sessionId ? `nalanda_mastery_checks_${sessionId}` : "";
  const [rawChecked, setRawChecked] = useSessionLocalStorage(storageKey, "[]");
  const [closedBookMode, setClosedBookMode] = useState(false);
  const [revealedIds, setRevealedIds] = useState<Set<string>>(() => new Set());

  useEffect(() => {
    setRevealedIds(new Set());
  }, [sessionId]);

  const checkedIds = useMemo(() => parseCheckedIds(rawChecked), [rawChecked]);

  const validItemIds = useMemo(() => new Set(items.map((item) => item.id)), [items]);
  const verifiedCount = useMemo(() => {
    let count = 0;
    for (const id of checkedIds) {
      if (validItemIds.has(id)) count += 1;
    }
    return count;
  }, [checkedIds, validItemIds]);

  const totalCount = items.length;
  if (totalCount === 0) return null;

  const progressPct = Math.round((verifiedCount / totalCount) * 100);
  const allVerified = verifiedCount === totalCount;
  const isParchment = surface === "parchment";

  const toggleChecked = (id: string) => {
    const next = new Set(checkedIds);
    if (next.has(id)) {
      next.delete(id);
    } else {
      next.add(id);
    }
    setRawChecked(JSON.stringify(Array.from(next)));
  };

  const handleReset = () => {
    setRawChecked("[]");
    setRevealedIds(new Set());
  };

  const toggleRevealHint = (id: string) => {
    setRevealedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  };

  const handleToggleClosedBook = () => {
    if (closedBookMode) {
      setRevealedIds(new Set());
    }
    setClosedBookMode((prev) => !prev);
  };

  return (
    <section
      aria-label="Mastery checklist self-audit"
      className={`no-print print:hidden mt-8 rounded-2xl border p-4 sm:p-5 ${
        isParchment
          ? "border-[#d9ccb2] bg-[#f4ede0] text-[#1c1917]"
          : "border-[#e8b84b]/22 bg-[#0d0d1a]/80 text-[#f3efe4]"
      }`}
    >
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3
            className={`text-sm font-semibold ${
              isParchment ? "text-[#78591c]" : "text-[#f6dfa0]"
            }`}
          >
            Closed-Book Mastery Self-Audit
          </h3>
          <p
            className={`mt-0.5 text-xs stat-number ${
              isParchment ? "text-[#57534e]" : "text-[#f3efe4]/60"
            }`}
          >
            {verifiedCount} / {totalCount} Verified Closed-Book ({progressPct}%)
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={handleToggleClosedBook}
            aria-pressed={closedBookMode}
            className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[11px] font-medium transition-colors cursor-pointer ${
              closedBookMode
                ? isParchment
                  ? "border-amber-600 bg-amber-100 text-amber-950"
                  : "border-[#e8b84b]/50 bg-[#e8b84b]/18 text-[#f6dfa0]"
                : isParchment
                  ? "border-[#d9ccb2] bg-white/70 text-[#44403c] hover:bg-white"
                  : "border-[#e8b84b]/18 bg-white/[0.04] text-[#f3efe4]/75 hover:bg-white/[0.08]"
            }`}
          >
            {closedBookMode ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
            <span>Closed-Book Mode</span>
          </button>

          <button
            type="button"
            onClick={handleReset}
            disabled={verifiedCount === 0 && revealedIds.size === 0}
            className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-[11px] font-medium transition-colors cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed ${
              isParchment
                ? "border-[#d9ccb2] bg-white/70 text-[#57534e] hover:bg-white"
                : "border-[#e8b84b]/15 bg-white/[0.03] text-[#f3efe4]/65 hover:bg-white/[0.07]"
            }`}
          >
            <RotateCcw className="h-3 w-3" />
            <span>Reset</span>
          </button>
        </div>
      </div>

      {/* Progress Bar */}
      <div
        className={`mt-3 h-2 w-full overflow-hidden rounded-full ${
          isParchment ? "bg-[#e2d6be]" : "bg-white/[0.08]"
        }`}
      >
        <div
          className={`h-full rounded-full transition-all duration-300 ${
            allVerified
              ? "bg-emerald-400"
              : "bg-gradient-to-r from-[#d4a536] to-[#f0c869]"
          }`}
          style={{ width: `${progressPct}%` }}
        />
      </div>

      {/* Checklist Items */}
      <ul className="mt-4 space-y-2">
        {items.map((item) => {
          const checked = checkedIds.has(item.id);
          const { stem, hint } = splitPromptAndHint(item.text);
          const isBlurred = closedBookMode && Boolean(hint) && !revealedIds.has(item.id);

          return (
            <li
              key={item.id}
              className={`flex items-start gap-2.5 rounded-xl border px-3 py-2.5 text-xs transition-colors ${
                checked
                  ? isParchment
                    ? "border-emerald-400/50 bg-emerald-50/70"
                    : "border-emerald-400/25 bg-emerald-400/[0.06]"
                  : isParchment
                    ? "border-[#e2d6be] bg-white/75"
                    : "border-[#e8b84b]/12 bg-white/[0.025]"
              }`}
            >
              <button
                type="button"
                onClick={() => toggleChecked(item.id)}
                aria-label={`Mark checklist item ${item.id} as ${checked ? "incomplete" : "verified"}`}
                aria-pressed={checked}
                className={`mt-0.5 shrink-0 transition-colors cursor-pointer ${
                  checked
                    ? isParchment
                      ? "text-emerald-700"
                      : "text-emerald-400"
                    : isParchment
                      ? "text-[#78716c] hover:text-[#926812]"
                      : "text-[#f3efe4]/45 hover:text-[#e8b84b]"
                }`}
              >
                {checked ? (
                  <CheckSquare className="h-4 w-4" />
                ) : (
                  <Square className="h-4 w-4" />
                )}
              </button>

              <div className="min-w-0 flex-1 leading-relaxed">
                <span className={checked ? "line-through opacity-75" : ""}>{stem}</span>
                {hint && (
                  <>
                    {" "}
                    {closedBookMode ? (
                      <button
                        type="button"
                        onClick={() => toggleRevealHint(item.id)}
                        title={isBlurred ? "Click to reveal hint" : "Click to hide hint again"}
                        className={`inline text-left transition-all ${
                          isBlurred
                            ? "blur-[4px] opacity-55 select-none hover:opacity-80 cursor-pointer"
                            : "cursor-pointer underline decoration-dotted underline-offset-2"
                        } ${checked ? "line-through opacity-70" : ""}`}
                      >
                        {hint}
                      </button>
                    ) : (
                      <span className={checked ? "line-through opacity-70" : ""}>{hint}</span>
                    )}
                  </>
                )}
              </div>
            </li>
          );
        })}
      </ul>

      {/* Completion CTA */}
      {allVerified && onReadyForDrill && (
        <div className="mt-4 flex justify-end">
          <button
            type="button"
            onClick={onReadyForDrill}
            className="btn-gold inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold cursor-pointer"
          >
            <Sparkles className="h-3.5 w-3.5" />
            <span>All checks passed — Jump to Drill</span>
          </button>
        </div>
      )}
    </section>
  );
}
