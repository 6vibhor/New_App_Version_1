import { FormEvent, ReactNode, useEffect, useRef, useState } from "react";
import {
  ArrowLeft,
  BookOpen,
  ChevronDown,
  ChevronRight,
  Compass,
  Loader2,
  MessageSquare,
  Send,
  Sparkles,
} from "lucide-react";
import { KrishnaResponse, MarkdownProse } from "./KrishnaResponse";
import { NoteAttachment } from "./NoteAttachment";

export interface UnifiedChatMessage {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  badge?: string;
  images?: string[];
  extraNode?: ReactNode;
}

export interface UnifiedSideTab {
  id: string;
  label: string;
  icon?: ReactNode;
  content: ReactNode;
}

export interface UnifiedChatBoxProps {
  /** Breadcrumb & Header */
  trackLabel: string;
  title: string;
  subtitle?: string;
  badges?: ReactNode;
  progressPct?: number;
  onBack?: () => void;
  backLabel?: string;
  headerActions?: ReactNode;

  /** Collapsible Context Brief above chat */
  briefTitle?: string;
  briefMarkdown?: string;
  briefExtra?: ReactNode;

  /** Chat Stream */
  messages: UnifiedChatMessage[];
  submitting?: boolean;
  submittingLabel?: string;
  error?: string | null;
  placeholder?: string;
  assistantDisplayName?: string;

  /** External draft append trigger (e.g. clicking an Emotion/Move Tag chip or finishing microphone dictation) */
  externalDraftAppend?: { token: string; text: string } | null;

  /** Send handler receives typed text + ordered base64 image pages; return false to preserve draft on error */
  onSend: (text: string, imagesBase64: string[]) => Promise<void | boolean> | void | boolean;

  /** Optional quick action bar directly above composer */
  composerToolbar?: ReactNode;

  /** Optional right-hand support sidebar tabs (Study Manual, Codex, Reference, etc.) */
  sideTabs?: UnifiedSideTab[];
}

/**
 * UnifiedChatBox — Dimosia CaseRoom-inspired single chat-first workspace
 * shared across Tracks 1, 2, 3, 4, and 5.
 */
