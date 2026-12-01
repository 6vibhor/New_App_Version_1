import type { StudyPackCitation } from "../api/types";

function sanitizeFileSlug(title: string, unitId?: string | null): string {
  const base = [unitId, title].filter(Boolean).join("-");
  const slug = base
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 72)
    .replace(/-+$/, "");
  return slug || "study-pack";
}

function triggerDownload(filename: string, content: string, mimeType: string): void {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  try {
    document.body.appendChild(anchor);
    anchor.click();
  } finally {
    if (anchor.parentNode) {
      anchor.parentNode.removeChild(anchor);
    }
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
}

function escapeHtml(value: string): string {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function sanitizeHttpUrl(rawUrl?: string): string | null {
  if (!rawUrl) return null;
  try {
    const parsed = new URL(rawUrl.trim());
    if (parsed.protocol === "http:" || parsed.protocol === "https:") {
      return parsed.href;
    }
    return null;
  } catch {
    return null;
  }
}

function escapeYaml(value: string): string {
  return value
    .replace(/\\/g, "\\\\")
    .replace(/"/g, '\\"')
    .replace(/\r/g, "\\r")
    .replace(/\n/g, "\\n");
}

export function downloadStudyPackMarkdown(opts: {
  title: string;
  unitId?: string | null;
  sessionId?: string;
  markdown: string;
  scratchpad?: string;
}): void {
  const exportedAt = new Date().toISOString();
  const frontmatterLines = [
    "---",
    `title: "${escapeYaml(opts.title)}"`,
    ...(opts.unitId ? [`unit_id: "${escapeYaml(opts.unitId)}"`] : []),
    ...(opts.sessionId ? [`session_id: "${escapeYaml(opts.sessionId)}"`] : []),
    `exported_at: "${exportedAt}"`,
    "---",
    "",
  ];

  const sections: string[] = [frontmatterLines.join("\n"), opts.markdown.trim()];

  if (opts.scratchpad && opts.scratchpad.trim()) {
    sections.push("", "## Session Scratchpad", "", opts.scratchpad.trim());
  }

  const filename = `${sanitizeFileSlug(opts.title, opts.unitId)}.md`;
  triggerDownload(filename, `${sections.join("\n")}\n`, "text/markdown;charset=utf-8");
}

export function downloadStudyPackHtml(opts: {
  title: string;
  unitId?: string | null;
  renderedHtml: string;
  citations?: StudyPackCitation[];
}): void {
  const safeTitle = escapeHtml(opts.title);
  const unitBadge = opts.unitId
    ? `<span class="meta-pill">${escapeHtml(opts.unitId)}</span>`
    : "";
  const exportedDate = new Date().toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });

  const citationsHtml =
    opts.citations && opts.citations.length > 0
      ? `<section class="citations">
  <h2>References &amp; Sources</h2>
  <ol>
    ${opts.citations
      .map((c) => {
        const label = escapeHtml(c.label);
        const cred = c.credibility ? ` <span class="cred">(${escapeHtml(c.credibility)})</span>` : "";
        const safeHref = sanitizeHttpUrl(c.url);
        if (safeHref) {
          return `<li><a href="${escapeHtml(safeHref)}" target="_blank" rel="noopener noreferrer">${label}</a>${cred}</li>`;
        }
        return `<li>${label}${cred}</li>`;
      })
      .join("\n    ")}
  </ol>
</section>`
      : "";

  const html = `<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${safeTitle} — Nalanda-Oxford Study Pack</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous" />
  <style>
    :root {
      color-scheme: light;
      --ink: #171717;
      --muted: #52525b;
      --paper: #fcfaf5;
      --surface: #ffffff;
      --border: #e4e4e7;
      --accent: #926812;
      --accent-soft: #fef9ec;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 2rem 1.25rem 4rem;
      background: var(--paper);
      color: var(--ink);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Georgia, serif;
      line-height: 1.72;
      font-size: 16px;
    }
    main {
      max-width: 78ch;
      margin: 0 auto;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 2.5rem 2.75rem;
      box-shadow: 0 4px 24px rgba(0, 0, 0, 0.04);
    }
    header.doc-header {
      border-bottom: 2px solid var(--accent);
      padding-bottom: 1rem;
      margin-bottom: 2rem;
    }
    header.doc-header h1 {
      margin: 0 0 0.5rem;
      font-size: 1.85rem;
      line-height: 1.25;
      color: #0f172a;
    }
    .meta-row {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem 1rem;
      font-size: 0.85rem;
      color: var(--muted);
    }
    .meta-pill {
      background: var(--accent-soft);
      color: var(--accent);
      border: 1px solid #e7d19b;
      border-radius: 999px;
      padding: 0.1rem 0.6rem;
      font-weight: 600;
    }
    h2 {
      margin-top: 2.25rem;
      padding-bottom: 0.35rem;
      border-bottom: 1px solid var(--border);
      font-size: 1.35rem;
      color: #0f172a;
      break-after: avoid;
    }
    h3 {
      margin-top: 1.5rem;
      font-size: 1.1rem;
      color: #1e293b;
      break-after: avoid;
    }
    p { margin: 0.85rem 0; }
    blockquote {
      margin: 1.25rem 0;
      padding: 0.85rem 1.15rem;
      border-left: 4px solid var(--accent);
      background: var(--accent-soft);
      color: #1f2937;
      border-radius: 0 8px 8px 0;
      break-inside: avoid;
    }
    pre, code {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 0.9em;
    }
    code {
      background: #f4f4f5;
      padding: 0.15em 0.35em;
      border-radius: 4px;
    }
    pre {
      background: #f4f4f5;
      padding: 1rem;
      border-radius: 8px;
      overflow-x: auto;
      white-space: pre-wrap;
      word-break: break-word;
      break-inside: avoid;
    }
    pre code { background: transparent; padding: 0; }
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 1.25rem 0;
      font-size: 0.92rem;
    }
    th, td {
      border: 1px solid #cbd5e1;
      padding: 0.55rem 0.75rem;
      text-align: left;
      vertical-align: top;
    }
    th {
      background: #f1f5f9;
      font-weight: 600;
      color: #0f172a;
    }
    thead { display: table-header-group; }
    tr { break-inside: avoid; }
    .katex-display {
      overflow-x: auto;
      overflow-y: hidden;
      padding: 0.5rem 0;
      break-inside: avoid;
    }
    a { color: #1d4ed8; text-decoration: underline; }
    section.citations {
      margin-top: 2.5rem;
      padding-top: 1.25rem;
      border-top: 1px solid var(--border);
      font-size: 0.92rem;
    }
    section.citations .cred { color: var(--muted); font-size: 0.85em; }
    @media print {
      @page { size: auto; margin: 16mm 14mm; }
      body { background: #ffffff; padding: 0; font-size: 11pt; }
      main { max-width: none; border: none; box-shadow: none; padding: 0; }
      .katex-display { overflow: visible; }
    }
  </style>
</head>
<body>
  <main>
    <header class="doc-header">
      <h1>${safeTitle}</h1>
      <div class="meta-row">
        ${unitBadge}
        <span>Nalanda-Oxford Active Thinking Studio</span>
        <span>Exported ${escapeHtml(exportedDate)}</span>
      </div>
    </header>
    <article class="study-pack-body">
      ${opts.renderedHtml}
    </article>
    ${citationsHtml}
  </main>
</body>
</html>`;

  const filename = `${sanitizeFileSlug(opts.title, opts.unitId)}.html`;
  triggerDownload(filename, html, "text/html;charset=utf-8");
}

export function printStudyPack(): void {
  window.print();
}
