import { FormEvent, useState } from "react";
import {
  AlertOctagon,
  CheckCircle2,
  ExternalLink,
  Lightbulb,
  Skull,
  Sparkles,
  XCircle,
} from "lucide-react";
import type { SessionView } from "../api/types";
import { buildObsidianHref } from "../utils/obsidian";

interface ColdGradingPanelProps {
  session: SessionView;
  submitting: boolean;
  onSubmitRepairTurn: (message: string) => Promise<void>;
  onOpenThesisModal: () => void;
  onCloseUnresolvedGap: () => Promise<void>;
}

export function ColdGradingPanel({
  session,
  submitting,
  onSubmitRepairTurn,
  onOpenThesisModal,
  onCloseUnresolvedGap,
}: ColdGradingPanelProps) {
  const [repairInput, setRepairInput] = useState("");
  const audit = session.latest_audit;
  const postMortem = session.post_mortem;
  const isMicroRepair = session.phase === "MICRO_REPAIR" && session.state !== "completed";
  const isCompleted = session.state === "completed" || session.phase === "COMPLETED";

  if (!isMicroRepair && !isCompleted && !audit) {
    return null;
  }

  const invariants = audit?.invariants ?? [];
  const zombiesDetected = audit?.zombies_detected ?? [];
  const microRepairCount = session.hud?.micro_repair_count ?? 0;
  const sessionPredictions = session.predictions ?? [];
  const postMortemPredictions = postMortem?.predictions ?? [];
  const displayPredictions =
    sessionPredictions.length > 0 ? sessionPredictions : postMortemPredictions;

  const gapPointers = invariants
    .filter((inv) => inv.verdict === "FAIL" && inv.gap_pointer)
    .map((inv) => {
      const gp = inv.gap_pointer;
      const pointerText =
        gp?.pointer ||
        (gp?.gap_category ? `${gp.gap_category}: ${gp.learner_excerpt || ""}`.trim() : "");
      return {
        invariant: inv.invariant,
        pointer: pointerText,
      };
    })
    .filter((g) => Boolean(g.pointer));

  const handleRepairSubmit = async (e: FormEvent) => {
    e.preventDefault();
    const msg = repairInput.trim();
    if (!msg || submitting) return;
    try {
      await onSubmitRepairTurn(msg);
      setRepairInput("");
    } catch {
      // Error is surfaced by parent; keep repairInput intact
    }
  };

  const debateLogRelPath =
    postMortem?.debate_log_rel_path ||
    session.debate_log_vault_rel_path ||
    `04_Debate_Logs/${session.session_id}_${session.topic_slug || "session"}.md`;
  const obsidianLogHref = buildObsidianHref(debateLogRelPath);

  return (
    <div className="glass-strong rounded-2xl p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#e8b84b]/20 pb-3">
        <div>
          <span className="text-[11px] font-semibold uppercase tracking-wider text-[#e8b84b]">
            {isCompleted ? "Cold Grading Complete" : "Mandatory Micro-Repair"}
          </span>
          <h3 className="text-base font-semibold text-[#f6dfa0]">
            {audit?.overall_pass
              ? "COMPLETE_OK — Passed Sealed Invariants"
              : isCompleted
                ? "Closed as Unresolved Gap"
                : session.state === "failed"
                  ? "Session Failed"
                  : "Revision Required"}
          </h3>
        </div>

        {isCompleted && (
          <a
            href={obsidianLogHref}
            className="pill pill-emerald inline-flex items-center gap-1.5 px-3 py-1 text-xs font-medium hover:brightness-110 transition"
          >
            <CheckCircle2 className="h-3.5 w-3.5" />
            <span>Saved to Obsidian Vault</span>
            <ExternalLink className="h-3 w-3" />
          </a>
        )}
      </div>

      {/* Server-Recomputed Binary Invariant Checklist */}
      {invariants.length > 0 && (
        <div className="space-y-2">
          <div className="text-xs font-semibold text-[#f3efe4]/80">
            Binary Invariant Checklist (Server-Recomputed)
          </div>
          <div className="grid grid-cols-1 gap-2">
            {invariants.map((inv, idx) => (
              <div
                key={`${inv.invariant}-${idx}`}
                className={`flex items-start justify-between gap-3 rounded-xl border px-3.5 py-2.5 text-xs ${
                  inv.verdict === "PASS"
                    ? "border-emerald-400/25 bg-emerald-500/10 text-emerald-100"
                    : "border-rose-400/25 bg-rose-500/10 text-rose-100"
                }`}
              >
                <div className="space-y-0.5 min-w-0">
                  <div className="font-medium text-[#f3efe4]">{inv.invariant}</div>
                  {inv.evidence_quote && (
                    <div className="text-[11px] text-[#f3efe4]/65 italic">
                      &ldquo;{inv.evidence_quote}&rdquo;
                    </div>
                  )}
                </div>
                <span
                  className={`pill shrink-0 ${
                    inv.verdict === "PASS" ? "pill-emerald" : "pill-rose"
                  }`}
                >
                  {inv.verdict === "PASS" ? (
                    <CheckCircle2 className="h-3 w-3" />
                  ) : (
                    <XCircle className="h-3 w-3" />
                  )}
                  {inv.verdict}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Caught Zombie Premises */}
      {zombiesDetected.length > 0 && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-3.5 text-xs text-rose-100">
          <div className="flex items-center gap-1.5 font-semibold text-rose-300">
            <Skull className="h-4 w-4 text-rose-400" />
            <span>Caught Zombie Premises ({zombiesDetected.length})</span>
          </div>
          <ul className="mt-1.5 list-disc pl-5 space-y-1 text-rose-100/90">
            {zombiesDetected.map((z, i) => (
              <li key={i}>{z}</li>
            ))}
          </ul>
        </div>
      )}

      {/* MANDATORY_MICRO_REPAIR Focused Repair Box */}
      {isMicroRepair && (
        <div className="rounded-xl border border-[#e8b84b]/35 bg-[#e8b84b]/10 p-4 space-y-3">
          <div className="flex items-center justify-between text-xs font-semibold text-[#f6dfa0]">
            <span className="inline-flex items-center gap-1.5">
              <AlertOctagon className="h-4 w-4 text-[#e8b84b]" />
              <span>Focused Micro-Repair (Attempt {microRepairCount} / 2)</span>
            </span>
          </div>

          {gapPointers.length > 0 && (
            <div className="space-y-1.5">
              {gapPointers.map((gp, i) => (
                <div
                  key={i}
                  className="rounded-lg border border-[#e8b84b]/25 bg-black/30 px-3 py-2 text-xs text-[#f3efe4]/85"
                >
                  <span className="font-semibold text-[#f6dfa0]">Gap Pointer: </span>
                  <span>{gp.pointer}</span>
                </div>
              ))}
            </div>
          )}

          <form onSubmit={(e) => void handleRepairSubmit(e)} className="flex gap-2">
            <input
              type="text"
              value={repairInput}
              onChange={(e) => setRepairInput(e.target.value)}
              disabled={submitting}
              aria-label="Micro-repair response"
              placeholder="Address the gap pointer concisely..."
              className="glass-input flex-1 rounded-xl px-3.5 py-2 text-xs"
            />
            <button
              type="submit"
              disabled={!repairInput.trim() || submitting}
              className="btn-gold rounded-xl px-3.5 py-2 text-xs font-semibold disabled:opacity-50 cursor-pointer"
            >
              Send Repair
            </button>
          </form>

          <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
            <button
              type="button"
              onClick={onOpenThesisModal}
              disabled={submitting}
              className="btn-ghost-gold rounded-xl px-3 py-1.5 text-xs font-medium cursor-pointer"
            >
              Resubmit Final Thesis
            </button>

            <button
              type="button"
              onClick={() => void onCloseUnresolvedGap()}
              disabled={microRepairCount < 2 || submitting}
              title={
                microRepairCount < 2
                  ? "Enabled after 2 micro-repair attempts"
                  : "Close session as unresolved gap"
              }
              className="rounded-xl border border-rose-400/35 bg-rose-500/10 px-3 py-1.5 text-xs font-medium text-rose-200 hover:bg-rose-500/20 disabled:opacity-40 cursor-pointer transition"
            >
              Close as Unresolved Gap
            </button>
          </div>
        </div>
      )}

      {/* COMPLETE_OK Post-Mortem, Transfer Law & Predictions */}
      {isCompleted && (
        <div className="space-y-3">
          {postMortem?.broken_operation && (
            <div className="rounded-xl border border-white/10 bg-white/[0.03] p-3.5 text-xs">
              <div className="flex items-center gap-1.5 font-semibold text-[#f6dfa0]">
                <Sparkles className="h-3.5 w-3.5 text-[#e8b84b]" />
                <span>7-Op Post-Mortem</span>
              </div>
              <p className="mt-1 text-[#f3efe4]/80">{postMortem.broken_operation}</p>
            </div>
          )}

          {postMortem?.transfer_law && (
            <div className="rounded-xl border border-[#e8b84b]/25 bg-[#e8b84b]/10 p-3.5 text-xs">
              <div className="flex items-center gap-1.5 font-semibold text-[#f6dfa0]">
                <Lightbulb className="h-3.5 w-3.5 text-[#e8b84b]" />
                <span>Transfer Law</span>
              </div>
              <p className="mt-1 text-[#f3efe4]/85">{postMortem.transfer_law}</p>
            </div>
          )}

          {displayPredictions.length > 0 && (
            <div className="rounded-xl border border-white/10 bg-white/[0.03] p-3.5 text-xs">
              <div className="font-semibold text-[#f6dfa0] mb-2">Logged Predictions</div>
              <ul className="space-y-1.5">
                {displayPredictions.map((p, idx) => (
                  <li
                    key={p.prediction_id || idx}
                    className="flex items-center justify-between gap-2 rounded-lg border border-white/5 bg-black/25 px-3 py-2"
                  >
                    <span className="text-[#f3efe4]/85">{p.claim}</span>
                    <span className="shrink-0 font-mono text-[11px] text-[#e8b84b]/85 stat-number">
                      {p.confidence_pct ?? 50}% · {p.due_date || "TBD"}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
