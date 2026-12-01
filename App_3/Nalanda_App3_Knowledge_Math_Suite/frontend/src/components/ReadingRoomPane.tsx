import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  AlertTriangle,
  BookMarked,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  ChevronUp,
  FileText,
  Layers,
  ShieldCheck,
  Sparkles,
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
import { normalizeStudyPack, slugifyHeading } from "../utils/studyPackParser";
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
  focusedProgressiveMode: boolean;
}

interface ParsedAccordionChapter {
  id: string;
  index: number;
  headingText: string;
  rawHeadingLine: string;
  bodyMarkdown: string;
  wordCount: number;
  digestBullets: string[];
}

const READING_PREFS_KEY = "nalanda_reading_prefs_v2";

const DEFAULT_PREFS: ReadingPrefs = {
  fontSize: "md",
  density: "comfortable",
  surface: "obsidian",
  tocOpen: false,
  focusedProgressiveMode: true,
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
    const focusedProgressiveMode =
      typeof record.focusedProgressiveMode === "boolean"
        ? record.focusedProgressiveMode
        : DEFAULT_PREFS.focusedProgressiveMode;
    return { fontSize, density, surface, tocOpen, focusedProgressiveMode };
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

function extractThreeBulletExecutiveDigest(headingText: string, bodyMd: string): string[] {
  const cleanedLines = bodyMd
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/<details[\s\S]*?<\/details>/gi, " ")
    .split(/\r?\n/)
    .map((l) =>
      l
        .replace(/^>\s*\[!(?:EXECUTIVE-DIGEST|FIRST-PRINCIPLES|POST-MORTEM)\]\s*/i, "")
        .replace(/^>\s*/, "")
        .replace(/^[-*+]\s+/, "")
        .replace(/^\d+[.)]\s+/, "")
        .replace(/\*\*([^*]+)\*\*/g, "$1")
        .trim(),
    )
    .filter((l) => l.length >= 28 && !l.startsWith("|") && !l.startsWith("#") && !l.startsWith("$$"));

  const bullets: string[] = [];
  for (const line of cleanedLines) {
    const sentences = line
      .split(/(?<=[.!?])\s+/)
      .map((s) => s.trim())
      .filter((s) => s.length >= 24);
    for (const s of sentences) {
      const clipped = s.length > 175 ? `${s.slice(0, 172)}…` : s;
      if (!bullets.includes(clipped)) {
        bullets.push(clipped);
      }
      if (bullets.length >= 3) break;
    }
    if (bullets.length >= 3) break;
  }

  if (bullets.length < 3) {
    const fallbacks = [
      `Core Focus: Establishes the formal architecture and primary invariants for ${headingText}.`,
      "70/30 Synthesis: Links canonical textbook axioms directly to boundary conditions and empirical collision tests.",
      "Closed-Book Action: Expand the chapter below to inspect step-by-step derivations, tables, and self-check proofs.",
    ];
    for (const fb of fallbacks) {
      if (bullets.length >= 3) break;
      bullets.push(fb);
    }
  }
  return bullets.slice(0, 3);
}

