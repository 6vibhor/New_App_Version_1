import { AlertTriangle, CheckCircle2, Clock, Hash, ShieldCheck, X } from "lucide-react";
import type { StudyPackQualityGate } from "../../api/types";
import type { StudyPackHeading } from "../../utils/studyPackParser";

export interface ReadingTocSidebarProps {
  headings: StudyPackHeading[];
  activeHeadingId: string | null;
  onSelectHeading: (id: string) => void;
  wordCount: number;
  readTimeMinutes: number;
  qualityGate?: (StudyPackQualityGate & { source: "backend" | "local" }) | null;
  surface?: "obsidian" | "parchment";
  onClose?: () => void;
  className?: string;
}

export function ReadingTocSidebar({
  headings,
  activeHeadingId,
  onSelectHeading,
  wordCount,
  readTimeMinutes,
  qualityGate,
  surface = "obsidian",
  onClose,
  className = "",
}: ReadingTocSidebarProps) {
  const isParchment = surface === "parchment";

  const containerCls = isParchment
    ? "bg-[#f4ede0] border-[#d9ccb2] text-[#292524]"
    : "bg-[#0a0a14]/95 border-[#e8b84b]/15 text-[#f3efe4]";

  const mutedCls = isParchment ? "text-[#57534e]" : "text-[#f3efe4]/55";
  const dividerCls = isParchment ? "border-[#d9ccb2]" : "border-[#e8b84b]/12";

  const renderQualityBadge = () => {
    if (!qualityGate) return null;
    if (qualityGate.is_fallback) {
      return (
        <span
          className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold ${
            isParchment
              ? "border border-amber-400/60 bg-amber-100 text-amber-900"
              : "pill-amber"
          }`}
          title="Fallback study pack generated without full expansion"
        >
          <AlertTriangle className="h-3 w-3 shrink-0" />
          <span>Fallback Pack</span>
        </span>
      );
    }
    if (qualityGate.source === "backend" && qualityGate.passed) {
      return (
        <span
          className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold ${
            isParchment
              ? "border border-emerald-400/60 bg-emerald-100 text-emerald-900"
              : "pill-emerald"
          }`}
          title="Backend quality gate passed"
        >
          <CheckCircle2 className="h-3 w-3 shrink-0" />
          <span>Quality Gate Passed</span>
        </span>
      );
    }
    if (qualityGate.source === "backend" && !qualityGate.passed) {
      return (
        <span
          className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold ${
            isParchment
              ? "border border-amber-400/60 bg-amber-100 text-amber-900"
              : "pill-amber"
          }`}
          title="Backend quality gate did not pass"
        >
          <AlertTriangle className="h-3 w-3 shrink-0" />
          <span>Quality Gate Flagged</span>
        </span>
      );
    }
    return (
      <span
        className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold ${
          isParchment
            ? "border border-stone-300 bg-stone-200/70 text-stone-700"
            : "border border-[#e8b84b]/20 bg-[#e8b84b]/10 text-[#f0c869]"
        }`}
        title="Computed from local markdown metrics"
      >
        <ShieldCheck className="h-3 w-3 shrink-0" />
        <span>Local · {qualityGate.section_count} sections</span>
      </span>
    );
  };

  return (
    <aside
      aria-label="Table of contents"
      className={`flex h-full flex-col border-r ${containerCls} ${className}`}
    >
      {/* Header */}
      <div className={`flex items-center justify-between gap-2 border-b px-3.5 py-2.5 ${dividerCls}`}>
        <span
          className={`text-[11px] font-semibold uppercase tracking-[0.12em] ${
            isParchment ? "text-[#78591c]" : "text-[#e8b84b]"
          }`}
        >
          Contents
        </span>
        {onClose && (
          <button
            type="button"
            onClick={onClose}
            aria-label="Close table of contents"
            className={`rounded-md p-1 transition-colors cursor-pointer ${
              isParchment
                ? "text-[#57534e] hover:bg-black/5 hover:text-[#1c1917]"
                : "text-[#f3efe4]/60 hover:bg-white/10 hover:text-[#f3efe4]"
            }`}
          >
            <X className="h-3.5 w-3.5" />
          </button>
        )}
      </div>

      {/* Stats & Quality Gate */}
      <div className={`space-y-2 border-b px-3.5 py-2.5 ${dividerCls}`}>
        <div className={`flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] ${mutedCls}`}>
          <span className="inline-flex items-center gap-1 stat-number">
            <Hash className="h-3 w-3 opacity-70" />
            {wordCount.toLocaleString()}w
          </span>
          <span className="inline-flex items-center gap-1 stat-number">
            <Clock className="h-3 w-3 opacity-70" />
            {readTimeMinutes} min read
          </span>
        </div>
        {qualityGate && <div className="flex flex-wrap gap-1">{renderQualityBadge()}</div>}
      </div>

      {/* Heading List */}
      <nav className="flex-1 overflow-y-auto px-2 py-2.5">
        {headings.length === 0 ? (
          <p className={`px-2 py-4 text-xs ${mutedCls}`}>No section headings detected.</p>
        ) : (
          <ul className="space-y-0.5">
            {headings.map((heading) => {
              const isActive = activeHeadingId === heading.id;
              const isSub = heading.level === 3;

              let itemCls: string;
              if (isActive) {
                itemCls = isParchment
                  ? "border-l-2 border-[#926812] bg-[#e8d9b8]/60 text-[#1c1917] font-semibold"
                  : "border-l-2 border-[#e8b84b] bg-[#e8b84b]/12 text-[#f6dfa0] font-semibold";
              } else {
                itemCls = isParchment
                  ? "border-l-2 border-transparent text-[#44403c] hover:bg-black/[0.04] hover:text-[#1c1917]"
                  : "border-l-2 border-transparent text-[#f3efe4]/72 hover:bg-white/[0.05] hover:text-[#f3efe4]";
              }

              return (
                <li key={heading.id}>
                  <button
                    type="button"
                    onClick={() => onSelectHeading(heading.id)}
                    title={heading.text}
                    aria-current={isActive ? "location" : undefined}
                    className={`w-full rounded-r-md py-1.5 pr-2.5 text-left leading-snug transition-colors cursor-pointer ${
                      isSub ? "pl-5 text-[11.5px]" : "pl-2.5 text-xs"
                    } ${itemCls}`}
                  >
                    <span className="line-clamp-2">{heading.text}</span>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </nav>
    </aside>
  );
}