export function UnifiedChatBox({
  trackLabel,
  title,
  subtitle,
  badges,
  progressPct,
  onBack,
  backLabel = "Back",
  headerActions,
  briefTitle = "Context Brief",
  briefMarkdown,
  briefExtra,
  messages,
  submitting = false,
  submittingLabel = "Krishna is examining your reasoning…",
  error,
  placeholder = "Type your reasoning, derivation, or attach handwritten page photos below…",
  assistantDisplayName = "Krishna",
  externalDraftAppend,
  onSend,
  composerToolbar,
  sideTabs = [],
}: UnifiedChatBoxProps) {
  const [inputText, setInputText] = useState("");
  const [images, setImages] = useState<string[]>([]);
  const [briefOpen, setBriefOpen] = useState(Boolean(briefMarkdown));
  const userToggledBriefRef = useRef(false);
  const [activeSideTab, setActiveSideTab] = useState<string>(sideTabs[0]?.id ?? "");
  const [mobileView, setMobileView] = useState<"chat" | "support">("chat");
  const endRef = useRef<HTMLDivElement>(null);
  const sendingRef = useRef(false);
  const lastExternalTokenRef = useRef<string>("");

  useEffect(() => {
    if (
      externalDraftAppend &&
      externalDraftAppend.token &&
      externalDraftAppend.token !== lastExternalTokenRef.current
    ) {
      lastExternalTokenRef.current = externalDraftAppend.token;
      setInputText((prev) => {
        const base = prev.trim();
        const add = externalDraftAppend.text.trim();
        return base ? `${base} ${add} ` : `${add} `;
      });
    }
  }, [externalDraftAppend]);

  // Sync briefOpen when briefMarkdown loads asynchronously unless user explicitly toggled it
  useEffect(() => {
    if (briefMarkdown && !userToggledBriefRef.current) {
      setBriefOpen(true);
    }
  }, [briefMarkdown]);

  useEffect(() => {
    if (sideTabs.length > 0 && !sideTabs.some((t) => t.id === activeSideTab)) {
      setActiveSideTab(sideTabs[0].id);
    }
  }, [sideTabs, activeSideTab]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages.length, submitting]);

  const handleSubmit = async (e?: FormEvent) => {
    e?.preventDefault();
    if (submitting || sendingRef.current) return;
    if (!inputText.trim() && images.length === 0) return;

    const text = inputText;
    const imgs = images;
    sendingRef.current = true;
    try {
      const result = await onSend(text, imgs);
      if (result !== false) {
        setInputText("");
        setImages([]);
      }
    } catch {
      // Preserve draft text & attached photos on send error
    } finally {
      sendingRef.current = false;
    }
  };

  const currentSide = sideTabs.find((t) => t.id === activeSideTab) ?? sideTabs[0];

  return (
    <div className="mx-auto flex w-full max-w-7xl flex-col gap-3 px-4 py-4 sm:px-6">
      {/* Breadcrumb */}
      <div className="flex flex-wrap items-center gap-1.5 text-[11px] text-[#f3efe4]/55">
        {onBack && (
          <>
            <button
              type="button"
              onClick={onBack}
              className="flex items-center gap-1 hover:text-[#e8b84b] transition-colors cursor-pointer"
            >
              <ArrowLeft className="h-3 w-3" /> {backLabel}
            </button>
            <ChevronRight className="h-3 w-3 text-[#f3efe4]/30" />
          </>
        )}
        <span className="text-[#e8b84b]/80 font-medium">{trackLabel}</span>
        <ChevronRight className="h-3 w-3 text-[#f3efe4]/30" />
        <span className="truncate font-semibold text-[#f3efe4]">{title}</span>
      </div>

      {/* Compact Glass Header */}
      <div className="glass flex flex-wrap items-center justify-between gap-3 rounded-2xl px-4 py-3">
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="text-sm font-semibold tracking-tight text-[#f6dfa0]">{title}</h2>
            {badges}
          </div>
          {subtitle && (
            <p className="mt-0.5 truncate text-[11px] text-[#f3efe4]/60">{subtitle}</p>
          )}
        </div>
        <div className="flex flex-wrap items-center gap-1.5">
          {briefMarkdown && (
            <button
              type="button"
              onClick={() => {
                userToggledBriefRef.current = true;
                setBriefOpen((v) => !v);
              }}
              className={`flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-[11px] font-medium transition cursor-pointer ${
                briefOpen ? "btn-ghost-gold" : "btn-ghost"
              }`}
            >
              <BookOpen className="h-3.5 w-3.5" />
              <span>Brief</span>
              <ChevronDown className={`h-3 w-3 transition-transform ${briefOpen ? "rotate-180" : ""}`} />
            </button>
          )}
          {headerActions}
        </div>
      </div>

      {/* Thin progress bar */}
      {typeof progressPct === "number" && (
        <div className="h-0.5 w-full overflow-hidden rounded-full bg-white/5">
          <div
            className="h-full rounded-full bg-gradient-to-r from-[#e8b84b] to-[#f6dfa0] transition-all duration-500"
            style={{ width: `${Math.min(100, Math.max(0, progressPct))}%` }}
          />
        </div>
      )}

      {/* Collapsible Brief */}
      {briefOpen && briefMarkdown && (
        <div className="glass-subtle min-w-0 rounded-2xl p-4 animate-fade-up">
          <div className="mb-1.5 flex items-center justify-between">
            <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[#e8b84b]">
              {briefTitle}
            </span>
          </div>
          <div className="max-h-56 min-w-0 overflow-y-auto pr-1 text-[13px]">
            <MarkdownProse content={briefMarkdown} />
          </div>
          {briefExtra}
        </div>
      )}

      {/* Mobile View Switcher */}
      {sideTabs.length > 0 && (
        <div className="flex items-center gap-1.5 rounded-xl border border-[#e8b84b]/15 bg-white/[0.02] p-1 lg:hidden">
          <button
            type="button"
            onClick={() => setMobileView("chat")}
            className={`flex flex-1 items-center justify-center gap-1.5 rounded-lg py-1.5 text-xs font-medium transition cursor-pointer ${
              mobileView === "chat" ? "nav-active" : "text-[#f3efe4]/60"
            }`}
          >
            <MessageSquare className="h-3.5 w-3.5" /> Dialogue
          </button>
          <button
            type="button"
            onClick={() => setMobileView("support")}
            className={`flex flex-1 items-center justify-center gap-1.5 rounded-lg py-1.5 text-xs font-medium transition cursor-pointer ${
              mobileView === "support" ? "nav-active" : "text-[#f3efe4]/60"
            }`}
          >
            <Compass className="h-3.5 w-3.5" /> Study &amp; Codex
          </button>
        </div>
      )}

      {/* Main 2-Column Workspace */}
      <div className={`grid gap-4 ${sideTabs.length > 0 ? "lg:grid-cols-12" : ""}`}>
        {/* Chat Column */}
        <section
          className={`${sideTabs.length > 0 ? "lg:col-span-7 xl:col-span-7" : ""} ${
            mobileView === "support" && sideTabs.length > 0 ? "hidden lg:flex" : "flex"
          } glass min-w-0 flex-col overflow-hidden rounded-2xl h-[70vh] min-h-[500px]`}
        >
          {/* Message Stream */}
          <div className="min-w-0 flex-1 space-y-4 overflow-y-auto p-4 sm:p-5">
            {messages.length === 0 && (
              <div className="grid place-items-center py-12 text-center">
                <div className="max-w-md space-y-2">
                  <Sparkles className="mx-auto h-6 w-6 text-[#e8b84b]/70" />
                  <p className="text-sm font-medium text-[#f6dfa0]">Krishna&apos;s Sabha is open</p>
                  <p className="text-xs text-[#f3efe4]/60">
                    Present your reasoning in the chat below or attach photos of your handwritten work.
                  </p>
                </div>
              </div>
            )}

            {messages.map((m) => {
              const isAssistant = m.role === "assistant";
              const isSystem = m.role === "system";
              if (isSystem) {
                return (
                  <div
                    key={m.id}
                    className="mx-auto max-w-[90%] min-w-0 rounded-xl border border-[#e8b84b]/20 bg-[#e8b84b]/5 px-3.5 py-2 text-center text-xs text-[#f6dfa0]/85"
                  >
                    <MarkdownProse content={m.content} />
                  </div>
                );
              }
              return (
                <div
                  key={m.id}
                  className={`flex min-w-0 flex-col gap-1 animate-fade-up ${
                    isAssistant ? "mr-auto max-w-[92%]" : "ml-auto max-w-[88%] items-end"
                  }`}
                >
                  <div className="flex items-center gap-2 px-1">
                    {isAssistant && (
                      <img
                        src="/assets/Krishna.png"
                        alt={assistantDisplayName}
                        className="h-6 w-6 rounded-full border border-[#e8b84b]/40 object-cover"
                      />
                    )}
                    <span
                      className={`text-[10px] font-semibold uppercase tracking-wider ${
                        isAssistant ? "text-[#e8b84b]" : "text-[#f3efe4]/55"
                      }`}
                    >
                      {isAssistant ? assistantDisplayName : "You"}
                    </span>
                    {m.badge && (
                      <span className="pill pill-violet text-[9px]" style={{ padding: "1px 7px" }}>
                        {m.badge}
                      </span>
                    )}
                  </div>
                  <div className={`min-w-0 max-w-full px-4 py-3 ${isAssistant ? "bubble-ai" : "bubble-user"}`}>
                    {isAssistant ? (
                      <KrishnaResponse text={m.content} />
                    ) : (
                      <MarkdownProse content={m.content} />
                    )}
                    {m.images && m.images.length > 0 && (
                      <div className="mt-2.5 flex flex-wrap gap-2">
                        {m.images.map((src, idx) => (
                          <img
                            key={`${m.id}-img-${idx}`}
                            src={src}
                            alt={`Submitted page ${idx + 1}`}
                            className="h-24 w-24 rounded-lg border border-[#e8b84b]/30 object-cover"
                          />
                        ))}
                      </div>
                    )}
                    {m.extraNode}
                  </div>
                </div>
              );
            })}

            {submitting && (
              <div className="mr-auto flex items-center gap-2.5 rounded-2xl border border-[#e8b84b]/20 bg-[#e8b84b]/5 px-4 py-2.5 text-xs text-[#f6dfa0]">
                <Loader2 className="h-4 w-4 animate-spin text-[#e8b84b]" />
                <span>{submittingLabel}</span>
              </div>
            )}
            <div ref={endRef} />
          </div>

          {/* Error Banner */}
          {error && (
            <div
              role="alert"
              className="border-t border-rose-500/30 bg-rose-500/10 px-4 py-2 text-xs text-rose-200"
            >
              {error}
            </div>
          )}

          {/* Composer */}
          <div className="border-t border-[#e8b84b]/15 bg-[#05050b]/70 p-3 space-y-2">
            {composerToolbar && <div className="flex flex-wrap items-center gap-2">{composerToolbar}</div>}

            {images.length > 0 && (
              <div className="rounded-xl border border-[#e8b84b]/20 bg-white/[0.02] p-2">
                <NoteAttachment images={images} onAttach={setImages} disabled={submitting} />
              </div>
            )}

            <form onSubmit={(e) => void handleSubmit(e)} className="flex items-end gap-2">
              {images.length === 0 && (
                <NoteAttachment images={images} onAttach={setImages} disabled={submitting} compact />
              )}
              <textarea
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    void handleSubmit();
                  }
                }}
                rows={2}
                placeholder={placeholder}
                disabled={submitting}
                className="glass-input flex-1 resize-none rounded-xl px-3.5 py-2.5 text-sm leading-relaxed disabled:opacity-50"
              />
              <button
                type="submit"
                disabled={submitting || (!inputText.trim() && images.length === 0)}
                className="btn-gold grid h-[42px] w-[46px] shrink-0 place-items-center rounded-xl cursor-pointer"
                title="Send to Krishna"
                aria-label="Send to Krishna"
              >
                {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
              </button>
            </form>
          </div>
        </section>

        {/* Support Sidebar */}
        {sideTabs.length > 0 && (
          <aside
            className={`lg:col-span-5 xl:col-span-5 ${
              mobileView === "chat" ? "hidden lg:flex" : "flex"
            } glass min-w-0 flex-col overflow-hidden rounded-2xl h-[70vh] min-h-[500px]`}
          >
            <div
              role="tablist"
              aria-label="Support workspace tabs"
              className="flex items-center gap-1 border-b border-[#e8b84b]/15 bg-white/[0.02] p-1.5 overflow-x-auto"
            >
              {sideTabs.map((t) => (
                <button
                  key={t.id}
                  type="button"
                  role="tab"
                  aria-selected={activeSideTab === t.id}
                  onClick={() => setActiveSideTab(t.id)}
                  className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-[11px] font-medium whitespace-nowrap transition cursor-pointer ${
                    activeSideTab === t.id
                      ? "nav-active"
                      : "text-[#f3efe4]/60 hover:bg-white/[0.04] hover:text-[#f3efe4]"
                  }`}
                >
                  {t.icon}
                  <span>{t.label}</span>
                </button>
              ))}
            </div>
            <div className="min-w-0 flex-1 overflow-y-auto p-4">{currentSide?.content}</div>
          </aside>
        )}
      </div>
    </div>
  );
}
