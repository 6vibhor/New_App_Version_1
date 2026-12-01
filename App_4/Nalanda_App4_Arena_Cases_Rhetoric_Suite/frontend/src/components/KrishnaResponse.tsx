import { useMemo } from "react";
import { HelpCircle } from "lucide-react";
import { MarkdownMath } from "./MarkdownMath";

interface KrishnaParts {
  preamble?: string;
  framing?: string;
  tension?: string;
  task?: string;
  diagnosis?: string;
  whyWrong?: string;
  thinkingInstead?: string;
  sharpQuestion?: string;
}

const HEADER_RULES: Array<[keyof Omit<KrishnaParts, "preamble">, RegExp]> = [
  ["framing", /^(?:#{1,4}\s*)?(?:\d+\.\s*)?\*{0,2}FRAMING THE (?:CRISIS|INQUIRY)\*{0,2}:?\*{0,2}\s*(.*)$/i],
  ["tension", /^(?:#{1,4}\s*)?(?:\d+\.\s*)?\*{0,2}THE CORE TENSION\*{0,2}:?\*{0,2}\s*(.*)$/i],
  ["task", /^(?:#{1,4}\s*)?(?:\d+\.\s*)?\*{0,2}YOUR FIRST (?:TASK|STEP)\*{0,2}:?\*{0,2}\s*(.*)$/i],
  ["diagnosis", /^(?:#{1,4}\s*)?(?:\d+\.\s*)?\*{0,2}DIAGNOSIS\*{0,2}:?\*{0,2}\s*(.*)$/i],
  ["whyWrong", /^(?:#{1,4}\s*)?(?:\d+\.\s*)?\*{0,2}(?:WHY IT['’]?S WRONG|WHY IT MATTERS|THE GAP OR AMBIGUITY)\*{0,2}:?\*{0,2}\s*(.*)$/i],
  ["thinkingInstead", /^(?:#{1,4}\s*)?(?:\d+\.\s*)?\*{0,2}(?:WHAT (?:HE|YOU) SHOULD BE THINKING INSTEAD|WHAT TO EXAMINE INSTEAD|WHAT TO CHECK INSTEAD)\*{0,2}:?\*{0,2}\s*(.*)$/i],
  ["sharpQuestion", /^(?:#{1,4}\s*)?(?:\d+\.\s*)?\*{0,2}THE (?:SHARP|GUIDING) QUESTION\*{0,2}:?\*{0,2}\s*(.*)$/i],
];

export function parseKrishnaResponse(text: string): { parts: KrishnaParts; matchedHeaders: number } {
  const buckets: Record<string, string[]> = {};
  let currentKey: keyof KrishnaParts = "preamble";
  let inFence = false;
  let matchedHeaders = 0;

  for (const line of text.split(/\r?\n/)) {
    if (/^\s*```/.test(line)) {
      inFence = !inFence;
      (buckets[currentKey] ??= []).push(line);
      continue;
    }
    if (!inFence) {
      let matched = false;
      for (const [key, re] of HEADER_RULES) {
        const m = line.trim().match(re);
        if (m) {
          currentKey = key;
          matchedHeaders += 1;
          buckets[currentKey] ??= [];
          if (m[1]?.trim()) buckets[currentKey].push(m[1].trim());
          matched = true;
          break;
        }
      }
      if (matched) continue;
    }
    (buckets[currentKey] ??= []).push(line);
  }

  const parts: KrishnaParts = {};
  for (const [k, lines] of Object.entries(buckets)) {
    const joined = lines.join("\n").trim();
    if (joined) parts[k as keyof KrishnaParts] = joined;
  }
  return { parts, matchedHeaders };
}

export function MarkdownProse({ content }: { content: string }) {
  return <MarkdownMath content={content} enableHeadingIds={false} />;
}

export interface KrishnaResponseProps {
  content?: string;
  text?: string;
  showAvatar?: boolean;
}

export function KrishnaResponse({ content, text, showAvatar = false }: KrishnaResponseProps) {
  const raw = content ?? text ?? "";
  const { parts, matchedHeaders } = useMemo(() => parseKrishnaResponse(raw), [raw]);

  const avatarHeader = showAvatar ? (
    <div className="mb-2 flex items-center gap-2">
      <img
        src="/assets/Krishna.png"
        alt="Krishna's Sabha"
        className="h-6 w-6 rounded-full object-cover border border-[#e8b84b]/40 shadow-[0_0_10px_rgba(232,184,75,0.22)]"
      />
      <span className="text-[11px] font-semibold uppercase tracking-[0.16em] text-[#e8b84b]/90">
        Krishna&apos;s Sabha
      </span>
    </div>
  ) : null;

  if (matchedHeaders < 2 && !parts.sharpQuestion) {
    return (
      <div className="min-w-0">
        {avatarHeader}
        <MarkdownProse content={raw} />
      </div>
    );
  }

  return (
    <div className="space-y-3 min-w-0">
      {avatarHeader}
      {parts.preamble && <MarkdownProse content={parts.preamble} />}
      {parts.framing && (
        <div>
          <h4 className="mb-1 text-[11px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">Framing the Inquiry</h4>
          <MarkdownProse content={parts.framing} />
        </div>
      )}
      {parts.tension && (
        <div>
          <h4 className="mb-1 text-[11px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">The Core Tension</h4>
          <MarkdownProse content={parts.tension} />
        </div>
      )}
      {parts.task && (
        <div>
          <h4 className="mb-1 text-[11px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">Your First Step</h4>
          <MarkdownProse content={parts.task} />
        </div>
      )}
      {parts.diagnosis && (
        <div>
          <h4 className="mb-1 text-[11px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">Diagnosis</h4>
          <MarkdownProse content={parts.diagnosis} />
        </div>
      )}
      {parts.whyWrong && (
        <div>
          <h4 className="mb-1 text-[11px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">Why It Matters</h4>
          <MarkdownProse content={parts.whyWrong} />
        </div>
      )}
      {parts.thinkingInstead && (
        <div>
          <h4 className="mb-1 text-[11px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">What to Examine Instead</h4>
          <MarkdownProse content={parts.thinkingInstead} />
        </div>
      )}
      {parts.sharpQuestion && (
        <div className="mt-2 rounded-xl border border-[#e8b84b]/40 bg-[#e8b84b]/8 p-3.5">
          <div className="mb-1.5 flex items-center gap-1.5">
            <HelpCircle className="h-3.5 w-3.5 text-[#e8b84b]" />
            <span className="text-[11px] font-bold uppercase tracking-[0.2em] text-[#e8b84b]">The Guiding Question</span>
          </div>
          <div className="text-[14px] font-semibold leading-snug text-[#f6dfa0]">
            <MarkdownProse content={parts.sharpQuestion} />
          </div>
        </div>
      )}
    </div>
  );
}
