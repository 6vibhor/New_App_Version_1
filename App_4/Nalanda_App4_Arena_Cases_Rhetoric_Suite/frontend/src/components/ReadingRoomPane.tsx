import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  AlertTriangle,
  BookMarked,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  ChevronUp,
  FileText,
  ShieldCheck,
  StickyNote,
} from "lucide-react";
import type {
  StudyPackCitation,
  StudyPackMeta,
  StudyPackQualityGate,
} from "../api/types";
import { useSessionLocalStorage } from "../hooks/useSessionLocalStorage";
import {
  downloadStudyPackHtml,
  downloadStudyPackMarkdown,
  printStudyPack,
} from "../utils/exportStudyPack";
import { normalizeStudyPack } from "../utils/studyPackParser";
import { MarkdownMath } from "./MarkdownMath";
import { MasteryChecklistWidget } from "./reading-room/MasteryChecklistWidget";
import { ReadingTocSidebar } from "./reading-room/ReadingTocSidebar";
import {
  ReadingToolbar,
  type ReadingDensity,
  type ReadingFontSize,
  type ReadingSurface,
} from "./reading-room/ReadingToolbar";
import { SourceInspectorDrawer } from "./reading-room/SourceInspectorDrawer";

export interface ReadingRoomPaneProps {
  sessionId?: string;
  title: string;
  briefMarkdown: string;
  briefVaultRelPath?: string;
  unitId?: string | null;
  trackLabel?: string;
  studyPack?: StudyPackMeta | null;
  packManifest?: string | null;
  qualityGate?: StudyPackQualityGate | null;
  citations?: StudyPackCitation[];
  onToggleExpand?: () => void;
  isExpanded?: boolean;
  onReadyForDrill?: () => void;
  jumpToHeadingId?: string | null;
  className?: string;
}

interface ReadingPrefs {
  fontSize: ReadingFontSize;
  density: ReadingDensity;
  surface: ReadingSurface;
  tocOpen: boolean;
}

const READING_PREFS_KEY = "nalanda_reading_prefs_v1";

const DEFAULT_PREFS: ReadingPrefs = {
  fontSize: "md",
  density: "comfortable",
  surface: "obsidian",
  tocOpen: false,
};

function loadReadingPrefs(): ReadingPrefs {
  try {
    const raw = window.localStorage.getItem(READING_PREFS_KEY);
    if (!raw) return DEFAULT_PREFS;
    const parsed: unknown = JSON.parse(raw);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
      return DEFAULT_PREFS;
    }
    const record = parsed as Record<string, unknown>;
    const fontSize: ReadingFontSize =
      record.fontSize === "sm" || record.fontSize === "md" || record.fontSize === "lg"
        ? record.fontSize
        : DEFAULT_PREFS.fontSize;
    const density: ReadingDensity =
      record.density === "compact" ||
      record.density === "comfortable" ||
      record.density === "spacious"
        ? record.density
        : DEFAULT_PREFS.density;
    const surface: ReadingSurface =
      record.surface === "obsidian" || record.surface === "parchment"
        ? record.surface
        : DEFAULT_PREFS.surface;
    const tocOpen =
      typeof record.tocOpen === "boolean" ? record.tocOpen : DEFAULT_PREFS.tocOpen;
    return { fontSize, density, surface, tocOpen };
  } catch {
    return DEFAULT_PREFS;
  }
}

function saveReadingPrefs(prefs: ReadingPrefs): void {
  try {
    window.localStorage.setItem(READING_PREFS_KEY, JSON.stringify(prefs));
  } catch {
    // Ignore storage quota or private-mode errors
  }
}

function getScratchpadKey(sessionId?: string): string {
  return sessionId ? `nalanda_scratchpad_${sessionId}` : "";
}

function isBookRagSource(c: StudyPackCitation): boolean {
  if (
    c.source_type === "book_rag" ||
    c.source_type === "primary_text" ||
    c.source_type === "curriculum"
  ) {
    return true;
  }
  return !c.url && Boolean(c.book_title || c.page_ref);
}

