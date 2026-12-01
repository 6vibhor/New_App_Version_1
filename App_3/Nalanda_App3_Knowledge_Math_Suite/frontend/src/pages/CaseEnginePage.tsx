import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  AlertOctagon,
  Briefcase,
  CheckCircle2,
  Compass,
  FileText,
  Gauge,
  Loader2,
  Lock,
  Plus,
  Search,
  Shield,
  ShieldAlert,
  Skull,
  Sparkles,
  Target,
  Unlock,
  XCircle,
} from "lucide-react";
import {
  createCase,
  fetchCases,
  fetchCaseView,
  stepCase,
  transcribeNotesMulti,
} from "../api/client";
import type { CaseCommandBrief, CaseSummary, CaseView } from "../api/types";
import { CodexWorkspacePanel } from "../components/CodexWorkspacePanel";
import { MarkdownMath } from "../components/MarkdownMath";
import { UnifiedChatBox, type UnifiedChatMessage, type UnifiedSideTab } from "../components/UnifiedChatBox";

const ARENA_LABELS: Record<string, { title: string; subtitle: string; badge: string }> = {
  "glacial-outburst-flood-command": {
    title: "1. Operation Broken Moraine: GLOF Valley Evacuation",
    subtitle: "District Disaster Relief Commander · 18-Hour Dam Breach, Buses & Chinook ICU Sorties",
    badge: "Natural Disaster Command",
  },
  "encircled-brigade-airlift-logistics": {
    title: "2. High-Altitude Encircled Brigade Airlift Logistics",
    subtitle: "Mountain Sector Logistics Commander · Oxygen, Diesel & Sortie Bottleneck",
    badge: "Military Command",
  },
  "cyclone-grid-blackstart-triage": {
    title: "3. Coastal Cyclone Black-Start & Hospital Oxygen Triage",
    subtitle: "Emergency Grid Restoration Chief · Cold-Load Pickup & Generator Fuel Allocation",
    badge: "Disaster Command",
  },
  "epidemic-coldchain-quarantine": {
    title: "4. Epidemic Ultra-Cold-Chain & Quarantine Ring Triage",
    subtitle: "Regional Epidemic Response Director · Dry-Ice Sublimation & Ring Vaccination",
    badge: "Public Health Command",
  },
  "dam-spillway-flashflood-control": {
    title: "5. Monsoon Reservoir Spillway & Levee Breach Control",
    subtitle: "Chief Hydrological Incident Commander · Inflow Surge, Cavitation & Downstream Evacuation",
    badge: "Hydrological Command",
  },
  "wildfire-corridor-evacuation": {
    title: "6. Canyon Wildfire Two-Road Contraflow Evacuation",
    subtitle: "Incident Air & Ground Evacuation Director · Contraflow Bottleneck & Smoke Ceiling",
    badge: "Natural Disaster Command",
  },
  "subsea-cable-island-microgrid": {
    title: "7. Island Strait Severed Subsea Cable & Desalination Siege",
    subtitle: "Civil Defense Microgrid & Water Commander · Reverse-Osmosis & Diesel Barge Convoy",
    badge: "Naval/Infrastructure Command",
  },
  "high-altitude-sar-fuel-depot": {
    title: "8. High-Altitude Search-and-Rescue Fuel Depot & Convoy",
    subtitle: "Forward Sector SAR Commander · Bingo Fuel, Payload Penalty & Blizzard Window",
    badge: "Military/SAR Command",
  },
  "flood-levee-command": {
    title: "1. Monsoon River Breach & Levee Command",
    subtitle: "District Flood Incident Commander · Hydrological Mass-Balance & Evacuation Triage",
    badge: "Natural Disaster Command",
  },
  "himalayan-convoy-rescue": {
    title: "2. High-Altitude Avalanche Convoy Cut-Off",
    subtitle: "Mountain Sector Logistics Commander · Oxygen, Diesel & Sortie Bottleneck",
    badge: "Military Command",
  },
  "cyclone-grid-blackstart": {
    title: "3. Coastal Cyclone Black-Start & Oxygen Triage",
    subtitle: "Emergency Grid Restoration Chief · Cold-Load Pickup & Hospital Fuel Allocation",
    badge: "Disaster Command",
  },
  "wildfire-airlift-corridor": {
    title: "4. Canyon Wildfire Two-Road Evacuation Trap",
    subtitle: "Incident Air & Ground Evacuation Director · Contraflow & Smoke Visibility",
    badge: "Natural Disaster Command",
  },
  "submarine-cable-island-siege": {
    title: "5. Island Strait Severed Undersea Power & Water Siege",
    subtitle: "Civil Defense Desalination & Fuel Commander · Reverse-Osmosis & Barge Convoy",
    badge: "Military/Naval Command",
  },
  "glacier-lake-outburst-dam": {
    title: "6. Glacial Lake Outburst Flood (GLOF) Siphon & Blast Decision",
    subtitle: "Alpine Dam Safety Commander · Siphon Priming vs. Controlled Spillway Breach",
    badge: "Natural Disaster Command",
  },
  "desert-forward-base-water": {
    title: "7. Forward Outpost Poisoned Well & Convoy Ambush Risk",
    subtitle: "Forward Operating Base Commander · Rationing, Solar Still & Decoy Route",
    badge: "Military Command",
  },
  "seismic-aftershock-hospital": {
    title: "8. Magnitude-7.1 Aftershock Structural Triage & Field Tent Pivot",
    subtitle: "Chief Municipal Crisis Coordinator · Shear-Crack Risk vs. ICU Ventilator Transfer",
    badge: "Disaster Command",
  },
  "agricultural-water-commons": {
    title: "9. Canal Tail-End Drought & Extraction Commons",
    subtitle: "Chief Irrigation Engineer · Mid-Reach Pump Enforcement & Reservoir Budget",
    badge: "Resource Command",
  },
};

