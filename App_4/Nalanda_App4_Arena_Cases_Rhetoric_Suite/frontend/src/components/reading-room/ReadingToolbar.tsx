import {
  BookMarked,
  ExternalLink,
  FileCode2,
  FileText,
  ListTree,
  Maximize2,
  Minimize2,
  Moon,
  PanelLeft,
  Printer,
  StickyNote,
  Sun,
} from "lucide-react";
import { buildObsidianHref } from "../../utils/obsidian";

export type ReadingFontSize = "sm" | "md" | "lg";
export type ReadingDensity = "compact" | "comfortable" | "spacious";
export type ReadingSurface = "obsidian" | "parchment";

export interface ReadingToolbarProps {
  title: string;
  unitId?: string | null;
  trackLabel?: string;
  tocOpen: boolean;
  hasHeadings: boolean;
  onToggleToc: () => void;
  fontSize: ReadingFontSize;
  onChangeFontSize: (size: ReadingFontSize) => void;
  density: ReadingDensity;
  onChangeDensity: (density: ReadingDensity) => void;
  surface: ReadingSurface;
  onChangeSurface: (surface: ReadingSurface) => void;
  scratchpadOpen: boolean;
  onToggleScratchpad: () => void;
  citationsCount: number;
  sourcesOpen: boolean;
  onToggleSources: () => void;
  onExportMarkdown: () => void;
  onExportHtml: () => void;
  onPrint: () => void;
  briefVaultRelPath?: string;
  onToggleExpand?: () => void;
  isExpanded?: boolean;
}

const FONT_OPTIONS: ReadonlyArray<{ value: ReadingFontSize; label: string; title: string }> = [
  { value: "sm", label: "A-", title: "Small font size" },
  { value: "md", label: "A", title: "Medium font size" },
  { value: "lg", label: "A+", title: "Large font size" },
];

const DENSITY_OPTIONS: ReadonlyArray<{ value: ReadingDensity; label: string }> = [
  { value: "compact", label: "Compact" },
  { value: "comfortable", label: "Comfortable" },
  { value: "spacious", label: "Spacious" },
];

