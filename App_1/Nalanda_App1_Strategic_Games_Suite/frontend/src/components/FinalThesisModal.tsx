import { FormEvent, useEffect, useState } from "react";
import { ShieldAlert, X } from "lucide-react";

interface FinalThesisModalProps {
  open: boolean;
  submitting: boolean;
  initialThesis?: string;
  onClose: () => void;
  onSubmit: (finalThesis: string, falsifier: string) => void;
}

export function FinalThesisModal({
  open,
  submitting,
  initialThesis = "",
  onClose,
  onSubmit,
}: FinalThesisModalProps) {
  const [thesis, setThesis] = useState(initialThesis);
  const [prediction, setPrediction] = useState("");
  const [timeframe, setTimeframe] = useState("");
  const [disconfirmer, setDisconfirmer] = useState("");
  const [alternative, setAlternative] = useState("");

  useEffect(() => {
    if (open) {
      setThesis(initialThesis);
      setPrediction("");
      setTimeframe("");
      setDisconfirmer("");
      setAlternative("");
    }
  }, [open, initialThesis]);

  useEffect(() => {
    if (!open) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape" && !submitting) {
        onClose();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [open, submitting, onClose]);

  if (!open) return null;

  const canSubmit =
    thesis.trim().length > 0 &&
    prediction.trim().length > 0 &&
    timeframe.trim().length > 0 &&
    disconfirmer.trim().length > 0 &&
    alternative.trim().length > 0;

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (!canSubmit || submitting) return;
    const formattedFalsifier = [
      `1. Observable Prediction: ${prediction.trim()}`,
      `2. Timeframe / Boundary: ${timeframe.trim()}`,
      `3. Disconfirming Evidence: ${disconfirmer.trim()}`,
      `4. Alternative Hypothesis: ${alternative.trim()}`,
    ].join("\n");
    onSubmit(thesis.trim(), formattedFalsifier);
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="final-thesis-modal-title"
      onClick={() => {
        if (!submitting) onClose();
      }}
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-md"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="glass-strong max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl p-6 shadow-2xl"
      >
        <div className="flex items-start justify-between gap-4 border-b border-[#e8b84b]/15 pb-3">
          <div>
            <h3 id="final-thesis-modal-title" className="text-lg font-semibold text-[#f6dfa0]">
              Submit Final Thesis &amp; 4-Part Hard Falsifier
            </h3>
            <p className="mt-0.5 text-xs text-[#f3efe4]/65">
              Your submission will be evaluated by the context-isolated Cold Grader against the
              sealed rubric and tombstoned zombie premises.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            disabled={submitting}
            aria-label="Close modal"
            className="btn-ghost rounded-lg p-1.5 text-[#f3efe4]/60 hover:text-[#f3efe4] cursor-pointer"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <div>
            <label
              htmlFor="final-thesis-input"
              className="block text-xs font-semibold text-[#f6dfa0]"
            >
              Final Thesis
            </label>
            <textarea
              id="final-thesis-input"
              value={thesis}
              onChange={(e) => setThesis(e.target.value)}
              rows={4}
              required
              placeholder="State your synthesized thesis clearly, addressing key mechanisms, trade-offs, and constraints..."
              className="glass-input mt-1.5 w-full rounded-xl px-3.5 py-2.5 text-sm"
            />
          </div>

          <div className="rounded-xl border border-[#e8b84b]/25 bg-[#e8b84b]/5 p-4 space-y-3">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-[#f6dfa0]">
              <ShieldAlert className="h-4 w-4 text-[#e8b84b]" />
              <span>4-Part Hard Falsifier</span>
            </div>

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label
                  htmlFor="falsifier-prediction"
                  className="block text-[11px] font-medium text-[#f3efe4]/75"
                >
                  1. Observable Prediction
                </label>
                <input
                  id="falsifier-prediction"
                  type="text"
                  value={prediction}
                  onChange={(e) => setPrediction(e.target.value)}
                  required
                  placeholder="What measurable outcome follows?"
                  className="glass-input mt-1 w-full rounded-lg px-3 py-2 text-xs"
                />
              </div>

              <div>
                <label
                  htmlFor="falsifier-timeframe"
                  className="block text-[11px] font-medium text-[#f3efe4]/75"
                >
                  2. Timeframe / Boundary
                </label>
                <input
                  id="falsifier-timeframe"
                  type="text"
                  value={timeframe}
                  onChange={(e) => setTimeframe(e.target.value)}
                  required
                  placeholder="By when / under what regime?"
                  className="glass-input mt-1 w-full rounded-lg px-3 py-2 text-xs"
                />
              </div>

              <div>
                <label
                  htmlFor="falsifier-disconfirmer"
                  className="block text-[11px] font-medium text-[#f3efe4]/75"
                >
                  3. Disconfirming Evidence
                </label>
                <input
                  id="falsifier-disconfirmer"
                  type="text"
                  value={disconfirmer}
                  onChange={(e) => setDisconfirmer(e.target.value)}
                  required
                  placeholder="Exact observation that proves you wrong"
                  className="glass-input mt-1 w-full rounded-lg px-3 py-2 text-xs"
                />
              </div>

              <div>
                <label
                  htmlFor="falsifier-alternative"
                  className="block text-[11px] font-medium text-[#f3efe4]/75"
                >
                  4. Alternative Hypothesis
                </label>
                <input
                  id="falsifier-alternative"
                  type="text"
                  value={alternative}
                  onChange={(e) => setAlternative(e.target.value)}
                  required
                  placeholder="What explains the disconfirming case?"
                  className="glass-input mt-1 w-full rounded-lg px-3 py-2 text-xs"
                />
              </div>
            </div>
          </div>

          <div className="flex justify-end gap-2.5 pt-2">
            <button
              type="button"
              onClick={onClose}
              disabled={submitting}
              className="btn-ghost rounded-xl px-4 py-2 text-xs font-medium cursor-pointer"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={!canSubmit || submitting}
              className="btn-gold rounded-xl px-5 py-2 text-xs font-semibold disabled:opacity-50 cursor-pointer"
            >
              {submitting ? "Submitting to Cold Grader..." : "Submit for Cold Grading"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