function deriveCommandBrief(active: CaseView): CaseCommandBrief {
  if (active.command_brief) {
    const cb = active.command_brief as CaseCommandBrief & {
      authority_role?: string;
      crisis_situation?: string;
      mission_target?: string;
      rules_of_the_world?: string;
    };
    const role = cb.role_and_command || cb.authority_role;
    const sit = cb.situation_summary || cb.crisis_situation;
    const obj = cb.primary_objective || cb.mission_target;
    if (role && sit) {
      return {
        role_and_command: role,
        situation_summary: sit,
        primary_objective:
          obj ||
          "Formulate at least 2 distinct physical/resource hypotheses and request targeted measurements before issuing your final command.",
        hard_constraints:
          cb.hard_constraints && cb.hard_constraints.length > 0
            ? cb.hard_constraints
            : [
                cb.rules_of_the_world || active.world_boundaries || "Self-contained physical stock-flow constraints.",
                `Sealed Recon Exhibits Unlocked: ${active.unlocked_facts?.length ?? 0} / ${active.total_facts ?? 5}`,
                "Final Command Call must include: (1) Quantified allocation, (2) Explicit sacrifice, and (3) Numeric tripwire falsifier.",
              ],
        fog_of_war_notice:
          cb.fog_of_war_notice ||
          "Initial field reports contain fog-of-war noise and at least 1 decoy rumor. Probe specific physical rates (flow, fuel, hours, headcount) to unlock verified Recon Exhibits.",
      };
    }
  }
  const sentences = (active.messy_prompt || "")
    .split(/(?<=[.!?])\s+/)
    .map((s) => s.trim())
    .filter(Boolean);
  return {
    role_and_command: sentences[0] || `Incident Commander (${active.arena})`,
    situation_summary: sentences.slice(0, 2).join(" ") || active.messy_prompt,
    primary_objective:
      sentences[sentences.length - 1] ||
      "Formulate at least 2 distinct physical/resource hypotheses and request targeted measurements before issuing your final command.",
    hard_constraints: [
      `Sealed Recon Exhibits Unlocked: ${active.unlocked_facts?.length ?? 0} / ${active.total_facts ?? 5}`,
      "Zero domain jargon required — solve strictly via arithmetic rates, bottlenecks, and trade-offs.",
      "Final Command Call must include: (1) Quantified allocation, (2) Explicit sacrifice, and (3) Numeric tripwire falsifier.",
    ],
    fog_of_war_notice:
      "Initial field reports contain fog-of-war noise and at least 1 decoy rumor. Probe specific physical rates (flow, fuel, hours, headcount) to unlock verified Recon Exhibits.",
  };
}