function isWebSource(c: StudyPackCitation): boolean {
  if (isBookRagSource(c)) return false;
  return c.source_type === "open_web" || Boolean(c.url);
}

/**
 * Isolated scratchpad drawer so keystrokes never trigger a re-render of
 * ReadingRoomPane or the memoized MarkdownMath tree.
 */
function ScratchpadDrawer({
  sessionId,
  surface,
}: {
  sessionId?: string;
  surface: ReadingSurface;
}) {
  const storageKey = getScratchpadKey(sessionId);
  const [scratchpad, setScratchpad] = useSessionLocalStorage(storageKey, "");
  const isParchment = surface === "parchment";

  return (
    <div
      className={`no-print print:hidden border-b px-4 py-3 ${
        isParchment
          ? "border-[#d9ccb2] bg-[#f4ede0]"
          : "border-[#e8b84b]/18 bg-[#0c0c18]/90"
      }`}
    >
      <div className="mb-1.5 flex items-center justify-between gap-2 text-[11px] font-medium">
        <span
          className={`inline-flex items-center gap-1.5 ${
            isParchment ? "text-[#78591c]" : "text-[#f0c869]"
          }`}
        >
          <StickyNote className="h-3.5 w-3.5" />
          <span>Session Scratchpad (saved locally)</span>
        </span>
        {scratchpad && (
          <button
            type="button"
            onClick={() => setScratchpad("")}
            className={`text-[11px] hover:underline cursor-pointer ${
              isParchment ? "text-[#926812]" : "text-[#e8b84b]"
            }`}
          >
            Clear
          </button>
        )}
      </div>
      <textarea
        value={scratchpad}
        onChange={(e) => setScratchpad(e.target.value)}
        rows={4}
        placeholder="Jot down definitions, counterexamples, or derivations while reading..."
        className={`w-full rounded-xl border p-2.5 text-xs focus:outline-none ${
          isParchment
            ? "border-[#d6c7a9] bg-white text-[#1c1917] placeholder:text-[#78716c] focus:border-[#926812]"
            : "glass-input"
        }`}
      />
    </div>
  );
}

const FONT_SIZE_CLASSES: Record<ReadingFontSize, string> = {
  sm: "[&_p]:!text-[13.5px] [&_li]:!text-[13.5px] [&_table]:!text-[12.5px]",
  md: "[&_p]:!text-[15px] [&_li]:!text-[15px] [&_table]:!text-[13.5px]",
  lg: "[&_p]:!text-[17px] [&_li]:!text-[17px] [&_table]:!text-[15px]",
};

const DENSITY_CLASSES: Record<ReadingDensity, string> = {
  compact:
    "[&_p]:!leading-[1.52] [&_p]:!mb-2 [&_li]:!leading-[1.48] [&_li]:!mb-1 [&_h2]:!mt-4 [&_h3]:!mt-3",
  comfortable:
    "[&_p]:!leading-[1.72] [&_p]:!mb-3 [&_li]:!leading-[1.65] [&_li]:!mb-1.5 [&_h2]:!mt-6 [&_h3]:!mt-4",
  spacious:
    "[&_p]:!leading-[1.92] [&_p]:!mb-4 [&_li]:!leading-[1.82] [&_li]:!mb-2 [&_h2]:!mt-8 [&_h3]:!mt-5",
};

const PARCHMENT_PROSE_OVERRIDES =
  "[&_h1]:!text-[#1c1917] [&_h2]:!text-[#78591c] [&_h2]:!border-[#d9ccb2] [&_h3]:!text-[#292524] [&_p]:!text-[#292524] [&_strong]:!text-[#1c1917] [&_ul]:!text-[#292524] [&_ol]:!text-[#292524] [&_blockquote]:!bg-[#f0e6d2] [&_blockquote]:!border-[#926812] [&_blockquote]:!text-[#44403c] [&_code]:!bg-[#ece2ce] [&_code]:!text-[#78591c] [&_pre]:!bg-[#f4ede0] [&_pre]:!border-[#d9ccb2] [&_pre]:!text-[#1c1917] [&_a]:!text-[#926812] [&_th]:!bg-[#ede3ce] [&_th]:!text-[#1c1917] [&_th]:!border-[#d6c7a9] [&_td]:!border-[#d6c7a9] [&_td]:!text-[#292524]";

