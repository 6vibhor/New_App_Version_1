import { useEffect, useMemo, useState } from "react";
import { BookMarked, BookOpen, ExternalLink, Globe, ShieldCheck, X } from "lucide-react";
import type { StudyPackCitation } from "../../api/types";

export interface SourceInspectorDrawerProps {
  open: boolean;
  onClose: () => void;
  citations: StudyPackCitation[];
  surface?: "obsidian" | "parchment";
}

type CitationFilter = "all" | "book_rag" | "web";

function getSafeExternalUrl(url?: string): string | null {
  if (!url) return null;
  const trimmed = url.trim();
  if (!trimmed) return null;
  try {
    const parsed = new URL(trimmed);
    if (parsed.protocol === "http:" || parsed.protocol === "https:") {
      return parsed.href;
    }
    return null;
  } catch {
    return null;
  }
}

function isBookRagCitation(c: StudyPackCitation): boolean {
  if (
    c.source_type === "book_rag" ||
    c.source_type === "primary_text" ||
    c.source_type === "curriculum"
  ) {
    return true;
  }
  return !c.url && Boolean(c.book_title || c.page_ref);
}

function isWebCitation(c: StudyPackCitation): boolean {
  if (isBookRagCitation(c)) return false;
  return c.source_type === "open_web" || Boolean(getSafeExternalUrl(c.url));
}

function getCredibilityLabel(c: StudyPackCitation): string {
  if (isBookRagCitation(c)) {
    if (!c.credibility || c.credibility.toLowerCase() === "textbook corpus") {
      return "Textbook RAG";
    }
    return c.credibility;
  }
  return c.credibility || "Web Reference";
}

function getHostDisplay(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./i, "");
  } catch {
    return url;
  }
}

