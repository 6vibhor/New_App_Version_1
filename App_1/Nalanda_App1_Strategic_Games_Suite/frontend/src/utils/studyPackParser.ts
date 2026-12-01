import type {
  AnalyticsOverview,
  AttemptRecord,
  ErrorTaxonomyItem,
  MasteryDomainSummary,
  MasteryUnitSummary,
  StudyPackCitation,
  StudyPackMeta,
  StudyPackQualityGate,
} from "../api/types";

export interface StudyPackHeading {
  id: string;
  text: string;
  level: 2 | 3;
}

export interface MasteryChecklistItem {
  id: string;
  text: string;
  sectionTitle: string;
}

export interface NormalizedStudyPack {
  title: string;
  wordCount: number;
  readTimeMinutes: number;
  headings: StudyPackHeading[];
  citations: StudyPackCitation[];
  checklistItems: MasteryChecklistItem[];
  qualityGate: StudyPackQualityGate & { source: "backend" | "local" };
  packManifest: string | null;
}

export interface NormalizedAnalyticsOverview {
  hasTrackingData: boolean;
  totalAttempts: number;
  correctAttempts: number;
  accuracyPct: number;
  avgHintsUsed: number | null;
  avgTimeSpentMs: number | null;
  overallMasteryScore: number | null;
  errorTaxonomy: ErrorTaxonomyItem[];
  byDomain: MasteryDomainSummary[];
  weakSpots: MasteryUnitSummary[];
  recentAttempts: AttemptRecord[];
}

const BARE_LATEX_ENV_RE =
  /\\begin\{(align\*?|equation\*?|gather\*?|pmatrix|bmatrix|vmatrix|matrix|cases)\}[\s\S]*?\\end\{\1\}/g;

function escapeCurrencyInProseLine(line: string): string {
  let out = "";
  let i = 0;

  while (i < line.length) {
    const ch = line[i];
    if (
      ch === "$" &&
      (i === 0 || (line[i - 1] !== "\\" && line[i - 1] !== "$")) &&
      line[i + 1] !== "$"
    ) {
      const rest = line.slice(i + 1);
      const numMatch = rest.match(/^(\d[\d,]*(?:\.\d+)?)([kKmMbBtT]|bn|mn)?(?=[\s,.;:)!?—–/-]|$)/);
      if (numMatch) {
        const numPart = numMatch[1] ?? "";
        const suffixPart = numMatch[2] ?? "";
        const hasCurrencyCue = suffixPart.length > 0 || numPart.includes(",");

        // Look for a matching unescaped single '$' later on the same line
        let nextDollar = -1;
        for (let j = i + 1; j < line.length; j++) {
          if (line[j] === "$" && line[j - 1] !== "\\") {
            nextDollar = j;
            break;
          }
        }

        if (nextDollar === -1) {
          out += "\\$";
          i += 1;
          continue;
        }

        const between = line.slice(i + 1, nextDollar);
        const hasProseWord = !between.includes("\\") && /\s[a-zA-Z]{2,}(?:\s|$)/.test(between);
        const invalidMathClose =
          /[\s,/—–(-]$/.test(between) || /\d/.test(line[nextDollar + 1] ?? "");
        if (hasCurrencyCue || hasProseWord || invalidMathClose) {
          out += "\\$";
          i += 1;
          continue;
        }
      }
    }
    out += ch;
    i += 1;
  }

  return out;
}

function mapOutsideDisplayMath(segment: string, transform: (part: string) => string): string {
  const mathSplit = segment.split(/(\$\$[\s\S]*?\$\$)/g);
  return mathSplit
    .map((part, idx) => (idx % 2 === 1 ? part : transform(part)))
    .join("");
}

function escapeCurrencyOutsideDisplayMath(segment: string): string {
  return mapOutsideDisplayMath(segment, (part) =>
    part
      .split("\n")
      .map((line) => escapeCurrencyInProseLine(line))
      .join("\n"),
  );
}

function normalizeMathInNonCodeSegment(seg: string): string {
  // 1. Convert \[...\] to display math outside existing $$...$$, ignoring \\[6pt] line-break spacing
  let out = mapOutsideDisplayMath(seg, (part) =>
    part.replace(/(?<!\\)\\\[([\s\S]*?)(?<!\\)\\\]/g, (match, inner: string) => {
      const trimmed = inner.trim();
      return trimmed ? `\n\n$$\n${trimmed}\n$$\n\n` : match;
    }),
  );

  // 2. Convert \(...\) to inline math outside $$...$$, ignoring \\( line breaks
  out = mapOutsideDisplayMath(out, (part) =>
    part.replace(/(?<!\\)\\\(([\s\S]*?)(?<!\\)\\\)/g, (match, inner: string) => {
      const trimmed = inner.trim();
      return trimmed ? `$${trimmed}$` : match;
    }),
  );

  // 3. Wrap bare LaTeX environments not already inside $$...$$ or inline $...$
  out = mapOutsideDisplayMath(out, (part) =>
    part
      .split(/((?<!\\)\$[^$\n]+(?<!\\)\$)/g)
      .map((sub, sIdx) =>
        sIdx % 2 === 1
          ? sub
          : sub.replace(BARE_LATEX_ENV_RE, (match) => `\n\n$$\n${match.trim()}\n$$\n\n`),
      )
      .join(""),
  );

  // 4. Escape currency $ outside display and valid inline math
  return escapeCurrencyOutsideDisplayMath(out);
}