export function CaseEnginePage() {
  const { caseId } = useParams<{ caseId?: string }>();
  const navigate = useNavigate();

  const [arenas, setArenas] = useState<string[]>([]);
  const [cases, setCases] = useState<CaseSummary[]>([]);
  const [selectedArena, setSelectedArena] = useState<string>("");
  const [tier, setTier] = useState<number>(2);
  const [creating, setCreating] = useState<boolean>(false);
  const [search, setSearch] = useState("");

  const [active, setActive] = useState<CaseView | null>(null);
  const [loadingView, setLoadingView] = useState<boolean>(false);
  const [sending, setSending] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [externalDraft, setExternalDraft] = useState<{ token: string; text: string } | null>(null);

  const refreshList = async () => {
    try {
      const res = await fetchCases();
      setArenas(res.arenas ?? []);
      setCases(res.cases ?? []);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to load cases");
    }
  };

  useEffect(() => {
    void refreshList();
  }, []);

  useEffect(() => {
    if (!caseId) {
      setActive(null);
      return;
    }
    let cancelled = false;
    setLoadingView(true);
    setErrorMsg(null);
    void fetchCaseView(caseId)
      .then((view) => {
        if (!cancelled) setActive(view);
      })
      .catch((err) => {
        if (!cancelled) setErrorMsg(err instanceof Error ? err.message : "Failed to load case");
      })
      .finally(() => {
        if (!cancelled) setLoadingView(false);
      });
    return () => {
      cancelled = true;
    };
  }, [caseId]);

  const handleCreate = async (arenaOverride?: string) => {
    if (creating) return;
    setCreating(true);
    setErrorMsg(null);
    try {
      const targetArena = arenaOverride !== undefined ? arenaOverride : selectedArena;
      const created = await createCase(targetArena || undefined, tier);
      await refreshList();
      navigate(`/cases/${encodeURIComponent(created.case_id)}`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to create case");
    } finally {
      setCreating(false);
    }
  };

  const handleStep = async (action: string = "message", overrideMsg?: string) => {
    if (!active || sending) return;
    const msg = (overrideMsg ?? "").trim();
    if (!msg && action === "message") return;
    setSending(true);
    setErrorMsg(null);
    try {
      const updated = await stepCase(active.case_id, msg, action);
      setActive(updated);
      void refreshList();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to advance case");
    } finally {
      setSending(false);
    }
  };

  const handleUnifiedSend = async (text: string, imagesBase64: string[]): Promise<boolean> => {
    if (!active || sending) return false;
    setSending(true);
    setErrorMsg(null);
    try {
      let finalMsg = text.trim();
      if (imagesBase64.length > 0) {
        const ocr = await transcribeNotesMulti(imagesBase64);
        finalMsg = [finalMsg, ocr.transcribed_text].filter(Boolean).join("\n\n");
      }
      if (!finalMsg) {
        if (imagesBase64.length > 0) {
          setErrorMsg("Could not extract text from the attached notes. Please add a message and retry.");
        }
        return false;
      }
      const updated = await stepCase(active.case_id, finalMsg, "message");
      setActive(updated);
      void refreshList();
      return true;
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to advance case");
      return false;
    } finally {
      setSending(false);
    }
  };

  const filteredCases = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return cases;
    return cases.filter(
      (c) =>
        c.title.toLowerCase().includes(q) ||
        c.arena.toLowerCase().includes(q) ||
        c.phase.toLowerCase().includes(q),
    );
  }, [cases, search]);

  if (caseId && loadingView) {
    return (
      <div className="grid place-items-center py-24" role="status" aria-live="polite">
        <div className="flex flex-col items-center gap-3">
          <Loader2 className="h-7 w-7 animate-spin text-[#e8b84b]" />
          <p className="text-xs text-[#f3efe4]/60">Summoning Krishna to the Command Room…</p>
        </div>
      </div>
    );
  }

  if (active) {
    const transcript = active.transcript ?? [];
    const unlockedFacts = active.unlocked_facts ?? [];
    const openTensions = active.open_tensions ?? [];
    const brokenOrUpdated = active.broken_or_updated ?? [];
    const debriefGatekeepers = active.debrief?.gatekeepers ?? [];
    const sealedReveal = active.phase === "COMPLETED" ? active.sealed_reveal : undefined;
    const sealedFacts = sealedReveal?.fact_sheet ?? [];
    const sealedGatekeepers = sealedReveal?.rubric_gatekeepers ?? [];
    const cmdBrief = deriveCommandBrief(active);

    const chatMessages: UnifiedChatMessage[] = transcript.map((t, idx) => ({
      id: `case-${idx}-${t.role}`,
      role: t.role,
      content: t.content,
      badge: t.phase,
    }));

    const isDone = active.phase === "COMPLETED" || active.phase === "CLOSED";
    const isMicroRepair = active.phase === "MICRO_REPAIR";
    const progressPct = isDone ? 100 : Math.min(90, Math.round((transcript.length / 8) * 100));

    // 4-Card Structured Command Dossier Banner
    const commandBriefCards = (
      <div className="mt-3 space-y-2.5">
        <div className="grid gap-2.5 sm:grid-cols-3 text-xs">
          <div className="rounded-xl border border-[#e8b84b]/30 bg-[#e8b84b]/8 p-3 space-y-1">
            <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-[#e8b84b]">
              <Shield className="h-3.5 w-3.5" />
              <span>1. Your Command Authority</span>
            </div>
            <p className="text-[#f3efe4]/90 leading-relaxed">{cmdBrief.role_and_command}</p>
          </div>

          <div className="rounded-xl border border-[#5eead4]/30 bg-[#5eead4]/8 p-3 space-y-1">
            <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-[#5eead4]">
              <Target className="h-3.5 w-3.5" />
              <span>2. Primary Command Objective</span>
            </div>
            <p className="text-[#f3efe4]/90 leading-relaxed">{cmdBrief.primary_objective}</p>
          </div>

          <div className="rounded-xl border border-[#8b7fff]/30 bg-[#8b7fff]/8 p-3 space-y-1">
            <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-[#cfc8ff]">
              <Gauge className="h-3.5 w-3.5" />
              <span>3. Recon &amp; Decision Rules</span>
            </div>
            <ul className="space-y-0.5 text-[11px] text-[#f3efe4]/85">
              {cmdBrief.hard_constraints.map((hc, i) => (
                <li key={i}>• {hc}</li>
              ))}
            </ul>
          </div>
        </div>

        {isMicroRepair && (
          <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#e8b84b]/35 bg-[#e8b84b]/10 px-3 py-2 text-xs text-[#f6dfa0]">
            <div className="flex items-center gap-2">
              <AlertOctagon className="h-4 w-4 shrink-0 text-[#e8b84b]" />
              <span>
                <strong>Micro-Repair Phase</strong> (Attempt {active.micro_repair_turns ?? 0} / 2) — address the missing gatekeeper directly in chat, or skip to unseal the canonical dossier.
              </span>
            </div>
          </div>
        )}
      </div>
    );

    const sideTabs: UnifiedSideTab[] = [
      {
        id: "brief",
        label: `Command Brief & Recon (${unlockedFacts.length}/${active.total_facts})`,
        icon: <FileText className="h-3.5 w-3.5 text-[#e8b84b]" />,
        content: (
          <div className="space-y-4">
            <div>
              <div className="mb-1 text-[10px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">
                Crisis Dispatch &amp; Field Situation
              </div>
              <MarkdownMath content={active.messy_prompt} />
            </div>

            {cmdBrief.fog_of_war_notice && (
              <div className="rounded-xl border border-amber-400/25 bg-amber-500/8 p-3 text-xs text-[#f6dfa0]">
                <strong>Fog-of-War Advisory:</strong> {cmdBrief.fog_of_war_notice}
              </div>
            )}

            {/* Interactive Recon Exhibit Board */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[#5eead4]">
                  Field Recon Exhibits ({unlockedFacts.length} / {active.total_facts} Unlocked)
                </span>
                <span className="pill pill-teal font-mono text-[10px]">
                  {active.total_facts - unlockedFacts.length} Sealed
                </span>
              </div>

              {unlockedFacts.map((f) => (
                <div
                  key={f.id}
                  className="rounded-xl border border-[#5eead4]/30 bg-[#5eead4]/8 p-3 text-xs space-y-1"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="flex items-center gap-1.5 font-semibold text-[#5eead4]">
                      <Unlock className="h-3.5 w-3.5" /> {f.id}: {f.title}
                    </span>
                    <span className="pill pill-emerald text-[9px]">UNLOCKED</span>
                  </div>
                  <p className="text-[#f3efe4]/85 leading-relaxed">{f.content}</p>
                </div>
              ))}

              {Array.from({
                length: Math.max(0, (active.total_facts || 5) - unlockedFacts.length),
              }).map((_, idx) => (
                <div
                  key={`sealed-${idx}`}
                  className="rounded-xl border border-white/10 bg-white/[0.02] px-3 py-2.5 text-xs flex items-center justify-between text-[#f3efe4]/50"
                >
                  <span className="flex items-center gap-1.5">
                    <Lock className="h-3.5 w-3.5 text-[#e8b84b]/70" />
                    <span>
                      Sealed Recon Exhibit #{unlockedFacts.length + idx + 1} (Ask a targeted rate/capacity question in chat to unseal)
                    </span>
                  </span>
                  <span className="pill pill-amber text-[9px]">SEALED</span>
                </div>
              ))}
            </div>

            {openTensions.length > 0 && (
              <div className="rounded-xl border border-[#e8b84b]/20 bg-[#e8b84b]/5 p-3 space-y-1">
                <div className="text-[10px] font-bold uppercase tracking-[0.18em] text-[#e8b84b]">
                  Open Tensions
                </div>
                {openTensions.map((ten, i) => (
                  <p key={i} className="text-xs text-[#f3efe4]/80">• {ten}</p>
                ))}
              </div>
            )}
          </div>
        ),
      },
      {
        id: "codex",
        label: `Codex (${unlockedFacts.length}/${active.total_facts})`,
        icon: <Compass className="h-3.5 w-3.5 text-[#5eead4]" />,
        content: (
          <CodexWorkspacePanel
            trackName="Track 4 · Unconventional Command Case"
            contextId={`case_${active.case_id}`}
            briefMarkdown={active.messy_prompt}
            trackSpecificNode={
              <div className="space-y-4">
                {(isMicroRepair || (active.micro_repair_turns ?? 0) > 0) && (
                  <div className="rounded-xl border border-[#e8b84b]/35 bg-[#e8b84b]/10 p-3 text-xs text-[#f6dfa0]">
                    <div className="flex items-center gap-1.5 font-semibold">
                      <ShieldAlert className="h-3.5 w-3.5 text-[#e8b84b]" />
                      <span>
                        {isMicroRepair
                          ? `Micro-Repair Active · Attempt ${active.micro_repair_turns ?? 0} / 2`
                          : `Repair Turns: ${active.micro_repair_turns ?? 0}`}
                      </span>
                    </div>
                  </div>
                )}

                {brokenOrUpdated.length > 0 && (
                  <div className="rounded-xl border border-rose-500/25 bg-rose-500/10 p-3 space-y-2 text-xs">
                    <div className="flex items-center gap-1.5 font-semibold text-rose-300">
                      <Skull className="h-3.5 w-3.5" />
                      <span>Tombstoned / Revised Claims ({brokenOrUpdated.length})</span>
                    </div>
                    <div className="space-y-1.5">
                      {brokenOrUpdated.map((item, idx) => (
                        <div
                          key={idx}
                          className="rounded-lg border border-rose-400/20 bg-black/25 px-2.5 py-2 space-y-0.5"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="font-medium text-[#f3efe4]">{item.claim}</span>
                            <span className="pill pill-rose shrink-0">{item.status}</span>
                          </div>
                          {item.reason && (
                            <p className="text-[11px] text-[#f3efe4]/65">{item.reason}</p>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {active.debrief && (
                  <div className="glass-strong rounded-xl border border-[#e8b84b]/25 p-3.5 text-xs space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-2">
                      <div className="font-semibold text-[#f6dfa0]">
                        Diagnostic Rubric &amp; Gatekeeper Verdict
                      </div>
                      <span
                        className={`pill ${
                          active.debrief.passed
                            ? "pill-emerald"
                            : active.debrief.unresolved_gap
                              ? "pill-amber"
                              : "pill-rose"
                        }`}
                      >
                        {active.debrief.passed ? (
                          <>
                            <CheckCircle2 className="h-3 w-3" /> Passed
                          </>
                        ) : active.debrief.unresolved_gap ? (
                          <>
                            <AlertOctagon className="h-3 w-3" /> Unresolved Gap
                          </>
                        ) : (
                          <>
                            <XCircle className="h-3 w-3" /> Revision Required
                          </>
                        )}
                      </span>
                    </div>

                    {active.debrief.unresolved_gap && (
                      <div className="rounded-lg border border-[#e8b84b]/25 bg-[#e8b84b]/10 px-2.5 py-2 text-[11px] text-[#f6dfa0]">
                        {active.debrief.unresolved_gap}
                      </div>
                    )}

                    {debriefGatekeepers.length > 0 && (
                      <div className="space-y-1.5">
                        <div className="text-[10px] font-bold uppercase tracking-wider text-[#f3efe4]/55">
                          Gatekeeper Invariants
                        </div>
                        {debriefGatekeepers.map((gk, idx) => (
                          <div
                            key={gk.id || idx}
                            className="flex items-start justify-between gap-2 rounded-lg border border-white/10 bg-white/[0.03] px-2.5 py-2"
                          >
                            <div className="min-w-0">
                              <span className="font-mono text-[10px] font-semibold text-[#e8b84b] mr-1.5">
                                {gk.id}
                              </span>
                              <span className="text-[#f3efe4]/85">{gk.invariant}</span>
                            </div>
                            <span
                              className={`pill shrink-0 ${
                                active.debrief?.passed ? "pill-emerald" : "pill-amber"
                              }`}
                            >
                              {active.debrief?.passed ? "PASS" : "CHECK"}
                            </span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {sealedReveal && (
                  <div className="rounded-xl border border-emerald-400/30 bg-emerald-500/5 p-3.5 text-xs space-y-3">
                    <div className="flex items-center gap-1.5 font-semibold text-emerald-300">
                      <Sparkles className="h-3.5 w-3.5" />
                      <span>Unsealed Case Dossier &amp; Canonical Solution</span>
                    </div>

                    {sealedReveal.canonical_solution && (
                      <div className="space-y-1">
                        <div className="text-[10px] font-bold uppercase tracking-wider text-[#e8b84b]">
                          Canonical Command Solution
                        </div>
                        <MarkdownMath content={sealedReveal.canonical_solution} />
                      </div>
                    )}

                    {sealedFacts.length > 0 && (
                      <div className="space-y-1.5 border-t border-white/10 pt-2.5">
                        <div className="text-[10px] font-bold uppercase tracking-wider text-[#5eead4]">
                          Complete Fact Sheet ({sealedFacts.length})
                        </div>
                        {sealedFacts.map((f) => (
                          <div
                            key={f.id}
                            className="rounded-lg border border-white/10 bg-black/25 px-2.5 py-2 space-y-0.5"
                          >
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-semibold text-[#f6dfa0]">{f.title}</span>
                              {f.is_decoy && <span className="pill pill-rose">Decoy</span>}
                            </div>
                            <p className="text-[11px] text-[#f3efe4]/75">{f.content}</p>
                          </div>
                        ))}
                      </div>
                    )}

                    {sealedGatekeepers.length > 0 && (
                      <div className="space-y-1 border-t border-white/10 pt-2.5">
                        <div className="text-[10px] font-bold uppercase tracking-wider text-[#cfc8ff]">
                          Rubric Gatekeepers
                        </div>
                        {sealedGatekeepers.map((gk, idx) => (
                          <div key={gk.id || idx} className="text-[11px] text-[#f3efe4]/80">
                            <span className="font-mono font-semibold text-[#e8b84b] mr-1">{gk.id}:</span>
                            {gk.invariant}
                          </div>
                        ))}
                      </div>
                    )}

                    {sealedReveal.isomorphic_transfer && (
                      <div className="rounded-lg border border-[#8b7fff]/30 bg-[#8b7fff]/10 p-2.5 space-y-1">
                        <div className="text-[10px] font-bold uppercase tracking-wider text-[#cfc8ff]">
                          Isomorphic Transfer Law
                        </div>
                        <MarkdownMath content={sealedReveal.isomorphic_transfer} />
                      </div>
                    )}
                  </div>
                )}
              </div>
            }
          />
        ),
      },
    ];

    const composerToolbar = !isDone ? (
      <div className="flex flex-wrap items-center gap-1.5 w-full">
        {(active.phase === "PROMPT_DELIVERED" || active.phase === "STRUCTURE_LINT") && (
          <button
            type="button"
            onClick={() =>
              setExternalDraft({
                token: `tpl-triage-${Date.now()}`,
                text:
                  "Hypothesis 1: primary bottleneck rate -> capacity exhaustion. Hypothesis 2: secondary route/supply loss -> threshold breach. What is the exact inflow/consumption rate and reserve stock budget?",
              })
            }
            className="btn-ghost rounded-xl px-2.5 py-1 text-[11px] text-[#5eead4] cursor-pointer"
          >
            + Insert 2-Hypothesis Triage Template
          </button>
        )}

        {(active.phase === "INQUIRY" || active.phase === "CURVEBALL_PIVOT") && (
          <button
            type="button"
            onClick={() =>
              setExternalDraft({
                token: `tpl-recon-${Date.now()}`,
                text: "What is the exact physical flow/depletion rate, transport capacity per hour, and critical survival threshold?",
              })
            }
            className="btn-ghost rounded-xl px-2.5 py-1 text-[11px] text-[#5eead4] cursor-pointer"
          >
            + Probe Recon Rates &amp; Bottleneck
          </button>
        )}

        {(active.phase === "FINAL_CALL" || isMicroRepair) && (
          <button
            type="button"
            onClick={() =>
              setExternalDraft({
                token: `tpl-final-${Date.now()}`,
                text:
                  "Command Order: Allocate [X units/hr] to [Primary Sector] over [T hours], sacrifice [Non-essential load/route] to protect life-safety margin. Falsifier: if measured rate drops below [Y threshold] at hour [H], immediately trigger backup protocol.",
              })
            }
            className="btn-ghost rounded-xl px-2.5 py-1 text-[11px] text-[#e8b84b] cursor-pointer"
          >
            + Insert Final Command &amp; Falsifier Template
          </button>
        )}

        <button
          type="button"
          onClick={() => void handleStep(isMicroRepair ? "skip_repair" : "ready_for_final", "")}
          disabled={sending}
          className="btn-ghost-gold ml-auto rounded-xl px-3 py-1.5 text-[11px] font-semibold disabled:opacity-40 cursor-pointer"
        >
          {isMicroRepair ? "Skip Repair & Unseal Dossier" : `Advance to Final Command (${active.phase})`}
        </button>
      </div>
    ) : undefined;

    return (
      <UnifiedChatBox
        trackLabel="Track 4 · Unconventional Command Case"
        title={active.title}
        subtitle={`Arena: ${active.arena} · Tier ${active.tier} · Phase: ${active.phase}`}
        badges={
          <>
            <span className="pill pill-violet">{active.phase}</span>
            <span className="pill pill-amber">Tier {active.tier}</span>
            <span className="pill pill-teal">
              Recon {unlockedFacts.length}/{active.total_facts}
            </span>
          </>
        }
        progressPct={progressPct}
        onBack={() => navigate("/cases")}
        backLabel="All Command Cases"
        briefTitle="Command Situation & Structured Dossier"
        briefMarkdown={active.messy_prompt}
        briefExtra={commandBriefCards}
        externalDraftAppend={externalDraft}
        messages={chatMessages}
        submitting={sending}
        submittingLabel="Krishna is auditing your command arithmetic & causal chain…"
        error={errorMsg}
        placeholder="State 2 distinct causal hypotheses, request a physical recon measurement, or issue your Final Command Call…"
        onSend={handleUnifiedSend}
        composerToolbar={composerToolbar}
        sideTabs={sideTabs}
      />
    );
  }

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6">
      {/* Hero */}
      <div className="liquid-glass p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-2xl space-y-2">
            <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.25em] text-[#e8b84b]">
              <Briefcase className="h-3.5 w-3.5" />
              <span>Track 4 · Unconventional Command &amp; Crisis Case Engine</span>
            </div>
            <h2 className="text-2xl font-semibold tracking-tight text-[#f6dfa0]">
              McKinsey-Style Unconventional Natural-Disaster &amp; Military Command Cases. Zero Domain Jargon Required.
            </h2>
            <p className="text-sm text-[#f3efe4]/70">
              You hold command authority under a ticking clock. Every case is 100% self-contained: test your real problem-solving, rate-of-change arithmetic, and decision-making under uncertainty.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <select
              aria-label="Select arena"
              value={selectedArena}
              onChange={(e) => setSelectedArena(e.target.value)}
              className="glass-input rounded-xl px-3 py-2 text-xs"
            >
              <option value="" className="bg-[#05050b]">Random Command Arena</option>
              {arenas.map((a) => (
                <option key={a} value={a} className="bg-[#05050b]">
                  {ARENA_LABELS[a]?.title || a}
                </option>
              ))}
            </select>
            <select
              aria-label="Select difficulty tier"
              value={tier}
              onChange={(e) => setTier(Number(e.target.value))}
              className="glass-input rounded-xl px-3 py-2 text-xs"
            >
              <option value={1} className="bg-[#05050b]">Tier 1 (Hard)</option>
              <option value={2} className="bg-[#05050b]">Tier 2 (Very Hard)</option>
              <option value={3} className="bg-[#05050b]">Tier 3 (Extreme)</option>
            </select>
            <button
              type="button"
              onClick={() => void handleCreate()}
              disabled={creating}
              className="btn-gold inline-flex items-center gap-1.5 rounded-xl px-4 py-2 text-xs cursor-pointer"
            >
              {creating ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Plus className="h-3.5 w-3.5" />}
              <span>Launch Command Case</span>
            </button>
          </div>
        </div>
      </div>

      {errorMsg && (
        <div role="alert" className="glass rounded-xl border-rose-500/30 p-3 text-xs text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* Curated Unconventional Command Scenarios Quick-Launch Grid */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-[#f6dfa0]">
            8 Unconventional Natural-Disaster &amp; Military Command Scenarios (Zero Domain Jargon)
          </h3>
          <span className="text-xs text-[#f3efe4]/55">Click any scenario to take command immediately</span>
        </div>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {Object.entries(ARENA_LABELS)
            .slice(0, 8)
            .map(([arenaKey, meta]) => (
              <button
                key={arenaKey}
                type="button"
                disabled={creating}
                onClick={() => void handleCreate(arenaKey)}
                className="glass group flex flex-col justify-between gap-2.5 rounded-2xl p-4 text-left transition hover:border-[#e8b84b]/45 hover:-translate-y-0.5 cursor-pointer disabled:opacity-50"
              >
                <div className="space-y-1.5">
                  <span className="pill pill-amber text-[10px]">{meta.badge}</span>
                  <h4 className="text-xs font-semibold text-[#f6dfa0] group-hover:text-[#e8b84b]">
                    {meta.title}
                  </h4>
                  <p className="text-[11px] text-[#f3efe4]/65 leading-relaxed">{meta.subtitle}</p>
                </div>
                <span className="text-[11px] font-semibold text-[#5eead4]">
                  Take Command →
                </span>
              </button>
            ))}
        </div>
      </div>

      {/* Search & Previous Case Sessions */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-[#f6dfa0]">
            Active &amp; Past Command Dossiers ({cases.length})
          </h3>
        </div>
        <div className="relative">
          <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[#f3efe4]/45" />
          <input
            aria-label="Search cases"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search your command dossiers by title, arena, or phase…"
            className="glass-input w-full rounded-xl py-2.5 pl-10 pr-4 text-sm"
          />
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {filteredCases.map((c) => (
            <button
              key={c.case_id}
              type="button"
              onClick={() => navigate(`/cases/${encodeURIComponent(c.case_id)}`)}
              className="glass group flex flex-col gap-2.5 rounded-2xl p-4 text-left transition hover:border-[#e8b84b]/40 hover:-translate-y-0.5 cursor-pointer"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="pill pill-amber">Tier {c.tier}</span>
                <span className={`pill ${c.phase === "COMPLETED" ? "pill-emerald" : "pill-violet"}`}>
                  {c.phase}
                </span>
              </div>
              <h3 className="text-sm font-semibold text-[#f6dfa0] group-hover:text-[#e8b84b]">
                {c.title}
              </h3>
              <p className="text-xs text-[#f3efe4]/55">{ARENA_LABELS[c.arena]?.title || c.arena}</p>
            </button>
          ))}
          {filteredCases.length === 0 && (
            <div className="glass col-span-full rounded-2xl p-8 text-center text-xs text-[#f3efe4]/50">
              No active command dossiers yet. Click any of the 8 Command Scenarios above or &ldquo;Launch Command Case&rdquo; to begin.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