function parseMarkdownIntoAccordionChapters(md: string): {
  preamble: string;
  chapters: ParsedAccordionChapter[];
} {
  if (!md || !md.trim()) {
    return { preamble: "", chapters: [] };
  }
  const lines = md.split(/\r?\n/);
  const preambleLines: string[] = [];
  const rawChapters: Array<{ headingText: string; rawHeadingLine: string; lines: string[] }> = [];
  let inFence = false;
  let current: { headingText: string; rawHeadingLine: string; lines: string[] } | null = null;

  for (const line of lines) {
    if (/^\s*```/.test(line)) {
      inFence = !inFence;
    }
    if (!inFence) {
      const h2Match = line.match(/^##\s+(.+?)\s*#*$/);
      if (h2Match) {
        if (current) {
          rawChapters.push(current);
        }
        current = {
          headingText: h2Match[1].trim(),
          rawHeadingLine: line,
          lines: [],
        };
        continue;
      }
    }
    if (current) {
      current.lines.push(line);
    } else {
      preambleLines.push(line);
    }
  }
  if (current) {
    rawChapters.push(current);
  }

  const slugCounts = new Map<string, number>();
  const chapters: ParsedAccordionChapter[] = rawChapters.map((ch, idx) => {
    const baseSlug = slugifyHeading(ch.headingText);
    const seen = slugCounts.get(baseSlug) ?? 0;
    slugCounts.set(baseSlug, seen + 1);
    const id = seen === 0 ? baseSlug : `${baseSlug}-${seen + 1}`;
    const bodyMarkdown = ch.lines.join("\n").trim();
    const wordCount = bodyMarkdown ? bodyMarkdown.split(/\s+/).filter(Boolean).length : 0;
    return {
      id,
      index: idx + 1,
      headingText: ch.headingText,
      rawHeadingLine: ch.rawHeadingLine,
      bodyMarkdown,
      wordCount,
      digestBullets: extractThreeBulletExecutiveDigest(ch.headingText, bodyMarkdown),
    };
  });

  return {
    preamble: preambleLines.join("\n").trim(),
    chapters,
  };
}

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
          : "border-[#E5B84B]/18 bg-[#090A0F]/95"
      }`}
    >
      <div className="mb-1.5 flex items-center justify-between gap-2 text-[11px] font-medium">
        <span
          className={`inline-flex items-center gap-1.5 ${
            isParchment ? "text-[#78591c]" : "text-[#E5B84B]"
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
              isParchment ? "text-[#926812]" : "text-[#E5B84B]"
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

  const parsedAccordion = useMemo(
    () => parseMarkdownIntoAccordionChapters(briefMarkdown),
    [briefMarkdown],
  );

  const [expandedChapters, setExpandedChapters] = useState<Record<string, boolean>>({});

  // Default chapter 1 open in Focused Progressive Mode so the reader starts focused without visual wall-of-text
  useEffect(() => {
    if (parsedAccordion.chapters.length === 0) return;
    setExpandedChapters((prev) => {
      if (Object.keys(prev).length > 0) return prev;
      const initial: Record<string, boolean> = {};
      parsedAccordion.chapters.forEach((ch, idx) => {
        initial[ch.id] = idx === 0;
      });
      return initial;
    });
  }, [parsedAccordion.chapters]);

  const toggleChapter = useCallback((chapterId: string) => {
    setExpandedChapters((prev) => ({
      ...prev,
      [chapterId]: !prev[chapterId],
    }));
  }, []);

  const setAllChaptersExpanded = useCallback(
    (open: boolean) => {
      const next: Record<string, boolean> = {};
      for (const ch of parsedAccordion.chapters) {
        next[ch.id] = open;
      }
      setExpandedChapters(next);
    },
    [parsedAccordion.chapters],
  );

  // Scroll-progress tracker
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
  }, [briefMarkdown, prefs.fontSize, prefs.density, prefs.focusedProgressiveMode, expandedChapters, isExpanded]);

  const scrollToHeading = useCallback(
    (id: string) => {
      if (!id) return;
      // Ensure matching accordion chapter is expanded if in Focused Progressive Mode
      const matchingChapter = parsedAccordion.chapters.find((c) => c.id === id);
      if (matchingChapter) {
        setExpandedChapters((prev) => ({ ...prev, [matchingChapter.id]: true }));
      }

      window.setTimeout(() => {
        const container = scrollContainerRef.current;
        const proseEl = proseRef.current;
        if (!container || !proseEl) return;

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
      }, 40);
    },
    [parsedAccordion.chapters],
  );

  // External jump-to-heading support (e.g., from 4-step Socratic Hint Ladder)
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
          <span>70/30 Quality Gate Passed · {qg.word_count.toLocaleString()}w</span>
        </span>
      );
    }
    return (
      <span
        className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
          isParchment
            ? "border border-[#d6c7a9] bg-[#f0e6d2] text-[#78591c]"
            : "border border-[#E5B84B]/28 bg-[#E5B84B]/10 text-[#E5B84B]"
        }`}
      >
        <ShieldCheck className="h-3.5 w-3.5 shrink-0" />
        <span>
          70/30 Synthesis · {qg.section_count} chapters · {qg.word_count.toLocaleString()}w
        </span>
      </span>
    );
  };

  return (
    <section
      className={`relative flex h-full min-w-0 flex-col overflow-hidden rounded-2xl border transition-colors ${
        isParchment
          ? "reading-surface-parchment border-[#d9ccb2] bg-[#faf6ee] text-[#1c1917]"
          : "glass border-white/10 bg-[#090A0F]/95 text-[#F5F5F7]"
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

      {/* Sticky Scroll-Progress Bar + Focused Progressive Mode Control Strip */}
      <div className="no-print print:hidden shrink-0">
        <div className="h-1 w-full bg-white/[0.06]">
          <div
            className="h-1 bg-[#E5B84B] transition-[width] duration-150"
            style={{ width: `${scrollProgress}%` }}
          />
        </div>
        <div
          className={`flex flex-wrap items-center justify-between gap-2 border-b px-3.5 py-2 text-[11px] ${
            isParchment
              ? "border-[#e2d6be] bg-[#f4ede0]/85 text-[#57534e]"
              : "border-white/10 bg-[#0D0F17]/90 text-[#F5F5F7]/70"
          }`}
        >
          <div className="flex min-w-0 items-center gap-1.5">
            <span className="shrink-0 font-semibold text-[#E5B84B]">Apple Reading Room</span>
            {activeHeading && (
              <>
                <ChevronRight className="h-3 w-3 shrink-0 opacity-50" />
                <span
                  className={`truncate font-medium ${
                    isParchment ? "text-[#1c1917]" : "text-[#F5F5F7]"
                  }`}
                  title={activeHeading.text}
                >
                  {activeHeading.text}
                </span>
              </>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {/* Focused Progressive Mode Toggle */}
            <button
              type="button"
              onClick={() =>
                updatePrefs({ focusedProgressiveMode: !prefs.focusedProgressiveMode })
              }
              aria-pressed={prefs.focusedProgressiveMode}
              className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[11px] font-semibold transition cursor-pointer ${
                prefs.focusedProgressiveMode
                  ? "border-[#E5B84B]/50 bg-[#E5B84B]/18 text-[#E5B84B]"
                  : "border-white/15 bg-white/[0.04] text-[#F5F5F7]/75 hover:text-[#F5F5F7]"
              }`}
              title="Toggle Focused Progressive Mode (Apple-style collapsible accordion chapters with 3-bullet Executive Digests)"
            >
              <Layers className="h-3 w-3" />
              <span>
                {prefs.focusedProgressiveMode
                  ? "Focused Progressive Mode: ON"
                  : "Focused Progressive Mode: OFF"}
              </span>
            </button>

            {prefs.focusedProgressiveMode && parsedAccordion.chapters.length > 1 && (
              <div className="inline-flex items-center gap-1">
                <button
                  type="button"
                  onClick={() => setAllChaptersExpanded(true)}
                  className="rounded-md border border-white/10 bg-white/[0.04] px-2 py-0.5 text-[10.5px] text-[#F5F5F7]/80 hover:border-[#E5B84B]/35 hover:text-[#E5B84B] cursor-pointer"
                >
                  Expand All
                </button>
                <button
                  type="button"
                  onClick={() => setAllChaptersExpanded(false)}
                  className="rounded-md border border-white/10 bg-white/[0.04] px-2 py-0.5 text-[10.5px] text-[#F5F5F7]/80 hover:border-[#E5B84B]/35 hover:text-[#E5B84B] cursor-pointer"
                >
                  Collapse All
                </button>
              </div>
            )}

            <span className="shrink-0 stat-number opacity-80">
              {normalized.readTimeMinutes} min read · {Math.round(scrollProgress)}%
            </span>
          </div>
        </div>
      </div>

      {/* Isolated Scratchpad Drawer */}
      {scratchpadOpen && <ScratchpadDrawer sessionId={sessionId} surface={prefs.surface} />}

      {/* Main Split Body: Docked/Overlay TOC + Scrollable Manual */}
      <div className="relative flex min-h-0 flex-1 overflow-hidden">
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
          <div className="mx-auto max-w-[78ch] min-w-0">
            {/* Quality Gate Status & Pack Manifest Summary */}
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
                        : "border-white/15 bg-white/[0.04] text-[#F5F5F7]/85 hover:border-[#E5B84B]/45 hover:text-[#E5B84B]"
                    }`}
                  >
                    <BookMarked className="h-3 w-3 text-[#E5B84B]" />
                    <span>
                      {normalized.citations.length} Grounded Sources
                      {bookRagCount > 0 && webCount > 0
                        ? ` (70% Canonical: ${bookRagCount} · 30% Delta-RAG: ${webCount})`
                        : bookRagCount > 0
                          ? " (Canonical Corpus)"
                          : webCount > 0
                            ? " (Live Delta-RAG)"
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
                      : "border-[#E5B84B]/20 bg-[#E5B84B]/[0.05]"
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
                        isParchment ? "text-[#78591c]" : "text-[#E5B84B]"
                      }`}
                    >
                      <FileText className="h-3.5 w-3.5 shrink-0" />
                      <span>Executive Knowledge Pack Manifest</span>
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
                          : "border-[#E5B84B]/12 text-[#F5F5F7]/82"
                      }`}
                    >
                      {normalized.packManifest}
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Body: Focused Progressive Mode (Apple Accordion Chapters with 3-bullet Executive Digest) OR Full Linear Stream */}
            {briefMarkdown ? (
              <div ref={proseRef} className="min-w-0">
                {prefs.focusedProgressiveMode && parsedAccordion.chapters.length > 0 ? (
                  <div className="space-y-4">
                    {parsedAccordion.preamble && (
                      <div className="mb-3">
                        <MarkdownMath
                          content={parsedAccordion.preamble}
                          enableHeadingIds
                          className={proseClassName}
                        />
                      </div>
                    )}

                    {parsedAccordion.chapters.map((ch) => {
                      const isOpen = Boolean(expandedChapters[ch.id]);
                      return (
                        <div
                          key={ch.id}
                          id={ch.id}
                          className={`apple-accordion-chapter transition-all ${
                            isParchment
                              ? "border-[#d6c7a9] bg-white/85"
                              : "border-white/12 bg-white/[0.025]"
                          }`}
                        >
                          {/* Accordion Header + 3-Bullet Executive Digest Always Scannable */}
                          <div className="p-4 sm:p-5">
                            <div className="flex flex-wrap items-center justify-between gap-2">
                              <button
                                type="button"
                                onClick={() => toggleChapter(ch.id)}
                                aria-expanded={isOpen}
                                className="flex min-w-0 flex-1 items-center gap-2.5 text-left cursor-pointer"
                              >
                                <span className="grid h-6 w-6 shrink-0 place-items-center rounded-lg border border-[#E5B84B]/35 bg-[#E5B84B]/12 text-xs font-bold text-[#E5B84B]">
                                  {ch.index}
                                </span>
                                <h2
                                  className={`truncate text-sm sm:text-base font-semibold tracking-tight ${
                                    isParchment ? "text-[#1c1917]" : "text-[#F5F5F7]"
                                  }`}
                                >
                                  {ch.headingText}
                                </h2>
                              </button>

                              <div className="flex items-center gap-2">
                                <span className="rounded-full border border-white/10 bg-white/[0.04] px-2.5 py-0.5 text-[10.5px] stat-number text-[#F5F5F7]/65">
                                  {ch.wordCount.toLocaleString()} words
                                </span>
                                <button
                                  type="button"
                                  onClick={() => toggleChapter(ch.id)}
                                  className="inline-flex items-center gap-1 rounded-lg border border-[#E5B84B]/30 bg-[#E5B84B]/12 px-2.5 py-1 text-[11px] font-semibold text-[#E5B84B] hover:bg-[#E5B84B]/20 cursor-pointer"
                                >
                                  <span>{isOpen ? "Collapse Proof & Depth" : "Expand Full Chapter"}</span>
                                  {isOpen ? (
                                    <ChevronUp className="h-3.5 w-3.5" />
                                  ) : (
                                    <ChevronDown className="h-3.5 w-3.5" />
                                  )}
                                </button>
                              </div>
                            </div>

                            {/* 3-Bullet Executive Digest at top of every section */}
                            <div className="executive-digest-card mt-3">
                              <div className="mb-1.5 flex items-center gap-1.5 text-[10.5px] font-bold uppercase tracking-wider text-[#E5B84B]">
                                <Sparkles className="h-3 w-3" />
                                <span>Executive Digest · 3-Point Synthesis</span>
                              </div>
                              <ul className="space-y-1 text-xs leading-relaxed text-[#F5F5F7]/85 list-disc pl-4">
                                {ch.digestBullets.map((b, bIdx) => (
                                  <li key={`${ch.id}-digest-${bIdx}`}>{b}</li>
                                ))}
                              </ul>
                            </div>
                          </div>

                          {/* Progressive Disclosure Deep Derivation & Proof Body */}
                          {isOpen && (
                            <div
                              className={`border-t px-4 pb-5 pt-4 sm:px-5 animate-fade-up ${
                                isParchment ? "border-[#e2d6be]" : "border-white/10"
                              }`}
                            >
                              <MarkdownMath
                                content={ch.bodyMarkdown}
                                enableHeadingIds
                                className={proseClassName}
                              />
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                ) : (
                  <MarkdownMath
                    content={briefMarkdown}
                    enableHeadingIds
                    className={proseClassName}
                  />
                )}
              </div>
            ) : (
              <div
                className={`py-14 text-center text-sm ${
                  isParchment ? "text-[#78716c]" : "text-[#F5F5F7]/50"
                }`}
              >
                Knowledge Pack is being prepared...
              </div>
            )}

            {/* Inline Clickable Citations Summary Bar */}
            {normalized.citations.length > 0 && (
              <div
                className={`no-print print:hidden mt-8 flex flex-wrap items-center justify-between gap-2 rounded-xl border px-4 py-3 ${
                  isParchment
                    ? "border-[#d9ccb2] bg-[#f4ede0]"
                    : "border-white/12 bg-white/[0.03]"
                }`}
              >
                <div className="flex items-center gap-2 text-xs">
                  <BookMarked
                    className={`h-4 w-4 shrink-0 ${
                      isParchment ? "text-[#926812]" : "text-[#E5B84B]"
                    }`}
                  />
                  <span className="font-semibold">
                    {normalized.citations.length} Grounded Citation
                    {normalized.citations.length === 1 ? "" : "s"}
                  </span>
                  <span className={isParchment ? "text-[#57534e]" : "text-[#F5F5F7]/60"}>
                    (70% Canonical Theory: {bookRagCount} · 30% Delta-RAG: {webCount})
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