export function ReadingRoomPane({
  sessionId,
  title,
  briefMarkdown,
  briefVaultRelPath,
  unitId,
  trackLabel,
  studyPack,
  packManifest,
  qualityGate,
  citations,
  onToggleExpand,
  isExpanded = false,
  onReadyForDrill,
  jumpToHeadingId,
  className = "",
}: ReadingRoomPaneProps) {
  const [prefs, setPrefs] = useState<ReadingPrefs>(() => loadReadingPrefs());
  const [scratchpadOpen, setScratchpadOpen] = useState(false);
  const [sourcesOpen, setSourcesOpen] = useState(false);
  const [manifestOpen, setManifestOpen] = useState(false);
  const [activeHeadingId, setActiveHeadingId] = useState<string | null>(null);
  const [scrollProgress, setScrollProgress] = useState(0);

  const scrollContainerRef = useRef<HTMLDivElement | null>(null);
  const proseRef = useRef<HTMLDivElement | null>(null);

  const updatePrefs = useCallback((patch: Partial<ReadingPrefs>) => {
    setPrefs((prev) => {
      const next = { ...prev, ...patch };
      saveReadingPrefs(next);
      return next;
    });
  }, []);

  const normalized = useMemo(
    () =>
      normalizeStudyPack({
        brief_markdown: briefMarkdown,
        title,
        unit_id: unitId,
        study_pack: studyPack,
        pack_manifest: packManifest,
        quality_gate: qualityGate,
        citations,
      }),
    [briefMarkdown, title, unitId, studyPack, packManifest, qualityGate, citations],
  );

  // Scroll-progress tracker (rAF-throttled)
  useEffect(() => {
    const container = scrollContainerRef.current;
    if (!container) return;

    let rafId: number | null = null;
    const handleScroll = () => {
      if (rafId !== null) return;
      rafId = window.requestAnimationFrame(() => {
        rafId = null;
        const maxScroll = container.scrollHeight - container.clientHeight;
        if (maxScroll <= 0) {
          setScrollProgress(0);
        } else {
          const pct = Math.min(100, Math.max(0, (container.scrollTop / maxScroll) * 100));
          setScrollProgress(pct);
        }
      });
    };

    handleScroll();
    container.addEventListener("scroll", handleScroll, { passive: true });
    window.addEventListener("resize", handleScroll, { passive: true });
    return () => {
      container.removeEventListener("scroll", handleScroll);
      window.removeEventListener("resize", handleScroll);
      if (rafId !== null) window.cancelAnimationFrame(rafId);
    };
  }, [briefMarkdown, prefs.fontSize, prefs.density, isExpanded]);

  // IntersectionObserver scroll-spy for H2/H3 headings
  useEffect(() => {
    const container = scrollContainerRef.current;
    const proseEl = proseRef.current;
    if (!container || !proseEl || normalized.headings.length === 0) {
      setActiveHeadingId(null);
      return;
    }

    const headingEls = Array.from(proseEl.querySelectorAll<HTMLElement>("h2[id], h3[id]"));
    if (headingEls.length === 0) {
      setActiveHeadingId(null);
      return;
    }

    setActiveHeadingId((prev) =>
      prev && headingEls.some((el) => el.id === prev) ? prev : headingEls[0].id,
    );

    if (typeof IntersectionObserver === "undefined") return;

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length > 0 && visible[0].target.id) {
          setActiveHeadingId(visible[0].target.id);
        }
      },
      {
        root: container,
        rootMargin: "-8% 0px -75% 0px",
        threshold: [0, 0.1],
      },
    );

    for (const el of headingEls) {
      observer.observe(el);
    }

    return () => observer.disconnect();
  }, [briefMarkdown, normalized.headings]);

  const scrollToHeading = useCallback((id: string) => {
    const container = scrollContainerRef.current;
    const proseEl = proseRef.current;
    if (!container || !proseEl || !id) return;

    let target: HTMLElement | null = null;
    try {
      const escaped =
        typeof CSS !== "undefined" && typeof CSS.escape === "function"
          ? CSS.escape(id)
          : id.replace(/([^\w-])/g, "\\$1");
      target = proseEl.querySelector<HTMLElement>(`#${escaped}`);
    } catch {
      target = null;
    }

    if (!target) {
      const byId = document.getElementById(id);
      if (byId && proseEl.contains(byId)) {
        target = byId;
      }
    }
    if (!target) return;

    const containerRect = container.getBoundingClientRect();
    const targetRect = target.getBoundingClientRect();
    const nextTop = container.scrollTop + (targetRect.top - containerRect.top) - 16;

    container.scrollTo({ top: Math.max(0, nextTop), behavior: "smooth" });
    setActiveHeadingId(id);
  }, []);

  // External jump-to-heading support (e.g., from Math Drill Socratic hints)
  useEffect(() => {
    if (!jumpToHeadingId) return;
    scrollToHeading(jumpToHeadingId);
  }, [jumpToHeadingId, briefMarkdown, scrollToHeading]);

  const handleExportMarkdown = useCallback(() => {
    const scratchpadKey = getScratchpadKey(sessionId);
    let scratchpad = "";
    if (scratchpadKey) {
      try {
        scratchpad = window.localStorage.getItem(scratchpadKey) || "";
      } catch {
        scratchpad = "";
      }
    }
    downloadStudyPackMarkdown({
      title: normalized.title || title,
      unitId,
      sessionId,
      markdown: briefMarkdown,
      scratchpad,
    });
  }, [sessionId, normalized.title, title, unitId, briefMarkdown]);

  const handleExportHtml = useCallback(() => {
    const renderedHtml = proseRef.current?.innerHTML ?? "";
    downloadStudyPackHtml({
      title: normalized.title || title,
      unitId,
      renderedHtml,
      citations: normalized.citations,
    });
  }, [normalized.title, normalized.citations, title, unitId]);

  const handlePrint = useCallback(() => {
    printStudyPack();
  }, []);

  const isParchment = prefs.surface === "parchment";

  const proseClassName = useMemo(() => {
    const parts = [FONT_SIZE_CLASSES[prefs.fontSize], DENSITY_CLASSES[prefs.density]];
    if (isParchment) {
      parts.push(PARCHMENT_PROSE_OVERRIDES);
    }
    return parts.join(" ");
  }, [prefs.fontSize, prefs.density, isParchment]);

  const activeHeading = useMemo(
    () => normalized.headings.find((h) => h.id === activeHeadingId) ?? null,
    [normalized.headings, activeHeadingId],
  );

  const { bookRagCount, webCount } = useMemo(() => {
    let bookRag = 0;
    let web = 0;
    for (const c of normalized.citations) {
      if (isBookRagSource(c)) {
        bookRag += 1;
      } else if (isWebSource(c)) {
        web += 1;
      }
    }
    return { bookRagCount: bookRag, webCount: web };
  }, [normalized.citations]);

  const renderQualityPill = () => {
    const qg = normalized.qualityGate;
    if (qg.is_fallback) {
      return (
        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
            isParchment
              ? "border border-amber-400 bg-amber-100 text-amber-950"
              : "pill-amber"
          }`}
        >
          <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
          <span>Fallback Pack · {qg.word_count.toLocaleString()}w</span>
        </span>
      );
    }
    if (qg.source === "backend" && qg.passed) {
      return (
        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
            isParchment
              ? "border border-emerald-400 bg-emerald-100 text-emerald-950"
              : "pill-emerald"
          }`}
        >
          <CheckCircle2 className="h-3.5 w-3.5 shrink-0" />
          <span>Quality Gate Passed · {qg.word_count.toLocaleString()}w</span>
        </span>
      );
    }
    if (qg.source === "backend" && !qg.passed) {
      return (
        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
            isParchment
              ? "border border-amber-400 bg-amber-100 text-amber-950"
              : "pill-amber"
          }`}
        >
          <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
          <span>Quality Gate Flagged · {qg.word_count.toLocaleString()}w</span>
        </span>
      );
    }
    return (
      <span
        className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
          isParchment
            ? "border border-[#d6c7a9] bg-[#f0e6d2] text-[#78591c]"
            : "border border-[#e8b84b]/22 bg-[#e8b84b]/10 text-[#f0c869]"
        }`}
      >
        <ShieldCheck className="h-3.5 w-3.5 shrink-0" />
        <span>
          Local Metrics · {qg.section_count} sections · {qg.word_count.toLocaleString()}w
        </span>
      </span>
    );
  };

  return (
    <section
      className={`relative flex h-full min-w-0 flex-col overflow-hidden rounded-2xl border transition-colors ${
        isParchment
          ? "reading-surface-parchment border-[#d9ccb2] bg-[#faf6ee] text-[#1c1917]"
          : "glass border-[#e8b84b]/16 bg-[#05050b]/92 text-[#f3efe4]"
      } ${className}`}
    >
      {/* Print-only Document Header */}
      <header className="hidden print:block border-b-2 border-black pb-3 mb-4 text-black">
        <h1 className="text-xl font-bold">{normalized.title || title}</h1>
        <div className="mt-1 flex flex-wrap gap-3 text-xs text-neutral-700">
          {unitId && <span>Unit: {unitId}</span>}
          <span>{normalized.wordCount.toLocaleString()} words</span>
          <span>{normalized.readTimeMinutes} min read</span>
        </div>
      </header>

      {/* Compact Dark-Glass Toolbar */}
      <ReadingToolbar
        title={normalized.title || title}
        unitId={unitId}
        trackLabel={trackLabel}
        tocOpen={prefs.tocOpen}
        hasHeadings={normalized.headings.length > 0}
        onToggleToc={() => updatePrefs({ tocOpen: !prefs.tocOpen })}
        fontSize={prefs.fontSize}
        onChangeFontSize={(fontSize) => updatePrefs({ fontSize })}
        density={prefs.density}
        onChangeDensity={(density) => updatePrefs({ density })}
        surface={prefs.surface}
        onChangeSurface={(surface) => updatePrefs({ surface })}
        scratchpadOpen={scratchpadOpen}
        onToggleScratchpad={() => setScratchpadOpen((v) => !v)}
        citationsCount={normalized.citations.length}
        sourcesOpen={sourcesOpen}
        onToggleSources={() => setSourcesOpen((v) => !v)}
        onExportMarkdown={handleExportMarkdown}
        onExportHtml={handleExportHtml}
        onPrint={handlePrint}
        briefVaultRelPath={briefVaultRelPath}
        onToggleExpand={onToggleExpand}
        isExpanded={isExpanded}
      />

      {/* Sticky Scroll-Progress Bar + Active Section Breadcrumb */}
      <div className="no-print print:hidden shrink-0">
        <div className="h-1 w-full bg-white/[0.06]">
          <div
            className="h-1 bg-[#e8b84b] transition-[width] duration-150"
            style={{ width: `${scrollProgress}%` }}
          />
        </div>
        <div
          className={`flex items-center justify-between gap-2 border-b px-3.5 py-1.5 text-[11px] ${
            isParchment
              ? "border-[#e2d6be] bg-[#f4ede0]/80 text-[#57534e]"
              : "border-[#e8b84b]/10 bg-[#080812]/80 text-[#f3efe4]/60"
          }`}
        >
          <div className="flex min-w-0 items-center gap-1.5">
            <span className="shrink-0 font-medium opacity-75">Reading Room</span>
            {activeHeading && (
              <>
                <ChevronRight className="h-3 w-3 shrink-0 opacity-50" />
                <span
                  className={`truncate font-medium ${
                    isParchment ? "text-[#1c1917]" : "text-[#f6dfa0]"
                  }`}
                  title={activeHeading.text}
                >
                  {activeHeading.text}
                </span>
              </>
            )}
          </div>
          <span className="shrink-0 stat-number opacity-80">
            {normalized.readTimeMinutes} min read · {Math.round(scrollProgress)}%
          </span>
        </div>
      </div>

      {/* Isolated Scratchpad Drawer */}
      {scratchpadOpen && <ScratchpadDrawer sessionId={sessionId} surface={prefs.surface} />}

      {/* Main Split Body: Docked/Overlay TOC + Scrollable Manual */}
      <div className="relative flex min-h-0 flex-1 overflow-hidden">
        {/* Docked TOC Rail on wide viewports (xl+ or lg+ when expanded) */}
        {prefs.tocOpen && normalized.headings.length > 0 && (
          <div
            className={`no-print print:hidden hidden shrink-0 w-56 ${
              isExpanded ? "lg:block" : "xl:block"
            }`}
          >
            <ReadingTocSidebar
              headings={normalized.headings}
              activeHeadingId={activeHeadingId}
              onSelectHeading={scrollToHeading}
              wordCount={normalized.wordCount}
              readTimeMinutes={normalized.readTimeMinutes}
              qualityGate={normalized.qualityGate}
              surface={prefs.surface}
            />
          </div>
        )}

        {/* Overlay TOC Drawer on narrower panes */}
        {prefs.tocOpen && normalized.headings.length > 0 && (
          <div
            className={`no-print print:hidden absolute inset-0 z-20 flex bg-black/45 backdrop-blur-[2px] ${
              isExpanded ? "lg:hidden" : "xl:hidden"
            }`}
            onClick={() => updatePrefs({ tocOpen: false })}
          >
            <div className="h-full w-64 max-w-[82%] shadow-2xl" onClick={(e) => e.stopPropagation()}>
              <ReadingTocSidebar
                headings={normalized.headings}
                activeHeadingId={activeHeadingId}
                onSelectHeading={(id) => {
                  scrollToHeading(id);
                  updatePrefs({ tocOpen: false });
                }}
                wordCount={normalized.wordCount}
                readTimeMinutes={normalized.readTimeMinutes}
                qualityGate={normalized.qualityGate}
                surface={prefs.surface}
                onClose={() => updatePrefs({ tocOpen: false })}
              />
            </div>
          </div>
        )}

        {/* Scrollable Study Pack Content */}
        <div
          ref={scrollContainerRef}
          className="min-w-0 flex-1 overflow-y-auto px-4 py-5 sm:px-6 lg:px-8 print:overflow-visible print:px-0 print:py-0"
        >
          <div className="mx-auto max-w-[76ch] min-w-0">
            {/* Quality Gate Status & Optional Pack Manifest Summary */}
            <div className="no-print print:hidden mb-5 space-y-2.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                {renderQualityPill()}
                {normalized.citations.length > 0 && (
                  <button
                    type="button"
                    onClick={() => setSourcesOpen(true)}
                    className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium transition-colors cursor-pointer ${
                      isParchment
                        ? "border-[#d6c7a9] bg-white/80 text-[#78591c] hover:bg-[#f0e6d2]"
                        : "border-[#e8b84b]/20 bg-white/[0.03] text-[#f3efe4]/80 hover:border-[#e8b84b]/40 hover:text-[#f6dfa0]"
                    }`}
                  >
                    <BookMarked className="h-3 w-3 text-[#e8b84b]" />
                    <span>
                      {normalized.citations.length} sources
                      {bookRagCount > 0 && webCount > 0
                        ? ` (${bookRagCount} textbook · ${webCount} web)`
                        : bookRagCount > 0
                          ? " (Textbook RAG)"
                          : webCount > 0
                            ? " (Web)"
                            : ""}
                    </span>
                  </button>
                )}
              </div>

              {normalized.packManifest && (
                <div
                  className={`rounded-xl border ${
                    isParchment
                      ? "border-[#d9ccb2] bg-[#f4ede0]"
                      : "border-[#e8b84b]/20 bg-[#e8b84b]/[0.05]"
                  }`}
                >
                  <button
                    type="button"
                    onClick={() => setManifestOpen((v) => !v)}
                    aria-expanded={manifestOpen}
                    className="flex w-full items-center justify-between gap-2 px-3.5 py-2.5 text-left text-xs font-semibold cursor-pointer"
                  >
                    <span
                      className={`inline-flex items-center gap-1.5 ${
                        isParchment ? "text-[#78591c]" : "text-[#f6dfa0]"
                      }`}
                    >
                      <FileText className="h-3.5 w-3.5 shrink-0" />
                      <span>Executive Study Pack Manifest</span>
                    </span>
                    {manifestOpen ? (
                      <ChevronUp className="h-3.5 w-3.5 opacity-70" />
                    ) : (
                      <ChevronDown className="h-3.5 w-3.5 opacity-70" />
                    )}
                  </button>
                  {manifestOpen && (
                    <div
                      className={`border-t px-3.5 py-2.5 text-xs leading-relaxed whitespace-pre-wrap ${
                        isParchment
                          ? "border-[#d9ccb2] text-[#44403c]"
                          : "border-[#e8b84b]/12 text-[#f3efe4]/82"
                      }`}
                    >
                      {normalized.packManifest}
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Memoized Markdown + KaTeX Body */}
            {briefMarkdown ? (
              <div ref={proseRef} className="min-w-0">
                <MarkdownMath
                  content={briefMarkdown}
                  enableHeadingIds
                  className={proseClassName}
                />
              </div>
            ) : (
              <div
                className={`py-14 text-center text-sm ${
                  isParchment ? "text-[#78716c]" : "text-[#f3efe4]/50"
                }`}
              >
                Study manual is being prepared...
              </div>
            )}

            {/* Inline Clickable Citations Summary Bar */}
            {normalized.citations.length > 0 && (
              <div
                className={`no-print print:hidden mt-8 flex flex-wrap items-center justify-between gap-2 rounded-xl border px-4 py-3 ${
                  isParchment
                    ? "border-[#d9ccb2] bg-[#f4ede0]"
                    : "border-[#e8b84b]/18 bg-white/[0.03]"
                }`}
              >
                <div className="flex items-center gap-2 text-xs">
                  <BookMarked
                    className={`h-4 w-4 shrink-0 ${
                      isParchment ? "text-[#926812]" : "text-[#e8b84b]"
                    }`}
                  />
                  <span className="font-semibold">
                    {normalized.citations.length} Grounded Citation
                    {normalized.citations.length === 1 ? "" : "s"}
                  </span>
                  <span className={isParchment ? "text-[#57534e]" : "text-[#f3efe4]/55"}>
                    ({bookRagCount} Textbook RAG · {webCount} Web)
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => setSourcesOpen(true)}
                  className={`rounded-lg border px-3 py-1 text-xs font-semibold transition-colors cursor-pointer ${
                    isParchment
                      ? "border-[#926812]/40 bg-white text-[#78591c] hover:bg-[#ede3ce]"
                      : "btn-ghost-gold"
                  }`}
                >
                  Inspect Sources
                </button>
              </div>
            )}

            {/* Interactive Closed-Book Mastery Checklist */}
            {normalized.checklistItems.length > 0 && (
              <MasteryChecklistWidget
                sessionId={sessionId}
                items={normalized.checklistItems}
                onReadyForDrill={onReadyForDrill}
                surface={prefs.surface}
              />
            )}
          </div>
        </div>
      </div>

      {/* Source Inspector Slide-Over Drawer */}
      <SourceInspectorDrawer
        open={sourcesOpen}
        onClose={() => setSourcesOpen(false)}
        citations={normalized.citations}
        surface={prefs.surface}
      />
    </section>
  );
}
