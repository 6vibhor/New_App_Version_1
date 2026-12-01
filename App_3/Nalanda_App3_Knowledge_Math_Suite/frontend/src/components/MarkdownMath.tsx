import { memo, useMemo } from "react";
import type { ComponentProps } from "react";
import ReactMarkdown from "react-markdown";
import type { Components } from "react-markdown";
import rehypeKatex from "rehype-katex";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import { normalizeMathDelimiters, slugifyHeading } from "../utils/studyPackParser";

export interface MarkdownMathProps {
  content: string;
  className?: string;
  enableHeadingIds?: boolean;
}

type RemarkPlugins = ComponentProps<typeof ReactMarkdown>["remarkPlugins"];
type RehypePlugins = ComponentProps<typeof ReactMarkdown>["rehypePlugins"];

interface HastNode {
  type: string;
  tagName?: string;
  value?: string;
  properties?: Record<string, unknown>;
  children?: unknown[];
}

const KATEX_OPTIONS = {
  throwOnError: false,
  strict: "ignore" as const,
  errorColor: "#ff8fa3",
  macros: {
    "\\R": "\\mathbb{R}",
    "\\N": "\\mathbb{N}",
    "\\Z": "\\mathbb{Z}",
    "\\E": "\\mathbb{E}",
    "\\Var": "\\operatorname{Var}",
    "\\Cov": "\\operatorname{Cov}",
    "\\bm": "\\boldsymbol",
  },
};

function isHastNode(value: unknown): value is HastNode {
  return (
    typeof value === "object" &&
    value !== null &&
    typeof (value as { type?: unknown }).type === "string"
  );
}

function extractHastText(node: HastNode): string {
  if (node.type === "text" && typeof node.value === "string") {
    return node.value;
  }
  if (Array.isArray(node.children)) {
    return node.children
      .map((child) => (isHastNode(child) ? extractHastText(child) : ""))
      .join("");
  }
  return "";
}

function rehypeHeadingIds() {
  return (tree: unknown): void => {
    if (!isHastNode(tree)) return;
    const slugCounts = new Map<string, number>();
    const visit = (node: HastNode): void => {
      if (node.type === "element" && (node.tagName === "h2" || node.tagName === "h3")) {
        const base = slugifyHeading(extractHastText(node));
        const seen = slugCounts.get(base) ?? 0;
        slugCounts.set(base, seen + 1);
        const id = seen === 0 ? base : `${base}-${seen + 1}`;
        node.properties = { ...(node.properties ?? {}), id };
      }
      if (Array.isArray(node.children)) {
        for (const child of node.children) {
          if (isHastNode(child)) {
            visit(child);
          }
        }
      }
    };
    visit(tree);
  };
}

function isExternalHref(href: string | undefined): boolean {
  if (!href) return false;
  return /^https?:\/\//i.test(href.trim());
}

const REMARK_PLUGINS: RemarkPlugins = [remarkGfm, remarkMath];
const REHYPE_PLUGINS_WITH_IDS: RehypePlugins = [
  rehypeHeadingIds,
  [rehypeKatex, KATEX_OPTIONS],
];
const REHYPE_PLUGINS_NO_IDS: RehypePlugins = [[rehypeKatex, KATEX_OPTIONS]];

const MARKDOWN_COMPONENTS: Components = {
  table: ({ node: _node, children, ...props }) => (
    <div className="my-3 overflow-x-auto">
      <table {...props}>{children}</table>
    </div>
  ),
  img: ({ node: _node, src, alt, ...props }) => (
    <span className="my-3 block">
      <img
        src={src}
        alt={alt || "Diagram"}
        loading="lazy"
        className="max-h-80 max-w-full rounded-xl border border-[#e8b84b]/30 bg-black/40 p-1.5 object-contain shadow-lg"
        {...props}
      />
    </span>
  ),
  a: ({ node: _node, href, children, ...props }) =>
    isExternalHref(href) ? (
      <a href={href} target="_blank" rel="noopener noreferrer" {...props}>
        {children}
      </a>
    ) : (
      <a href={href} {...props}>
        {children}
      </a>
    ),
};

export const MarkdownMath = memo(function MarkdownMath({
  content,
  className,
  enableHeadingIds = true,
}: MarkdownMathProps) {
  const normalized = useMemo(() => normalizeMathDelimiters(content), [content]);

  const wrapperClass = className
    ? `reading-prose max-w-none min-w-0 ${className}`
    : "reading-prose max-w-none min-w-0";

  return (
    <div className={wrapperClass}>
      <ReactMarkdown
        remarkPlugins={REMARK_PLUGINS}
        rehypePlugins={enableHeadingIds ? REHYPE_PLUGINS_WITH_IDS : REHYPE_PLUGINS_NO_IDS}
        components={MARKDOWN_COMPONENTS}
      >
        {normalized}
      </ReactMarkdown>
    </div>
  );
});