/**
 * Normalizes LaTeX delimiters and escapes currency '$' while protecting
 * both fenced code blocks (```...```) and inline code spans (`...`).
 */
export function normalizeMathDelimiters(md: string): string {
  if (!md) return "";
  const fencedParts = md.split(/(```[\s\S]*?```)/g);
  return fencedParts
    .map((fencedSeg, fIdx) => {
      if (fIdx % 2 === 1) return fencedSeg;
      const inlineParts = fencedSeg.split(/(`+[^`\n]+`+)/g);
      return inlineParts
        .map((seg, iIdx) => (iIdx % 2 === 1 ? seg : normalizeMathInNonCodeSegment(seg)))
        .join("");
    })
    .join("");
}

function stripInlineMarkdown(text: string): string {
  return text
    .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/__([^_]+)__/g, "$1")
    .replace(/\*([^*]+)\*/g, "$1")
    .replace(/_([^_]+)_/g, "$1")
    .replace(/\\\(|\\\)/g, "")
    .replace(/\$/g, "")
    .trim();
}

export function slugifyHeading(text: string): string {
  const cleaned = stripInlineMarkdown(text)
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s-]/gu, "")
    .trim()
    .replace(/[\s_-]+/g, "-")
    .replace(/^-+|-+$/g, "");
  return cleaned || "section";
}

export function extractStudyPackHeadings(md: string): StudyPackHeading[] {
  if (!md) return [];
  const headings: StudyPackHeading[] = [];
  const slugCounts = new Map<string, number>();
  let inFence = false;

  for (const line of md.split(/\r?\n/)) {
    if (/^\s*```/.test(line)) {
      inFence = !inFence;
      continue;
    }
    if (inFence) continue;

    const match = line.match(/^(#{2,3})\s+(.+?)\s*#*$/);
    if (!match) continue;

    const hashes = match[1];
    const rawText = match[2];
    const level: 2 | 3 = hashes.length === 2 ? 2 : 3;
    const text = stripInlineMarkdown(rawText);
    const baseSlug = slugifyHeading(text);
    const seen = slugCounts.get(baseSlug) ?? 0;
    slugCounts.set(baseSlug, seen + 1);
    const id = seen === 0 ? baseSlug : `${baseSlug}-${seen + 1}`;

    headings.push({ id, text, level });
  }

  return headings;
}

function stripCodeAndMath(md: string): string {
  return normalizeMathDelimiters(md)
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/`+[^`\n]+`+/g, " ")
    .replace(/\$\$[\s\S]*?\$\$/g, " ")
    .replace(/(?<!\\)\$[^$\n]+(?<!\\)\$/g, " ");
}

function classifyWebCredibility(url: string): string {
  try {
    const host = new URL(url).hostname.replace(/^www\./i, "").toLowerCase();
    if (host.endsWith(".edu") || host.endsWith(".gov") || host === "arxiv.org" || host.endsWith(".arxiv.org")) {
      return "High Authority";
    }
    if (host.endsWith("wikipedia.org") || host.endsWith("reuters.com") || host.endsWith("ft.com")) {
      return "Verified Reference";
    }
    return host || "External";
  } catch {
    return "External";
  }
}

export function extractUnifiedCitations(
  md: string,
  structured?: StudyPackCitation[],
): StudyPackCitation[] {
  const dedup = new Map<string, StudyPackCitation>();

  const addCitation = (item: StudyPackCitation) => {
    const key = item.url ? item.url.trim().toLowerCase() : item.label.trim().toLowerCase();
    if (!key) return;
    const existing = dedup.get(key);
    if (!existing) {
      dedup.set(key, item);
    } else {
      dedup.set(key, {
        ...existing,
        ...item,
        id: existing.id || item.id,
        label: existing.label || item.label,
        credibility: existing.credibility || item.credibility,
        source_type: existing.source_type || item.source_type,
      });
    }
  };

  if (Array.isArray(structured)) {
    for (const item of structured) {
      if (!item || typeof item.label !== "string" || !item.label.trim()) continue;
      addCitation({
        ...item,
        label: item.label.trim(),
        credibility:
          item.credibility ||
          (item.url ? classifyWebCredibility(item.url) : item.source_type === "book_rag" ? "Textbook Corpus" : undefined),
      });
    }
  }

  if (md) {
    const proseOnly = stripCodeAndMath(md);

    // 1. Web markdown links: [Title](https://...) (skip image syntax ![Alt](...))
    const webRe = /(?<!!)\[([^\]]+)\]\((https?:\/\/(?:[^\s()]+|\([^\s()]*\))+)\)/g;
    let m: RegExpExecArray | null;
    while ((m = webRe.exec(proseOnly)) !== null) {
      const label = m[1].trim();
      const url = m[2].trim();
      if (!label || !url) continue;
      addCitation({
        id: `web-${dedup.size + 1}`,
        label,
        url,
        source_type: "open_web",
        credibility: classifyWebCredibility(url),
      });
    }

    // 2. Textbook RAG citations: [Book, p. X] or [Author, Ch. N, pp. X-Y]
    const ragRe =
      /\[([^\]\n]{2,80}?),\s*((?:(?:Ch\.|Chapter|Sec\.|Section|§)\s*[^\]\n,]{1,20},\s*)?(?:pp?\.|ch\.|sec\.|§)\s*[^\]\n]{1,24})\](?!\()/gi;
    while ((m = ragRe.exec(proseOnly)) !== null) {
      const bookTitle = m[1].trim();
      const pageRef = m[2].trim();
      if (!bookTitle || !pageRef) continue;
      const label = `${bookTitle}, ${pageRef}`;
      addCitation({
        id: `rag-${dedup.size + 1}`,
        label,
        book_title: bookTitle,
        page_ref: pageRef,
        source_type: "book_rag",
        credibility: "Textbook Corpus",
      });
    }
  }

  return Array.from(dedup.values());
}

export function extractMasteryChecklistItems(md: string): MasteryChecklistItem[] {
  if (typeof md !== "string" || !md) return [];
  const items: MasteryChecklistItem[] = [];
  let inFence = false;
  let checklistSectionLevel: 0 | 2 | 3 = 0;
  let activeSectionTitle = "";

  for (const line of md.split(/\r?\n/)) {
    if (/^\s*```/.test(line)) {
      inFence = !inFence;
      continue;
    }
    if (inFence) continue;

    const headingMatch = line.match(/^(#{2,3})\s+(.+?)\s*#*$/);
    if (headingMatch) {
      const level: 2 | 3 = headingMatch[1].length === 2 ? 2 : 3;
      const title = stripInlineMarkdown(headingMatch[2]);
      if (/mastery\s+checklist|self[- ]audit|closed[- ]book\s+(?:check|audit)/i.test(title)) {
        checklistSectionLevel = level;
        activeSectionTitle = title;
      } else if (checklistSectionLevel > 0 && level <= checklistSectionLevel) {
        checklistSectionLevel = 0;
      }
      continue;
    }

    if (checklistSectionLevel === 0) continue;

    const listMatch = line.match(/^\s*(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+)(.+)$/);
    if (listMatch) {
      const text = listMatch[1].trim();
      if (text) {
        items.push({
          id: `check-${items.length + 1}`,
          text,
          sectionTitle: activeSectionTitle,
        });
      }
    }
  }

  return items;
}

function countWords(md: string): number {
  const trimmed = md.trim();
  if (!trimmed) return 0;
  return trimmed.split(/\s+/).filter(Boolean).length;
}

export function normalizeStudyPack(session: {
  brief_markdown?: string;
  title?: string;
  unit_id?: string | null;
  study_pack?: StudyPackMeta | null;
  pack_manifest?: string | null;
  quality_gate?: StudyPackQualityGate | null;
  citations?: StudyPackCitation[];
}): NormalizedStudyPack {
  const md = session?.brief_markdown ?? "";
  const title = session?.study_pack?.title || session?.title || "Study Pack";
  const headings = extractStudyPackHeadings(md);
  const h2Count = headings.filter((h) => h.level === 2).length;
  const localWordCount = countWords(md);

  const backendGate = session?.study_pack?.quality_gate ?? session?.quality_gate ?? null;
  const wordCount =
    backendGate?.word_count ??
    session?.study_pack?.word_count ??
    localWordCount;

  const readTimeMinutes = Math.max(1, Math.ceil(wordCount / 180));
  const structuredCitations = session?.study_pack?.citations ?? session?.citations;
  const citations = extractUnifiedCitations(md, structuredCitations);
  const checklistItems = extractMasteryChecklistItems(md);

  const qualityGate: StudyPackQualityGate & { source: "backend" | "local" } = backendGate
    ? { ...backendGate, source: "backend" }
    : {
        passed: wordCount >= 1500 && h2Count >= 4,
        word_count: wordCount,
        min_word_count: 1500,
        section_count: h2Count,
        rag_source_count: citations.filter((c) => c.source_type === "book_rag").length,
        source: "local",
      };

  const packManifest = session?.study_pack?.pack_manifest ?? session?.pack_manifest ?? null;

  return {
    title,
    wordCount,
    readTimeMinutes,
    headings,
    citations,
    checklistItems,
    qualityGate,
    packManifest,
  };
}

function normalizeMasteryScore(score: number): number {
  if (!Number.isFinite(score)) return 0;
  if (score > 0 && score <= 1) {
    return Math.round(score * 1000) / 10;
  }
  return Math.round(Math.max(0, Math.min(100, score)) * 10) / 10;
}

export function normalizeAnalyticsOverview(raw: AnalyticsOverview): NormalizedAnalyticsOverview {
  const tracking = raw?.answer_tracking;
  const mastery = raw?.mastery;

  const recentAttempts: AttemptRecord[] = Array.isArray(tracking?.recent_attempts)
    ? tracking.recent_attempts
    : Array.isArray(raw?.recent_attempts)
      ? raw.recent_attempts
      : [];
  const errorTaxonomy: ErrorTaxonomyItem[] = Array.isArray(tracking?.error_taxonomy)
    ? tracking.error_taxonomy
    : Array.isArray(raw?.error_taxonomy)
      ? raw.error_taxonomy
      : [];

  const rawByDomain: MasteryDomainSummary[] =
    Array.isArray(tracking?.by_domain) && tracking.by_domain.length > 0
      ? tracking.by_domain
      : Array.isArray(mastery?.by_domain)
        ? mastery.by_domain
        : [];
  const byDomain: MasteryDomainSummary[] = rawByDomain.map((d) => ({
    ...d,
    mastery_score: normalizeMasteryScore(d.mastery_score),
    accuracy_pct: normalizeMasteryScore(d.accuracy_pct),
  }));

  const rawWeakSpots: MasteryUnitSummary[] =
    Array.isArray(tracking?.weak_spots) && tracking.weak_spots.length > 0
      ? tracking.weak_spots
      : Array.isArray(mastery?.weak_spots)
        ? mastery.weak_spots
        : [];
  const weakSpots: MasteryUnitSummary[] = rawWeakSpots.map((u) => ({
    ...u,
    mastery_score: normalizeMasteryScore(u.mastery_score),
    accuracy_pct: normalizeMasteryScore(u.accuracy_pct),
  }));

  const totalAttempts =
    typeof tracking?.total_attempts === "number" && Number.isFinite(tracking.total_attempts)
      ? tracking.total_attempts
      : recentAttempts.length;
  const correctAttempts =
    typeof tracking?.correct_attempts === "number" && Number.isFinite(tracking.correct_attempts)
      ? tracking.correct_attempts
      : recentAttempts.filter((a) => a?.is_correct).length;

  const accuracyPct =
    typeof tracking?.accuracy_pct === "number" && Number.isFinite(tracking.accuracy_pct)
      ? normalizeMasteryScore(tracking.accuracy_pct)
      : totalAttempts > 0
        ? Math.round((correctAttempts / totalAttempts) * 1000) / 10
        : 0;

  const avgHintsUsed =
    typeof tracking?.avg_hints_used === "number" && Number.isFinite(tracking.avg_hints_used)
      ? Math.round(tracking.avg_hints_used * 100) / 100
      : null;

  const avgTimeSpentMs =
    typeof tracking?.avg_time_spent_ms === "number" && Number.isFinite(tracking.avg_time_spent_ms)
      ? tracking.avg_time_spent_ms
      : null;

  let overallMasteryScore: number | null = null;
  if (typeof mastery?.overall_score === "number" && Number.isFinite(mastery.overall_score)) {
    overallMasteryScore = normalizeMasteryScore(mastery.overall_score);
  } else if (byDomain.length > 0) {
    const avg = byDomain.reduce((acc, item) => acc + item.mastery_score, 0) / byDomain.length;
    overallMasteryScore = Math.round(avg * 10) / 10;
  }

  const hasTrackingData =
    totalAttempts > 0 ||
    errorTaxonomy.length > 0 ||
    byDomain.length > 0 ||
    weakSpots.length > 0 ||
    recentAttempts.length > 0 ||
    overallMasteryScore !== null;

  return {
    hasTrackingData,
    totalAttempts,
    correctAttempts,
    accuracyPct,
    avgHintsUsed,
    avgTimeSpentMs,
    overallMasteryScore,
    errorTaxonomy,
    byDomain,
    weakSpots,
    recentAttempts,
  };
}