export function SourceInspectorDrawer({
  open,
  onClose,
  citations,
  surface = "obsidian",
}: SourceInspectorDrawerProps) {
  const [filter, setFilter] = useState<CitationFilter>("all");

  useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, onClose]);

  const counts = useMemo(() => {
    let bookRag = 0;
    let web = 0;
    for (const c of citations) {
      if (isBookRagCitation(c)) bookRag += 1;
      else if (isWebCitation(c)) web += 1;
    }
    return { all: citations.length, bookRag, web };
  }, [citations]);

  const filteredCitations = useMemo(() => {
    if (filter === "book_rag") return citations.filter(isBookRagCitation);
    if (filter === "web") return citations.filter(isWebCitation);
    return citations;
  }, [citations, filter]);

  if (!open) return null;

  const isParchment = surface === "parchment";

  const panelCls = isParchment
    ? "bg-[#faf6ee] border-l border-[#d9ccb2] text-[#1c1917]"
    : "bg-[#0a0a14]/98 border-l border-[#e8b84b]/22 text-[#f3efe4]";

  const cardCls = isParchment
    ? "border-[#e2d6be] bg-white/80"
    : "border-[#e8b84b]/14 bg-white/[0.03]";

  const mutedCls = isParchment ? "text-[#57534e]" : "text-[#f3efe4]/55";

  const renderCredibilityBadge = (c: StudyPackCitation) => {
    const label = getCredibilityLabel(c);
    const lower = label.toLowerCase();

    if (lower.includes("high authority")) {
      return (
        <span
          className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold ${
            isParchment
              ? "border border-emerald-300 bg-emerald-50 text-emerald-800"
              : "pill-emerald"
          }`}
        >
          <ShieldCheck className="h-3 w-3 shrink-0" />
          <span>{label}</span>
        </span>
      );
    }

    if (lower.includes("verified reference")) {
      return (
        <span
          className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold ${
            isParchment ? "border border-sky-300 bg-sky-50 text-sky-800" : "pill-blue"
          }`}
        >
          <ShieldCheck className="h-3 w-3 shrink-0" />
          <span>{label}</span>
        </span>
      );
    }

    if (isBookRagCitation(c)) {
      return (
        <span
          className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold ${
            isParchment
              ? "border border-violet-300 bg-violet-50 text-violet-800"
              : "pill-violet"
          }`}
        >
          <BookOpen className="h-3 w-3 shrink-0" />
          <span>{label}</span>
        </span>
      );
    }

    return (
      <span
        className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold ${
          isParchment ? "border border-amber-300 bg-amber-50 text-amber-800" : "pill-amber"
        }`}
      >
        <span>{label}</span>
      </span>
    );
  };

  return (
    <div
      className="no-print print:hidden absolute inset-0 z-30 flex justify-end bg-black/50 backdrop-blur-[2px]"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Source citations inspector"
    >
      <div
        className={`flex h-full w-full max-w-md flex-col shadow-2xl ${panelCls}`}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div
          className={`flex items-center justify-between gap-2 border-b px-4 py-3 ${
            isParchment ? "border-[#d9ccb2]" : "border-[#e8b84b]/15"
          }`}
        >
          <div className="flex items-center gap-2">
            <BookMarked
              className={`h-4 w-4 ${isParchment ? "text-[#926812]" : "text-[#e8b84b]"}`}
            />
            <h3 className="text-sm font-semibold">
              Sources &amp; Citations ({citations.length})
            </h3>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close source inspector"
            className={`rounded-lg p-1.5 transition-colors cursor-pointer ${
              isParchment
                ? "text-[#57534e] hover:bg-black/5 hover:text-[#1c1917]"
                : "text-[#f3efe4]/60 hover:bg-white/10 hover:text-[#f3efe4]"
            }`}
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Filter tabs */}
        <div
          className={`flex items-center gap-1.5 border-b px-4 py-2 ${
            isParchment ? "border-[#d9ccb2]" : "border-[#e8b84b]/12"
          }`}
        >
          {(
            [
              { id: "all", label: `All (${counts.all})` },
              { id: "book_rag", label: `Textbook RAG (${counts.bookRag})` },
              { id: "web", label: `Web (${counts.web})` },
            ] as const
          ).map((tab) => {
            const active = filter === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setFilter(tab.id)}
                className={`rounded-full px-2.5 py-1 text-[11px] font-medium transition-colors cursor-pointer ${
                  active
                    ? isParchment
                      ? "bg-[#926812] text-white"
                      : "bg-[#e8b84b]/20 text-[#f6dfa0] border border-[#e8b84b]/40"
                    : isParchment
                      ? "bg-black/[0.04] text-[#44403c] hover:bg-black/[0.08]"
                      : "bg-white/[0.04] text-[#f3efe4]/70 hover:bg-white/[0.08]"
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </div>

        {/* Citation list */}
        <div className="flex-1 overflow-y-auto p-4 space-y-2.5">
          {filteredCitations.length === 0 ? (
            <div className={`py-10 text-center text-xs ${mutedCls}`}>
              {citations.length === 0
                ? "No citations attached to this study pack yet."
                : "No citations match this filter."}
            </div>
          ) : (
            filteredCitations.map((citation, idx) => {
              const key = citation.id || `${citation.url || citation.label}-${idx}`;
              const bookRag = isBookRagCitation(citation);
              const safeUrl = getSafeExternalUrl(citation.url);

              return (
                <article key={key} className={`rounded-xl border p-3 space-y-2 ${cardCls}`}>
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex min-w-0 items-center gap-2">
                      <span
                        className={`inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-md text-[10px] font-semibold stat-number ${
                          isParchment
                            ? "bg-[#e8d9b8] text-[#78591c]"
                            : "bg-[#e8b84b]/15 text-[#f0c869]"
                        }`}
                      >
                        {idx + 1}
                      </span>
                      {bookRag ? (
                        <BookOpen
                          className={`h-3.5 w-3.5 shrink-0 ${
                            isParchment ? "text-violet-700" : "text-[#cfc8ff]"
                          }`}
                        />
                      ) : (
                        <Globe
                          className={`h-3.5 w-3.5 shrink-0 ${
                            isParchment ? "text-sky-700" : "text-[#7dd3fc]"
                          }`}
                        />
                      )}
                      <span className="truncate text-xs font-semibold">
                        {citation.book_title || citation.label}
                      </span>
                    </div>
                    <div className="shrink-0">{renderCredibilityBadge(citation)}</div>
                  </div>

                  {/* Book page ref or clickable external URL */}
                  {bookRag && citation.page_ref && (
                    <div className={`flex items-center gap-1.5 text-[11px] ${mutedCls}`}>
                      <span className="font-medium">Reference:</span>
                      <span
                        className={`rounded px-1.5 py-0.5 font-mono text-[10.5px] ${
                          isParchment
                            ? "bg-black/[0.05] text-[#292524]"
                            : "bg-white/[0.06] text-[#f6dfa0]"
                        }`}
                      >
                        {citation.page_ref}
                      </span>
                    </div>
                  )}

                  {safeUrl && (
                    <a
                      href={safeUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className={`inline-flex max-w-full items-center gap-1.5 text-[11.5px] font-medium hover:underline ${
                        isParchment ? "text-[#926812]" : "text-[#e8b84b]"
                      }`}
                    >
                      <span className="truncate">{getHostDisplay(safeUrl)}</span>
                      <ExternalLink className="h-3 w-3 shrink-0" />
                    </a>
                  )}

                  {citation.excerpt && (
                    <blockquote
                      className={`rounded-lg border-l-2 px-2.5 py-1.5 text-[11.5px] leading-relaxed ${
                        isParchment
                          ? "border-[#926812]/50 bg-[#f4ede0] text-[#44403c]"
                          : "border-[#e8b84b]/40 bg-white/[0.03] text-[#f3efe4]/75"
                      }`}
                    >
                      {citation.excerpt}
                    </blockquote>
                  )}
                </article>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
}