export function ReadingToolbar({
  title,
  unitId,
  trackLabel,
  tocOpen,
  hasHeadings,
  onToggleToc,
  fontSize,
  onChangeFontSize,
  density,
  onChangeDensity,
  surface,
  onChangeSurface,
  scratchpadOpen,
  onToggleScratchpad,
  citationsCount,
  sourcesOpen,
  onToggleSources,
  onExportMarkdown,
  onExportHtml,
  onPrint,
  briefVaultRelPath,
  onToggleExpand,
  isExpanded = false,
}: ReadingToolbarProps) {
  const trimmedVaultPath = briefVaultRelPath?.trim();
  const obsidianHref = trimmedVaultPath ? buildObsidianHref(trimmedVaultPath) : undefined;

  const btnBase =
    "inline-flex items-center gap-1 rounded-lg border px-2 py-1 text-[11px] font-medium transition-colors cursor-pointer";
  const btnIdle =
    "border-[#e8b84b]/15 bg-white/[0.03] text-[#f3efe4]/80 hover:border-[#e8b84b]/35 hover:bg-[#e8b84b]/10 hover:text-[#f6dfa0]";
  const btnActive =
    "border-[#e8b84b]/45 bg-[#e8b84b]/16 text-[#f6dfa0]";

  return (
    <header className="no-print print:hidden border-b border-[#e8b84b]/15 bg-[#090912]/90 backdrop-blur-xl px-3 py-2">
      {/* Row 1: Title + TOC + Expand */}
      <div className="flex items-center justify-between gap-2">
        <div className="flex min-w-0 items-center gap-2">
          <button
            type="button"
            onClick={onToggleToc}
            disabled={!hasHeadings}
            title={tocOpen ? "Hide Table of Contents" : "Show Table of Contents"}
            aria-label="Toggle Table of Contents"
            aria-pressed={tocOpen}
            className={`${btnBase} shrink-0 disabled:opacity-40 disabled:cursor-not-allowed ${
              tocOpen ? btnActive : btnIdle
            }`}
          >
            {tocOpen ? <PanelLeft className="h-3.5 w-3.5" /> : <ListTree className="h-3.5 w-3.5" />}
            <span className="hidden sm:inline">TOC</span>
          </button>

          <div className="min-w-0 flex items-center gap-2">
            <h2
              className="truncate text-xs sm:text-sm font-semibold text-[#f6dfa0]"
              title={title}
            >
              {title}
            </h2>
            {unitId && (
              <span className="hidden md:inline-flex shrink-0 rounded-full border border-[#e8b84b]/25 bg-[#e8b84b]/10 px-2 py-0.5 text-[10px] font-semibold text-[#f0c869]">
                {unitId}
              </span>
            )}
            {trackLabel && (
              <span className="hidden xl:inline-flex shrink-0 rounded-full border border-[#8b7fff]/25 bg-[#8b7fff]/12 px-2 py-0.5 text-[10px] font-medium text-[#cfc8ff]">
                {trackLabel}
              </span>
            )}
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-1.5">
          {obsidianHref && (
            <a
              href={obsidianHref}
              title="Open brief in Obsidian vault"
              className={`${btnBase} ${btnIdle}`}
            >
              <ExternalLink className="h-3.5 w-3.5" />
              <span className="hidden md:inline">Obsidian</span>
            </a>
          )}

          {onToggleExpand && (
            <button
              type="button"
              onClick={onToggleExpand}
              title={isExpanded ? "Restore split pane" : "Expand Reading Room"}
              aria-label={isExpanded ? "Restore split pane" : "Expand Reading Room"}
              className={`${btnBase} ${isExpanded ? btnActive : btnIdle}`}
            >
              {isExpanded ? (
                <Minimize2 className="h-3.5 w-3.5" />
              ) : (
                <Maximize2 className="h-3.5 w-3.5" />
              )}
              <span className="hidden sm:inline">{isExpanded ? "Collapse" : "Expand"}</span>
            </button>
          )}
        </div>
      </div>

      {/* Row 2: Ergonomics, Scratchpad, Sources, Export & Print */}
      <div className="mt-2 flex flex-wrap items-center justify-between gap-1.5">
        <div className="flex flex-wrap items-center gap-1.5">
          {/* Font size stepper */}
          <div
            role="group"
            aria-label="Font size"
            className="inline-flex items-center overflow-hidden rounded-lg border border-[#e8b84b]/15 bg-white/[0.02]"
          >
            {FONT_OPTIONS.map((opt) => {
              const active = fontSize === opt.value;
              return (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => onChangeFontSize(opt.value)}
                  title={opt.title}
                  aria-pressed={active}
                  className={`px-2 py-1 text-[11px] font-semibold transition-colors cursor-pointer ${
                    active
                      ? "bg-[#e8b84b]/20 text-[#f6dfa0]"
                      : "text-[#f3efe4]/70 hover:bg-white/[0.06] hover:text-[#f3efe4]"
                  }`}
                >
                  {opt.label}
                </button>
              );
            })}
          </div>

          {/* Density toggle */}
          <div
            role="group"
            aria-label="Reading density"
            className="inline-flex items-center overflow-hidden rounded-lg border border-[#e8b84b]/15 bg-white/[0.02]"
          >
            {DENSITY_OPTIONS.map((opt) => {
              const active = density === opt.value;
              return (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => onChangeDensity(opt.value)}
                  aria-pressed={active}
                  className={`px-2 py-1 text-[11px] font-medium transition-colors cursor-pointer ${
                    active
                      ? "bg-[#e8b84b]/20 text-[#f6dfa0]"
                      : "text-[#f3efe4]/70 hover:bg-white/[0.06] hover:text-[#f3efe4]"
                  }`}
                >
                  {opt.label}
                </button>
              );
            })}
          </div>

          {/* Surface toggle: Obsidian vs Parchment */}
          <button
            type="button"
            onClick={() => onChangeSurface(surface === "obsidian" ? "parchment" : "obsidian")}
            title={
              surface === "obsidian"
                ? "Switch to Parchment warm paper surface"
                : "Switch to Obsidian dark glass surface"
            }
            aria-label="Toggle reading surface"
            aria-pressed={surface === "parchment"}
            className={`${btnBase} ${
              surface === "parchment"
                ? "border-amber-300/60 bg-amber-100/90 text-stone-900 hover:bg-amber-100"
                : btnIdle
            }`}
          >
            {surface === "obsidian" ? (
              <>
                <Moon className="h-3.5 w-3.5 text-[#e8b84b]" />
                <span>Obsidian</span>
              </>
            ) : (
              <>
                <Sun className="h-3.5 w-3.5 text-amber-700" />
                <span>Parchment</span>
              </>
            )}
          </button>
        </div>

        {/* Right utilities: Scratchpad, Sources, Exports, Print */}
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={onToggleScratchpad}
            aria-pressed={scratchpadOpen}
            title="Toggle session scratchpad"
            className={`${btnBase} ${scratchpadOpen ? btnActive : btnIdle}`}
          >
            <StickyNote className="h-3.5 w-3.5" />
            <span>Scratchpad</span>
          </button>

          <button
            type="button"
            onClick={onToggleSources}
            aria-pressed={sourcesOpen}
            title="Inspect textbook and web citations"
            className={`${btnBase} ${sourcesOpen ? btnActive : btnIdle}`}
          >
            <BookMarked className="h-3.5 w-3.5" />
            <span>Sources ({citationsCount})</span>
          </button>

          <div className="inline-flex items-center overflow-hidden rounded-lg border border-[#e8b84b]/15 bg-white/[0.02]">
            <button
              type="button"
              onClick={onExportMarkdown}
              title="Export Study Pack as Markdown (.md)"
              className="inline-flex items-center gap-1 px-2 py-1 text-[11px] font-medium text-[#f3efe4]/75 hover:bg-[#e8b84b]/12 hover:text-[#f6dfa0] transition-colors cursor-pointer"
            >
              <FileText className="h-3.5 w-3.5" />
              <span>.md</span>
            </button>
            <button
              type="button"
              onClick={onExportHtml}
              title="Export Standalone HTML (.html)"
              className="inline-flex items-center gap-1 border-l border-[#e8b84b]/15 px-2 py-1 text-[11px] font-medium text-[#f3efe4]/75 hover:bg-[#e8b84b]/12 hover:text-[#f6dfa0] transition-colors cursor-pointer"
            >
              <FileCode2 className="h-3.5 w-3.5" />
              <span>.html</span>
            </button>
            <button
              type="button"
              onClick={onPrint}
              title="Print Study Pack"
              aria-label="Print Study Pack"
              className="inline-flex items-center gap-1 border-l border-[#e8b84b]/15 px-2 py-1 text-[11px] font-medium text-[#f3efe4]/75 hover:bg-[#e8b84b]/12 hover:text-[#f6dfa0] transition-colors cursor-pointer"
            >
              <Printer className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
