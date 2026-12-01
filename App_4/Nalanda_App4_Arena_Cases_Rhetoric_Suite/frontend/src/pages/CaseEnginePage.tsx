import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  AlertOctagon,
  Briefcase,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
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
  Users,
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
                cb.rules_of_the_world ||
                  "Self-contained physical stock-flow constraints.",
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
  const [tier, setTier] = useState<number>(3);
  const [creating, setCreating] = useState<boolean>(false);
  const [search, setSearch] = useState("");

  const [active, setActive] = useState<CaseView | null>(null);
  const [loadingView, setLoadingView] = useState<boolean>(false);
  const [sending, setSending] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [externalDraft, setExternalDraft] = useState<{ token: string; text: string } | null>(null);

  // Apple HIG Progressive Disclosure collapsible tab/dropdown state so the executive command workspace is never crowded
  const [activeDisclosurePanel, setActiveDisclosurePanel] = useState<
    "none" | "exhibits" | "invariants" | "personas"
  >("none");
  const [showSideCodex, setShowSideCodex] = useState<boolean>(false);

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
      setActiveDisclosurePanel("none");
      setShowSideCodex(false);
      return;
    }
    let cancelled = false;
    setLoadingView(true);
    setErrorMsg(null);
    setActiveDisclosurePanel("none");
    setShowSideCodex(false);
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
          <Loader2 className="h-7 w-7 animate-spin text-[#E5B84B]" />
          <p className="text-xs text-[#F5F5F7]/65">Summoning Krishna to the Command Room…</p>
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
    const adversaries =
      active.ministerial_adversaries && active.ministerial_adversaries.length > 0
        ? active.ministerial_adversaries
        : [
            {
              name: "Minister of Transport & Municipal Police",
              role: "Civil Corridor & Traffic Authority",
              hostile_agenda: "Demands opening highway lanes to private vehicles to appease panicked VIP commuters.",
              trap_demand: "Unrestricted private car self-evacuation (triggers fatal gridlock & blocks buses).",
            },
            {
              name: "Chief Asset & Infrastructure Custodian",
              role: "Industrial Equipment & Hardware Director",
              hostile_agenda: "Pressures you to divert heavy airlift sorties to salvage high-cost capital machinery.",
              trap_demand: "Sling-loading non-essential heavy equipment instead of non-ambulatory ICU patients.",
            },
          ];

    const quantGuide = active.quantitative_invariants_guide || {
      primary_unit: "units/hr",
      required_invariant_labels: [
        "1. Stock-Flow Rate Conservation (Inflow vs. Outflow Capacity)",
        "2. Binding Bottleneck Throughput Ceiling",
        "3. Explicit Forced Sacrifice & Numeric Falsifier Tripwire",
      ],
      conservation_law:
        "Reconcile total demand against transport/power/supply throughput over the exact survival deadline window.",
    };

    const incentiveHazards = active.incentive_hazard_radar || [];

    const chatMessages: UnifiedChatMessage[] = transcript.map((t, idx) => ({
      id: `case-${idx}-${t.role}`,
      role: t.role,
      content: t.content,
      badge: t.phase,
    }));

    const isDone = active.phase === "COMPLETED" || active.phase === "CLOSED";
    const isMicroRepair = active.phase === "MICRO_REPAIR";
    const progressPct = isDone ? 100 : Math.min(90, Math.round((transcript.length / 8) * 100));

    const togglePanel = (panel: "exhibits" | "invariants" | "personas") => {
      setActiveDisclosurePanel((prev) => (prev === panel ? "none" : panel));
    };

    // Apple HIG Progressive Disclosure Collapsible Tabs/Dropdowns with Fade Effects
    const commandProgressiveDisclosureHeader = (
      <div className="mt-3 space-y-2.5">
        {/* Compact Command Authority Strip */}
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 px-3.5 py-2.5 text-xs">
          <div className="flex items-center gap-2 min-w-0">
            <Shield className="h-4 w-4 shrink-0 text-[#E5B84B]" />
            <span className="font-semibold text-[#F5F5F7] truncate">{cmdBrief.role_and_command}</span>
          </div>

          {/* 3 Progressive-Disclosure Collapsible Dropdown Triggers */}
          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              onClick={() => togglePanel("exhibits")}
              aria-expanded={activeDisclosurePanel === "exhibits"}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                activeDisclosurePanel === "exhibits" ? "nav-active" : "btn-ghost"
              }`}
            >
              <FileText className="h-3.5 w-3.5 text-[#5EEAD4]" />
              <span>
                Dossier Exhibits ({unlockedFacts.length}/{active.total_facts})
              </span>
              {activeDisclosurePanel === "exhibits" ? (
                <ChevronUp className="h-3.5 w-3.5" />
              ) : (
                <ChevronDown className="h-3.5 w-3.5" />
              )}
            </button>

            <button
              type="button"
              onClick={() => togglePanel("invariants")}
              aria-expanded={activeDisclosurePanel === "invariants"}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                activeDisclosurePanel === "invariants" ? "nav-active" : "btn-ghost"
              }`}
            >
              <Gauge className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Quantitative Invariants</span>
              {activeDisclosurePanel === "invariants" ? (
                <ChevronUp className="h-3.5 w-3.5" />
              ) : (
                <ChevronDown className="h-3.5 w-3.5" />
              )}
            </button>

            <button
              type="button"
              onClick={() => togglePanel("personas")}
              aria-expanded={activeDisclosurePanel === "personas"}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                activeDisclosurePanel === "personas" ? "nav-active" : "btn-ghost"
              }`}
            >
              <Users className="h-3.5 w-3.5 text-[#60A5FA]" />
              <span>Board &amp; Ministerial Personas ({adversaries.length})</span>
              {activeDisclosurePanel === "personas" ? (
                <ChevronUp className="h-3.5 w-3.5" />
              ) : (
                <ChevronDown className="h-3.5 w-3.5" />
              )}
            </button>
          </div>
        </div>

        {/* Collapsible Panel 1: Dossier Exhibits */}
        {activeDisclosurePanel === "exhibits" && (
          <div className="hig-disclosure-drawer animate-hig-reveal p-4 space-y-3 text-xs">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold uppercase tracking-wider text-[#5EEAD4]">
                Field Recon &amp; Dossier Exhibits ({unlockedFacts.length} / {active.total_facts} Unlocked)
              </span>
              <span className="pill pill-teal font-mono text-[10px]">
                {Math.max(0, (active.total_facts || 5) - unlockedFacts.length)} Sealed
              </span>
            </div>

            {cmdBrief.fog_of_war_notice && (
              <div className="rounded-xl border border-[#E5B84B]/25 bg-[#E5B84B]/8 p-2.5 text-[11px] text-[#F3D78B]">
                <strong>Fog-of-War Advisory:</strong> {cmdBrief.fog_of_war_notice}
              </div>
            )}

            <div className="grid gap-2 sm:grid-cols-2">
              {unlockedFacts.map((f) => (
                <div
                  key={f.id}
                  className="rounded-xl border border-[#5EEAD4]/30 bg-[#5EEAD4]/8 p-3 space-y-1"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="flex items-center gap-1.5 font-semibold text-[#5EEAD4]">
                      <Unlock className="h-3.5 w-3.5" /> {f.id}: {f.title}
                    </span>
                    <span className="pill pill-emerald text-[9px]">UNLOCKED</span>
                  </div>
                  <p className="text-[#F5F5F7]/85 leading-relaxed">{f.content}</p>
                </div>
              ))}

              {Array.from({
                length: Math.max(0, (active.total_facts || 5) - unlockedFacts.length),
              }).map((_, idx) => (
                <div
                  key={`sealed-${idx}`}
                  className="rounded-xl border border-[#F5F5F7]/10 bg-[#090A0F]/60 px-3 py-2.5 flex items-center justify-between text-[#F5F5F7]/55"
                >
                  <span className="flex items-center gap-1.5">
                    <Lock className="h-3.5 w-3.5 text-[#E5B84B]" />
                    <span>
                      Sealed Exhibit #{unlockedFacts.length + idx + 1} (Probe rate/capacity in chat to unseal)
                    </span>
                  </span>
                  <span className="pill pill-amber text-[9px]">SEALED</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Collapsible Panel 2: Quantitative Invariants & Zombie Premise Audit */}
        {activeDisclosurePanel === "invariants" && (
          <div className="hig-disclosure-drawer animate-hig-reveal p-4 space-y-3 text-xs">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-[11px] font-bold uppercase tracking-wider text-[#E5B84B]">
                Quantitative Stock-Flow Invariants &amp; Decision Rules
              </span>
              <span className="pill pill-amber font-mono text-[10px]">
                Unit: {quantGuide.primary_unit || "physical rates"}
              </span>
            </div>

            <div className="grid gap-2.5 sm:grid-cols-2">
              <div className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 space-y-1.5">
                <div className="font-semibold text-[#F3D78B]">Primary Mission Objective</div>
                <p className="text-[#F5F5F7]/80 leading-relaxed">{cmdBrief.primary_objective}</p>
              </div>
              <div className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 space-y-1.5">
                <div className="font-semibold text-[#5EEAD4]">Required Command Invariants</div>
                <ul className="space-y-1 text-[#F5F5F7]/80">
                  {cmdBrief.hard_constraints.map((hc, i) => (
                    <li key={i}>• {hc}</li>
                  ))}
                </ul>
              </div>
            </div>

            {brokenOrUpdated.length > 0 && (
              <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 space-y-1.5">
                <div className="flex items-center gap-1.5 font-semibold text-rose-300">
                  <Skull className="h-3.5 w-3.5" />
                  <span>Tombstoned / Zombie Claims ({brokenOrUpdated.length})</span>
                </div>
                {brokenOrUpdated.map((item, idx) => (
                  <div key={idx} className="text-[11px] text-[#F5F5F7]/85">
                    • <strong>{item.claim}</strong> ({item.status}){item.reason ? ` — ${item.reason}` : ""}
                  </div>
                ))}
              </div>
            )}

            {active.debrief && (
              <div className="rounded-xl border border-[#E5B84B]/30 bg-[#E5B84B]/8 p-3 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-[#F3D78B]">Gatekeeper Invariant Audit</span>
                  <span className={`pill ${active.debrief.passed ? "pill-emerald" : "pill-amber"}`}>
                    {active.debrief.passed ? "PASSED" : "REVISION NEEDED"}
                  </span>
                </div>
                {debriefGatekeepers.map((gk, idx) => (
                  <div key={gk.id || idx} className="text-[11px] text-[#F5F5F7]/85">
                    <span className="font-mono font-bold text-[#E5B84B] mr-1.5">{gk.id}:</span>
                    {gk.invariant}
                  </div>
                ))}
              </div>
            )}

            {sealedReveal && (
              <div className="rounded-xl border border-emerald-400/30 bg-emerald-500/8 p-3 space-y-2">
                <div className="font-bold text-emerald-300">Unsealed Canonical Command Solution</div>
                <MarkdownMath content={sealedReveal.canonical_solution} />
              </div>
            )}
          </div>
        )}

        {/* Collapsible Panel 3: Board & Ministerial Persona Profiles + 2nd-Order Incentive Hazards */}
        {activeDisclosurePanel === "personas" && (
          <div className="hig-disclosure-drawer animate-hig-reveal p-4 space-y-3 text-xs">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold uppercase tracking-wider text-[#60A5FA]">
                Board &amp; Ministerial Adversary Personas (2nd-Order Incentive Crucible)
              </span>
              <span className="pill pill-blue text-[10px]">Adversarial Pushback Active</span>
            </div>

            <div className="grid gap-2.5 sm:grid-cols-2">
              {adversaries.map((adv, idx) => (
                <div
                  key={adv.persona_id || idx}
                  className="rounded-xl border border-[#F5F5F7]/12 bg-[#090A0F]/65 p-3 space-y-1.5"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-bold text-[#F5F5F7]">{adv.name}</span>
                    <span className="pill pill-amber text-[10px]">{adv.role}</span>
                  </div>
                  {adv.hostile_agenda && (
                    <p className="text-[11px] text-[#F5F5F7]/80">
                      <strong>Institutional Pressure:</strong> {adv.hostile_agenda}
                    </p>
                  )}
                  {adv.trap_demand && (
                    <p className="text-[11px] text-rose-300">
                      <strong>2nd-Order Trap to Reject:</strong> {adv.trap_demand}
                    </p>
                  )}
                </div>
              ))}
            </div>

            {incentiveHazards.length > 0 && (
              <div className="rounded-xl border border-amber-400/25 bg-amber-500/8 p-3 space-y-1.5">
                <div className="font-semibold text-[#F3D78B]">
                  Second-Order Incentive Hazards Monitored by Cold-Grader
                </div>
                {incentiveHazards.map((h, i) => (
                  <div key={h.hazard_id || i} className="text-[11px] text-[#F5F5F7]/80">
                    • <strong>{h.title}:</strong> {h.mechanism}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {isMicroRepair && (
          <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#E5B84B]/35 bg-[#E5B84B]/10 px-3 py-2 text-xs text-[#F3D78B]">
            <div className="flex items-center gap-2">
              <AlertOctagon className="h-4 w-4 shrink-0 text-[#E5B84B]" />
              <span>
                <strong>Micro-Repair Phase</strong> (Attempt {active.micro_repair_turns ?? 0} / 2) — address the missing quantitative or incentive gatekeeper directly in chat, or skip to unseal the canonical dossier.
              </span>
            </div>
          </div>
        )}
      </div>
    );

    const sideTabs: UnifiedSideTab[] = showSideCodex
      ? [
          {
            id: "codex",
            label: `Command Codex (${unlockedFacts.length}/${active.total_facts})`,
            icon: <Compass className="h-3.5 w-3.5 text-[#5EEAD4]" />,
            content: (
              <CodexWorkspacePanel
                trackName="Track 4 · Unconventional Command Case"
                contextId={`case_${active.case_id}`}
                briefMarkdown={active.messy_prompt}
              />
            ),
          },
        ]
      : [];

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
            className="btn-ghost rounded-xl px-2.5 py-1 text-[11px] text-[#5EEAD4] cursor-pointer"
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
            className="btn-ghost rounded-xl px-2.5 py-1 text-[11px] text-[#5EEAD4] cursor-pointer"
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
                  "Command Order: Allocate [X units/hr] to [Primary Sector] over [T hours], sacrifice [Non-essential load/route] to protect life-safety margin, and enforce police/corridor control against second-order panic. Falsifier: if measured rate drops below [Y threshold] at hour [H], immediately trigger backup protocol.",
              })
            }
            className="btn-ghost rounded-xl px-2.5 py-1 text-[11px] text-[#E5B84B] cursor-pointer"
          >
            + Insert Final Command &amp; Falsifier Template
          </button>
        )}

        <button
          type="button"
          onClick={() => setShowSideCodex((v) => !v)}
          className="btn-ghost rounded-xl px-2.5 py-1 text-[11px] text-[#F5F5F7]/75 cursor-pointer"
        >
          <Compass className="inline h-3.5 w-3.5 mr-1 text-[#5EEAD4]" />
          {showSideCodex ? "Hide Scratchpad" : "Open Scratchpad"}
        </button>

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
        trackLabel="Track 4 · Unconventional Command Case Engine"
        title={active.title}
        subtitle={`Arena: ${active.arena} · Tier ${active.tier} · Phase: ${active.phase}`}
        badges={
          <>
            <span className="pill pill-violet">{active.phase}</span>
            <span className="pill pill-amber">Tier {active.tier}</span>
            <span className="pill pill-teal">
              Exhibits {unlockedFacts.length}/{active.total_facts}
            </span>
          </>
        }
        progressPct={progressPct}
        onBack={() => navigate("/cases")}
        backLabel="All Command Cases"
        briefTitle="Active Crisis Dispatch"
        briefMarkdown={active.messy_prompt}
        briefExtra={commandProgressiveDisclosureHeader}
        externalDraftAppend={externalDraft}
        messages={chatMessages}
        submitting={sending}
        submittingLabel="Krishna is auditing your stock-flow arithmetic, 2nd-order incentives & causal chain…"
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
      {/* Apple HIG Hero */}
      <div className="cupertino-glass p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-2xl space-y-2">
            <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-[#E5B84B] font-bold">
              <Briefcase className="h-3.5 w-3.5" />
              <span>Track 4 · Unconventional Command &amp; Crisis Case Engine</span>
            </div>
            <h2 className="text-2xl font-bold tracking-tight text-[#F5F5F7]">
              Adversarial Natural-Disaster &amp; Military Command Crucibles. Zero Corporate Jargon.
            </h2>
            <p className="text-sm text-[#F5F5F7]/72">
              Hold executive command under a ticking clock. Dossier Exhibits, Quantitative Invariants, and Board/Ministerial Persona Profiles open on demand via progressive-disclosure drawers so your command room stays razor-focused.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <select
              aria-label="Select arena"
              value={selectedArena}
              onChange={(e) => setSelectedArena(e.target.value)}
              className="glass-input rounded-xl px-3 py-2 text-xs"
            >
              <option value="" className="bg-[#090A0F]">Random Command Arena</option>
              {arenas.map((a) => (
                <option key={a} value={a} className="bg-[#090A0F]">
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
              <option value={1} className="bg-[#090A0F]">Tier 1 (Tactical)</option>
              <option value={2} className="bg-[#090A0F]">Tier 2 (Adversarial)</option>
              <option value={3} className="bg-[#090A0F]">Tier 3 (Crucible)</option>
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

      {/* 8 Curated Unconventional Command Scenarios Grid */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-[#F5F5F7]">
            8 Unconventional Natural-Disaster &amp; Military Command Scenarios
          </h3>
          <span className="text-xs text-[#F5F5F7]/60">Click any scenario to take command immediately</span>
        </div>
        <div className="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
          {Object.entries(ARENA_LABELS).map(([arenaKey, meta]) => (
            <button
              key={arenaKey}
              type="button"
              disabled={creating}
              onClick={() => void handleCreate(arenaKey)}
              className="glass liquid-card-3d group flex flex-col justify-between gap-2.5 rounded-2xl p-4 text-left cursor-pointer disabled:opacity-50"
            >
              <div className="space-y-1.5">
                <span className="pill pill-amber text-[10px]">{meta.badge}</span>
                <h4 className="text-xs font-bold text-[#F5F5F7] group-hover:text-[#E5B84B] transition-colors">
                  {meta.title}
                </h4>
                <p className="text-[11px] text-[#F5F5F7]/65 leading-relaxed">{meta.subtitle}</p>
              </div>
              <span className="text-[11px] font-semibold text-[#5EEAD4]">
                Take Command →
              </span>
            </button>
          ))}
        </div>
      </div>

      {/* Search & Previous Case Sessions */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-[#F5F5F7]">
            Active &amp; Past Command Dossiers ({cases.length})
          </h3>
        </div>
        <div className="relative">
          <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[#F5F5F7]/45" />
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
              className="glass liquid-card-3d group flex flex-col gap-2.5 rounded-2xl p-4 text-left cursor-pointer"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="pill pill-amber">Tier {c.tier}</span>
                <span className={`pill ${c.phase === "COMPLETED" ? "pill-emerald" : "pill-violet"}`}>
                  {c.phase}
                </span>
              </div>
              <h3 className="text-sm font-bold text-[#F5F5F7] group-hover:text-[#E5B84B]">
                {c.title}
              </h3>
              <p className="text-xs text-[#F5F5F7]/60">{ARENA_LABELS[c.arena]?.title || c.arena}</p>
            </button>
          ))}
          {filteredCases.length === 0 && (
            <div className="glass col-span-full rounded-2xl p-8 text-center text-xs text-[#F5F5F7]/55">
              No active command dossiers yet. Click any of the 8 Command Scenarios above or &ldquo;Launch Command Case&rdquo; to begin.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
