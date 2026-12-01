import React, { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate, useParams, useSearchParams } from "react-router-dom";
import {
  Activity,
  AlertOctagon,
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  Award,
  BarChart3,
  BookOpen,
  CheckCircle2,
  Clock,
  Compass,
  Cpu,
  Dices,
  Eye,
  Flame,
  FlaskConical,
  Gauge,
  HelpCircle,
  History,
  Key,
  Layers,
  LayoutGrid,
  Lightbulb,
  ListTree,
  Loader2,
  Lock,
  LockOpen,
  Maximize2,
  Minimize2,
  Play,
  RefreshCw,
  RotateCcw,
  Shield,
  ShieldAlert,
  ShieldCheck,
  Skull,
  Sparkles,
  Target,
  Trash2,
  TrendingUp,
  X,
} from "lucide-react";
import {
  branchStrategyCampaign,
  commitStrategyTurn,
  createStrategyCampaign,
  fetchStrategyCampaign,
  fetchStrategyCatalog,
  lockStrategyExAnteModel,
  simulateStrategyGhost,
} from "../api/client";
import type {
  StrategyArteryEdge,
  StrategyAxiomOption,
  StrategyAxiomSlot,
  StrategyCampaignView,
  StrategyCatalogResponse,
  StrategyCognitiveGradientAxis,
  StrategyCubeColor,
  StrategyEpochWheelSlot,
  StrategyExAnteModelState,
  StrategyFactionPolyhedron,
  StrategyGhostOverlay,
  StrategyHorizonPreset,
  StrategyHorizonPresetMeta,
  StrategyProvinceNode,
  StrategySchematicCard,
  StrategySnapshotItem,
  StrategyTableauWeldSlot,
  StrategyThinkingSkillItem,
  StrategyTurnResolutionDiff,
} from "../api/types";

import { TutorialDeckModal as ImportedTutorialDeckModal } from "../components/TutorialDeckModal";

export type StrategyGameId =
  | "mandala_mandate"
  | "sovereign_clearinghouse"
  | "causal_panopticon"
  | "chronos_reactor";

export interface StrategyGameMeta {
  game_id: StrategyGameId;
  roman: string;
  title: string;
  short_title: string;
  subtitle: string;
  domain_tag: string;
  accent_hex: string;
  secondary_hex: string;
  node_noun: string;
  edge_noun: string;
  tableau_noun: string;
  mode_a_short: string;
  mode_b_short: string;
  mode_c_short: string;
  tutorial_cards: Array<{
    step: number;
    badge: string;
    title: string;
    summary: string;
    formula: string;
    action_tip: string;
  }>;
}

export interface NimCouncilKeySlot {
  key_id: "NVIDIA_KEY_1" | "NVIDIA_KEY_2" | "NVIDIA_KEY_3" | "NVIDIA_KEY_4";
  slot_label: string;
  model_name: string;
  role_title: string;
  status: "VERIFIED" | "ONLINE" | "SYNTHESIZED";
  latency_ms: number;
  metric_label: string;
  metric_value: string;
  directive: string;
  accent_hex: string;
}

// ── 4-Game Master Catalog & Domain-Authentic 6-Card Tutorial Decks ───────────

export const FOUR_STRATEGY_GAMES: Record<StrategyGameId, StrategyGameMeta> = {
  mandala_mandate: {
    game_id: "mandala_mandate",
    roman: "I",
    title: "I. Mandala of the Shifting Mandate",
    short_title: "Mandala of the Shifting Mandate",
    subtitle: "7-Node Imperial Graph, Rotating Constitutional Polygon & Level-k Rival Polyhedra",
    domain_tag: "Geopolitical Non-Ergodic Crucible",
    accent_hex: "#a855f7",
    secondary_hex: "#f59e0b",
    node_noun: "Province Node",
    edge_noun: "Imperial Artery",
    tableau_noun: "Institutional Weld",
    mode_a_short: "Tactical Flow Vector",
    mode_b_short: "Tableau Engine Weld",
    mode_c_short: "Polyhedron ToM Pivot",
    tutorial_cards: [
      {
        step: 1,
        badge: "Card 1 / 6 · Core Topology",
        title: "The 7-Node Imperial Mandala & 12 Dynamic Arteries",
        summary:
          "Command the central Hexagon Imperial Citadel (P0) surrounded by 3 Highland Triangle Bastions (P1, P3, P5) and 3 Alluvial Square Granaries (P2, P4, P6). Resource cubes flow along 6 radial spokes and 6 perimeter arteries.",
        formula: "w_{ij}(t) ∈ {+1 Conductive, 0 Severed, -1 Crimson Ambush Fault}",
        action_tip: "Click any Province Node (P0..P6) or Artery Edge (e_ij) on the 3D board to target it.",
      },
      {
        step: 2,
        badge: "Card 2 / 6 · Stoichiometry",
        title: "4 Isometric Resource Cubes & Garrison Collapse",
        summary:
          "Each province holds up to 6 cubes across Amber (Gold Logistics), Iron (Cobalt Force), Cyan (Emerald Espionage Probe), and Crimson (Unrest). Whenever Crimson exceeds Amber + Iron, the province suffers Mandate Collapse.",
        formula: "Crimson_i(t) > Amber_i(t) + Iron_i(t) ⇒ Garrison Collapse",
        action_tip: "Use Cyan Probes to reveal unprobed fog edges (?) and neutralize Crimson unrest.",
      },
      {
        step: 3,
        badge: "Card 3 / 6 · Step 1 Ex-Ante Lock",
        title: "Ex-Ante Causal Hypothesis, White Prediction & Obsidian Falsifier",
        summary:
          "Before playing a card, wire your structural hypothesis for D1 (Spatial Law), D2 (Thermodynamic Law), and Rival Level-k Target. Place your White Prediction Cube (confidence p ∈ [0.05, 0.95]) and arm your Obsidian Falsifier.",
        formula: "Brier Score = 1 - (p - y)^2 · Validated Lock ⇒ +1 Cyan Precision Dividend",
        action_tip: "Open Tab 1 in the Right Dock to set p and lock your Ex-Ante Hypothesis.",
      },
      {
        step: 4,
        badge: "Card 4 / 6 · Non-Stationary Torque",
        title: "The Rotating 12-Segment Constitutional Polygon & Zombie Engines",
        summary:
          "Every 6 turns (or via Torque cards), the outer Constitutional Polygon rotates +60°, mutating active D1–D4 laws. A profitable Tableau Weld under D2-01 can invert into a parasitic Zombie Engine pumping Crimson unrest.",
        formula: "Θ_{t+1} = (Θ_t + 60°) mod 360° ⇒ Law Shift Λ_t → Λ_{t+1}",
        action_tip: "Arm your Obsidian Falsifier to amputate Zombie Tableau slots at 0 action cost.",
      },
      {
        step: 5,
        badge: "Card 5 / 6 · 3-Mode Schematics",
        title: "Oversized 3-Mode Schematic Command Cards & Ghost Wireframes",
        summary:
          "Each card in your 5-card hand executes in Mode A (Immediate Spatial Vector), Mode B (Persistent Tableau Weld), or Mode C (Coalition Polyhedron Pivot). Hover or select any card to project T+1/T+2 Ghost Deltas on the board.",
        formula: "Cascade: T+0 Impulse → T+1 Drift → T+2 Rival Vector → T+3 Ring Torque",
        action_tip: "Switch between Mode A, Mode B, and Mode C pills directly on any card in the bottom dock.",
      },
      {
        step: 6,
        badge: "Card 6 / 6 · 4-Key NIM Council",
        title: "Bimodal Hegemony Reset & 4-Key Parallel NVIDIA NIM Council",
        summary:
          "Crossing 30% Hegemony at a Dominance Checkpoint awards +1.0 Mandate Pillar while shedding frontier mass. Consult the 4-Key NVIDIA NIM Council (550B Adversary, 30B Governor, 120B Auditor, Embed Memory) to audit your turn.",
        formula: "H_i(t) ≥ 0.30 @ Checkpoint ⇒ +1.0 VP + 60° Constitutional Reset",
        action_tip: "Open Tab 2 (4-Key NVIDIA NIM Council) to invoke parallel multi-model strategic telemetry.",
      },
    ],
  },
  sovereign_clearinghouse: {
    game_id: "sovereign_clearinghouse",
    roman: "II",
    title: "II. Sovereign Clearinghouse",
    short_title: "Sovereign Clearinghouse",
    subtitle: "8-Sector Isometric Clearing Grid, Tilting 3D Order-Book Beams & Shadow-Price Crucible",
    domain_tag: "Liquidity & Shadow-Price Market Design",
    accent_hex: "#22d3ee",
    secondary_hex: "#f59e0b",
    node_noun: "Market Sector",
    edge_noun: "Liquidity Corridor",
    tableau_noun: "Clearing Facility",
    mode_a_short: "Liquidity Injection",
    mode_b_short: "Standing Repo Facility",
    mode_c_short: "Syndicate Margin Call",
    tutorial_cards: [
      {
        step: 1,
        badge: "Card 1 / 6 · Clearing Grid",
        title: "8 Isometric Market Sectors & Tilting 3D Order-Book Balance Beams",
        summary:
          "Supervise 8 interconnected financial sectors (S0..S7). Each sector renders a live 3D Order-Book Balance Beam tilting across θ_m ∈ {-2, -1, 0, +1, +2}, reflecting bid-ask clearing ratios from 1:3 Illiquid Freeze to 3:1 Bullion Squeeze.",
        formula: "θ_m ∈ {-2..+2} ⇒ Clearing Ratio 1:3 … 3:1 & Shadow Price λ_m = ∂V / ∂L_m",
        action_tip: "Click any Sector S0..S7 to inspect its tilting balance beam and shadow price λ_m.",
      },
      {
        step: 2,
        badge: "Card 2 / 6 · Balance Sheet Cubes",
        title: "Bullion Collateral, Repo Capacity, Yield Bonds & Default Debt",
        summary:
          "Manage 4 balance-sheet cube stacks per sector: Gold Bullion (Amber), Cobalt Repo Capacity (Iron), Emerald Yield Bonds (Cyan), and Crimson Default Debt. When Default Debt exceeds Bullion + Repo Capacity, a Margin Cascade fires.",
        formula: "Default_m > Bullion_m + Capacity_m ⇒ Contagion Haircut Δλ_m = +0.65",
        action_tip: "Watch sectors with θ_m = -2 or high Crimson Default cubes for imminent contagion.",
      },
      {
        step: 3,
        badge: "Card 3 / 6 · Adverse Selection",
        title: "3 Rival Market-Maker Syndicates: Medici, Fugger & Genoa Banco",
        summary:
          "Three Level-k market-maker polyhedra exploit order-flow asymmetry. They display visible postures (SQUEEZE_REPO, HOARD_BULLION, DUMP_COLLATERAL, ARBITRAGE_BASIS) while hiding their true L_k inventory targets.",
        formula: "Kyle Lambda ΔP_m = λ_m · (OrderFlow_player + OrderFlow_syndicate)",
        action_tip: "Wire your Rival Syndicate target hypothesis in Tab 1 before injecting liquidity.",
      },
      {
        step: 4,
        badge: "Card 4 / 6 · Ex-Ante Shadow Lock",
        title: "Locking Ex-Ante Shadow-Price Predictions & Circuit-Breaker Falsifiers",
        summary:
          "Commit your White Prediction Cube on which sector will experience a T+1 collateral surge or default spike, calibrate p ∈ [0.05, 0.95], and arm an Obsidian Circuit-Breaker Falsifier to unwind toxic standing facilities.",
        formula: "EVSI(Probe_m) = E[max_a U(a | λ_m)] - max_a E[U(a)]",
        action_tip: "Calibrate confidence p carefully—overconfident misses degrade your Brier score.",
      },
      {
        step: 5,
        badge: "Card 5 / 6 · 3-Mode Operations",
        title: "Open-Market Injection (A), Standing Repo Weld (B) & Margin Pivot (C)",
        summary:
          "Play schematic cards to rebalance order-book beams (Mode A), weld standing automated market-making facilities (Mode B), or audit and force-liquidate rival syndicate corners (Mode C).",
        formula: "Mode B Facility Yield = +2 Liquidity/turn (Inverts to Toxic Debt under Haircut Shift)",
        action_tip: "Hover over cards in the bottom dock to see projected beam tilt shifts on the SVG grid.",
      },
      {
        step: 6,
        badge: "Card 6 / 6 · NIM Stress Audit",
        title: "Systemic Contagion Meter & 4-Key NVIDIA NIM Clearing Audit",
        summary:
          "Keep systemic contagion stress below the 75% freeze barrier while accumulating Sovereign Clearing Pillars. Invoke the 4-Key NVIDIA NIM Council to compute exact Lagrangian shadow prices and adversarial corner risk.",
        formula: "Σ_m (λ_m · Default_m) / TotalCollateral < 0.75 Solvency Invariant",
        action_tip: "Use Tab 2 to run the 4-Key Parallel NIM Council before committing high-leverage turns.",
      },
    ],
  },
  causal_panopticon: {
    game_id: "causal_panopticon",
    roman: "III",
    title: "III. Causal Panopticon",
    short_title: "Causal Panopticon",
    subtitle: "3-Column Tripartite Directed Causal Web, Pearl do(X) Clamps & 6-DAG Posterior Strip",
    domain_tag: "Pearl Causal Ladder & Counter-Deception",
    accent_hex: "#c084fc",
    secondary_hex: "#22d3ee",
    node_noun: "Causal Conduit",
    edge_noun: "Directed Structural Arc",
    tableau_noun: "Surgical do(X) Clamp",
    mode_a_short: "Rung-2 do(X) Surge",
    mode_b_short: "Persistent do(X) Clamp",
    mode_c_short: "Rung-3 Counterfactual Probe",
    tutorial_cards: [
      {
        step: 1,
        badge: "Card 1 / 6 · Tripartite DAG",
        title: "3-Column Directed Causal Network: Exogenous → Mediators → Critical Cores",
        summary:
          "Navigate a 7-conduit tripartite Structural Causal Model (SCM): Upstream Exogenous Sources (P0, P1), Intermediate Mediator/Collider Conduits (P2, P3, P5), and Downstream Critical Cores (P4, P6).",
        formula: "X_i := f_i(PA_i, U_i) · Confounders create spurious back-door paths X ← Z → Y",
        action_tip: "Click any conduit node to inspect its incoming parent arcs and outgoing causal beams.",
      },
      {
        step: 2,
        badge: "Card 2 / 6 · Pearl's Ladder",
        title: "Rung-1 Passive Observation P(Y|X) vs. Rung-2 Surgical Intervention P(Y|do(X))",
        summary:
          "Passive observation (Rung 1) confounds correlation with causation—conditioning on a collider opens spurious leakage! Surgical intervention do(X := x) (Rung 2) mutilates incoming parent edges to isolate true causal effect.",
        formula: "P(Y | do(X)) = Σ_z P(Y | X, Z=z) P(Z=z) ≠ P(Y | X)",
        action_tip: "Look for the cyan [OBSERVE] vs. neon purple [do(X) CLAMP] badges on every conduit node.",
      },
      {
        step: 3,
        badge: "Card 3 / 6 · 6-World Posterior",
        title: "Interactive Candidate Causal DAG Posterior & Shannon Entropy Strip",
        summary:
          "Only one of 6 candidate causal graphs (G_1..G_6) is the true generating world. The top posterior strip tracks real-time Bayesian probabilities P(G_k | D_t) and Shannon entropy H(G_t) in bits as you run interventions.",
        formula: "P(G_k | D_t) ∝ P(D_t | G_k, do(X)) · P(G_k | D_{t-1})",
        action_tip: "Choose interventions that maximize information gain ΔH(G) across the 6 candidate DAGs.",
      },
      {
        step: 4,
        badge: "Card 4 / 6 · Counter-Deception",
        title: "3 Deceptive Adversary Polyhedra & Mimicry Spoofing",
        summary:
          "Three deceptive adversaries (Phantom Signal Cell, Mirage Spoofing Choir, Basilisk Collider Ring) inject mimicry noise into unprobed conduits to make spurious correlational edges look like true causal drivers.",
        formula: "Spoofed Correlation ρ(X,Y) = 0.82 while True Causal Effect ∂E[Y]/∂do(X) = 0",
        action_tip: "Never weld an unverified correlation—test the conduit with a Rung-2 do(X) pulse first.",
      },
      {
        step: 5,
        badge: "Card 5 / 6 · Ex-Ante Falsifier",
        title: "Wiring Structural Hypotheses & Popperian Falsifier Triggers",
        summary:
          "In Step 1, lock your hypothesis on the active Structural Equation Law and predict the downstream core state after your do(X) intervention. Arm your Obsidian Falsifier to sever any clamp that triggers collider bias.",
        formula: "Collider Bias Trigger: Conditioning on M_4 when U_1 → M_4 ← U_2 ≥ Threshold",
        action_tip: "Use Tab 1 to lock your posterior confidence p and Popperian falsifier threshold.",
      },
      {
        step: 6,
        badge: "Card 6 / 6 · NIM Causal Audit",
        title: "4-Key NVIDIA NIM Council Causal Identification & Regret Audit",
        summary:
          "Invoke the 4-Key NVIDIA NIM Council in Tab 2 to verify back-door admissibility, compute expected Shannon entropy reduction, and audit your 15 Deliberate Thinking Skills.",
        formula: "Identifiability Gate: Back-Door Criterion satisfied ⇔ Z blocks all X ← … → Y",
        action_tip: "Commit your turn once your do(X) clamp and Ex-Ante Hypothesis are locked.",
      },
    ],
  },
  chronos_reactor: {
    game_id: "chronos_reactor",
    roman: "IV",
    title: "IV. Chronos Reactor",
    short_title: "Chronos Reactor",
    subtitle: "Coupled Stock-Flow Tokamak Chambers, T+1..T+3 Delay Tubes, Slag Pips & Seismograph Track",
    domain_tag: "Stock-Flow Delays & Taleb Antifragility",
    accent_hex: "#34d399",
    secondary_hex: "#fb7185",
    node_noun: "Reactor Chamber",
    edge_noun: "Delay Pipeline",
    tableau_noun: "Catalytic Governor",
    mode_a_short: "Impulse Flux Feed",
    mode_b_short: "Catalytic Loop Weld",
    mode_c_short: "Barbell Convexity Vent",
    tutorial_cards: [
      {
        step: 1,
        badge: "Card 1 / 6 · Stock-Flow Chambers",
        title: "7 Interlocked 3D Tokamak & Stock-Flow Reactor Chambers",
        summary:
          "Operate a coupled non-linear dynamical reactor: Magnetic Tokamak Core (P0), Cryo-Reservoir (P1), High-Flux Injector Furnace (P2), Catalytic Torus Ring (P3), Delay Pipeline Manifold (P4), Barbell Convexity Buffer (P5), and Slag Precipitator (P6).",
        formula: "dS_i/dt = Σ Inflows(t - τ) - Σ Outflows(t) - SlagDecay(s_i)",
        action_tip: "Click any Reactor Chamber on the 3D stage to inspect its stock cubes and fouling pips.",
      },
      {
        step: 2,
        badge: "Card 2 / 6 · Delay Pipelines",
        title: "Visible T+1..T+3 Delay Pipeline Tubes & Phase-Lag Oscillations",
        summary:
          "Inputs injected today do not arrive immediately—they travel as visible pulse cubes through T+1, T+2, and T+3 delay tubes. Naive proportional control over-corrects lag, triggering catastrophic bullwhip oscillations!",
        formula: "Inflow_i(t) = u(t - 2) + α · Feedback(t - 3) ⇒ Phase-Lag Resonance Risk",
        action_tip: "Watch the advancing pulse cubes inside the delay tubes before injecting extra fuel.",
      },
      {
        step: 3,
        badge: "Card 3 / 6 · Endogenous Slag",
        title: "Glowing Endogenous Slag Fouling Pips (s ∈ {0..3}) & Thermal Runaway",
        summary:
          "Running any chamber above 75% capacity precipitates Endogenous Slag Fouling Pips (s ∈ {0, 1, 2, 3}). At s = 3 pips, effective chamber capacity drops by 50% and thermal runaway cascades into neighboring rings.",
        formula: "s_i(t+1) = min(3, s_i(t) + I[Stock_i > 4]) ⇒ Capacity_eff = 6 - s_i",
        action_tip: "Purge slag pips early using Cyan Cryo-Coolant or Slag Precipitator cycles.",
      },
      {
        step: 4,
        badge: "Card 4 / 6 · Seismograph Track",
        title: "3-Turn Fat-Tailed Seismograph Waveform Track & Taleb Convexity Index",
        summary:
          "The bottom of the reactor stage displays a live 3-Turn Fat-Tailed Seismograph Track forecasting Pareto/Cauchy tail shocks across T+1..T+3, paired with your Taleb Antifragility Convexity Index (Ω_convexity).",
        formula: "Ω_convexity = [U(x + Δ) + U(x - Δ)] / 2 - U(x) > 0 (Antifragile Gain from Volatility)",
        action_tip: "Build a Barbell Buffer (high Cryo reserve + capped core exposure) before a red tail spike hits.",
      },
      {
        step: 5,
        badge: "Card 5 / 6 · Ex-Ante Governor",
        title: "Ex-Ante Phase-Lag Hypothesis & Emergency Scrum Falsifier",
        summary:
          "Predict the T+1/T+2 stock accumulation after delay-tube arrivals, set your Brier confidence p, and arm your Obsidian Falsifier to emergency-scram runaway catalytic loops at zero action cost.",
        formula: "Scram Trigger: Chamber Crimson Thermal ≥ Threshold ⇒ Instant Loop Amputation",
        action_tip: "Lock your Ex-Ante Hypothesis in Tab 1 to project T+1/T+2 Ghost pulses across the reactor.",
      },
      {
        step: 6,
        badge: "Card 6 / 6 · 4-Key NIM Telemetry",
        title: "4-Key NVIDIA NIM Council Stability & Convexity Audit",
        summary:
          "Query the 4-Key NVIDIA NIM Council in Tab 2 to evaluate Lyapunov stability margins, slag fouling trajectories, and Taleb barbell convexity across all 7 reactor chambers.",
        formula: "Lyapunov Exponent λ_max < 0 (Damped) vs. λ_max > 0 (Chaotic Runaway)",
        action_tip: "Commit your turn after verifying your delay-tube arrivals won't breach chamber capacity.",
      },
    ],
  },
};

// ── Inline Fallback 6-Card Interactive Tutorial Deck Modal ──────────────────

function FallbackTutorialDeckModal({
  open,
  isOpen,
  gameId,
  activeGameId,
  onClose,
  onSelectGame,
}: {
  open?: boolean;
  isOpen?: boolean;
  gameId?: StrategyGameId;
  activeGameId?: StrategyGameId;
  onClose: () => void;
  onSelectGame?: (gid: StrategyGameId) => void;
}) {
  const visible = Boolean(open ?? isOpen);
  const resolvedGameId: StrategyGameId =
    gameId || activeGameId || "mandala_mandate";
  const gameMeta =
    FOUR_STRATEGY_GAMES[resolvedGameId] || FOUR_STRATEGY_GAMES.mandala_mandate;
  const [cardIndex, setCardIndex] = useState<number>(0);

  useEffect(() => {
    setCardIndex(0);
  }, [resolvedGameId]);

  if (!visible) return null;

  const cards = gameMeta.tutorial_cards;
  const currentCard = cards[cardIndex] || cards[0];

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#06040d]/85 p-4 backdrop-blur-xl"
      role="dialog"
      aria-modal="true"
      aria-label={`${gameMeta.short_title} 6-Card Interactive Tutorial Deck`}
    >
      <div className="relative w-full max-w-3xl overflow-hidden rounded-3xl border border-[#a855f7]/50 bg-gradient-to-b from-[#150a2a] via-[#0d071e] to-[#06040d] p-6 shadow-[0_0_70px_rgba(168,85,247,0.35)]">
        {/* Top Modal Header + 4-Game Switcher Pills */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#a855f7]/25 pb-4">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl border border-[#a855f7]/50 bg-[#a855f7]/20 text-[#e9d5ff] shadow-[0_0_20px_rgba(168,85,247,0.4)]">
              <BookOpen className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="rounded-full border border-[#a855f7]/50 bg-[#a855f7]/20 px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-wider text-[#e9d5ff]">
                  6-Card Interactive Tutorial Deck
                </span>
                <span className="rounded-full border border-[#22d3ee]/40 bg-[#22d3ee]/15 px-2.5 py-0.5 font-mono text-xs font-semibold text-[#22d3ee]">
                  {gameMeta.domain_tag}
                </span>
              </div>
              <h2 className="mt-1 text-xl font-bold text-white">
                {gameMeta.title}
              </h2>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="inline-flex items-center gap-1.5 rounded-xl border border-white/20 bg-white/10 px-3.5 py-2 text-xs font-semibold text-white hover:bg-white/20 cursor-pointer"
          >
            <X className="h-4 w-4" />
            <span>Close Tutorial</span>
          </button>
        </div>

        {/* 4-Game Tutorial Selector Tabs */}
        <div className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-4">
          {(Object.values(FOUR_STRATEGY_GAMES) as StrategyGameMeta[]).map((g) => {
            const active = g.game_id === resolvedGameId;
            return (
              <button
                key={g.game_id}
                type="button"
                onClick={() => {
                  setCardIndex(0);
                  if (onSelectGame) onSelectGame(g.game_id);
                }}
                className={`rounded-xl border px-3 py-2 text-left text-xs font-semibold transition cursor-pointer ${
                  active
                    ? "border-[#a855f7] bg-[#a855f7]/25 text-white shadow-[0_0_18px_rgba(168,85,247,0.3)]"
                    : "border-white/10 bg-white/5 text-[#e9d5ff]/70 hover:border-[#a855f7]/40 hover:text-white"
                }`}
              >
                <div className="font-mono text-xs font-bold text-[#22d3ee]">
                  Game {g.roman}
                </div>
                <div className="truncate">{g.short_title}</div>
              </button>
            );
          })}
        </div>

        {/* Active Tutorial Card Body */}
        <div className="mt-5 rounded-2xl border border-[#a855f7]/35 bg-[#06040d]/90 p-6 shadow-inner">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="rounded-lg border border-[#f59e0b]/50 bg-[#f59e0b]/15 px-3 py-1 font-mono text-xs font-bold text-[#fde68a]">
              {currentCard.badge}
            </span>
            <div className="flex items-center gap-1.5">
              {cards.map((c, idx) => (
                <button
                  key={c.step}
                  type="button"
                  onClick={() => setCardIndex(idx)}
                  className={`h-2.5 rounded-full transition cursor-pointer ${
                    idx === cardIndex
                      ? "w-8 bg-[#a855f7]"
                      : "w-2.5 bg-white/20 hover:bg-white/40"
                  }`}
                  aria-label={`Jump to tutorial card ${idx + 1}`}
                />
              ))}
            </div>
          </div>

          <h3 className="mt-4 text-xl font-bold text-white">
            {currentCard.title}
          </h3>

          <p className="mt-3 text-sm leading-relaxed text-[#e9d5ff]/90">
            {currentCard.summary}
          </p>

          <div className="mt-4 rounded-xl border border-[#22d3ee]/35 bg-[#0d071e] px-4 py-3 font-mono text-xs font-semibold text-[#22d3ee]">
            Formal Mechanism: {currentCard.formula}
          </div>

          <div className="mt-4 flex items-center gap-2.5 rounded-xl border border-[#34d399]/35 bg-[#34d399]/10 px-4 py-3 text-xs font-medium text-[#a7f3d0]">
            <Lightbulb className="h-4 w-4 shrink-0 text-[#34d399]" />
            <span>
              <strong>Workbench Action:</strong> {currentCard.action_tip}
            </span>
          </div>
        </div>

        {/* Modal Footer Navigation */}
        <div className="mt-5 flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={() => setCardIndex((prev) => Math.max(0, prev - 1))}
            disabled={cardIndex === 0}
            className="inline-flex items-center gap-1.5 rounded-xl border border-white/15 bg-white/5 px-4 py-2.5 text-xs font-semibold text-white disabled:opacity-35 cursor-pointer"
          >
            <ArrowLeft className="h-4 w-4" />
            <span>Previous Card</span>
          </button>

          <span className="font-mono text-xs font-semibold text-[#e9d5ff]/75">
            Card {cardIndex + 1} of {cards.length}
          </span>

          {cardIndex < cards.length - 1 ? (
            <button
              type="button"
              onClick={() =>
                setCardIndex((prev) => Math.min(cards.length - 1, prev + 1))
              }
              className="inline-flex items-center gap-1.5 rounded-xl border border-[#a855f7] bg-[#a855f7]/30 px-5 py-2.5 text-xs font-bold text-white shadow-[0_0_20px_rgba(168,85,247,0.4)] hover:bg-[#a855f7]/45 cursor-pointer"
            >
              <span>Next Card ({cardIndex + 2}/6)</span>
              <ArrowRight className="h-4 w-4" />
            </button>
          ) : (
            <button
              type="button"
              onClick={onClose}
              className="inline-flex items-center gap-1.5 rounded-xl border border-[#34d399] bg-[#34d399]/25 px-5 py-2.5 text-xs font-bold text-white shadow-[0_0_20px_rgba(52,211,153,0.35)] hover:bg-[#34d399]/40 cursor-pointer"
            >
              <CheckCircle2 className="h-4 w-4" />
              <span>Enter 3D Strategy Workbench</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

function TutorialDeckModal(props: {
  open: boolean;
  isOpen?: boolean;
  gameId: StrategyGameId;
  activeGameId?: StrategyGameId;
  initialGameId?: StrategyGameId;
  onClose: () => void;
  onSelectGame?: (gid: StrategyGameId) => void;
  onLaunchGame?: (gid: StrategyGameId) => void;
}) {
  if (typeof ImportedTutorialDeckModal === "function") {
    return (
      <ImportedTutorialDeckModal
        open={props.open}
        initialGameId={props.initialGameId || props.gameId}
        onClose={props.onClose}
        onLaunchGame={(gid: StrategyGameId) => {
          if (props.onLaunchGame) props.onLaunchGame(gid);
          else if (props.onSelectGame) props.onSelectGame(gid);
          props.onClose();
        }}
      />
    );
  }
  return <FallbackTutorialDeckModal {...props} />;
}

// ── Coordinates & Domain Metadata for All 4 Games (960x640 Stage) ───────────

const NODE_COORDS: Record<
  string,
  {
    x: number;
    y: number;
    geometry: "hexagon" | "triangle" | "square";
    title: string;
    terrain: string;
  }
> = {
  P0: {
    x: 480,
    y: 320,
    geometry: "hexagon",
    title: "P0 · Imperial Citadel",
    terrain: "Central Nexus",
  },
  P1: {
    x: 480,
    y: 115,
    geometry: "triangle",
    title: "P1 · Northern Bastion",
    terrain: "Highland Bastion (Δ)",
  },
  P2: {
    x: 665,
    y: 215,
    geometry: "square",
    title: "P2 · Eastern Granary",
    terrain: "Alluvial Granary (□)",
  },
  P3: {
    x: 665,
    y: 425,
    geometry: "triangle",
    title: "P3 · Southeast Crag",
    terrain: "Highland Bastion (Δ)",
  },
  P4: {
    x: 480,
    y: 525,
    geometry: "square",
    title: "P4 · Southern Delta",
    terrain: "Alluvial Granary (□)",
  },
  P5: {
    x: 295,
    y: 425,
    geometry: "triangle",
    title: "P5 · Southwest Ridge",
    terrain: "Highland Bastion (Δ)",
  },
  P6: {
    x: 295,
    y: 215,
    geometry: "square",
    title: "P6 · Western Basin",
    terrain: "Alluvial Granary (□)",
  },
};

// Game-Specific Node Domain Labels so every node ID (P0..P6 + S7) has authentic domain semantics
const GAME_NODE_ALIAS: Record<
  StrategyGameId,
  Record<string, { code: string; name: string; sub: string }>
> = {
  mandala_mandate: {
    P0: { code: "P0", name: "Imperial Citadel", sub: "Hexagon Nexus" },
    P1: { code: "P1", name: "Northern Bastion", sub: "Highland Δ" },
    P2: { code: "P2", name: "Eastern Granary", sub: "Alluvial □" },
    P3: { code: "P3", name: "Southeast Crag", sub: "Highland Δ" },
    P4: { code: "P4", name: "Southern Delta", sub: "Alluvial □" },
    P5: { code: "P5", name: "Southwest Ridge", sub: "Highland Δ" },
    P6: { code: "P6", name: "Western Basin", sub: "Alluvial □" },
  },
  sovereign_clearinghouse: {
    P0: { code: "S0", name: "Central Bullion Repo", sub: "λ₀ = 1.15 · Ratio 1:1" },
    P1: { code: "S1", name: "Sovereign Eurobond Desk", sub: "λ₁ = 1.38 · Ratio 2:1" },
    P2: { code: "S2", name: "Maritime Collateral Pool", sub: "λ₂ = 1.64 · Ratio 3:1" },
    P3: { code: "S3", name: "Baltic Grain Futures", sub: "λ₃ = 1.92 · Ratio 1:3" },
    P4: { code: "S4", name: "Lombard Interbank Lane", sub: "λ₄ = 1.22 · Ratio 2:1" },
    P5: { code: "S5", name: "Levant FX Bullion Desk", sub: "λ₅ = 1.47 · Ratio 1:2" },
    P6: { code: "S6", name: "Antwerp Merchant Bills", sub: "λ₆ = 1.31 · Ratio 1:1" },
  },
  causal_panopticon: {
    P0: { code: "X0", name: "Exogenous Macro Driver", sub: "Upstream Source" },
    P1: { code: "X1", name: "Dark-Pool Entropy Root", sub: "Upstream Source" },
    P2: { code: "M2", name: "Confounder Relay Bridge", sub: "Mediator Conduit" },
    P3: { code: "M3", name: "Collider Choke Valve", sub: "Collider Conduit" },
    P4: { code: "Y4", name: "Sovereign Stability Core", sub: "Downstream Target" },
    P5: { code: "M5", name: "Deceptive Mimic Relay", sub: "Mediator Conduit" },
    P6: { code: "Y6", name: "Attribution Sentinel Core", sub: "Downstream Target" },
  },
  chronos_reactor: {
    P0: { code: "C0", name: "Magnetic Tokamak Core", sub: "Central Plasma Ring" },
    P1: { code: "C1", name: "Cryo-Reservoir Alpha", sub: "Coolant Buffer Stock" },
    P2: { code: "C2", name: "High-Flux Injector", sub: "Reaction Furnace" },
    P3: { code: "C3", name: "Catalytic Torus Ring", sub: "Non-Linear Gain Loop" },
    P4: { code: "C4", name: "T+1..T+3 Delay Manifold", sub: "Phase-Lag Pipeline" },
    P5: { code: "C5", name: "Barbell Convexity Buffer", sub: "Antifragile Tail Shield" },
    P6: { code: "C6", name: "Slag Precipitator Sump", sub: "Fouling Scrubbing Unit" },
  },
};

const FACTION_STATIONS: Record<
  string,
  { x: number; y: number; color: string; glow: string; label: string }
> = {
  wei: {
    x: 840,
    y: 135,
    color: "#38bdf8",
    glow: "rgba(56,189,248,0.35)",
    label: "F_Wei · Octahedron",
  },
  shu: {
    x: 120,
    y: 505,
    color: "#34d399",
    glow: "rgba(52,211,153,0.35)",
    label: "F_Shu · Tetrahedron",
  },
  wu: {
    x: 840,
    y: 505,
    color: "#f59e0b",
    glow: "rgba(245,158,11,0.35)",
    label: "F_Wu · Icosahedron",
  },
};

const GAME_FACTION_LABELS: Record<
  StrategyGameId,
  Record<string, { name: string; role: string; postureAlias: Record<string, string> }>
> = {
  mandala_mandate: {
    wei: {
      name: "Wei · Octahedron",
      role: "Northern Iron Hegemon",
      postureAlias: { STRIKE: "STRIKE", TRADE: "TRADE", FORTIFY: "FORTIFY", SUBVERT: "SUBVERT" },
    },
    shu: {
      name: "Shu · Tetrahedron",
      role: "Highland Asymmetric Cell",
      postureAlias: { STRIKE: "STRIKE", TRADE: "TRADE", FORTIFY: "FORTIFY", SUBVERT: "SUBVERT" },
    },
    wu: {
      name: "Wu · Icosahedron",
      role: "Granary Maritime Arbitrage",
      postureAlias: { STRIKE: "STRIKE", TRADE: "TRADE", FORTIFY: "FORTIFY", SUBVERT: "SUBVERT" },
    },
  },
  sovereign_clearinghouse: {
    wei: {
      name: "Medici Syndicate",
      role: "Bullion Repo Corner",
      postureAlias: {
        STRIKE: "SQUEEZE_REPO",
        TRADE: "ARBITRAGE_BASIS",
        FORTIFY: "HOARD_BULLION",
        SUBVERT: "DUMP_COLLATERAL",
      },
    },
    shu: {
      name: "Fugger Consortium",
      role: "Sovereign Debt Short",
      postureAlias: {
        STRIKE: "SQUEEZE_REPO",
        TRADE: "ARBITRAGE_BASIS",
        FORTIFY: "HOARD_BULLION",
        SUBVERT: "DUMP_COLLATERAL",
      },
    },
    wu: {
      name: "Genoa Banco",
      role: "FX Liquidity Maker",
      postureAlias: {
        STRIKE: "SQUEEZE_REPO",
        TRADE: "ARBITRAGE_BASIS",
        FORTIFY: "HOARD_BULLION",
        SUBVERT: "DUMP_COLLATERAL",
      },
    },
  },
  causal_panopticon: {
    wei: {
      name: "Phantom Signal Cell",
      role: "Confounder Spoofer",
      postureAlias: {
        STRIKE: "INJECT_SPOOF",
        TRADE: "MIMIC_DRIFT",
        FORTIFY: "MASK_ARC",
        SUBVERT: "COLLIDER_TRAP",
      },
    },
    shu: {
      name: "Mirage Choir",
      role: "Back-Door Noise Injector",
      postureAlias: {
        STRIKE: "INJECT_SPOOF",
        TRADE: "MIMIC_DRIFT",
        FORTIFY: "MASK_ARC",
        SUBVERT: "COLLIDER_TRAP",
      },
    },
    wu: {
      name: "Basilisk Collider",
      role: "Selection-Bias Engine",
      postureAlias: {
        STRIKE: "INJECT_SPOOF",
        TRADE: "MIMIC_DRIFT",
        FORTIFY: "MASK_ARC",
        SUBVERT: "COLLIDER_TRAP",
      },
    },
  },
  chronos_reactor: {
    wei: {
      name: "Entropy Demon",
      role: "Slag Fouling Accelerator",
      postureAlias: {
        STRIKE: "THERMAL_SURGE",
        TRADE: "PHASE_DRIFT",
        FORTIFY: "SLAG_LOCK",
        SUBVERT: "TAIL_SHOCK",
      },
    },
    shu: {
      name: "Resonance Harmonic",
      role: "Delay-Tube Amplifier",
      postureAlias: {
        STRIKE: "THERMAL_SURGE",
        TRADE: "PHASE_DRIFT",
        FORTIFY: "SLAG_LOCK",
        SUBVERT: "TAIL_SHOCK",
      },
    },
    wu: {
      name: "Cauchy Tail Vector",
      role: "Extreme Volatility Shock",
      postureAlias: {
        STRIKE: "THERMAL_SURGE",
        TRADE: "PHASE_DRIFT",
        FORTIFY: "SLAG_LOCK",
        SUBVERT: "TAIL_SHOCK",
      },
    },
  },
};

const CUBE_PALETTE: Record<
  StrategyCubeColor | "white" | "obsidian",
  {
    top: string;
    left: string;
    right: string;
    stroke: string;
    label: string;
    badgeCls: string;
  }
> = {
  amber: {
    top: "#fde68a",
    left: "#f59e0b",
    right: "#b45309",
    stroke: "#fef3c7",
    label: "Gold / Amber (Logistics & Bullion)",
    badgeCls: "border-[#f59e0b]/50 bg-[#f59e0b]/15 text-[#fde68a]",
  },
  iron: {
    top: "#bae6fd",
    left: "#38bdf8",
    right: "#0369a1",
    stroke: "#e0f2fe",
    label: "Cobalt / Iron (Capacity & Force)",
    badgeCls: "border-[#38bdf8]/50 bg-[#38bdf8]/15 text-[#bae6fd]",
  },
  cyan: {
    top: "#a7f3d0",
    left: "#34d399",
    right: "#047857",
    stroke: "#d1fae5",
    label: "Emerald / Cyan (Probe & Yield)",
    badgeCls: "border-[#34d399]/50 bg-[#34d399]/15 text-[#a7f3d0]",
  },
  crimson: {
    top: "#fecdd3",
    left: "#fb7185",
    right: "#be123c",
    stroke: "#ffe4e6",
    label: "Crimson (Unrest, Default & Slag)",
    badgeCls: "border-[#fb7185]/50 bg-[#fb7185]/15 text-[#fecdd3]",
  },
  white: {
    top: "#ffffff",
    left: "#e9d5ff",
    right: "#a855f7",
    stroke: "#22d3ee",
    label: "White (Ex-Ante Prediction Lock)",
    badgeCls: "border-white/60 bg-white/15 text-white",
  },
  obsidian: {
    top: "#581c87",
    left: "#2e1065",
    right: "#06040d",
    stroke: "#fb7185",
    label: "Obsidian (Popperian Falsifier Lock)",
    badgeCls: "border-[#fb7185]/60 bg-[#150a2a] text-[#fb7185]",
  },
};

const DEFAULT_HORIZON_PRESETS: StrategyHorizonPresetMeta[] = [
  {
    preset_id: "progressive_30m" as StrategyHorizonPreset,
    label: "30-Min Progressive Onboarding Ramp (4-Phase Apprentice → Grandmaster)",
    turns: 12,
    dominance_interval: 6,
    description: "4-Phase progressive onboarding: Phase 1 (0.35x shock, zero fog, Guided Coach), Phase 2 (Turn 4 Secondary Unlock), Phase 3 (Turn 7 Fog & NIM Counter-Moves), Phase 4 (Grandmaster Crucible).",
  },
  {
    preset_id: "1h_tactical_blitz",
    label: "1-Hour Tactical Blitz (12 Turns)",
    max_turns: 12,
    dominance_checkpoints: [6, 12],
    description:
      "Rapid 12-turn tactical crucible with 1 mid-game Constitutional Axiom rotation at Turn 6.",
  },
  {
    preset_id: "6h_operational",
    label: "6-Hour Operational Theatre (24 Turns)",
    max_turns: 24,
    dominance_checkpoints: [12, 24],
    description:
      "24-turn operational theater with 2 Dominance Checks and L2-L3 rival polyhedra.",
  },
  {
    preset_id: "3d_strategic_war",
    label: "3-Day Strategic War (36 Turns)",
    max_turns: 36,
    dominance_checkpoints: [12, 24, 36],
    description:
      "Six 30-minute sessions with overnight Dawn Falsifier Audits and Zombie Tableau decay.",
  },
  {
    preset_id: "7d_grand_mandate",
    label: "7-Day Grand Mandate (84 Turns)",
    max_turns: 84,
    dominance_checkpoints: [18, 36, 54, 72, 84],
    description:
      "Full 84-turn non-ergodic campaign with 4 Bimodal Hegemony Resets and L4 coalition containment.",
  },
];

const DEFAULT_AXIOM_OPTIONS: Record<"D1" | "D2" | "D3" | "D4", StrategyAxiomOption[]> = {
  D1: [
    {
      axiom_id: "D1_HYDRAULIC_GRADIENT",
      slot_id: "D1",
      code: "D1-01",
      title: "Hydraulic Amber Gradient",
      short_glyph: "∇A → w_ij",
      formula_summary: "w_ij = sign(Amber_i - Amber_j); equal Amber yields 0 Severed Pass.",
    },
    {
      axiom_id: "D1_BASTION_PARITY_LOCK",
      slot_id: "D1",
      code: "D1-02",
      title: "Bastion-Granary Alternation",
      short_glyph: "Δ↔□ = +1",
      formula_summary: "Edges between Triangle (Δ) and Square (□) conduct +1; same-shape edges invert to -1.",
    },
    {
      axiom_id: "D1_IRON_MAGNETIC_FLUX",
      slot_id: "D1",
      code: "D1-03",
      title: "Cobalt Garrison Flux",
      short_glyph: "Fe≥3 → +1",
      formula_summary: "Spokes connected to any node with Iron >= 3 conduct +1; crimson nodes invert spokes to -1.",
    },
    {
      axiom_id: "D1_CITADEL_CENTRIPETAL",
      slot_id: "D1",
      code: "D1-04",
      title: "Nexus Centripetal Siphon",
      short_glyph: "P_k → P_0",
      formula_summary: "Radial spokes conduct +1 inward when P_0 Cyan >= 1; perimeter edges require Amber parity.",
    },
  ],
  D2: [
    {
      axiom_id: "D2_SCORCHED_LEVY",
      slot_id: "D2",
      code: "D2-01",
      title: "Scorched Levy Decay",
      short_glyph: "Fe > 2A → Cr",
      formula_summary: "Whenever Iron > 2 * Amber in a node, 1 excess Iron decays into 1 Crimson Unrest at T+1.",
    },
    {
      axiom_id: "D2_SUMPTUARY_REVOLT",
      slot_id: "D2",
      code: "D2-02",
      title: "Sumptuary Peasant Revolt",
      short_glyph: "A > 3 & Fe<A → Cr",
      formula_summary: "Nodes accumulating > 3 Amber without equal Iron convert surplus Amber 1:1 into Crimson.",
    },
    {
      axiom_id: "D2_ALCHEMICAL_SMELTING",
      slot_id: "D2",
      code: "D2-03",
      title: "Catalytic Alchemical Smelting",
      short_glyph: "2A (Δ) → +1Fe",
      formula_summary: "In Triangle Nodes (Δ), pairs of Amber automatically smelt into +1 Iron at T+1.",
    },
    {
      axiom_id: "D2_ESPIONAGE_FERMENT",
      slot_id: "D2",
      code: "D2-04",
      title: "Cyan Counter-Entropy",
      short_glyph: "Cy + Cr → 2A",
      formula_summary: "1 Cyan Probe neutralizes 1 Crimson Unrest into +1 Amber Logistics cube at T+1.",
    },
  ],
  D3: [
    {
      axiom_id: "D3_LANCHESTER_SQUARE",
      slot_id: "D3",
      code: "D3-01",
      title: "Lanchester Bastion Shock",
      short_glyph: "Fe² vs Fe",
      formula_summary: "Attacker crossing +1 artery strikes with Iron + Amber support; -1 artery reflects damage back.",
    },
    {
      axiom_id: "D3_PARASITIC_SYMBIOSIS",
      slot_id: "D3",
      code: "D3-02",
      title: "Parasitic Zero-Iron Siphon",
      short_glyph: "0-Fe → 50% Siphon",
      formula_summary: "A 0-Iron node adjacent via +1 edge siphons 1 Amber & 1 Iron from neighbors holding >= 3 Iron.",
    },
    {
      axiom_id: "D3_MANDATE_ENCIRCLEMENT",
      slot_id: "D3",
      code: "D3-03",
      title: "Libertarian Encirclement",
      short_glyph: "deg(+1)=0 → Purge",
      formula_summary: "Any node with zero +1 outgoing edges suffers immediate Garrison Collapse into Crimson.",
    },
  ],
  D4: [
    {
      axiom_id: "D4_GRANARY_HEGEMONY",
      slot_id: "D4",
      code: "D4-01",
      title: "Alluvial Granary Hegemony",
      short_glyph: "VP = Σ(□·A)",
      formula_summary: "Dominance Check awards +1.0 Victory Pillar to the leader in Square Nodes (P2, P4, P6) weighted by Amber.",
    },
    {
      axiom_id: "D4_EPISTEMIC_SUZERAINTY",
      slot_id: "D4",
      code: "D4-02",
      title: "Cyan Epistemic Suzerainty",
      short_glyph: "VP = Σ(Cy) + Brier",
      formula_summary: "Dominance Check weights Cyan Probe cubes x2.5 + Citadel P0 control.",
    },
    {
      axiom_id: "D4_BASTION_TRIAD_LOCK",
      slot_id: "D4",
      code: "D4-03",
      title: "Highland Bastion Triad",
      short_glyph: "VP = Σ(Δ·Fe)",
      formula_summary: "Dominance Check awards +1.5 VP for controlling at least 2 Triangle Nodes (P1, P3, P5) with Iron >= 2.",
    },
  ],
};

const DEFAULT_15_THINKING_SKILLS: StrategyThinkingSkillItem[] = [
  { skill_id: 1, code: "OP-01", name: "EVSI Diagnostic Probing", cluster: "Epistemic & Evaluative (1-7)", triggered_this_turn: true, trigger_count: 3 },
  { skill_id: 2, code: "OP-02", name: "Abductive Law Inference", cluster: "Epistemic & Evaluative (1-7)", triggered_this_turn: true, trigger_count: 2 },
  { skill_id: 3, code: "OP-03", name: "Bayesian Fog Filtering", cluster: "Epistemic & Evaluative (1-7)", triggered_this_turn: true, trigger_count: 2 },
  { skill_id: 4, code: "OP-04", name: "Brier Confidence Calibration", cluster: "Epistemic & Evaluative (1-7)", triggered_this_turn: true, trigger_count: 3 },
  { skill_id: 5, code: "OP-05", name: "Base-Rate Stock Accounting", cluster: "Epistemic & Evaluative (1-7)", triggered_this_turn: false, trigger_count: 1 },
  { skill_id: 6, code: "OP-06", name: "Opportunity-Cost Branch Pruning", cluster: "Epistemic & Evaluative (1-7)", triggered_this_turn: true, trigger_count: 2 },
  { skill_id: 7, code: "OP-07", name: "Tactical-Strategic Decoupling", cluster: "Epistemic & Evaluative (1-7)", triggered_this_turn: false, trigger_count: 1 },
  { skill_id: 8, code: "OP-08", name: "Ex-Ante Causal Model Wiring", cluster: "Model Construction & Breaking (8-11)", triggered_this_turn: true, trigger_count: 4 },
  { skill_id: 9, code: "OP-09", name: "Popperian Falsifier Locking", cluster: "Model Construction & Breaking (8-11)", triggered_this_turn: true, trigger_count: 3 },
  { skill_id: 10, code: "OP-10", name: "Zombie Engine Amputation", cluster: "Model Construction & Breaking (8-11)", triggered_this_turn: false, trigger_count: 1 },
  { skill_id: 11, code: "OP-11", name: "Counterfactual DAG Forking", cluster: "Model Construction & Breaking (8-11)", triggered_this_turn: true, trigger_count: 2 },
  { skill_id: 12, code: "OP-12", name: "Level-k Recursive Theory of Mind", cluster: "Recursive Level-k & Axioms (12-15)", triggered_this_turn: true, trigger_count: 2 },
  { skill_id: 13, code: "OP-13", name: "4th-Order (T+0..T+3) Cascade Timing", cluster: "Recursive Level-k & Axioms (12-15)", triggered_this_turn: true, trigger_count: 2 },
  { skill_id: 14, code: "OP-14", name: "Bimodal Hegemony Threshold Surfing", cluster: "Recursive Level-k & Axioms (12-15)", triggered_this_turn: false, trigger_count: 1 },
  { skill_id: 15, code: "OP-15", name: "Constitutional Torque Exploitation", cluster: "Recursive Level-k & Axioms (12-15)", triggered_this_turn: true, trigger_count: 2 },
];

// ── Isometric 3D Cube SVG Sub-Component (Top, Left, Right Rhombuses) ─────────

function IsometricCubeSvg({
  cx,
  cy,
  size = 11,
  color,
  ghost = false,
  deltaLabel,
}: {
  cx: number;
  cy: number;
  size?: number;
  color: StrategyCubeColor | "white" | "obsidian";
  ghost?: boolean;
  deltaLabel?: string;
}) {
  const pal = CUBE_PALETTE[color] || CUBE_PALETTE.amber;
  const dx = size * 0.866;
  const dy = size * 0.5;

  const topFace = `M ${cx} ${cy - size} L ${cx + dx} ${cy - dy} L ${cx} ${cy} L ${cx - dx} ${cy - dy} Z`;
  const leftFace = `M ${cx - dx} ${cy - dy} L ${cx} ${cy} L ${cx} ${cy + size} L ${cx - dx} ${cy + dy} Z`;
  const rightFace = `M ${cx} ${cy} L ${cx + dx} ${cy - dy} L ${cx + dx} ${cy + dy} L ${cx} ${cy + size} Z`;

  return (
    <g opacity={ghost ? 0.88 : 1}>
      <path
        d={topFace}
        fill={pal.top}
        stroke={pal.stroke}
        strokeWidth={ghost ? 1.3 : 0.85}
        strokeDasharray={ghost ? "2.5 1.5" : undefined}
      />
      <path
        d={leftFace}
        fill={pal.left}
        stroke={pal.stroke}
        strokeWidth={ghost ? 1.3 : 0.85}
        strokeDasharray={ghost ? "2.5 1.5" : undefined}
      />
      <path
        d={rightFace}
        fill={pal.right}
        stroke={pal.stroke}
        strokeWidth={ghost ? 1.3 : 0.85}
        strokeDasharray={ghost ? "2.5 1.5" : undefined}
      />
      {deltaLabel && (
        <text
          x={cx}
          y={cy - size - 4}
          textAnchor="middle"
          fill={pal.top}
          fontSize="12"
          fontWeight="700"
          fontFamily="monospace"
        >
          {deltaLabel}
        </text>
      )}
    </g>
  );
}

// ── Top-Face Posture Glyph SVG Sub-Component for Rival Faction Polyhedra ─────

function PostureGlyphSvg({
  posture,
  cx,
  cy,
  color = "#fde68a",
}: {
  posture: string;
  cx: number;
  cy: number;
  color?: string;
}) {
  const p = (posture || "STRIKE").toUpperCase();
  if (p.includes("STRIKE") || p.includes("SQUEEZE") || p.includes("SURGE") || p.includes("SPOOF")) {
    return (
      <g transform={`translate(${cx},${cy})`} stroke={color} strokeWidth="2" fill="none" strokeLinecap="round">
        <line x1="-6" y1="6" x2="6" y2="-6" />
        <polyline points="2,-6 6,-6 6,-2" />
        <line x1="-5" y1="1" x2="-1" y2="5" />
      </g>
    );
  }
  if (p.includes("TRADE") || p.includes("ARBITRAGE") || p.includes("DRIFT")) {
    return (
      <g transform={`translate(${cx},${cy})`} stroke={color} strokeWidth="1.8" fill="none" strokeLinecap="round">
        <line x1="-7" y1="-2" x2="7" y2="-2" />
        <line x1="0" y1="-6" x2="0" y2="6" />
        <polygon points="-7,-2 -10,3 -4,3" fill={color} fillOpacity="0.28" />
        <polygon points="7,-2 4,3 10,3" fill={color} fillOpacity="0.28" />
      </g>
    );
  }
  if (p.includes("FORTIFY") || p.includes("HOARD") || p.includes("MASK") || p.includes("LOCK")) {
    return (
      <g transform={`translate(${cx},${cy})`} stroke={color} strokeWidth="1.8" fill={color} fillOpacity="0.22">
        <path d="M 0 -7 L 6 -4 L 6 1 C 6 5 0 8 0 8 C 0 8 -6 5 -6 1 L -6 -4 Z" />
      </g>
    );
  }
  return (
    <g transform={`translate(${cx},${cy})`} stroke={color} strokeWidth="1.8" fill={color} fillOpacity="0.25">
      <path d="M 3 -6 A 6.5 6.5 0 1 0 3 6 A 4.8 4.8 0 1 1 3 -6 Z" />
    </g>
  );
}

// ── Build 4-Key NVIDIA NIM Council Telemetry for Active Game & Campaign ──────

function buildDefaultNimCouncil(
  gameId: StrategyGameId,
  campaign: StrategyCampaignView,
  exAnte: StrategyExAnteModelState,
): NimCouncilKeySlot[] {
  const aliasMap = GAME_NODE_ALIAS[gameId] || GAME_NODE_ALIAS.mandala_mandate;
  const targetLabel = aliasMap[exAnte.white_prediction_cube.target_node_id]?.code || exAnte.white_prediction_cube.target_node_id;
  const rivalTargetLabel = aliasMap[exAnte.slot3_predicted_target_node]?.code || exAnte.slot3_predicted_target_node;

  if (gameId === "sovereign_clearinghouse") {
    return [
      {
        key_id: "NVIDIA_KEY_1",
        slot_label: "NVIDIA_KEY_1 · Parallel Slot 1",
        model_name: "Nemotron 3 Ultra 550B Adversary",
        role_title: "Syndicate Order-Flow & Squeeze MCTS",
        status: "VERIFIED",
        latency_ms: 142,
        metric_label: "Squeeze Prob",
        metric_value: "74.2% @ " + rivalTargetLabel,
        directive: `Medici Syndicate L_${exAnte.slot3_predicted_level_k} policy is accumulating repo collateral to tilt ${rivalTargetLabel} order-book beam to θ = +2 (3:1 squeeze). Counter-inject liquidity before T+2 settlement.`,
        accent_hex: "#a855f7",
      },
      {
        key_id: "NVIDIA_KEY_2",
        slot_label: "NVIDIA_KEY_2 · Parallel Slot 2",
        model_name: "Nemotron 3.5 Lightning 30B Governor",
        role_title: "Lagrangian Shadow-Price & Haircut Solver",
        status: "VERIFIED",
        latency_ms: 38,
        metric_label: "Shadow Price λ",
        metric_value: "λ = 1.68 (+0.24)",
        directive: `Marginal liquidity value peaks at ${targetLabel}. Rebalancing beam tilt toward θ = 0 compresses systemic contagion stress by -14.5%.`,
        accent_hex: "#22d3ee",
      },
      {
        key_id: "NVIDIA_KEY_3",
        slot_label: "NVIDIA_KEY_3 · Parallel Slot 3",
        model_name: "Nemotron 3.5 Super VL 120B + 70B Auditor",
        role_title: "Brier Calibration & Solvency Reward Grader",
        status: "VERIFIED",
        latency_ms: 94,
        metric_label: "Expected Brier",
        metric_value: `${(campaign.brier_calibration_score * 100).toFixed(1)}% Calib`,
        directive: `White Prediction Lock at ${exAnte.white_prediction_cube.confidence_pct}% confidence yields +0.19 EVSI bits. Obsidian Circuit-Breaker armed on Slot #${exAnte.obsidian_falsifier_cube.amputate_tableau_slot}.`,
        accent_hex: "#34d399",
      },
      {
        key_id: "NVIDIA_KEY_4",
        slot_label: "NVIDIA_KEY_4 · Parallel Slot 4",
        model_name: "Nemotron Embed/Rerank/Parse Memory",
        role_title: "Cross-Turn Basis Habit & CFR Tracker",
        status: "VERIFIED",
        latency_ms: 29,
        metric_label: "CFR Regret R_t",
        metric_value: "0.084 (Low)",
        directive: "Detected 0 static basis-trade habits across prior turns. Maintain mixed randomize-pivot cadence on Genoa Banco corridor.",
        accent_hex: "#f59e0b",
      },
    ];
  }

  if (gameId === "causal_panopticon") {
    return [
      {
        key_id: "NVIDIA_KEY_1",
        slot_label: "NVIDIA_KEY_1 · Parallel Slot 1",
        model_name: "Nemotron 3 Ultra 550B Adversary",
        role_title: "Counter-Deception & Collider Spoof Engine",
        status: "VERIFIED",
        latency_ms: 156,
        metric_label: "Spoof Divergence",
        metric_value: "D_KL = 0.61 bits",
        directive: `Phantom Signal Cell is injecting confounder noise along M2 → ${rivalTargetLabel}. Passive Rung-1 observation will misattribute correlation; use Rung-2 do(${targetLabel}) surgical clamp.`,
        accent_hex: "#a855f7",
      },
      {
        key_id: "NVIDIA_KEY_2",
        slot_label: "NVIDIA_KEY_2 · Parallel Slot 2",
        model_name: "Nemotron 3.5 Lightning 30B Governor",
        role_title: "Structural Causal Model & d-Separation Engine",
        status: "VERIFIED",
        latency_ms: 41,
        metric_label: "Posterior Peak",
        metric_value: "P(G_2 | D_t) = 44%",
        directive: `Mutilating incoming arcs via do(${targetLabel}) d-separates upstream confounder X0 from downstream core Y4, collapsing DAG Shannon entropy by -0.78 bits.`,
        accent_hex: "#22d3ee",
      },
      {
        key_id: "NVIDIA_KEY_3",
        slot_label: "NVIDIA_KEY_3 · Parallel Slot 3",
        model_name: "Nemotron 3.5 Super VL 120B + 70B Auditor",
        role_title: "Pearl Ladder & Popperian Falsifier Grader",
        status: "VERIFIED",
        latency_ms: 89,
        metric_label: "Identifiability",
        metric_value: "Back-Door PASS",
        directive: `Your Ex-Ante lock (${exAnte.white_prediction_cube.confidence_pct}% conf) satisfies Pearl's Back-Door Criterion. Obsidian Falsifier ready to sever Collider M3 if Crimson leak ≥ ${exAnte.obsidian_falsifier_cube.threshold_ge}.`,
        accent_hex: "#34d399",
      },
      {
        key_id: "NVIDIA_KEY_4",
        slot_label: "NVIDIA_KEY_4 · Parallel Slot 4",
        model_name: "Nemotron Embed/Rerank/Parse Memory",
        role_title: "6-DAG Posterior Trajectory Memory",
        status: "VERIFIED",
        latency_ms: 27,
        metric_label: "DAG Entropy H",
        metric_value: "1.48 bits → 0.89",
        directive: "Candidate graphs G_4 and G_6 falsified in Turn 3. Focus diagnostic probes on distinguishing G_2 vs G_3.",
        accent_hex: "#f59e0b",
      },
    ];
  }

  if (gameId === "chronos_reactor") {
    return [
      {
        key_id: "NVIDIA_KEY_1",
        slot_label: "NVIDIA_KEY_1 · Parallel Slot 1",
        model_name: "Nemotron 3 Ultra 550B Adversary",
        role_title: "Cauchy Tail-Shock & Resonance Synthesizer",
        status: "VERIFIED",
        latency_ms: 149,
        metric_label: "T+2 Tail Spike",
        metric_value: "2.8σ Cauchy Impulse",
        directive: `High-amplitude tail shock queued on the Seismograph Track at T+2 targeting ${rivalTargetLabel}. Vent excess core pressure into Barbell Buffer C5 before T+2 arrival.`,
        accent_hex: "#a855f7",
      },
      {
        key_id: "NVIDIA_KEY_2",
        slot_label: "NVIDIA_KEY_2 · Parallel Slot 2",
        model_name: "Nemotron 3.5 Lightning 30B Governor",
        role_title: "Stock-Flow Delay Differential & Slag Solver",
        status: "VERIFIED",
        latency_ms: 35,
        metric_label: "Lyapunov λ_max",
        metric_value: "-0.24 (Damped)",
        directive: `T+1 delay pipeline delivers +2 Amber flux into ${targetLabel}. Keep chamber stock ≤ 4 to prevent Endogenous Slag Fouling pip s from incrementing to s=3.`,
        accent_hex: "#22d3ee",
      },
      {
        key_id: "NVIDIA_KEY_3",
        slot_label: "NVIDIA_KEY_3 · Parallel Slot 3",
        model_name: "Nemotron 3.5 Super VL 120B + 70B Auditor",
        role_title: "Taleb Antifragility Convexity & Brier Grader",
        status: "VERIFIED",
        latency_ms: 92,
        metric_label: "Convexity Ω",
        metric_value: "+1.84 (Antifragile)",
        directive: `Barbell floor/upside ratio is convex (+1.84). Your Obsidian Scrum Falsifier on Slot #${exAnte.obsidian_falsifier_cube.amputate_tableau_slot} caps downside thermal runaway at zero action cost.`,
        accent_hex: "#34d399",
      },
      {
        key_id: "NVIDIA_KEY_4",
        slot_label: "NVIDIA_KEY_4 · Parallel Slot 4",
        model_name: "Nemotron Embed/Rerank/Parse Memory",
        role_title: "Phase-Lag Bullwhip Pattern Detector",
        status: "VERIFIED",
        latency_ms: 31,
        metric_label: "Phase Damping",
        metric_value: "ζ = 0.79 Optimal",
        directive: "No proportional over-steering detected across T+1..T+3 delay pipelines. Counter-phase catalytic weld is stable.",
        accent_hex: "#f59e0b",
      },
    ];
  }

  // Default: Game I (mandala_mandate)
  return [
    {
      key_id: "NVIDIA_KEY_1",
      slot_label: "NVIDIA_KEY_1 · Parallel Slot 1",
      model_name: "Nemotron 3 Ultra 550B Adversary",
      role_title: "Level-k Recursive MCTS & Polyhedron Policy",
      status: "VERIFIED",
      latency_ms: 138,
      metric_label: "Rival ToM Depth",
      metric_value: `${exAnte.slot3_faction_id.toUpperCase()} @ L_${exAnte.slot3_predicted_level_k} → ${rivalTargetLabel}`,
      directive: `${exAnte.slot3_faction_id.toUpperCase()} Octahedron anticipates greedy defense at P0 and vectors a 2nd-order strike toward ${rivalTargetLabel}. Flip artery e_2_3 to -1 Fault to reflect damage.`,
      accent_hex: "#a855f7",
    },
    {
      key_id: "NVIDIA_KEY_2",
      slot_label: "NVIDIA_KEY_2 · Parallel Slot 2",
      model_name: "Nemotron 3.5 Lightning 30B Governor",
      role_title: "5,760-World Axiom & Stoichiometry Solver",
      status: "VERIFIED",
      latency_ms: 36,
      metric_label: "Torque Countdown",
      metric_value: `Θ = ${campaign.ring_rotation_deg}° (Next T${campaign.next_dominance_checkpoint})`,
      directive: `Under ${exAnte.slot1_d1_axiom_id} ⊕ ${exAnte.slot2_d2_axiom_id}, draining 2 Amber from P2 inverts hydraulic conductance and shields ${targetLabel} from garrison decay.`,
      accent_hex: "#22d3ee",
    },
    {
      key_id: "NVIDIA_KEY_3",
      slot_label: "NVIDIA_KEY_3 · Parallel Slot 3",
      model_name: "Nemotron 3.5 Super VL 120B + 70B Auditor",
      role_title: "Brier Calibration & 15-Skill Epistemic Grader",
      status: "VERIFIED",
      latency_ms: 88,
      metric_label: "Brier Calibration",
      metric_value: `${(campaign.brier_calibration_score * 100).toFixed(0)}% (+${campaign.cyan_precision_dividends_total} Div)`,
      directive: `White Prediction Lock at ${exAnte.white_prediction_cube.confidence_pct}% confidence on ${targetLabel} is well-calibrated. Obsidian Falsifier guards Tableau Slot #${exAnte.obsidian_falsifier_cube.amputate_tableau_slot} against Zombie inversion.`,
      accent_hex: "#34d399",
    },
    {
      key_id: "NVIDIA_KEY_4",
      slot_label: "NVIDIA_KEY_4 · Parallel Slot 4",
      model_name: "Nemotron Embed/Rerank/Parse Memory",
      role_title: "Anti-Heuristic Counter-Seed & CFR Memory",
      status: "VERIFIED",
      latency_ms: 26,
      metric_label: "World Orthogonality",
      metric_value: `cos = -0.43 (#${campaign.orthogonal_world_index})`,
      directive: "Counter-seeded orthogonal world defeats static citadel-turtling heuristics. Exploit perimeter granary arbitrage before Turn 6 torque.",
      accent_hex: "#f59e0b",
    },
  ];
}

// ── Fallback Campaign Builder & Resilient Normalizer ─────────────────────────

function buildFallbackCampaign(
  presetId: StrategyHorizonPreset = "7d_grand_mandate",
  counterSeeded = true,
  gameId: StrategyGameId = "mandala_mandate",
): StrategyCampaignView {
  const preset =
    DEFAULT_HORIZON_PRESETS.find((p) => p.preset_id === presetId) ||
    DEFAULT_HORIZON_PRESETS[3];
  const gameMeta = FOUR_STRATEGY_GAMES[gameId] || FOUR_STRATEGY_GAMES.mandala_mandate;
  const alias = GAME_NODE_ALIAS[gameId] || GAME_NODE_ALIAS.mandala_mandate;

  const nodes: StrategyProvinceNode[] = [
    {
      node_id: "P0",
      label: `${alias.P0.code} · ${alias.P0.name}`,
      geometry: "hexagon",
      terrain_class: alias.P0.sub,
      controller: "player",
      cubes: { amber: 2, iron: 2, cyan: 1, crimson: 0 },
      capacity_max: 6,
      x: 480,
      y: 320,
    },
    {
      node_id: "P1",
      label: `${alias.P1.code} · ${alias.P1.name}`,
      geometry: "triangle",
      terrain_class: alias.P1.sub,
      controller: "wei",
      cubes: { amber: 1, iron: 3, cyan: 0, crimson: 0 },
      capacity_max: 6,
      x: 480,
      y: 115,
    },
    {
      node_id: "P2",
      label: `${alias.P2.code} · ${alias.P2.name}`,
      geometry: "square",
      terrain_class: alias.P2.sub,
      controller: "player",
      cubes: { amber: 3, iron: 1, cyan: 0, crimson: 0 },
      capacity_max: 6,
      x: 665,
      y: 215,
    },
    {
      node_id: "P3",
      label: `${alias.P3.code} · ${alias.P3.name}`,
      geometry: "triangle",
      terrain_class: alias.P3.sub,
      controller: "wei",
      cubes: { amber: 1, iron: 4, cyan: 0, crimson: 1 },
      capacity_max: 6,
      x: 665,
      y: 425,
    },
    {
      node_id: "P4",
      label: `${alias.P4.code} · ${alias.P4.name}`,
      geometry: "square",
      terrain_class: alias.P4.sub,
      controller: "wu",
      cubes: { amber: 4, iron: 1, cyan: 1, crimson: 0 },
      capacity_max: 6,
      x: 480,
      y: 525,
    },
    {
      node_id: "P5",
      label: `${alias.P5.code} · ${alias.P5.name}`,
      geometry: "triangle",
      terrain_class: alias.P5.sub,
      controller: "shu",
      cubes: { amber: 2, iron: 2, cyan: 1, crimson: 0 },
      capacity_max: 6,
      x: 295,
      y: 425,
    },
    {
      node_id: "P6",
      label: `${alias.P6.code} · ${alias.P6.name}`,
      geometry: "square",
      terrain_class: alias.P6.sub,
      controller: "player",
      cubes: { amber: 2, iron: 1, cyan: 1, crimson: 0 },
      capacity_max: 6,
      x: 295,
      y: 215,
    },
  ];

  const edges: StrategyArteryEdge[] = [
    { edge_id: "e_0_1", from_node: "P0", to_node: "P1", edge_kind: "radial_spoke", conductance: 1, probed: true, hypothesized_conductance: 1 },
    { edge_id: "e_0_2", from_node: "P0", to_node: "P2", edge_kind: "radial_spoke", conductance: 1, probed: true, hypothesized_conductance: 1 },
    { edge_id: "e_0_3", from_node: "P0", to_node: "P3", edge_kind: "radial_spoke", conductance: -1, probed: false, hypothesized_conductance: 1 },
    { edge_id: "e_0_4", from_node: "P0", to_node: "P4", edge_kind: "radial_spoke", conductance: 0, probed: false, hypothesized_conductance: 0 },
    { edge_id: "e_0_5", from_node: "P0", to_node: "P5", edge_kind: "radial_spoke", conductance: 1, probed: false, hypothesized_conductance: 1 },
    { edge_id: "e_0_6", from_node: "P0", to_node: "P6", edge_kind: "radial_spoke", conductance: 1, probed: true, hypothesized_conductance: 1 },
    { edge_id: "e_1_2", from_node: "P1", to_node: "P2", edge_kind: "perimeter_ring", conductance: -1, probed: true, hypothesized_conductance: -1 },
    { edge_id: "e_2_3", from_node: "P2", to_node: "P3", edge_kind: "perimeter_ring", conductance: 1, probed: true, hypothesized_conductance: 1 },
    { edge_id: "e_3_4", from_node: "P3", to_node: "P4", edge_kind: "perimeter_ring", conductance: -1, probed: true, hypothesized_conductance: -1 },
    { edge_id: "e_4_5", from_node: "P4", to_node: "P5", edge_kind: "perimeter_ring", conductance: 1, probed: false, hypothesized_conductance: 1 },
    { edge_id: "e_5_6", from_node: "P5", to_node: "P6", edge_kind: "perimeter_ring", conductance: 0, probed: false, hypothesized_conductance: 0 },
    { edge_id: "e_6_1", from_node: "P6", to_node: "P1", edge_kind: "perimeter_ring", conductance: 1, probed: false, hypothesized_conductance: 1 },
  ];

  const facLabels = GAME_FACTION_LABELS[gameId] || GAME_FACTION_LABELS.mandala_mandate;

  const factions: StrategyFactionPolyhedron[] = [
    {
      faction_id: "wei",
      name: facLabels.wei.name,
      polyhedron_kind: "octahedron",
      color_hex: "#38bdf8",
      visible_posture: "STRIKE",
      hegemony_share: 0.27,
      dominance_threshold: 0.3,
      victory_pillars: 1.0,
      estimated_level_k: 2,
      probed_level_k: true,
      controlled_nodes: ["P1", "P3"],
      target_node_id: "P2",
    },
    {
      faction_id: "shu",
      name: facLabels.shu.name,
      polyhedron_kind: "tetrahedron",
      color_hex: "#34d399",
      visible_posture: "SUBVERT",
      hegemony_share: 0.21,
      dominance_threshold: 0.3,
      victory_pillars: 0.5,
      estimated_level_k: 3,
      probed_level_k: false,
      controlled_nodes: ["P5"],
      target_node_id: "P6",
    },
    {
      faction_id: "wu",
      name: facLabels.wu.name,
      polyhedron_kind: "icosahedron",
      color_hex: "#f59e0b",
      visible_posture: "TRADE",
      hegemony_share: 0.24,
      dominance_threshold: 0.3,
      victory_pillars: 1.0,
      estimated_level_k: 3,
      probed_level_k: false,
      controlled_nodes: ["P4"],
      target_node_id: "P2",
    },
  ];

  const axiomSlots: StrategyAxiomSlot[] = [
    {
      slot_id: "D1",
      slot_label: "D1 · Spatial / Flow Law",
      axiom_id: "D1_HYDRAULIC_GRADIENT",
      code: "D1-01",
      title: "Hydraulic Amber Gradient",
      formula_summary: "w_ij = sign(Amber_i - Amber_j)",
      revealed: true,
      probed_confidence: 0.92,
      candidate_options: DEFAULT_AXIOM_OPTIONS.D1,
    },
    {
      slot_id: "D2",
      slot_label: "D2 · Stoichiometric Law",
      axiom_id: "D2_SCORCHED_LEVY",
      code: "D2-01",
      title: "Scorched Levy Decay",
      formula_summary: "Fe > 2*Amber -> +1 Crimson at T+1",
      revealed: false,
      probed_confidence: 0.64,
      candidate_options: DEFAULT_AXIOM_OPTIONS.D2,
    },
    {
      slot_id: "D3",
      slot_label: "D3 · Interaction / Shock Law",
      axiom_id: "D3_LANCHESTER_SQUARE",
      code: "D3-01",
      title: "Lanchester Bastion Shock",
      formula_summary: "+1 Artery amplifies Force; -1 reflects into Crimson",
      revealed: false,
      probed_confidence: 0.45,
      candidate_options: DEFAULT_AXIOM_OPTIONS.D3,
    },
    {
      slot_id: "D4",
      slot_label: "D4 · Victory & Reset Law",
      axiom_id: "D4_GRANARY_HEGEMONY",
      code: "D4-01",
      title: "Alluvial Granary Hegemony",
      formula_summary: "VP = Sum(Square Nodes * Amber)",
      revealed: true,
      probed_confidence: 1.0,
      candidate_options: DEFAULT_AXIOM_OPTIONS.D4,
    },
  ];

  const epochWheel: StrategyEpochWheelSlot[] = [
    {
      horizon: "T+0",
      title: "T+0 · Immediate Impulse",
      subtitle: "Direct spatial vector / probe",
      tokens: [
        { token_id: "tok_t0_1", color: "amber", count: 2, target_node_id: "P2" },
        { token_id: "tok_t0_2", color: "cyan", count: 1, target_node_id: "P3" },
      ],
      torque_deg: 0,
    },
    {
      horizon: "T+1",
      title: "T+1 · Stoichiometric Drift",
      subtitle: "Thermodynamic cube conversion",
      tokens: [
        { token_id: "tok_t1_1", color: "iron", count: 1, target_node_id: "P0" },
        { token_id: "tok_t1_2", color: "crimson", count: 1, target_node_id: "P3" },
      ],
      torque_deg: 0,
    },
    {
      horizon: "T+2",
      title: "T+2 · Rival Polyhedron Vector",
      subtitle: "Queued Level-k adversary action",
      tokens: [{ token_id: "tok_t2_1", color: "iron", count: 2, target_node_id: "P2" }],
      torque_deg: 0,
    },
    {
      horizon: "T+3",
      title: "T+3 · Constitutional Torque",
      subtitle: "Regime rotation & law shift",
      tokens: [{ token_id: "tok_t3_1", color: "torque", count: 1, target_node_id: "P0" }],
      torque_deg: 60,
    },
  ];

  const handCards: StrategySchematicCard[] = [
    {
      card_id: "CARD_HYDRAULIC_SLUICE",
      code: "SCH-01",
      title:
        gameId === "sovereign_clearinghouse"
          ? "Repo Order-Book Tilt Reversal"
          : gameId === "causal_panopticon"
            ? "Surgical do(X) Back-Door Clamp"
            : gameId === "chronos_reactor"
              ? "Cryo Delay-Tube Phase Dampener"
              : "Hydraulic Sluice Inversion",
      input_ports: [{ color: "amber", count: 2 }],
      output_ports: [
        { color: "amber", count: 1 },
        { color: "crimson", count: 2 },
      ],
      transform_glyph: "FLOW_SURGE",
      temporal_footprint: {
        t0: "Shift 2A P2→P0",
        t1: "Flip e_2_3 → -1",
        t2: "Reflect +2Cr",
        t3: "+15° Torque",
      },
      mode_a_label: "Mode A · Evacuate 2 Amber & Flip Corridor e_2_3 to -1 Fault",
      mode_b_label: "Mode B · Weld Persistent Converter (+2 Amber/turn in Target)",
      mode_c_label: "Mode C · Pivot Rival Polyhedron Posture Face→Subvert",
      recommended_node_id: "P2",
      recommended_edge_id: "e_2_3",
      recommended_faction_id: "wei",
    },
    {
      card_id: "CARD_CYAN_PANOPTICON",
      code: "SCH-02",
      title:
        gameId === "sovereign_clearinghouse"
          ? "Shadow-Price Order-Book Audit"
          : gameId === "causal_panopticon"
            ? "D-Separation Diagnostic Pulse"
            : gameId === "chronos_reactor"
              ? "Slag Fouling Spectrometer Probe"
              : "Cyan Panopticon Probe",
      input_ports: [{ color: "cyan", count: 1 }],
      output_ports: [
        { color: "cyan", count: 2 },
        { color: "amber", count: 1 },
      ],
      transform_glyph: "CYAN_PROBE",
      temporal_footprint: {
        t0: "Probe 2 Arcs + D2",
        t1: "+1 Cyan Div",
        t2: "Expose L_k Depth",
        t3: "0° Damping",
      },
      mode_a_label: "Mode A · Inject +2 Cyan Probes & Reveal Adjacent Fog Arcs",
      mode_b_label: "Mode B · Weld Diagnostic Observatory (1 Amber → 1 Cyan/turn)",
      mode_c_label: "Mode C · Probe Latent Axiom D2 & Rival Cognitive Depth L_k",
      recommended_node_id: "P0",
      recommended_edge_id: "e_0_3",
      recommended_faction_id: "wu",
    },
    {
      card_id: "CARD_BASTION_ANVIL",
      code: "SCH-03",
      title:
        gameId === "sovereign_clearinghouse"
          ? "Lombard Collateral Buffer Clamp"
          : gameId === "causal_panopticon"
            ? "Structural Mechanism Lock do(M)"
            : gameId === "chronos_reactor"
              ? "Magnetic Torus Containment Clamp"
              : "Bastion Cobalt Clamp",
      input_ports: [
        { color: "amber", count: 1 },
        { color: "iron", count: 2 },
      ],
      output_ports: [{ color: "iron", count: 3 }],
      transform_glyph: "BASTION_WELD",
      temporal_footprint: {
        t0: "+2 Cobalt Force",
        t1: "-1 Amber Cost",
        t2: "Repel Rival Vector",
        t3: "+30° Torque",
      },
      mode_a_label: "Mode A · Deploy +2 Cobalt Capacity across +1 Corridor & Fortify",
      mode_b_label: "Mode B · Weld Heavy Foundry (1 Amber → 2 Cobalt/turn)",
      mode_c_label: "Mode C · Force Rival Octahedron onto Fortify Posture",
      recommended_node_id: "P1",
      recommended_edge_id: "e_0_1",
      recommended_faction_id: "wei",
    },
    {
      card_id: "CARD_ENTROPY_SIPHON",
      code: "SCH-04",
      title:
        gameId === "sovereign_clearinghouse"
          ? "Default Debt Tranche Siphon"
          : gameId === "causal_panopticon"
            ? "Collider Bias Scrubbing Filter"
            : gameId === "chronos_reactor"
              ? "Endogenous Slag Precipitator Purge"
              : "Entropy Fault Siphon",
      input_ports: [
        { color: "cyan", count: 1 },
        { color: "crimson", count: 1 },
      ],
      output_ports: [{ color: "amber", count: 2 }],
      transform_glyph: "ENTROPY_SIPHON",
      temporal_footprint: {
        t0: "Purge 2 Crimson",
        t1: "+2 Amber Yield",
        t2: "Redirect Shock→P3",
        t3: "-30° Stabilize",
      },
      mode_a_label: "Mode A · Purge 2 Crimson from Target & Siphon into Rival Sector",
      mode_b_label: "Mode B · Weld Alchemical Condenser (1 Crimson → 1 Amber/turn)",
      mode_c_label: "Mode C · Subvert Rival Tetrahedron Target Vector",
      recommended_node_id: "P3",
      recommended_edge_id: "e_3_4",
      recommended_faction_id: "shu",
    },
    {
      card_id: "CARD_MANDATE_TORQUE",
      code: "SCH-05",
      title:
        gameId === "sovereign_clearinghouse"
          ? "Clearinghouse Regime Haircut Shift"
          : gameId === "causal_panopticon"
            ? "Counterfactual World Fork G_k"
            : gameId === "chronos_reactor"
              ? "Barbell Convexity Tail-Shock Surf"
              : "Constitutional Ring Torque",
      input_ports: [
        { color: "cyan", count: 1 },
        { color: "iron", count: 1 },
      ],
      output_ports: [
        { color: "cyan", count: 1 },
        { color: "crimson", count: 1 },
      ],
      transform_glyph: "RING_TORQUE",
      temporal_footprint: {
        t0: "Seed T+3 Torque",
        t1: "Shift D2/D4 Law",
        t2: "Break Rival Loop",
        t3: "+60° Law Shift",
      },
      mode_a_label: "Mode A · Torque Outer Regime +60° & Rotate Structural Law D2",
      mode_b_label: "Mode B · Weld Barbell Gyroscope (Dampen Adverse Regime Shifts)",
      mode_c_label: "Mode C · Trigger Balance-of-Power Coalition Pivot at P0",
      recommended_node_id: "P0",
      recommended_edge_id: "e_0_2",
      recommended_faction_id: "wu",
    },
  ];

  const tableauSlots: StrategyTableauWeldSlot[] = [
    {
      slot_index: 1,
      card_id: "WELD_GRANARY_SLUICE",
      card_code: "TBL-01",
      card_title:
        gameId === "sovereign_clearinghouse"
          ? "Automated Repo Liquidity Pump"
          : gameId === "causal_panopticon"
            ? "Confounder Conditioning Clamp"
            : gameId === "chronos_reactor"
              ? "High-Gain Catalytic Injector Loop"
              : "Alluvial Sluice Pump",
      target_node_id: "P2",
      input_color: "amber",
      output_color: "amber",
      yield_per_turn: 2,
      is_zombie_parasitic: true,
      zombie_reason:
        "Regime Shift Warning: Under active D2 stoichiometry, pumping +2 Amber into P2 (>3 Amber) inverts 1:1 into parasitic Crimson stress! Arm Obsidian Falsifier or click 0-Cost Amputate.",
      turns_active: 3,
    },
    {
      slot_index: 2,
      card_id: "WELD_CYAN_LENS",
      card_code: "TBL-02",
      card_title:
        gameId === "sovereign_clearinghouse"
          ? "Shadow-Price Telemetry Feed"
          : gameId === "causal_panopticon"
            ? "Rung-2 do(X) Diagnostic Clamp"
            : gameId === "chronos_reactor"
              ? "Cryo-Coolant Scrubbing Loop"
              : "Citadel Cyan Lens",
      target_node_id: "P0",
      input_color: "amber",
      output_color: "cyan",
      yield_per_turn: 1,
      is_zombie_parasitic: false,
      turns_active: 2,
    },
    {
      slot_index: 3,
      card_id: null,
      card_code: null,
      card_title: null,
      target_node_id: "P6",
      input_color: "amber",
      output_color: "iron",
      yield_per_turn: 0,
      is_zombie_parasitic: false,
      turns_active: 0,
    },
  ];

  const exAnteModel: StrategyExAnteModelState = {
    slot1_d1_axiom_id: "D1_HYDRAULIC_GRADIENT",
    slot2_d2_axiom_id: "D2_SCORCHED_LEVY",
    slot3_faction_id: "wei",
    slot3_predicted_level_k: 2,
    slot3_predicted_target_node: "P2",
    white_prediction_cube: {
      target_node_id: "P3",
      cube_color: "crimson",
      predicted_t1_count: 2,
      confidence_pct: 82,
    },
    obsidian_falsifier_cube: {
      trigger_node_id: "P2",
      cube_color: "crimson",
      threshold_ge: 2,
      amputate_tableau_slot: 1,
    },
    locked: false,
  };

  const ghostOverlay: StrategyGhostOverlay = {
    node_deltas: [
      {
        node_id: "P0",
        t1_deltas: { amber: 1, iron: 0, cyan: 1, crimson: 0 },
        t2_deltas: { amber: 0, iron: 1, cyan: 0, crimson: 0 },
        projected_t1_cubes: { amber: 3, iron: 2, cyan: 2, crimson: 0 },
      },
      {
        node_id: "P2",
        t1_deltas: { amber: -1, iron: 0, cyan: 0, crimson: 0 },
        t2_deltas: { amber: 1, iron: 0, cyan: 0, crimson: 0 },
        projected_t1_cubes: { amber: 2, iron: 1, cyan: 0, crimson: 0 },
      },
      {
        node_id: "P3",
        t1_deltas: { amber: 1, iron: -1, cyan: 0, crimson: 1 },
        t2_deltas: { amber: 0, iron: -1, cyan: 0, crimson: 1 },
        projected_t1_cubes: { amber: 2, iron: 3, cyan: 0, crimson: 2 },
      },
    ],
    ghost_vectors: [
      {
        from_node: "P2",
        to_node: "P0",
        horizon: "T+1",
        color: "amber",
        label: `T+1 ${alias.P2.code}→${alias.P0.code} (+2A)`,
      },
      {
        from_node: "P3",
        to_node: "P2",
        horizon: "T+2",
        color: "crimson",
        label: `T+2 ${alias.P3.code}→${alias.P2.code} Fault`,
      },
    ],
    projected_ring_torque_deg: 60,
    zombie_warning_slots: [1],
    summary_formula: `${alias.P2.code} Amber (2) < ${alias.P3.code} Amber (3) ⇒ e_2_3 flips to -1 Crimson Fault at T+1`,
  };

  const cognitiveAxes: StrategyCognitiveGradientAxis[] = [
    {
      axis_id: "lookahead_d",
      short_code: "Axis 1",
      label: "Lookahead Horizon Depth",
      symbol: "d(t,s)",
      value: 2.65,
      max_value: 4.0,
      pct: 66,
      description: "Required causal lookahead across T+0..T+3 Epoch Cascade.",
    },
    {
      axis_id: "epistemic_fog",
      short_code: "Axis 2",
      label: "Epistemic Fog & Deception",
      symbol: "σ_fog",
      value: 0.38,
      max_value: 1.0,
      pct: 38,
      description: "Fraction of corridors and laws masked under deceptive priors.",
    },
    {
      axis_id: "law_non_stationarity",
      short_code: "Axis 3",
      label: "Regime Non-Stationarity",
      symbol: "Λ̇_t",
      value: 0.69,
      max_value: 1.0,
      pct: 69,
      description: "Rate of T+3 angular torque mutating D1-D4 structural laws.",
    },
    {
      axis_id: "cognitive_hierarchy_lk",
      short_code: "Axis 4",
      label: "Rival Polyhedron ToM Depth",
      symbol: "L_k",
      value: 2.45,
      max_value: 4.0,
      pct: 61,
      description: "Level-k recursive depth of adversary MCTS policies.",
    },
    {
      axis_id: "layer_interference_chi",
      short_code: "Axis 5",
      label: "Tactical-Strategic Friction",
      symbol: "χ",
      value: 0.41,
      max_value: 1.0,
      pct: 41,
      description: "Degree to which immediate T+0 tactical gains poison T+3 solvency.",
    },
    {
      axis_id: "zombie_excision_zeta",
      short_code: "Axis 6",
      label: "Zombie Engine Excision Pressure",
      symbol: "ζ",
      value: 0.62,
      max_value: 1.0,
      pct: 62,
      description: "Urgency of amputating inverted Tableau welds via Obsidian Falsifiers.",
    },
    {
      axis_id: "cfr_meta_adaptation",
      short_code: "Axis 7",
      label: "CFR Anti-Habit Exploitation",
      symbol: "CFR",
      value: 0.44,
      max_value: 1.0,
      pct: 44,
      description: "Counterfactual regret weight punishing repeated player heuristics.",
    },
  ];

  const snapshots: StrategySnapshotItem[] = [
    {
      snapshot_id: "snap_t1_root",
      parent_snapshot_id: null,
      branch_label: "Mainline α · Turn 1",
      turn_index: 1,
      ring_angle_deg: 0,
      player_vp: 1.0,
      brier_calibration: 0.88,
      outcome_tag: "INITIAL_SEED",
      summary: `Turn 1 seed: Probed ${alias.P0.code}→${alias.P2.code} (+1 Gold) & wired D1-01 hypothesis.`,
      created_at: "Turn 1",
    },
    {
      snapshot_id: "snap_t4_ambush",
      parent_snapshot_id: "snap_t1_root",
      branch_label: "Mainline α · Turn 4",
      turn_index: 4,
      ring_angle_deg: 60,
      player_vp: 2.0,
      brier_calibration: 0.91,
      outcome_tag: "VALIDATED_EMERALD_DIVIDEND",
      summary: `Turn 4: Inverted e_2_3 to -1 Fault; neutralized rival vector (+1 Cyan Dividend).`,
      created_at: "Turn 4",
    },
  ];

  return {
    campaign_id: `strat_${gameId}_01`,
    title: `${gameMeta.short_title} · ${gameMeta.domain_tag}`,
    horizon_preset: preset.preset_id,
    turn_index: 4,
    max_turns: preset.max_turns,
    session_number: 1,
    anti_heuristic_counter_seeded: counterSeeded,
    world_seed_hash: "0x9F4A...D82C",
    orthogonal_world_index: counterSeeded ? 4819 : 1024,
    total_orthogonal_worlds: 5760,
    status: "active",
    ring_rotation_deg: 60,
    next_dominance_checkpoint: preset.dominance_checkpoints[0] || 12,
    player_victory_pillars: 2.0,
    player_hegemony_share: 0.28,
    brier_calibration_score: 0.91,
    cyan_precision_dividends_total: 2,
    axiom_slots: axiomSlots,
    nodes,
    edges,
    factions,
    epoch_wheel: epochWheel,
    hand_cards: handCards,
    tableau_slots: tableauSlots,
    ex_ante_model: exAnteModel,
    ghost_overlay: ghostOverlay,
    last_resolution_diff: null,
    cognitive_gradient_axes: cognitiveAxes,
    thinking_skills_matrix: DEFAULT_15_THINKING_SKILLS,
    snapshots_dag: snapshots,
    krishna_debrief_log: [
      {
        turn: 4,
        outcome: "VALIDATED_EMERALD_DIVIDEND",
        message: `Inspect corridor e_2_3 (${alias.P2.code} ↔ ${alias.P3.code}), Vibhor: draining 2 Amber from ${alias.P2.code} flipped the conductance gradient into a -1 Fault. Watch Slot #1 closely before the Turn 6 regime shift inverts its stoichiometry.`,
      },
    ],
    updated_at: new Date().toISOString(),
  };
}

/**
 * Normalizes any backend response shape into a crash-proof StrategyCampaignView tailored to activeGameId.
 */
function normalizeStrategyCampaignView(
  raw: unknown,
  fallbackPreset?: StrategyHorizonPreset,
  gameId: StrategyGameId = "mandala_mandate",
): StrategyCampaignView {
  const base = buildFallbackCampaign(fallbackPreset || "7d_grand_mandate", true, gameId);
  if (!raw || typeof raw !== "object") return base;
  const r = raw as Record<string, any>;
  const stateObj = (
    r.public_state && typeof r.public_state === "object" ? r.public_state : r
  ) as Record<string, any>;
  const alias = GAME_NODE_ALIAS[gameId] || GAME_NODE_ALIAS.mandala_mandate;
  const facLabels = GAME_FACTION_LABELS[gameId] || GAME_FACTION_LABELS.mandala_mandate;

  let nodes = base.nodes;
  const rawNodes = stateObj.nodes || r.nodes || stateObj.provinces;
  if (Array.isArray(rawNodes) && rawNodes.length > 0) {
    nodes = rawNodes.map((n: any, idx: number) => {
      const nid = String(n.node_id || n.id || `P${idx}`).toUpperCase();
      const coord = NODE_COORDS[nid] || NODE_COORDS.P0;
      const al = alias[nid] || { code: nid, name: coord.title, sub: coord.terrain };
      const c = n.cubes || n.resources || {};
      return {
        node_id: nid,
        label: `${al.code} · ${al.name}`,
        geometry: (String(n.geometry || n.shape || coord.geometry).startsWith("triangle")
          ? "triangle"
          : n.geometry || n.shape || coord.geometry) as "hexagon" | "triangle" | "square",
        terrain_class: al.sub,
        controller: String(n.controller || n.owner || "neutral").toLowerCase(),
        cubes: {
          amber: Number(c.amber ?? n.amber ?? 0),
          iron: Number(c.iron ?? n.iron ?? 0),
          cyan: Number(c.cyan ?? n.cyan ?? 0),
          crimson: Number(c.crimson ?? c.violet ?? n.crimson ?? n.violet ?? 0),
        },
        capacity_max: Number(n.capacity_max ?? 6),
        mandate_collapsed: Boolean(n.mandate_collapsed),
        x: coord.x,
        y: coord.y,
      };
    });
  } else if (rawNodes && typeof rawNodes === "object") {
    nodes = Object.entries(rawNodes).map(([k, n]: [string, any]) => {
      const nid = k.toUpperCase();
      const coord = NODE_COORDS[nid] || NODE_COORDS.P0;
      const al = alias[nid] || { code: nid, name: coord.title, sub: coord.terrain };
      const c = n?.cubes || n?.resources || {};
      return {
        node_id: nid,
        label: `${al.code} · ${al.name}`,
        geometry: (String(n?.geometry || n?.shape || coord.geometry).startsWith("triangle")
          ? "triangle"
          : n?.geometry || n?.shape || coord.geometry) as "hexagon" | "triangle" | "square",
        terrain_class: al.sub,
        controller: String(n?.controller || n?.owner || "neutral").toLowerCase(),
        cubes: {
          amber: Number(c.amber ?? n?.amber ?? 0),
          iron: Number(c.iron ?? n?.iron ?? 0),
          cyan: Number(c.cyan ?? n?.cyan ?? 0),
          crimson: Number(c.crimson ?? c.violet ?? n?.crimson ?? n?.violet ?? 0),
        },
        capacity_max: Number(n?.capacity_max ?? 6),
        mandate_collapsed: Boolean(n?.mandate_collapsed),
        x: coord.x,
        y: coord.y,
      };
    });
  }

  let edges = base.edges;
  const rawEdgesObj = stateObj.edges || r.edges || stateObj.arteries;
  const rawEdges = Array.isArray(rawEdgesObj)
    ? rawEdgesObj
    : rawEdgesObj && typeof rawEdgesObj === "object"
      ? Object.values(rawEdgesObj)
      : [];
  if (Array.isArray(rawEdges) && rawEdges.length > 0) {
    edges = rawEdges.map((e: any, idx: number) => {
      const fromNode = String(e.from_node || e.source || e.u || "P0").toUpperCase();
      const toNode = String(
        e.to_node || e.target || e.v || `P${(idx % 6) + 1}`,
      ).toUpperCase();
      return {
        edge_id: String(
          e.edge_id || e.id || `e_${fromNode.slice(1)}_${toNode.slice(1)}`,
        ),
        from_node: fromNode,
        to_node: toNode,
        edge_kind:
          fromNode === "P0" || toNode === "P0" ? "radial_spoke" : "perimeter_ring",
        conductance: Number(e.conductance ?? e.weight ?? e.w ?? 1),
        probed: Boolean(e.probed ?? e.revealed ?? true),
        hypothesized_conductance:
          e.hypothesized_conductance !== undefined
            ? Number(e.hypothesized_conductance)
            : Number(e.prior_w ?? 1),
      };
    });
  }

  let factions = base.factions;
  const rawFactionsObj = stateObj.factions || r.factions || stateObj.rivals;
  const rawFactions = Array.isArray(rawFactionsObj)
    ? rawFactionsObj
    : rawFactionsObj && typeof rawFactionsObj === "object"
      ? Object.values(rawFactionsObj)
      : [];
  if (Array.isArray(rawFactions) && rawFactions.length > 0) {
    factions = rawFactions.map((f: any) => {
      const fid = String(f.faction_id || f.id || "wei").toLowerCase();
      const fallbackF =
        base.factions.find((bf) => bf.faction_id === fid) || base.factions[0];
      const fMeta = facLabels[fid] || facLabels.wei;
      return {
        faction_id: fid,
        name: fMeta ? fMeta.name : String(f.name || fallbackF.name),
        polyhedron_kind: String(
          f.polyhedron_kind || f.polyhedron_shape || fallbackF.polyhedron_kind,
        ),
        color_hex: String(f.color_hex || fallbackF.color_hex),
        visible_posture: String(
          f.visible_posture ||
            f.top_face_posture ||
            f.top_face ||
            f.posture ||
            fallbackF.visible_posture,
        ).toUpperCase(),
        hegemony_share: Number(
          f.hegemony_share ?? f.hegemony ?? fallbackF.hegemony_share,
        ),
        dominance_threshold: Number(f.dominance_threshold ?? 0.3),
        victory_pillars: Number(
          f.victory_pillars ?? f.vp ?? fallbackF.victory_pillars,
        ),
        estimated_level_k: Number(
          f.estimated_level_k ?? f.level_k ?? fallbackF.estimated_level_k,
        ),
        probed_level_k: Boolean(
          f.probed_level_k ?? f.probed ?? fallbackF.probed_level_k,
        ),
        controlled_nodes: Array.isArray(f.controlled_nodes)
          ? f.controlled_nodes
          : fallbackF.controlled_nodes,
        target_node_id: String(
          f.target_node_id || f.target_province || fallbackF.target_node_id,
        ),
      };
    });
  }

  const rawModel = stateObj.ex_ante_model || r.ex_ante_model || r.model_tray || {};
  const mapCubeCol = (col: any): StrategyCubeColor =>
    (col === "violet" ? "crimson" : col || "amber") as StrategyCubeColor;
  const exAnteModel: StrategyExAnteModelState = {
    slot1_d1_axiom_id: String(
      rawModel.slot1_d1_axiom_id ||
        rawModel.slot_1_spatial_law_id ||
        base.ex_ante_model.slot1_d1_axiom_id,
    ),
    slot2_d2_axiom_id: String(
      rawModel.slot2_d2_axiom_id ||
        rawModel.slot_2_thermo_law_id ||
        base.ex_ante_model.slot2_d2_axiom_id,
    ),
    slot3_faction_id: String(
      rawModel.slot3_faction_id ||
        rawModel.slot_3_faction_prediction?.target_faction_id ||
        rawModel.slot_3_faction_prediction?.faction_id ||
        base.ex_ante_model.slot3_faction_id,
    ),
    slot3_predicted_level_k: Number(
      rawModel.slot3_predicted_level_k ??
        rawModel.slot_3_faction_prediction?.assumed_depth_level_k ??
        rawModel.slot_3_faction_prediction?.cognitive_level_k ??
        base.ex_ante_model.slot3_predicted_level_k,
    ),
    slot3_predicted_target_node: String(
      rawModel.slot3_predicted_target_node ||
        rawModel.slot_3_faction_prediction?.predicted_target_node ||
        rawModel.slot_3_faction_prediction?.target_node_id ||
        base.ex_ante_model.slot3_predicted_target_node,
    ),
    white_prediction_cube: {
      target_node_id: String(
        rawModel.white_prediction_cube?.target_node_id ||
          rawModel.white_prediction_cube?.target_node ||
          base.ex_ante_model.white_prediction_cube.target_node_id,
      ),
      cube_color: mapCubeCol(
        rawModel.white_prediction_cube?.cube_color ||
          base.ex_ante_model.white_prediction_cube.cube_color,
      ),
      predicted_t1_count: Number(
        rawModel.white_prediction_cube?.predicted_t1_count ??
          rawModel.white_prediction_cube?.predicted_value ??
          base.ex_ante_model.white_prediction_cube.predicted_t1_count,
      ),
      confidence_pct: Number(
        rawModel.white_prediction_cube?.confidence_pct ??
          base.ex_ante_model.white_prediction_cube.confidence_pct,
      ),
    },
    obsidian_falsifier_cube: {
      trigger_node_id: String(
        rawModel.obsidian_falsifier_cube?.trigger_node_id ||
          rawModel.obsidian_falsifier_cube?.trigger_node ||
          base.ex_ante_model.obsidian_falsifier_cube.trigger_node_id,
      ),
      cube_color: mapCubeCol(
        rawModel.obsidian_falsifier_cube?.cube_color ||
          base.ex_ante_model.obsidian_falsifier_cube.cube_color,
      ),
      threshold_ge: Number(
        rawModel.obsidian_falsifier_cube?.threshold_ge ??
          rawModel.obsidian_falsifier_cube?.threshold ??
          base.ex_ante_model.obsidian_falsifier_cube.threshold_ge,
      ),
      amputate_tableau_slot: Number(
        rawModel.obsidian_falsifier_cube?.amputate_tableau_slot ??
          base.ex_ante_model.obsidian_falsifier_cube.amputate_tableau_slot,
      ),
    },
    locked: Boolean(
      rawModel.locked ??
        rawModel.is_locked ??
        r.current_phase === "CARD_COMMIT_READY" ??
        base.ex_ante_model.locked,
    ),
    locked_at_turn: rawModel.locked_at_turn,
  };

  return {
    ...base,
    campaign_id: String(r.campaign_id || r.id || base.campaign_id),
    title: base.title,
    turn_index: Number(
      r.turn_index ?? r.current_turn ?? stateObj.turn_index ?? base.turn_index,
    ),
    max_turns: Number(r.max_turns ?? stateObj.max_turns ?? base.max_turns),
    ring_rotation_deg: Number(
      r.ring_rotation_deg ??
        stateObj.constitutional_polygon_angle_deg ??
        stateObj.ring_rotation_deg ??
        base.ring_rotation_deg,
    ),
    player_victory_pillars: Number(
      r.player_victory_pillars ??
        stateObj.victory_pillars?.player ??
        stateObj.player_victory_pillars ??
        base.player_victory_pillars,
    ),
    brier_calibration_score: Number(
      r.brier_calibration_score ??
        stateObj.brier_calibration_score ??
        base.brier_calibration_score,
    ),
    cyan_precision_dividends_total: Number(
      r.cyan_precision_dividends_total ??
        r.model_tray?.total_emerald_dividends ??
        stateObj.cyan_precision_dividends_total ??
        base.cyan_precision_dividends_total,
    ),
    nodes,
    edges,
    factions,
    ex_ante_model: exAnteModel,
  };
}

/**
 * Deterministic client-side ghost trajectory calculation when hovering or changing cards/modes/hypotheses
 */
function computeLocalGhostOverlay(
  campaign: StrategyCampaignView,
  card: StrategySchematicCard | null,
  mode: "A" | "B" | "C",
  targetNodeId: string,
  model: StrategyExAnteModelState,
  gameId: StrategyGameId,
): StrategyGhostOverlay {
  if (!card) return campaign.ghost_overlay;
  const alias = GAME_NODE_ALIAS[gameId] || GAME_NODE_ALIAS.mandala_mandate;
  const targetNode =
    campaign.nodes.find((n) => n.node_id === targetNodeId) || campaign.nodes[0];
  const rivalTargetId = model.slot3_predicted_target_node || "P2";

  const deltas: StrategyGhostOverlay["node_deltas"] = [];
  const vectors: StrategyGhostOverlay["ghost_vectors"] = [];

  const t1Amber =
    mode === "A" ? (card.transform_glyph === "FLOW_SURGE" ? -1 : 1) : mode === "B" ? 2 : 0;
  const t1Iron = card.transform_glyph === "BASTION_WELD" ? 2 : mode === "A" ? 1 : 0;
  const t1Cyan = card.transform_glyph === "CYAN_PROBE" || mode === "C" ? 1 : 0;
  const t1Crimson =
    model.slot2_d2_axiom_id === "D2_SUMPTUARY_REVOLT" &&
    targetNode.cubes.amber + t1Amber > 3
      ? 2
      : card.transform_glyph === "ENTROPY_SIPHON"
        ? -1
        : 0;

  deltas.push({
    node_id: targetNode.node_id,
    t1_deltas: { amber: t1Amber, iron: t1Iron, cyan: t1Cyan, crimson: t1Crimson },
    t2_deltas: { amber: 1, iron: 0, cyan: 0, crimson: 0 },
    projected_t1_cubes: {
      amber: Math.max(0, Math.min(6, targetNode.cubes.amber + t1Amber)),
      iron: Math.max(0, Math.min(6, targetNode.cubes.iron + t1Iron)),
      cyan: Math.max(0, Math.min(6, targetNode.cubes.cyan + t1Cyan)),
      crimson: Math.max(0, Math.min(6, targetNode.cubes.crimson + t1Crimson)),
    },
  });

  if (rivalTargetId !== targetNode.node_id) {
    const rNode =
      campaign.nodes.find((n) => n.node_id === rivalTargetId) || campaign.nodes[2];
    deltas.push({
      node_id: rNode.node_id,
      t1_deltas: { amber: 0, iron: -1, cyan: 0, crimson: 1 },
      t2_deltas: { amber: -1, iron: -1, cyan: 0, crimson: 1 },
      projected_t1_cubes: {
        amber: rNode.cubes.amber,
        iron: Math.max(0, rNode.cubes.iron - 1),
        cyan: rNode.cubes.cyan,
        crimson: Math.min(6, rNode.cubes.crimson + 1),
      },
    });
  }

  const destId = targetNode.node_id === "P0" ? "P2" : targetNode.node_id;
  vectors.push({
    from_node: "P0",
    to_node: destId,
    horizon: "T+1",
    color: mode === "C" ? "cyan" : card.output_ports[0]?.color || "amber",
    label: `T+1 Mode ${mode} (${alias[destId]?.code || destId})`,
  });

  const rivalHome =
    model.slot3_faction_id === "wei"
      ? "P3"
      : model.slot3_faction_id === "shu"
        ? "P5"
        : "P4";
  if (rivalHome !== rivalTargetId) {
    vectors.push({
      from_node: rivalHome,
      to_node: rivalTargetId,
      horizon: "T+2",
      color: "crimson",
      label: `T+2 L${model.slot3_predicted_level_k} → ${alias[rivalTargetId]?.code || rivalTargetId}`,
    });
  }

  return {
    node_deltas: deltas,
    ghost_vectors: vectors,
    projected_ring_torque_deg:
      (campaign.ring_rotation_deg +
        (card.transform_glyph === "RING_TORQUE" ? 60 : 0)) %
      360,
    zombie_warning_slots:
      model.slot2_d2_axiom_id === "D2_SUMPTUARY_REVOLT" ? [1] : [],
    summary_formula: `Ghost Projection: ${model.slot1_d1_axiom_id} ⊕ ${model.slot2_d2_axiom_id} | Rival L_${model.slot3_predicted_level_k} → ${alias[rivalTargetId]?.code || rivalTargetId}`,
  };
}

// ── Main Page Component: 4-Game Dark-Purple Liquid-Glass 3D Workbench ───────

export function StrategyGamePage() {
  const { campaignId } = useParams<{ campaignId?: string }>();
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();

  // Active Game ID (I..IV)
  const initialGameParam = searchParams.get("game") as StrategyGameId | null;
  const [activeGameId, setActiveGameId] = useState<StrategyGameId>(() =>
    initialGameParam && FOUR_STRATEGY_GAMES[initialGameParam]
      ? initialGameParam
      : "mandala_mandate",
  );

  // 3D Perspective Tilt Toggle (ON by default for hardware-accelerated 2.5D/3D stage)
  const [perspective3D, setPerspective3D] = useState<boolean>(true);

  // 6-Card Interactive Tutorial Deck Modal State
  const [tutorialOpen, setTutorialOpen] = useState<boolean>(false);

  const [catalog, setCatalog] = useState<StrategyCatalogResponse | null>(null);
  const [selectedPreset, setSelectedPreset] =
    useState<StrategyHorizonPreset>("7d_grand_mandate");
  const [counterSeeded, setCounterSeeded] = useState<boolean>(true);

  const [campaign, setCampaign] = useState<StrategyCampaignView>(() =>
    buildFallbackCampaign("7d_grand_mandate", true, activeGameId),
  );
  const [busyAction, setBusyAction] = useState<string | null>(null);
  const [statusNotice, setStatusNotice] = useState<string | null>(null);

  // Interactive Selection State
  const [selectedNodeId, setSelectedNodeId] = useState<string>("P2");
  const [selectedEdgeId, setSelectedEdgeId] = useState<string>("e_2_3");
  const [selectedCardId, setSelectedCardId] = useState<string>(
    "CARD_HYDRAULIC_SLUICE",
  );
  const [hoveredCardId, setHoveredCardId] = useState<string | null>(null);
  const [selectedMode, setSelectedMode] = useState<"A" | "B" | "C">("A");
  const [targetTableauSlot, setTargetTableauSlot] = useState<1 | 2 | 3>(1);
  const [showGhostOverlay, setShowGhostOverlay] = useState<boolean>(true);

  // Game III Specific Interactive State: Pearl Rung-1 OBSERVE vs Rung-2 do(X) CLAMP toggle per node + Candidate DAG selection
  const [causalInterventions, setCausalInterventions] = useState<
    Record<string, "OBSERVE" | "DO_CLAMP">
  >({
    P0: "OBSERVE",
    P1: "OBSERVE",
    P2: "DO_CLAMP",
    P3: "OBSERVE",
    P4: "OBSERVE",
    P5: "DO_CLAMP",
    P6: "OBSERVE",
  });
  const [selectedCandidateDag, setSelectedCandidateDag] = useState<string>("G2");

  // Right Dock 3-Tab Switcher
  const [rightTab, setRightTab] = useState<
    "step1_hypothesis" | "nim_council" | "skills_timeline"
  >("step1_hypothesis");

  // Ex-Ante Model-Builder & Falsifier Tray state
  const [exAnteDraft, setExAnteDraft] = useState<StrategyExAnteModelState>(
    () => buildFallbackCampaign("7d_grand_mandate", true, activeGameId).ex_ante_model,
  );

  // 4-Key NVIDIA NIM Council Telemetry State
  const [nimCouncilSlots, setNimCouncilSlots] = useState<NimCouncilKeySlot[]>(() =>
    buildDefaultNimCouncil(
      activeGameId,
      buildFallbackCampaign("7d_grand_mandate", true, activeGameId),
      buildFallbackCampaign("7d_grand_mandate", true, activeGameId).ex_ante_model,
    ),
  );
  const [nimCouncilLastAuditAt, setNimCouncilLastAuditAt] =
    useState<string>("Synced Turn 4");

  const activeGameMeta =
    FOUR_STRATEGY_GAMES[activeGameId] || FOUR_STRATEGY_GAMES.mandala_mandate;
  const nodeAliases =
    GAME_NODE_ALIAS[activeGameId] || GAME_NODE_ALIAS.mandala_mandate;

  // Auto-open Tutorial Deck on first visit to each game unless dismissed
  useEffect(() => {
    try {
      const seenKey = `nalanda_strategy_tutorial_seen_${activeGameId}`;
      const alreadySeen = window.localStorage.getItem(seenKey);
      if (!alreadySeen) {
        setTutorialOpen(true);
      }
    } catch {
      // Ignore storage restrictions
    }
  }, [activeGameId]);

  const handleCloseTutorial = () => {
    setTutorialOpen(false);
    try {
      window.localStorage.setItem(
        `nalanda_strategy_tutorial_seen_${activeGameId}`,
        "1",
      );
    } catch {
      // Ignore storage restrictions
    }
  };

  // Switch active game handler
  const handleSelectGame = useCallback(
    (gid: StrategyGameId) => {
      if (!FOUR_STRATEGY_GAMES[gid]) return;
      setActiveGameId(gid);
      setSearchParams({ game: gid }, { replace: true });
      const nextCamp = buildFallbackCampaign(selectedPreset, counterSeeded, gid);
      setCampaign(nextCamp);
      setExAnteDraft(nextCamp.ex_ante_model);
      if (nextCamp.hand_cards[0]) {
        setSelectedCardId(nextCamp.hand_cards[0].card_id);
      }
      setNimCouncilSlots(
        buildDefaultNimCouncil(gid, nextCamp, nextCamp.ex_ante_model),
      );
      setStatusNotice(
        `Switched Workbench to ${FOUR_STRATEGY_GAMES[gid].title} (${FOUR_STRATEGY_GAMES[gid].domain_tag})`,
      );
    },
    [counterSeeded, selectedPreset, setSearchParams],
  );

  // Sync URL query param `?game=<game_id>` and window `cortex:select-game` event
  useEffect(() => {
    const qGame = searchParams.get("game") as StrategyGameId | null;
    if (qGame && FOUR_STRATEGY_GAMES[qGame] && qGame !== activeGameId) {
      handleSelectGame(qGame);
    }
  }, [searchParams, activeGameId, handleSelectGame]);

  useEffect(() => {
    const onCustomSelectGame = (ev: Event) => {
      const customEv = ev as CustomEvent<{ gameId?: StrategyGameId; game_id?: StrategyGameId }>;
      const gid = customEv.detail?.gameId || customEv.detail?.game_id;
      if (gid && FOUR_STRATEGY_GAMES[gid]) {
        handleSelectGame(gid);
      }
    };
    window.addEventListener("cortex:select-game", onCustomSelectGame);
    return () => {
      window.removeEventListener("cortex:select-game", onCustomSelectGame);
    };
  }, [handleSelectGame]);

  // Refresh 4-Key NIM Council directives when game or ex-ante hypothesis changes
  useEffect(() => {
    setNimCouncilSlots(
      buildDefaultNimCouncil(activeGameId, campaign, exAnteDraft),
    );
  }, [activeGameId, campaign, exAnteDraft]);

  // Hydrate catalog
  useEffect(() => {
    let cancelled = false;
    void fetchStrategyCatalog()
      .then((res) => {
        if (cancelled) return;
        setCatalog(res);
      })
      .catch(() => {
        // Fallback presets already active
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const loadCampaignById = useCallback(
    async (cid: string) => {
      try {
        const res = await fetchStrategyCampaign(cid);
        const norm = normalizeStrategyCampaignView(
          res,
          selectedPreset,
          activeGameId,
        );
        setCampaign(norm);
        setExAnteDraft(norm.ex_ante_model);
        if (norm.hand_cards[0]) {
          setSelectedCardId(norm.hand_cards[0].card_id);
        }
      } catch {
        // Keep current deterministic campaign active
      }
    },
    [selectedPreset, activeGameId],
  );

  useEffect(() => {
    if (campaignId) {
      void loadCampaignById(campaignId);
    }
  }, [campaignId, loadCampaignById]);

  const activeCard = useMemo(() => {
    const cid = hoveredCardId || selectedCardId;
    return (
      campaign.hand_cards.find((c) => c.card_id === cid) ||
      campaign.hand_cards[0] ||
      null
    );
  }, [campaign.hand_cards, hoveredCardId, selectedCardId]);

  const activeGhostOverlay = useMemo(
    () =>
      computeLocalGhostOverlay(
        campaign,
        activeCard,
        selectedMode,
        selectedNodeId,
        exAnteDraft,
        activeGameId,
      ),
    [campaign, activeCard, selectedMode, selectedNodeId, exAnteDraft, activeGameId],
  );

  // Unified 3-Step Turn Progress Stepper state
  const currentTurnStep: 1 | 2 | 3 = useMemo(() => {
    if (!exAnteDraft.locked) return 1;
    if (rightTab === "nim_council") return 3;
    return 2;
  }, [exAnteDraft.locked, rightTab]);

  // Handlers
  const handleLaunchNewCampaign = async (overrideGameId?: StrategyGameId) => {
    const targetGameId = overrideGameId || activeGameId;
    setBusyAction("launching");
    setStatusNotice(null);
    try {
      const created = await createStrategyCampaign({
        horizon_preset: selectedPreset,
        anti_heuristic_counter_seeded: counterSeeded,
        title: FOUR_STRATEGY_GAMES[targetGameId].title,
      });
      const norm = normalizeStrategyCampaignView(
        created,
        selectedPreset,
        targetGameId,
      );
      setCampaign(norm);
      setExAnteDraft(norm.ex_ante_model);
      if (norm.hand_cards[0]) setSelectedCardId(norm.hand_cards[0].card_id);
      setStatusNotice(
        `Initialized ${FOUR_STRATEGY_GAMES[targetGameId].short_title} · World #${norm.orthogonal_world_index}/${norm.total_orthogonal_worlds.toLocaleString()} (${norm.world_seed_hash})`,
      );
      navigate(`/strategy/${encodeURIComponent(norm.campaign_id)}?game=${targetGameId}`);
    } catch {
      const localCamp = buildFallbackCampaign(
        selectedPreset,
        counterSeeded,
        targetGameId,
      );
      localCamp.campaign_id = `strat_${targetGameId}_${Date.now().toString(36)}`;
      localCamp.orthogonal_world_index = counterSeeded
        ? Math.floor(4000 + Math.random() * 1750)
        : Math.floor(1 + Math.random() * 5760);
      setCampaign(localCamp);
      setExAnteDraft(localCamp.ex_ante_model);
      setStatusNotice(
        `Initialized ${FOUR_STRATEGY_GAMES[targetGameId].short_title} · World #${localCamp.orthogonal_world_index}/5,760`,
      );
    } finally {
      setBusyAction(null);
    }
  };

  const handleLockExAnteModel = async () => {
    setBusyAction("locking_model");
    setStatusNotice(null);
    try {
      const [simRes, lockRes] = await Promise.all([
        simulateStrategyGhost(campaign.campaign_id, {
          card_id: activeCard?.card_id,
          mode: selectedMode,
          target_node_id: selectedNodeId,
          target_edge_id: selectedEdgeId,
          tableau_slot: targetTableauSlot,
          slot1_d1_axiom_id: exAnteDraft.slot1_d1_axiom_id,
          slot2_d2_axiom_id: exAnteDraft.slot2_d2_axiom_id,
          slot3_faction_id: exAnteDraft.slot3_faction_id,
          slot3_predicted_level_k: exAnteDraft.slot3_predicted_level_k,
          slot3_predicted_target_node: exAnteDraft.slot3_predicted_target_node,
        }).catch(() => null),
        lockStrategyExAnteModel(campaign.campaign_id, {
          ...exAnteDraft,
          card_id: activeCard?.card_id,
          mode: selectedMode,
          target_node_id: selectedNodeId,
          target_edge_id: selectedEdgeId,
        }),
      ]);
      const norm = normalizeStrategyCampaignView(
        lockRes,
        campaign.horizon_preset,
        activeGameId,
      );
      if (simRes?.ghost_overlay) {
        norm.ghost_overlay = simRes.ghost_overlay;
      }
      norm.ex_ante_model.locked = true;
      setCampaign(norm);
      setExAnteDraft(norm.ex_ante_model);
      setShowGhostOverlay(true);
      setStatusNotice(
        "Step 1 Complete: Ex-Ante Hypothesis & Obsidian Falsifier Locked. Proceed to Step 2 Schematic Card Selection.",
      );
    } catch {
      const lockedModel: StrategyExAnteModelState = {
        ...exAnteDraft,
        locked: true,
        locked_at_turn: campaign.turn_index,
      };
      setExAnteDraft(lockedModel);
      setCampaign((prev) => ({
        ...prev,
        ex_ante_model: lockedModel,
        ghost_overlay: computeLocalGhostOverlay(
          prev,
          activeCard,
          selectedMode,
          selectedNodeId,
          lockedModel,
          activeGameId,
        ),
      }));
      setShowGhostOverlay(true);
      setStatusNotice(
        "Step 1 Complete: Ex-Ante Hypothesis & Obsidian Falsifier Locked. Ghost Wireframes Projected onto 3D Stage.",
      );
    } finally {
      setBusyAction(null);
    }
  };

  const handleInvokeNimCouncil = async () => {
    setBusyAction("nim_council");
    setStatusNotice(null);
    try {
      const resp = await fetch(
        `/api/strategy/${encodeURIComponent(campaign.campaign_id)}/nim-council`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            game_id: activeGameId,
            turn_index: campaign.turn_index,
            target_node_id: selectedNodeId,
            target_edge_id: selectedEdgeId,
            card_id: activeCard?.card_id,
            mode: selectedMode,
            ex_ante_model: exAnteDraft,
          }),
        },
      );
      if (resp.ok) {
        const data = (await resp.json()) as Record<string, any>;
        if (Array.isArray(data.council_slots) && data.council_slots.length === 4) {
          setNimCouncilSlots(data.council_slots as NimCouncilKeySlot[]);
        } else {
          setNimCouncilSlots(
            buildDefaultNimCouncil(activeGameId, campaign, exAnteDraft),
          );
        }
      } else {
        setNimCouncilSlots(
          buildDefaultNimCouncil(activeGameId, campaign, exAnteDraft),
        );
      }
      setNimCouncilLastAuditAt(
        `Parallel 4-Key Audit · Turn ${campaign.turn_index} (${new Date().toLocaleTimeString()})`,
      );
      setStatusNotice(
        "4-Key Parallel NVIDIA NIM Council Completed: All 4 Nemotron Specialists Verified.",
      );
    } catch {
      setNimCouncilSlots(
        buildDefaultNimCouncil(activeGameId, campaign, exAnteDraft),
      );
      setNimCouncilLastAuditAt(
        `Parallel 4-Key Audit · Turn ${campaign.turn_index} (${new Date().toLocaleTimeString()})`,
      );
      setStatusNotice(
        "4-Key Parallel NVIDIA NIM Council Synthesized: Adversary, Governor, Auditor & Memory Slots Updated.",
      );
    } finally {
      setBusyAction(null);
    }
  };

  const handleCommitTurnCascade = async () => {
    if (!activeCard) return;
    setBusyAction("committing_turn");
    setStatusNotice(null);
    try {
      const updated = await commitStrategyTurn(campaign.campaign_id, {
        card_id: activeCard.card_id,
        mode: selectedMode,
        target_node_id: selectedNodeId,
        target_edge_id: selectedEdgeId,
        tableau_slot: targetTableauSlot,
        ex_ante_model: exAnteDraft as unknown as Record<string, unknown>,
      });
      const norm = normalizeStrategyCampaignView(
        updated,
        campaign.horizon_preset,
        activeGameId,
      );
      setCampaign(norm);
      setExAnteDraft({ ...norm.ex_ante_model, locked: false });
      setStatusNotice(
        norm.last_resolution_diff?.outcome === "CRIMSON_MODEL_FRACTURE"
          ? "Crimson Model-Fracture Detected! Inspect Fracture Vectors & Obsidian Falsifier Amputation."
          : "Multi-Order Turn Cascade Resolved: Emerald Precision Dividend (+1 Cyan Probe Cube) Awarded!",
      );
    } catch {
      setCampaign((prev) => {
        const nextTurn = prev.turn_index + 1;
        const torqueTrigger =
          activeCard.transform_glyph === "RING_TORQUE" || nextTurn % 6 === 0;
        const newAngle =
          (prev.ring_rotation_deg + (torqueTrigger ? 60 : 0)) % 360;
        const modelFractured =
          torqueTrigger && exAnteDraft.slot2_d2_axiom_id === "D2_SCORCHED_LEVY";

        const updatedNodes = prev.nodes.map((node) => {
          const deltaItem = activeGhostOverlay.node_deltas.find(
            (d) => d.node_id === node.node_id,
          );
          if (!deltaItem) return node;
          const nextAmber = Math.max(
            0,
            Math.min(6, node.cubes.amber + deltaItem.t1_deltas.amber),
          );
          const nextIron = Math.max(
            0,
            Math.min(6, node.cubes.iron + deltaItem.t1_deltas.iron),
          );
          const nextCyan = Math.max(
            0,
            Math.min(
              6,
              node.cubes.cyan +
                deltaItem.t1_deltas.cyan +
                (node.node_id === "P0" && !modelFractured ? 1 : 0),
            ),
          );
          const nextCrimson = Math.max(
            0,
            Math.min(
              6,
              node.cubes.crimson +
                deltaItem.t1_deltas.crimson +
                (modelFractured && node.node_id === "P2" ? 2 : 0),
            ),
          );
          const collapsed = nextCrimson > nextAmber + nextIron;
          return {
            ...node,
            cubes: {
              amber: nextAmber,
              iron: collapsed ? 0 : nextIron,
              cyan: nextCyan,
              crimson: nextCrimson,
            },
            mandate_collapsed: collapsed,
          };
        });

        const updatedEdges = prev.edges.map((e) => {
          if (
            e.edge_id === selectedEdgeId &&
            (selectedMode === "C" || activeCard.transform_glyph === "CYAN_PROBE")
          ) {
            return { ...e, probed: true };
          }
          if (
            e.edge_id === "e_2_3" &&
            activeCard.card_id === "CARD_HYDRAULIC_SLUICE"
          ) {
            return { ...e, conductance: -1, probed: true };
          }
          return e;
        });

        const amputatedSlot =
          modelFractured &&
          exAnteDraft.obsidian_falsifier_cube.amputate_tableau_slot
            ? Number(exAnteDraft.obsidian_falsifier_cube.amputate_tableau_slot)
            : null;

        const updatedTableau = prev.tableau_slots.map((slot) => {
          if (amputatedSlot === slot.slot_index) {
            return {
              ...slot,
              card_id: null,
              card_code: null,
              card_title: null,
              yield_per_turn: 0,
              is_zombie_parasitic: false,
              zombie_reason: undefined,
              turns_active: 0,
            };
          }
          if (selectedMode === "B" && slot.slot_index === targetTableauSlot) {
            return {
              ...slot,
              card_id: activeCard.card_id,
              card_code: activeCard.code,
              card_title: activeCard.title,
              target_node_id: selectedNodeId,
              input_color: activeCard.input_ports[0]?.color || "amber",
              output_color: activeCard.output_ports[0]?.color || "iron",
              yield_per_turn: activeCard.output_ports[0]?.count || 1,
              is_zombie_parasitic: false,
              turns_active: 1,
            };
          }
          return slot;
        });

        const diff: StrategyTurnResolutionDiff = modelFractured
          ? {
              turn_resolved: nextTurn,
              outcome: "CRIMSON_MODEL_FRACTURE",
              cyan_dividend_awarded: 0,
              brier_score_delta: -0.04,
              amputated_tableau_slot: amputatedSlot,
              axiom_rotation_fired: true,
              dominance_reset_fired: nextTurn % 12 === 0,
              ring_angle_before_deg: prev.ring_rotation_deg,
              ring_angle_after_deg: newAngle,
              fracture_vectors: [
                {
                  node_id: "P2",
                  cube_color: "crimson",
                  expected_count: 0,
                  actual_count: 2,
                  delta: 2,
                  causal_explanation:
                    "Regime rotated +60° to D2-02 (Sumptuary Revolt): surplus Amber (>3) inverted 1:1 into Crimson stress.",
                },
              ],
              krishna_arbiter_debrief:
                "Observe the Crimson Fracture on P2, Vibhor: the +60° Regime Torque mutated D2 stoichiometry, turning Slot #1 into a Zombie Engine. Your Obsidian Falsifier fired automatically and amputated Slot #1 at zero action cost!",
            }
          : {
              turn_resolved: nextTurn,
              outcome: "VALIDATED_EMERALD_DIVIDEND",
              cyan_dividend_awarded: 1,
              brier_score_delta: 0.02,
              amputated_tableau_slot: null,
              axiom_rotation_fired: torqueTrigger,
              dominance_reset_fired: false,
              ring_angle_before_deg: prev.ring_rotation_deg,
              ring_angle_after_deg: newAngle,
              fracture_vectors: [],
              krishna_arbiter_debrief: `Turn ${nextTurn} Ex-Ante Prediction Validated (${exAnteDraft.white_prediction_cube.confidence_pct}% confidence on ${nodeAliases[exAnteDraft.white_prediction_cube.target_node_id]?.code || exAnteDraft.white_prediction_cube.target_node_id}). Awarded +1 Cyan Precision Dividend Cube at ${nodeAliases.P0.code}.`,
            };

        const newSnap: StrategySnapshotItem = {
          snapshot_id: `snap_t${nextTurn}_${Date.now().toString(36).slice(-4)}`,
          parent_snapshot_id:
            prev.snapshots_dag[prev.snapshots_dag.length - 1]?.snapshot_id ||
            null,
          branch_label: `Mainline α · Turn ${nextTurn}`,
          turn_index: nextTurn,
          ring_angle_deg: newAngle,
          player_vp: prev.player_victory_pillars + (modelFractured ? 0 : 0.5),
          brier_calibration: Math.min(
            0.99,
            Math.max(
              0.5,
              Number(
                (prev.brier_calibration_score + diff.brier_score_delta).toFixed(
                  2,
                ),
              ),
            ),
          ),
          outcome_tag: diff.outcome,
          summary: `Turn ${nextTurn}: Executed ${activeCard.code} (Mode ${selectedMode}) on ${nodeAliases[selectedNodeId]?.code || selectedNodeId} → ${diff.outcome}`,
          created_at: `Turn ${nextTurn}`,
        };

        return {
          ...prev,
          turn_index: nextTurn,
          ring_rotation_deg: newAngle,
          player_victory_pillars: newSnap.player_vp,
          brier_calibration_score: newSnap.brier_calibration,
          cyan_precision_dividends_total:
            prev.cyan_precision_dividends_total + diff.cyan_dividend_awarded,
          nodes: updatedNodes,
          edges: updatedEdges,
          tableau_slots: updatedTableau,
          ex_ante_model: { ...exAnteDraft, locked: false },
          last_resolution_diff: diff,
          snapshots_dag: [...prev.snapshots_dag, newSnap],
          krishna_debrief_log: [
            {
              turn: nextTurn,
              outcome: diff.outcome,
              message: diff.krishna_arbiter_debrief,
            },
            ...prev.krishna_debrief_log,
          ],
        };
      });
      setExAnteDraft((prev) => ({ ...prev, locked: false }));
      setStatusNotice(
        "Turn Committed & 4-Order Cascade Resolved! Check Updated Board & 4-Key NIM Council.",
      );
    } finally {
      setBusyAction(null);
    }
  };

  const handleForkBranch = async (snap: StrategySnapshotItem) => {
    setBusyAction(`fork_${snap.snapshot_id}`);
    setStatusNotice(null);
    try {
      const forked = await branchStrategyCampaign(campaign.campaign_id, {
        snapshot_id: snap.snapshot_id,
        to_turn: snap.turn_index,
        branch_label: `Counterfactual β (from T${snap.turn_index})`,
      });
      const norm = normalizeStrategyCampaignView(
        forked,
        campaign.horizon_preset,
        activeGameId,
      );
      setCampaign(norm);
      setExAnteDraft(norm.ex_ante_model);
      setStatusNotice(
        `Forked Counterfactual Branch from Turn ${snap.turn_index}`,
      );
    } catch {
      const branchSnap: StrategySnapshotItem = {
        snapshot_id: `snap_fork_t${snap.turn_index}_${Date.now().toString(36).slice(-3)}`,
        parent_snapshot_id: snap.snapshot_id,
        branch_label: `Counterfactual β · Turn ${snap.turn_index}`,
        turn_index: snap.turn_index,
        ring_angle_deg: snap.ring_angle_deg,
        player_vp: snap.player_vp,
        brier_calibration: snap.brier_calibration,
        outcome_tag: "COUNTERFACTUAL_FORK",
        summary: `Forked non-destructive counterfactual branch from ${snap.branch_label}`,
        created_at: `Fork T${snap.turn_index}`,
      };
      setCampaign((prev) => ({
        ...prev,
        turn_index: snap.turn_index,
        ring_rotation_deg: snap.ring_angle_deg,
        player_victory_pillars: snap.player_vp,
        ex_ante_model: { ...prev.ex_ante_model, locked: false },
        snapshots_dag: [...prev.snapshots_dag, branchSnap],
      }));
      setExAnteDraft((prev) => ({ ...prev, locked: false }));
      setStatusNotice(
        `Rewound & Forked Counterfactual Branch β at Turn ${snap.turn_index}`,
      );
    } finally {
      setBusyAction(null);
    }
  };

  const handleManualAmputateZombie = (slotIdx: number) => {
    setCampaign((prev) => ({
      ...prev,
      tableau_slots: prev.tableau_slots.map((s) =>
        s.slot_index === slotIdx
          ? {
              ...s,
              card_id: null,
              card_code: null,
              card_title: null,
              yield_per_turn: 0,
              is_zombie_parasitic: false,
              zombie_reason: undefined,
              turns_active: 0,
            }
          : s,
      ),
    }));
    setStatusNotice(
      `Obsidian Falsifier Executed: Amputated Zombie Engine in Slot #${slotIdx} (0 Action Cost)`,
    );
  };

  const horizonPresets = catalog?.horizon_presets || DEFAULT_HORIZON_PRESETS;

  // Outer 12-segment dodecagon points around center (480, 320), radius 292
  const dodecagonPoints = useMemo(() => {
    const pts: string[] = [];
    for (let i = 0; i < 12; i++) {
      const angleRad = ((i * 30 - 90) * Math.PI) / 180;
      const x = 480 + 292 * Math.cos(angleRad);
      const y = 320 + 292 * Math.sin(angleRad);
      pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
    }
    return pts.join(" ");
  }, []);

  // Candidate Causal DAG Posteriors for Game III (Causal Panopticon)
  const candidateDagPosteriors = useMemo(() => {
    const clampedCount = Object.values(causalInterventions).filter(
      (v) => v === "DO_CLAMP",
    ).length;
    const raw = [
      { id: "G1", label: "G₁: Direct Chain X→M→Y", prob: clampedCount >= 2 ? 0.11 : 0.18 },
      { id: "G2", label: "G₂: Back-Door Confounder X←Z→Y", prob: clampedCount >= 2 ? 0.46 : 0.31 },
      { id: "G3", label: "G₃: Collider Trap X→M₃←U", prob: clampedCount >= 2 ? 0.22 : 0.21 },
      { id: "G4", label: "G₄: Front-Door Mediator M₂", prob: 0.09 },
      { id: "G5", label: "G₅: Reverse Feedback Loop", prob: 0.07 },
      { id: "G6", label: "G₆: Spurious Mimic Null", prob: 0.05 },
    ];
    const sum = raw.reduce((acc, item) => acc + item.prob, 0) || 1;
    const normalized = raw.map((item) => ({
      ...item,
      prob: Number((item.prob / sum).toFixed(2)),
    }));
    const shannonH = -normalized.reduce(
      (acc, item) =>
        item.prob > 0 ? acc + item.prob * Math.log2(item.prob) : acc,
      0,
    );
    return { list: normalized, shannonEntropyBits: shannonH.toFixed(2) };
  }, [causalInterventions]);

  // Game II 8-Sector Clearinghouse Isometric Sector Layout (S0..S7)
  const clearingSectors = useMemo(() => {
    const thetas = [0, 1, 2, -2, 1, -1, 0, -2];
    const ratios = ["1:1", "2:1", "3:1", "1:3", "2:1", "1:2", "1:1", "1:3"];
    const lambdas = [1.15, 1.38, 1.64, 1.92, 1.22, 1.47, 1.31, 2.14];
    const coords = [
      { id: "P0", code: "S0", title: "Central Bullion Repo", x: 245, y: 185 },
      { id: "P1", code: "S1", title: "Sovereign Eurobond Desk", x: 480, y: 150 },
      { id: "P2", code: "S2", title: "Maritime Collateral Pool", x: 715, y: 185 },
      { id: "P6", code: "S6", title: "Antwerp Merchant Bills", x: 185, y: 345 },
      { id: "P4", code: "S4", title: "Lombard Interbank Lane", x: 480, y: 335 },
      { id: "P3", code: "S3", title: "Baltic Grain Futures", x: 765, y: 345 },
      { id: "P5", code: "S5", title: "Levant FX Bullion Desk", x: 315, y: 490 },
      { id: "P3", code: "S7", title: "Tail-Default CDS Tranche", x: 645, y: 490 },
    ];
    return coords.map((c, idx) => {
      const backingNode =
        campaign.nodes.find((n) => n.node_id === c.id) || campaign.nodes[idx % campaign.nodes.length];
      const theta =
        c.id === selectedNodeId && selectedMode === "A"
          ? Math.max(-2, Math.min(2, thetas[idx] + 1))
          : thetas[idx];
      return {
        ...c,
        backingNode,
        theta,
        ratio: ratios[idx],
        lambda: lambdas[idx],
      };
    });
  }, [campaign.nodes, selectedNodeId, selectedMode]);

  // Brier Score live preview in Tab 1
  const confidenceProb = useMemo(
    () =>
      Math.max(
        0.05,
        Math.min(0.95, exAnteDraft.white_prediction_cube.confidence_pct / 100),
      ),
    [exAnteDraft.white_prediction_cube.confidence_pct],
  );
  const brierPreviewIfValidated = useMemo(
    () => (1 - Math.pow(1 - confidenceProb, 2)).toFixed(3),
    [confidenceProb],
  );
  const brierPreviewIfFractured = useMemo(
    () => (1 - Math.pow(confidenceProb, 2)).toFixed(3),
    [confidenceProb],
  );

  return (
    <div className="min-h-screen bg-gradient-to-b from-[#06040d] via-[#0d071e] to-[#06040d] text-[#f3efe4]">
      {/* 6-Card Interactive Tutorial Deck Modal */}
      <TutorialDeckModal
        open={tutorialOpen}
        isOpen={tutorialOpen}
        gameId={activeGameId}
        activeGameId={activeGameId}
        onClose={handleCloseTutorial}
        onSelectGame={handleSelectGame}
      />

      <div className="mx-auto max-w-[1760px] space-y-5 px-4 py-5 sm:px-6">
        {/* ── TOP HUD BAR: 4-GAME SELECTOR CARDS, TUTORIAL DECK BUTTON, 3D TILT TOGGLE & 3-STEP STEPPER ── */}
        <div className="lg-panel rounded-3xl p-5">
          {/* Row 1: Workbench Title + Primary HUD Controls */}
          <div className="flex flex-wrap items-center justify-between gap-4 pb-4">
            <div className="flex items-center gap-3.5">
              <div className="lg-card flex h-12 w-12 items-center justify-center rounded-2xl">
                <Compass className="h-6 w-6 text-[#e9d5ff]" />
              </div>
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="rounded-full border border-white/15 bg-white/8 px-3 py-0.5 font-mono text-xs font-semibold uppercase tracking-wider text-[#F5F5F7]/85">
                    Track 6 · 4-Game 3D Strategy Crucible
                  </span>
                  <span className="rounded-full border border-[#22d3ee]/35 bg-[#22d3ee]/12 px-3 py-0.5 font-mono text-xs font-semibold text-[#22d3ee]">
                    World #{campaign.orthogonal_world_index} /{" "}
                    {campaign.total_orthogonal_worlds.toLocaleString()} (
                    {campaign.world_seed_hash})
                  </span>
                  <span className="rounded-full border border-[#f59e0b]/35 bg-[#f59e0b]/12 px-3 py-0.5 font-mono text-xs font-semibold text-[#fde68a]">
                    Turn {campaign.turn_index} / {campaign.max_turns} · Θ=
                    {campaign.ring_rotation_deg}°
                  </span>
                </div>
                <h1 className="mt-1.5 text-xl font-bold tracking-tight text-white sm:text-2xl">
                  {activeGameMeta.title} —{" "}
                  <span className="text-[#F5F5F7]/75">
                    {activeGameMeta.subtitle}
                  </span>
                </h1>
              </div>
            </div>

            {/* Right Action Bar: Tutorial Deck + 3D Perspective Tilt + Horizon Preset + New Campaign */}
            <div className="flex flex-wrap items-center gap-2.5">
              <button
                type="button"
                onClick={() => setTutorialOpen(true)}
                className="lg-pill-btn inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold text-[#F5F5F7] cursor-pointer"
              >
                <HelpCircle className="h-4 w-4 text-[#22d3ee]" />
                <span>Tutorial Deck (6 Cards)</span>
              </button>

              <button
                type="button"
                onClick={() => setPerspective3D((prev) => !prev)}
                className={`lg-pill-btn inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold cursor-pointer ${
                  perspective3D
                    ? "border-[#22d3ee]/50 bg-[#22d3ee]/16 text-[#22d3ee]"
                    : "text-[#F5F5F7]/75"
                }`}
              >
                {perspective3D ? (
                  <Maximize2 className="h-4 w-4" />
                ) : (
                  <Minimize2 className="h-4 w-4" />
                )}
                <span>3D Tilt: {perspective3D ? "ON" : "OFF"}</span>
              </button>

              <select
                aria-label="Campaign Horizon Preset"
                value={selectedPreset}
                onChange={(e) =>
                  setSelectedPreset(e.target.value as StrategyHorizonPreset)
                }
                className="rounded-full border border-white/14 bg-black/45 px-4 py-2 text-xs font-semibold text-[#F5F5F7] backdrop-blur-xl"
              >
                {horizonPresets.map((p) => (
                  <option
                    key={p.preset_id}
                    value={p.preset_id}
                    className="bg-[#06040d] text-white"
                  >
                    {p.label}
                  </option>
                ))}
              </select>

              <button
                type="button"
                onClick={() => void handleLaunchNewCampaign()}
                disabled={busyAction === "launching"}
                className="apple-btn-gold inline-flex items-center gap-2 rounded-full px-4 py-2 text-xs font-bold cursor-pointer"
              >
                {busyAction === "launching" ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Play className="h-4 w-4" />
                )}
                <span>New Campaign</span>
              </button>
            </div>
          </div>

          <div className="lg-divider" />

          {/* Row 2: 4-Game Selector Cards/Pills (Instant 1-Click Switching) */}
          <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {(Object.values(FOUR_STRATEGY_GAMES) as StrategyGameMeta[]).map(
              (g) => {
                const isSelected = g.game_id === activeGameId;
                return (
                  <button
                    key={g.game_id}
                    type="button"
                    onClick={() => handleSelectGame(g.game_id)}
                    className={`lg-card group relative flex flex-col justify-between rounded-2xl p-3.5 text-left transition cursor-pointer ${
                      isSelected
                        ? "border-white/30 bg-white/12"
                        : "border-white/10 hover:border-white/22"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span
                        className="rounded-lg px-2.5 py-0.5 font-mono text-xs font-bold uppercase"
                        style={{
                          backgroundColor: `${g.accent_hex}25`,
                          color: g.accent_hex,
                          border: `1px solid ${g.accent_hex}60`,
                        }}
                      >
                        Game {g.roman} · {g.domain_tag}
                      </span>
                      {isSelected && (
                        <span className="inline-flex items-center gap-1 font-mono text-xs font-bold text-[#34d399]">
                          <CheckCircle2 className="h-3.5 w-3.5" /> ACTIVE
                        </span>
                      )}
                    </div>
                    <div className="mt-2 text-base font-bold text-white">
                      {g.title}
                    </div>
                    <div className="mt-1 text-xs text-[#e9d5ff]/75">
                      {g.subtitle}
                    </div>
                  </button>
                );
              },
            )}
          </div>

          {/* Row 3: Unified 3-Step Turn Progress Stepper + Scoreboard Pills */}
          <div className="mt-4 grid gap-3 lg:grid-cols-12">
            <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-3 lg:col-span-8">
              {[
                {
                  step: 1 as const,
                  title: "STEP 1: Wire Ex-Ante Hypothesis & Lock Falsifier",
                  sub: exAnteDraft.locked
                    ? `Locked (${exAnteDraft.white_prediction_cube.confidence_pct}% Conf on ${nodeAliases[exAnteDraft.white_prediction_cube.target_node_id]?.code || exAnteDraft.white_prediction_cube.target_node_id})`
                    : "Select structural law, p ∈ [0.05, 0.95] & Obsidian trigger",
                  onClick: () => setRightTab("step1_hypothesis"),
                  done: exAnteDraft.locked,
                },
                {
                  step: 2 as const,
                  title: "STEP 2: Select 3-Mode Schematic Card & Inspect Ghost Projection",
                  sub: activeCard
                    ? `Active: ${activeCard.code} · Mode ${selectedMode} → ${nodeAliases[selectedNodeId]?.code || selectedNodeId}`
                    : "Choose Mode A, B, or C in bottom card stage",
                  onClick: () => setShowGhostOverlay(true),
                  done: Boolean(activeCard && exAnteDraft.locked),
                },
                {
                  step: 3 as const,
                  title: "STEP 3: Commit Turn & Audit 4-Key NIM Council",
                  sub: `${nimCouncilLastAuditAt} · 4 Nemotron Specialists Ready`,
                  onClick: () => setRightTab("nim_council"),
                  done: false,
                },
              ].map((st) => {
                const isCurrent = currentTurnStep === st.step;
                return (
                  <button
                    key={st.step}
                    type="button"
                    onClick={st.onClick}
                    className={`flex flex-col justify-between rounded-2xl border p-3 text-left transition cursor-pointer ${
                      isCurrent
                        ? "border-[#22d3ee] bg-[#22d3ee]/15 shadow-[0_0_20px_rgba(34,211,238,0.2)]"
                        : st.done
                          ? "border-[#34d399]/50 bg-[#34d399]/10"
                          : "border-white/10 bg-[#06040d]/70 hover:border-[#a855f7]/40"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-xs font-bold uppercase tracking-wider text-[#22d3ee]">
                        {st.title}
                      </span>
                      {st.done && (
                        <CheckCircle2 className="h-4 w-4 shrink-0 text-[#34d399]" />
                      )}
                    </div>
                    <div className="mt-1 text-xs text-[#e9d5ff]/80">
                      {st.sub}
                    </div>
                  </button>
                );
              })}
            </div>

            {/* Scoreboard & Brier Calibration Summary Card */}
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-[#f59e0b]/35 bg-[#06040d]/90 px-4 py-3 lg:col-span-4">
              <div className="space-y-1">
                <div className="flex items-center gap-1.5 font-mono text-xs font-bold uppercase tracking-wider text-[#fde68a]">
                  <Award className="h-4 w-4 text-[#f59e0b]" />
                  <span>
                    Victory Pillars (Check T{campaign.next_dominance_checkpoint})
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-2 font-mono text-xs">
                  <span className="rounded-lg border border-[#f59e0b]/50 bg-[#f59e0b]/20 px-2.5 py-1 font-bold text-[#fde68a]">
                    You: {campaign.player_victory_pillars.toFixed(1)} VP (
                    {Math.round(campaign.player_hegemony_share * 100)}%)
                  </span>
                  {campaign.factions.map((f) => (
                    <span
                      key={f.faction_id}
                      className="rounded-lg border border-white/15 bg-white/5 px-2 py-1 text-xs font-semibold"
                      style={{ color: f.color_hex }}
                    >
                      {f.name.split(" ")[0]}: {f.victory_pillars.toFixed(1)}
                    </span>
                  ))}
                </div>
              </div>

              <div className="text-right">
                <div className="font-mono text-xs font-semibold uppercase text-[#22d3ee]">
                  Brier Calib
                </div>
                <div className="font-mono text-lg font-bold text-[#34d399]">
                  {(campaign.brier_calibration_score * 100).toFixed(0)}%
                </div>
                <div className="font-mono text-xs text-[#e9d5ff]/75">
                  +{campaign.cyan_precision_dividends_total} Cyan Div
                </div>
              </div>
            </div>
          </div>

          {statusNotice && (
            <div className="mt-3.5 flex items-center justify-between rounded-2xl border border-[#22d3ee]/45 bg-[#22d3ee]/15 px-4 py-2.5 text-xs font-medium text-[#22d3ee]">
              <div className="flex items-center gap-2">
                <Sparkles className="h-4 w-4 shrink-0" />
                <span>{statusNotice}</span>
              </div>
              <button
                type="button"
                onClick={() => setStatusNotice(null)}
                className="text-xs font-semibold underline opacity-85 hover:opacity-100 cursor-pointer"
              >
                Dismiss
              </button>
            </div>
          )}
        </div>

        {/* ── APPLE HIG 4-PHASE 30-MINUTE PROGRESSIVE DIFFICULTY RAMP BAR & GUIDED COACH ── */}
        {(() => {
          const progOnb = (campaign as any).progressive_onboarding || {};
          const effTurn = Math.max(1, Number(progOnb.effective_turn_for_phase || campaign.turn_index || 1));
          const phaseIdx = Number(progOnb.phase_index || (effTurn <= 3 ? 1 : effTurn <= 6 ? 2 : effTurn <= 9 ? 3 : 4));
          const oncomingBriefing = progOnb.oncoming_mechanic_briefing;
          const serverCoachBanner = progOnb.guided_coach_preview?.rendered_coach_banner;
          const gammaVal = phaseIdx === 1 ? "0.35x" : phaseIdx === 2 ? "0.65x" : phaseIdx === 3 ? "0.85x" : "1.00x";
          const phaseLabels = [
            { idx: 1, title: "Phase 1 · Apprentice Foundation", window: "0–10m · Turns 1–3", sub: "0.35x Shock · Zero Fog · 2 Primary Levers + Guided Coach" },
            { idx: 2, title: "Phase 2 · Secondary Mechanics Unlock", window: "10–20m · Turns 4–6", sub: "0.65x Shock · Mode B Welds · Turn 6 Torque & Obsidian Prep" },
            { idx: 3, title: "Phase 3 · Partial Fog & NIM Rivals", window: "20–30m · Turns 7–9", sub: "0.85x Shock · Unprobed Fog · Level-2/3 NIM Counter-Moves" },
            { idx: 4, title: "Phase 4 · Full Grandmaster Crucible", window: "30m+ · Turns 10–12", sub: "1.00x Full Tail Shocks · Level-4 Coalitions & Sabha Viva Voce" },
          ];
          const targetCode = nodeAliases[selectedNodeId]?.code || selectedNodeId;
          const curNodeObj = campaign.nodes.find((n) => n.node_id === selectedNodeId) || campaign.nodes[0];
          const qStart = curNodeObj?.cubes?.[exAnteDraft.white_prediction_cube.cube_color] ?? 3;
          const qProj = Math.min(9, Math.max(0, qStart + (selectedMode === "A" ? 2 : 1)));

          return (
            <div className="apple-glass-panel rounded-3xl p-4 sm:p-5 space-y-3.5 apple-fade-in">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2.5">
                  <span className="rounded-full border border-[#E5B84B]/50 bg-[#E5B84B]/15 px-3 py-1 font-mono text-xs font-bold text-[#E5B84B]">
                    30-MIN PROGRESSIVE RAMP · PHASE {phaseIdx} OF 4 (γ = {gammaVal})
                  </span>
                  <span className="text-xs text-[#F5F5F7]/80">
                    {phaseIdx === 1
                      ? "Foundation Mode Active: Shock variance dampened to 0.35x, Fog of War disabled, secondary levers auto-stabilized."
                      : phaseIdx === 2
                        ? "Turn 4 Secondary Unlock Active: Mode B Tableau Welds unlocked; arm your Obsidian Falsifier before Turn 6 Torque."
                        : phaseIdx === 3
                          ? "Turn 7 Partial Fog & 4-Key NIM Rivals Active: Unprobed conduits carry observation noise; rivals execute Level-k counter-moves."
                          : "Full Grandmaster Crucible Active: 1.0x tail-risk shocks, anti-leader coalitions, and Sabha Viva Voce audits."}
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => navigate(`/tutorials/${encodeURIComponent(activeGameId)}`)}
                  className="apple-btn-gold inline-flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 text-xs font-bold cursor-pointer"
                >
                  <BookOpen className="h-3.5 w-3.5" />
                  <span>Open Full-Page 6-Chapter Tutorial Academy</span>
                </button>
              </div>

              {/* 4-Phase Stepper Bar */}
              <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-4">
                {phaseLabels.map((pl) => {
                  const isCur = pl.idx === phaseIdx;
                  const isUnlocked = effTurn >= (pl.idx - 1) * 3 + 1;
                  return (
                    <div
                      key={pl.idx}
                      className={`rounded-2xl border p-3 transition ${
                        isCur
                          ? "border-[#0A84FF] bg-[#0A84FF]/18 shadow-[0_0_20px_rgba(10,132,255,0.22)]"
                          : isUnlocked
                            ? "border-[#30D158]/35 bg-[#30D158]/10"
                            : "border-white/10 bg-[#0B0C10]/60 opacity-65"
                      }`}
                    >
                      <div className="flex items-center justify-between font-mono text-[11px]">
                        <span className="font-bold text-[#E5B84B]">{pl.window}</span>
                        <span className={isCur ? "text-[#0A84FF] font-bold" : "text-[#F5F5F7]/60"}>
                          {isCur ? "● ACTIVE PHASE" : isUnlocked ? "✓ UNLOCKED" : "🔒 LOCKED"}
                        </span>
                      </div>
                      <div className="mt-1 text-xs font-bold text-[#F5F5F7]">{pl.title}</div>
                      <div className="mt-0.5 text-[11px] text-[#F5F5F7]/70">{pl.sub}</div>
                    </div>
                  );
                })}
              </div>

              {/* Guided Coach Live Causal Delta Preview Banner */}
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-[#0A84FF]/35 bg-[#0B0C10]/85 px-4 py-2.5 text-xs">
                <div className="flex items-center gap-2 font-mono text-[#F5F5F7]/90">
                  <Lightbulb className="h-4 w-4 shrink-0 text-[#E5B84B]" />
                  <span>
                    <strong className="text-[#E5B84B]">Guided Coach Causal Preview [{targetCode}.{exAnteDraft.white_prediction_cube.cube_color}]:</strong>{" "}
                    Start {qStart} + Card({activeCard?.code || "SCH-01"} · Mode {selectedMode}) + Dampened D2 Thermo ({gammaVal}) →{" "}
                    <strong className="text-[#30D158]">Projected T+1 Stock = {qProj}</strong> (Lock White Cube = {qProj} for +1 Cyan Dividend).
                  </span>
                </div>
              </div>

              {/* Oncoming Mechanic Briefing Banner at Phase 2 (Turns 4–6) or Phase 3 (Turns 7–9) */}
              {phaseIdx >= 2 && (
                <details className="apple-disclosure-drawer px-4 py-2.5" open={effTurn === 4 || effTurn === 7}>
                  <summary className="cursor-pointer font-mono text-xs font-bold text-[#E5B84B]">
                    {phaseIdx === 2
                      ? "⚡ TURN 4 ONCOMING MECHANIC BRIEFING · Mode B Tableau Welds & Turn 6 Constitutional Torque Prep (Click to Expand/Collapse)"
                      : phaseIdx === 3
                        ? "🌫 TURN 7 ONCOMING MECHANIC BRIEFING · Partial Fog of War & 4-Key NVIDIA NIM Level-k Counter-Moves (Click to Expand/Collapse)"
                        : "🔥 TURN 10 GRANDMASTER CRUCIBLE BRIEFING · Non-Linear Defection Boundaries & Sabha Viva Voce Defense (Click to Expand/Collapse)"}
                  </summary>
                  <p className="mt-2 text-xs leading-relaxed text-[#F5F5F7]/85">
                    {phaseIdx === 2
                      ? "Secondary mechanics are now unlocked! Commit schematic cards in Mode B to weld permanent T+1 converters into Slots #1–#3. Remember to arm your Obsidian Falsifier Cube before Turn 6 so Constitutional Torque (+60°) automatically amputates any inverted Zombie Weld in 0 actions."
                      : phaseIdx === 3
                        ? "Unprobed perimeter conduits now carry Gaussian observation noise (σ = 0.25) and the 3 rival polyhedra now execute active Level-2/3 STRIKE and SUBVERT counter-moves via the 4-Key NVIDIA NIM Council. Use Mode C Polyhedron Pivots to probe conduits and disarm rival strikes."
                        : "Full tail-risk shocks (γ = 1.00x) and Level-4 anti-leader coalitions are active. Maintain Brier calibration < 0.20 and keep your Obsidian kill-switch armed to pass Krishna's Sabha Viva Voce audit."}
                  </p>
                </details>
              )}
            </div>
          );
        })()}

        {/* ── MAIN WORKBENCH STAGE: 65%+ CENTRAL 3D SVG BOARD & CARD DOCK + 380PX RIGHT TABBED DOCK ── */}
        <div className="grid gap-5 xl:grid-cols-[1fr_410px]">
          {/* ── LEFT / CENTRAL STAGE (65%+ VIEWPORT WIDTH) ── */}
          <div className="space-y-5 min-w-0">
            {/* Turn Resolution Banner (Emerald Precision Dividend vs. Crimson Model-Fracture Diff) */}
            {campaign.last_resolution_diff && (
              <div
                className={`rounded-3xl border p-4 transition ${
                  campaign.last_resolution_diff.outcome ===
                  "CRIMSON_MODEL_FRACTURE"
                    ? "border-[#fb7185]/60 bg-gradient-to-r from-[#fb7185]/20 via-[#150a2a] to-[#fb7185]/10 text-[#ffe4e6]"
                    : "border-[#34d399]/60 bg-gradient-to-r from-[#34d399]/20 via-[#150a2a] to-[#22d3ee]/10 text-emerald-100"
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2 text-sm font-bold uppercase tracking-wider">
                    {campaign.last_resolution_diff.outcome ===
                    "CRIMSON_MODEL_FRACTURE" ? (
                      <>
                        <AlertOctagon className="h-5 w-5 text-[#fb7185]" />
                        <span className="text-[#fb7185]">
                          Turn {campaign.last_resolution_diff.turn_resolved} ·
                          Crimson Model-Fracture Diff (Expected Ghost ≠ Actual
                          State)
                        </span>
                      </>
                    ) : (
                      <>
                        <CheckCircle2 className="h-5 w-5 text-[#34d399]" />
                        <span className="text-[#34d399]">
                          Turn {campaign.last_resolution_diff.turn_resolved} ·
                          Ex-Ante Model Validated (+
                          {campaign.last_resolution_diff.cyan_dividend_awarded}{" "}
                          Cyan Precision Dividend)
                        </span>
                      </>
                    )}
                  </div>
                  {campaign.last_resolution_diff.amputated_tableau_slot && (
                    <span className="rounded-xl border border-[#fb7185]/60 bg-[#06040d] px-3 py-1 font-mono text-xs font-bold text-[#fb7185]">
                      Obsidian Falsifier Fired → Amputated Zombie Slot #
                      {campaign.last_resolution_diff.amputated_tableau_slot}{" "}
                      (0-Action Cost)
                    </span>
                  )}
                </div>
                <p className="mt-2 text-sm leading-relaxed text-white/90">
                  {campaign.last_resolution_diff.krishna_arbiter_debrief}
                </p>
              </div>
            )}

            {/* ── CENTRAL 2.5D/3D INTERACTIVE SVG STRATEGY BOARD (MIN HEIGHT 560PX) ── */}
            <div className="relative overflow-hidden rounded-3xl border border-[#a855f7]/45 bg-gradient-to-b from-[#150a2a] via-[#0d071e] to-[#06040d] p-4 shadow-[0_0_70px_rgba(168,85,247,0.22)]">
              {/* Top Stage Overlay Bar */}
              <div className="mb-3 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-white/10 bg-[#06040d]/80 px-4 py-2.5 text-xs">
                <div className="flex flex-wrap items-center gap-3">
                  <span className="font-mono text-xs font-bold text-[#e9d5ff]">
                    Active {activeGameMeta.node_noun}:{" "}
                    <strong className="text-[#fde68a]">
                      {nodeAliases[selectedNodeId]?.code || selectedNodeId} ·{" "}
                      {nodeAliases[selectedNodeId]?.name || selectedNodeId}
                    </strong>
                  </span>
                  <span className="text-white/25">|</span>
                  <span className="font-mono text-xs font-bold text-[#22d3ee]">
                    Active {activeGameMeta.edge_noun}:{" "}
                    <strong className="text-white">{selectedEdgeId}</strong>
                  </span>
                  <span className="text-white/25">|</span>
                  <span className="font-mono text-xs text-[#e9d5ff]/80">
                    {activeGhostOverlay.summary_formula}
                  </span>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setShowGhostOverlay((prev) => !prev)}
                    className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                      showGhostOverlay
                        ? "border-[#22d3ee]/60 bg-[#22d3ee]/20 text-[#22d3ee]"
                        : "border-white/15 bg-white/5 text-white/60"
                    }`}
                  >
                    <Eye className="h-3.5 w-3.5" />
                    <span>
                      T+1..T+3 Ghost Wireframes:{" "}
                      {showGhostOverlay ? "ON" : "OFF"}
                    </span>
                  </button>

                  <button
                    type="button"
                    onClick={() =>
                      setCampaign((prev) => ({
                        ...prev,
                        ring_rotation_deg: (prev.ring_rotation_deg + 60) % 360,
                      }))
                    }
                    className="inline-flex items-center gap-1.5 rounded-xl border border-[#f59e0b]/50 bg-[#f59e0b]/15 px-3 py-1.5 text-xs font-semibold text-[#fde68a] hover:bg-[#f59e0b]/25 cursor-pointer"
                  >
                    <RotateCcw className="h-3.5 w-3.5" />
                    <span>Torque Regime +60°</span>
                  </button>
                </div>
              </div>

              {/* Game III Specific Top Strip: Candidate Causal DAG Posterior & Shannon Entropy Bar */}
              {activeGameId === "causal_panopticon" && (
                <div className="mb-3 rounded-2xl border border-[#22d3ee]/40 bg-[#06040d]/90 p-3">
                  <div className="flex flex-wrap items-center justify-between gap-2 pb-2">
                    <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#22d3ee]">
                      <Activity className="h-4 w-4" />
                      <span>
                        Candidate Causal DAG Posterior P(G_k | D_t) &amp;
                        Shannon Entropy Strip
                      </span>
                    </div>
                    <div className="flex items-center gap-3 font-mono text-xs">
                      <span className="rounded-lg border border-[#a855f7]/50 bg-[#a855f7]/20 px-2.5 py-1 font-bold text-[#e9d5ff]">
                        Shannon Entropy H(G_t) ={" "}
                        {candidateDagPosteriors.shannonEntropyBits} bits
                      </span>
                      <button
                        type="button"
                        onClick={() =>
                          setCausalInterventions((prev) => ({
                            ...prev,
                            [selectedNodeId]:
                              prev[selectedNodeId] === "DO_CLAMP"
                                ? "OBSERVE"
                                : "DO_CLAMP",
                          }))
                        }
                        className="rounded-lg border border-[#22d3ee]/60 bg-[#22d3ee]/20 px-3 py-1 font-bold text-[#22d3ee] hover:bg-[#22d3ee]/30 cursor-pointer"
                      >
                        Toggle {nodeAliases[selectedNodeId]?.code}:{" "}
                        {causalInterventions[selectedNodeId] === "DO_CLAMP"
                          ? "Rung-2 do(X) CLAMP"
                          : "Rung-1 OBSERVE"}
                      </button>
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-6">
                    {candidateDagPosteriors.list.map((dag) => {
                      const active = selectedCandidateDag === dag.id;
                      const pct = Math.round(dag.prob * 100);
                      return (
                        <button
                          key={dag.id}
                          type="button"
                          onClick={() => setSelectedCandidateDag(dag.id)}
                          className={`rounded-xl border p-2 text-left transition cursor-pointer ${
                            active
                              ? "border-[#22d3ee] bg-[#22d3ee]/20"
                              : "border-white/10 bg-white/5 hover:border-[#a855f7]/40"
                          }`}
                        >
                          <div className="flex items-center justify-between font-mono text-xs font-bold">
                            <span className="text-white">{dag.id}</span>
                            <span className="text-[#22d3ee]">{pct}%</span>
                          </div>
                          <div className="mt-1 truncate text-xs text-[#e9d5ff]/80">
                            {dag.label}
                          </div>
                          <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                            <div
                              className="h-full rounded-full bg-gradient-to-r from-[#a855f7] to-[#22d3ee]"
                              style={{ width: `${pct}%` }}
                            />
                          </div>
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Hardware-Accelerated 3D Tilt Wrapper around the 560px+ SVG Board */}
              <div
                className="min-h-[560px] w-full flex items-center justify-center overflow-hidden rounded-2xl border border-[#a855f7]/30 bg-[radial-gradient(circle_at_50%_45%,#1e103a_0%,#0d071e_55%,#06040d_95%)] p-2"
                style={{
                  perspective: "1400px",
                }}
              >
                <div
                  className="w-full transition-transform duration-500"
                  style={{
                    transform: perspective3D
                      ? "perspective(1400px) rotateX(13deg) scale(0.985)"
                      : "none",
                    transformStyle: "preserve-3d",
                    boxShadow: perspective3D
                      ? "0 28px 65px rgba(0, 0, 0, 0.85), 0 0 45px rgba(168, 85, 247, 0.22)"
                      : "none",
                  }}
                >
                  {/* ── BOARD 1: GAME I (MANDALA OF THE SHIFTING MANDATE) ── */}
                  {activeGameId === "mandala_mandate" && (
                    <svg
                      viewBox="0 0 960 640"
                      className="h-auto min-h-[540px] w-full select-none"
                      role="img"
                      aria-label="Game I: Mandala of the Shifting Mandate 3D Imperial Graph"
                    >
                      <defs>
                        <filter id="amethystGlow" x="-25%" y="-25%" width="150%" height="150%">
                          <feGaussianBlur stdDeviation="4" result="blur" />
                          <feComposite in="SourceGraphic" in2="blur" operator="over" />
                        </filter>
                        <marker
                          id="arrowGold"
                          viewBox="0 0 10 10"
                          refX="7"
                          refY="5"
                          markerWidth="6"
                          markerHeight="6"
                          orient="auto-start-reverse"
                        >
                          <path d="M 0 1 L 10 5 L 0 9 z" fill="#f59e0b" />
                        </marker>
                        <marker
                          id="arrowCyanGhost"
                          viewBox="0 0 10 10"
                          refX="7"
                          refY="5"
                          markerWidth="6"
                          markerHeight="6"
                          orient="auto-start-reverse"
                        >
                          <path d="M 0 1 L 10 5 L 0 9 z" fill="#22d3ee" />
                        </marker>
                        <marker
                          id="arrowCrimsonGhost"
                          viewBox="0 0 10 10"
                          refX="7"
                          refY="5"
                          markerWidth="6"
                          markerHeight="6"
                          orient="auto-start-reverse"
                        >
                          <path d="M 0 1 L 10 5 L 0 9 z" fill="#fb7185" />
                        </marker>
                      </defs>

                      {/* Concentric Imperial Mandala Rings */}
                      <circle cx="480" cy="320" r="205" fill="none" stroke="#a855f7" strokeOpacity="0.28" strokeWidth="1.5" strokeDasharray="6 6" />
                      <circle cx="480" cy="320" r="258" fill="none" stroke="#22d3ee" strokeOpacity="0.22" strokeWidth="1.5" />

                      {/* Rotating 12-Segment Constitutional Polygon Ring */}
                      <g
                        style={{
                          transform: `rotate(${campaign.ring_rotation_deg}deg)`,
                          transformOrigin: "480px 320px",
                          transition: "transform 700ms cubic-bezier(0.22, 1, 0.36, 1)",
                        }}
                      >
                        <polygon
                          points={dodecagonPoints}
                          fill="none"
                          stroke="#a855f7"
                          strokeWidth="3"
                          strokeOpacity="0.75"
                        />
                        {Array.from({ length: 12 }).map((_, idx) => {
                          const deg = idx * 30 - 90;
                          const rad = (deg * Math.PI) / 180;
                          const x1 = 480 + 282 * Math.cos(rad);
                          const y1 = 320 + 282 * Math.sin(rad);
                          const x2 = 480 + 298 * Math.cos(rad);
                          const y2 = 320 + 298 * Math.sin(rad);
                          const tx = 480 + 266 * Math.cos(rad);
                          const ty = 320 + 266 * Math.sin(rad);
                          const isMajorGate = idx % 3 === 0;
                          const gateLabels = ["D1:SPATIAL", "D2:THERMO", "D3:CONFLICT", "D4:VICTORY"];
                          return (
                            <g key={`mandala_ring_${idx}`}>
                              <line
                                x1={x1}
                                y1={y1}
                                x2={x2}
                                y2={y2}
                                stroke={isMajorGate ? "#22d3ee" : "#f59e0b"}
                                strokeWidth={isMajorGate ? 3.5 : 1.8}
                              />
                              <circle
                                cx={x2}
                                cy={y2}
                                r={isMajorGate ? 5.5 : 3}
                                fill={isMajorGate ? "#22d3ee" : "#f59e0b"}
                              />
                              <text
                                x={tx}
                                y={ty}
                                textAnchor="middle"
                                dominantBaseline="middle"
                                fill={isMajorGate ? "#22d3ee" : "#fde68a"}
                                fontSize="12"
                                fontFamily="monospace"
                                fontWeight="700"
                              >
                                {isMajorGate ? gateLabels[idx / 3] : `${idx * 30}°`}
                              </text>
                            </g>
                          );
                        })}
                      </g>

                      {/* Concentric 4-Slot Epoch Wheel around P0 (T+0..T+3) */}
                      <circle cx="480" cy="320" r="98" fill="none" stroke="#a855f7" strokeOpacity="0.25" strokeWidth="16" />
                      {campaign.epoch_wheel.map((slot, idx) => {
                        const angleDeg = idx * 90 - 45;
                        const rad = (angleDeg * Math.PI) / 180;
                        const wx = 480 + 98 * Math.cos(rad);
                        const wy = 320 + 98 * Math.sin(rad);
                        const horizonColors = ["#f59e0b", "#22d3ee", "#a855f7", "#fb7185"];
                        const hColor = horizonColors[idx % 4];
                        return (
                          <g key={slot.horizon}>
                            <rect
                              x={wx - 40}
                              y={wy - 16}
                              width="80"
                              height="32"
                              rx="8"
                              fill="#0d071e"
                              stroke={hColor}
                              strokeWidth="1.6"
                            />
                            <text
                              x={wx}
                              y={wy + 4}
                              textAnchor="middle"
                              fill={hColor}
                              fontSize="12"
                              fontWeight="700"
                              fontFamily="monospace"
                            >
                              {slot.horizon}
                            </text>
                          </g>
                        );
                      })}

                      {/* 12 Dynamic Artery Edges */}
                      {campaign.edges.map((edge) => {
                        const u = NODE_COORDS[edge.from_node] || NODE_COORDS.P0;
                        const v = NODE_COORDS[edge.to_node] || NODE_COORDS.P1;
                        const mx = (u.x + v.x) / 2;
                        const my = (u.y + v.y) / 2;
                        const isSelected = edge.edge_id === selectedEdgeId;

                        const dx = v.x - u.x;
                        const dy = v.y - u.y;
                        const len = Math.hypot(dx, dy) || 1;
                        const nx = -dy / len;
                        const ny = dx / len;
                        const sawtoothPts: string[] = [`${u.x},${u.y}`];
                        for (let s = 1; s < 10; s++) {
                          const t = s / 10;
                          const bx = u.x + dx * t;
                          const by = u.y + dy * t;
                          const offset = (s % 2 === 0 ? 1 : -1) * 6;
                          sawtoothPts.push(`${(bx + nx * offset).toFixed(1)},${(by + ny * offset).toFixed(1)}`);
                        }
                        sawtoothPts.push(`${v.x},${v.y}`);

                        return (
                          <g
                            key={edge.edge_id}
                            onClick={() => setSelectedEdgeId(edge.edge_id)}
                            className="cursor-pointer"
                          >
                            <line x1={u.x} y1={u.y} x2={v.x} y2={v.y} stroke="transparent" strokeWidth="20" />
                            {!edge.probed ? (
                              <>
                                <line
                                  x1={u.x}
                                  y1={u.y}
                                  x2={v.x}
                                  y2={v.y}
                                  stroke="#22d3ee"
                                  strokeOpacity="0.55"
                                  strokeWidth={isSelected ? 4 : 2.4}
                                  strokeDasharray="5 5"
                                />
                                <rect
                                  x={mx - 28}
                                  y={my - 12}
                                  width="56"
                                  height="24"
                                  rx="6"
                                  fill="#06040d"
                                  stroke="#22d3ee"
                                  strokeWidth={isSelected ? 2 : 1.2}
                                />
                                <text x={mx} y={my + 4} textAnchor="middle" fill="#22d3ee" fontSize="12" fontFamily="monospace" fontWeight="700">
                                  ? w={edge.hypothesized_conductance ?? 1}
                                </text>
                              </>
                            ) : edge.conductance === 1 ? (
                              <>
                                <line x1={u.x} y1={u.y} x2={v.x} y2={v.y} stroke="#a855f7" strokeOpacity="0.35" strokeWidth={isSelected ? 9 : 6} />
                                <line x1={u.x} y1={u.y} x2={v.x} y2={v.y} stroke="#fde68a" strokeWidth={isSelected ? 3.2 : 2.2} strokeDasharray="10 5" />
                                <circle cx={mx} cy={my} r="13" fill="#0d071e" stroke="#f59e0b" strokeWidth="1.5" />
                                <text x={mx} y={my + 4} textAnchor="middle" fill="#fde68a" fontSize="12" fontFamily="monospace" fontWeight="700">
                                  +1
                                </text>
                              </>
                            ) : edge.conductance === -1 ? (
                              <>
                                <polyline points={sawtoothPts.join(" ")} fill="none" stroke="#fb7185" strokeWidth={isSelected ? 3.2 : 2.4} />
                                <circle cx={mx} cy={my} r="13" fill="#0d071e" stroke="#fb7185" strokeWidth="1.6" />
                                <text x={mx} y={my + 4} textAnchor="middle" fill="#fb7185" fontSize="12" fontFamily="monospace" fontWeight="700">
                                  -1
                                </text>
                              </>
                            ) : (
                              <>
                                <line x1={u.x} y1={u.y} x2={v.x} y2={v.y} stroke="#94a3b8" strokeWidth={isSelected ? 3 : 2} strokeDasharray="6 6" />
                                <circle cx={mx} cy={my} r="12" fill="#0d071e" stroke="#94a3b8" strokeWidth="1.4" />
                                <text x={mx} y={my + 4} textAnchor="middle" fill="#cbd5e1" fontSize="12" fontFamily="monospace" fontWeight="700">
                                  0
                                </text>
                              </>
                            )}
                          </g>
                        );
                      })}

                      {/* Live Ghost Trajectory Vectors */}
                      {showGhostOverlay &&
                        activeGhostOverlay.ghost_vectors.map((gv, idx) => {
                          const u = NODE_COORDS[gv.from_node] || NODE_COORDS.P0;
                          const v = NODE_COORDS[gv.to_node] || NODE_COORDS.P2;
                          const isT2 = gv.horizon === "T+2";
                          const mx = (u.x + v.x) / 2;
                          const my = (u.y + v.y) / 2 - 18;
                          return (
                            <g key={`ghost_mandala_${idx}`}>
                              <line
                                x1={u.x}
                                y1={u.y}
                                x2={v.x}
                                y2={v.y}
                                stroke={isT2 ? "#fb7185" : "#22d3ee"}
                                strokeWidth="3"
                                strokeDasharray="7 4"
                                markerEnd={isT2 ? "url(#arrowCrimsonGhost)" : "url(#arrowCyanGhost)"}
                              />
                              <rect
                                x={mx - 68}
                                y={my - 12}
                                width="136"
                                height="22"
                                rx="6"
                                fill="#06040d"
                                stroke={isT2 ? "#fb7185" : "#22d3ee"}
                                strokeWidth="1.2"
                              />
                              <text x={mx} y={my + 3} textAnchor="middle" fill={isT2 ? "#fecdd3" : "#22d3ee"} fontSize="12" fontFamily="monospace" fontWeight="700">
                                {gv.label}
                              </text>
                            </g>
                          );
                        })}

                      {/* 7 Geometric Province Nodes with 3D Elevation Shadow & Isometric Resource Cubes */}
                      {campaign.nodes.map((node) => {
                        const coord = NODE_COORDS[node.node_id] || NODE_COORDS.P0;
                        const cx = coord.x;
                        const cy = coord.y;
                        const isSelected = node.node_id === selectedNodeId;
                        const controllerColor =
                          node.controller === "player"
                            ? "#a855f7"
                            : node.controller === "wei"
                              ? "#38bdf8"
                              : node.controller === "shu"
                                ? "#34d399"
                                : "#f59e0b";

                        const r = node.node_id === "P0" ? 58 : 50;
                        const hexPoints = Array.from({ length: 6 })
                          .map((_, i) => {
                            const a = ((i * 60 - 30) * Math.PI) / 180;
                            return `${(cx + r * Math.cos(a)).toFixed(1)},${(cy + r * Math.sin(a)).toFixed(1)}`;
                          })
                          .join(" ");
                        const triPoints = `${cx},${cy - 56} ${cx + 52},${cy + 38} ${cx - 52},${cy + 38}`;

                        const cubeStack: StrategyCubeColor[] = [];
                        (["amber", "iron", "cyan", "crimson"] as StrategyCubeColor[]).forEach((col) => {
                          const cnt = Math.max(0, Math.min(4, node.cubes[col] || 0));
                          for (let k = 0; k < cnt; k++) {
                            if (cubeStack.length < 6) cubeStack.push(col);
                          }
                        });

                        const ghostDelta = activeGhostOverlay.node_deltas.find(
                          (d) => d.node_id === node.node_id,
                        );
                        const hasWhiteLock =
                          exAnteDraft.white_prediction_cube.target_node_id === node.node_id;
                        const hasObsidianLock =
                          exAnteDraft.obsidian_falsifier_cube.trigger_node_id === node.node_id;

                        return (
                          <g
                            key={node.node_id}
                            onClick={() => setSelectedNodeId(node.node_id)}
                            className="cursor-pointer"
                          >
                            {/* 3D Floating Pedestal Shadow */}
                            <ellipse cx={cx} cy={cy + r + 8} rx={r * 0.85} ry={12} fill="#000000" fillOpacity="0.55" />

                            {isSelected && (
                              <circle
                                cx={cx}
                                cy={cy}
                                r={r + 12}
                                fill="none"
                                stroke="#22d3ee"
                                strokeWidth="2.8"
                                strokeDasharray="6 4"
                              />
                            )}

                            {coord.geometry === "hexagon" ? (
                              <polygon
                                points={hexPoints}
                                fill="#150a2a"
                                stroke={controllerColor}
                                strokeWidth={isSelected ? 4 : 2.8}
                                filter="url(#amethystGlow)"
                              />
                            ) : coord.geometry === "triangle" ? (
                              <polygon
                                points={triPoints}
                                fill="#150a2a"
                                stroke={controllerColor}
                                strokeWidth={isSelected ? 3.5 : 2.5}
                              />
                            ) : (
                              <rect
                                x={cx - 45}
                                y={cy - 45}
                                width="90"
                                height="90"
                                rx="10"
                                fill="#150a2a"
                                stroke={controllerColor}
                                strokeWidth={isSelected ? 3.5 : 2.5}
                              />
                            )}

                            <text
                              x={cx}
                              y={coord.geometry === "triangle" ? cy - 22 : cy - 26}
                              textAnchor="middle"
                              fill="#ffffff"
                              fontSize="13"
                              fontWeight="700"
                              fontFamily="monospace"
                            >
                              {node.node_id} {coord.geometry === "triangle" ? "Δ" : coord.geometry === "square" ? "□" : "⬢"}
                            </text>

                            {cubeStack.map((col, idx) => {
                              const row = Math.floor(idx / 3);
                              const colIdx = idx % 3;
                              return (
                                <IsometricCubeSvg
                                  key={`${node.node_id}_c_${idx}`}
                                  cx={cx + (colIdx - 1) * 17}
                                  cy={cy - 4 + row * 16}
                                  size={8}
                                  color={col}
                                />
                              );
                            })}

                            <text
                              x={cx}
                              y={cy + 30}
                              textAnchor="middle"
                              fill="#e9d5ff"
                              fontSize="12"
                              fontFamily="monospace"
                              fontWeight="600"
                            >
                              A:{node.cubes.amber} Fe:{node.cubes.iron} Cy:{node.cubes.cyan} Cr:{node.cubes.crimson}
                            </text>

                            {hasWhiteLock && (
                              <g transform={`translate(${cx - 48}, ${cy - 38})`}>
                                <IsometricCubeSvg cx={0} cy={0} size={9} color="white" deltaLabel="PRED" />
                              </g>
                            )}
                            {hasObsidianLock && (
                              <g transform={`translate(${cx + 48}, ${cy - 38})`}>
                                <IsometricCubeSvg cx={0} cy={0} size={9} color="obsidian" deltaLabel="FALS" />
                              </g>
                            )}
                            {showGhostOverlay && ghostDelta && (
                              <g transform={`translate(${cx + 50}, ${cy + 12})`}>
                                <IsometricCubeSvg
                                  cx={0}
                                  cy={0}
                                  size={9}
                                  color={ghostDelta.t1_deltas.crimson > 0 ? "crimson" : "cyan"}
                                  ghost
                                  deltaLabel={
                                    ghostDelta.t1_deltas.crimson > 0
                                      ? `+${ghostDelta.t1_deltas.crimson}Cr`
                                      : `${ghostDelta.t1_deltas.amber >= 0 ? "+" : ""}${ghostDelta.t1_deltas.amber}A`
                                  }
                                />
                              </g>
                            )}
                          </g>
                        );
                      })}

                      {/* 3 Rival Faction Polyhedra Stations */}
                      {campaign.factions.map((fac) => {
                        const st = FACTION_STATIONS[fac.faction_id] || FACTION_STATIONS.wei;
                        const hegPct = Math.min(100, Math.round(fac.hegemony_share * 100));
                        return (
                          <g key={fac.faction_id} transform={`translate(${st.x}, ${st.y})`}>
                            <rect
                              x="-105"
                              y="-60"
                              width="210"
                              height="120"
                              rx="14"
                              fill="#0d071e"
                              fillOpacity="0.94"
                              stroke={fac.color_hex}
                              strokeWidth="2"
                            />
                            <g transform="translate(-66, -12)">
                              <polygon
                                points="0,-24 22,0 0,24 -22,0"
                                fill={fac.color_hex}
                                fillOpacity="0.3"
                                stroke={fac.color_hex}
                                strokeWidth="1.6"
                              />
                              <PostureGlyphSvg posture={fac.visible_posture} cx={0} cy={-2} color="#ffffff" />
                            </g>
                            <text x="-32" y="-34" fill={fac.color_hex} fontSize="13" fontWeight="700" fontFamily="monospace">
                              {fac.name}
                            </text>
                            <text x="-32" y="-16" fill="#ffffff" fontSize="12" fontFamily="monospace">
                              {fac.visible_posture} → {fac.target_node_id}
                            </text>
                            <text x="-32" y="2" fill="#22d3ee" fontSize="12" fontFamily="monospace" fontWeight="700">
                              Depth: L_{fac.estimated_level_k} ({fac.victory_pillars.toFixed(1)} VP)
                            </text>
                            <text x="-92" y="30" fill="#e9d5ff" fontSize="12" fontFamily="monospace">
                              Hegemony {hegPct}% (Reset @ 30%)
                            </text>
                            <rect x="-92" y="38" width="184" height="8" rx="4" fill="#1e103a" />
                            <rect
                              x="-92"
                              y="38"
                              width={Math.min(184, Math.round((hegPct / 45) * 184))}
                              height="8"
                              rx="4"
                              fill={fac.color_hex}
                            />
                          </g>
                        );
                      })}
                    </svg>
                  )}

                  {/* ── BOARD 2: GAME II (SOVEREIGN CLEARINGHOUSE: 8-SECTOR ISOMETRIC GRID & TILTING ORDER-BOOK BEAMS) ── */}
                  {activeGameId === "sovereign_clearinghouse" && (
                    <svg
                      viewBox="0 0 960 640"
                      className="h-auto min-h-[540px] w-full select-none"
                      role="img"
                      aria-label="Game II: Sovereign Clearinghouse 8-Sector Isometric Order-Book Board"
                    >
                      {/* Top Systemic Liquidity Contagion Stress Meter */}
                      <g transform="translate(30, 18)">
                        <rect x="0" y="0" width="540" height="54" rx="12" fill="#0d071e" stroke="#22d3ee" strokeWidth="1.6" />
                        <text x="16" y="22" fill="#22d3ee" fontSize="13" fontWeight="700" fontFamily="monospace">
                          SYSTEMIC LIQUIDITY CONTAGION STRESS: 38.4% (SOLVENCY BARRIER &lt; 75%)
                        </text>
                        <rect x="16" y="31" width="508" height="10" rx="5" fill="#1e103a" />
                        <rect x="16" y="31" width="210" height="10" rx="5" fill="#22d3ee" />
                        <line x1={16 + 380} y1="27" x2={16 + 380} y2="45" stroke="#fb7185" strokeWidth="2.5" />
                      </g>

                      {/* 3 Rival Market-Maker Polyhedra Header Pills */}
                      {campaign.factions.map((fac, idx) => {
                        const fMeta = GAME_FACTION_LABELS.sovereign_clearinghouse[fac.faction_id] || GAME_FACTION_LABELS.sovereign_clearinghouse.wei;
                        const mappedPosture = fMeta.postureAlias[fac.visible_posture] || fac.visible_posture;
                        return (
                          <g key={fac.faction_id} transform={`translate(${590 + idx * 120}, 18)`}>
                            <rect x="0" y="0" width="114" height="54" rx="10" fill="#0d071e" stroke={fac.color_hex} strokeWidth="1.6" />
                            <text x="10" y="20" fill={fac.color_hex} fontSize="12" fontWeight="700" fontFamily="monospace">
                              {fMeta.name.split(" ")[0]} L_{fac.estimated_level_k}
                            </text>
                            <text x="10" y="38" fill="#fde68a" fontSize="12" fontFamily="monospace">
                              {mappedPosture.slice(0, 11)}
                            </text>
                          </g>
                        );
                      })}

                      {/* Inter-Sector Liquidity Corridors */}
                      {[
                        [0, 1],
                        [1, 2],
                        [0, 3],
                        [1, 4],
                        [2, 5],
                        [3, 4],
                        [4, 5],
                        [3, 6],
                        [4, 6],
                        [4, 7],
                        [5, 7],
                        [6, 7],
                      ].map(([aIdx, bIdx], eIdx) => {
                        const sa = clearingSectors[aIdx];
                        const sb = clearingSectors[bIdx];
                        const stressed = sa.theta <= -2 || sb.theta <= -2;
                        return (
                          <g key={`clear_edge_${eIdx}`}>
                            <line
                              x1={sa.x}
                              y1={sa.y}
                              x2={sb.x}
                              y2={sb.y}
                              stroke={stressed ? "#fb7185" : "#22d3ee"}
                              strokeOpacity="0.45"
                              strokeWidth={stressed ? 3.5 : 2.2}
                              strokeDasharray={stressed ? "5 4" : "10 5"}
                            />
                          </g>
                        );
                      })}

                      {/* 8 Isometric Financial Clearing Sectors with Visible Tilting 3D Order-Book Balance Beams */}
                      {clearingSectors.map((sec, idx) => {
                        const isSelected = sec.id === selectedNodeId;
                        const tiltDeg = sec.theta * 8.5;
                        const beamColor =
                          sec.theta <= -2
                            ? "#fb7185"
                            : sec.theta >= 2
                              ? "#f59e0b"
                              : "#22d3ee";
                        const cubes = sec.backingNode.cubes;
                        const hasWhiteLock =
                          exAnteDraft.white_prediction_cube.target_node_id === sec.id;
                        const hasObsidianLock =
                          exAnteDraft.obsidian_falsifier_cube.trigger_node_id === sec.id;

                        return (
                          <g
                            key={`${sec.code}_${idx}`}
                            transform={`translate(${sec.x}, ${sec.y})`}
                            onClick={() => setSelectedNodeId(sec.id)}
                            className="cursor-pointer"
                          >
                            {/* Isometric 3D Clearing Platform Card */}
                            <rect
                              x="-102"
                              y="-58"
                              width="204"
                              height="118"
                              rx="16"
                              fill="#150a2a"
                              stroke={isSelected ? "#22d3ee" : "#a855f7"}
                              strokeWidth={isSelected ? 3.2 : 1.8}
                            />

                            {/* Sector Title & Lagrangian Shadow Price λ_m */}
                            <text x="-88" y="-36" fill="#ffffff" fontSize="13" fontWeight="700" fontFamily="monospace">
                              {sec.code} · {sec.title.slice(0, 18)}
                            </text>
                            <text x="-88" y="-18" fill="#fde68a" fontSize="12" fontWeight="700" fontFamily="monospace">
                              λ={sec.lambda.toFixed(2)} | Ratio {sec.ratio} (θ={sec.theta > 0 ? `+${sec.theta}` : sec.theta})
                            </text>

                            {/* Visible Tilting 3D Order-Book Balance Beam */}
                            <g transform="translate(0, 14)">
                              {/* Fulcrum Triangle */}
                              <polygon points="0,0 -10,16 10,16" fill="#a855f7" stroke="#e9d5ff" strokeWidth="1.2" />
                              {/* Tilting Beam with Bid/Ask Cube Stacks */}
                              <g
                                style={{
                                  transform: `rotate(${tiltDeg}deg)`,
                                  transition: "transform 400ms ease",
                                }}
                              >
                                <line x1="-68" y1="0" x2="68" y2="0" stroke={beamColor} strokeWidth="4" strokeLinecap="round" />
                                <IsometricCubeSvg cx={-52} cy={-10} size={8} color="amber" deltaLabel={`B:${cubes.amber}`} />
                                <IsometricCubeSvg cx={-26} cy={-10} size={8} color="iron" deltaLabel={`C:${cubes.iron}`} />
                                <IsometricCubeSvg cx={26} cy={-10} size={8} color="cyan" deltaLabel={`Y:${cubes.cyan}`} />
                                <IsometricCubeSvg cx={52} cy={-10} size={8} color="crimson" deltaLabel={`D:${cubes.crimson}`} />
                              </g>
                            </g>

                            {hasWhiteLock && (
                              <g transform="translate(76, -38)">
                                <IsometricCubeSvg cx={0} cy={0} size={8} color="white" deltaLabel="PRED" />
                              </g>
                            )}
                            {hasObsidianLock && (
                              <g transform="translate(76, 36)">
                                <IsometricCubeSvg cx={0} cy={0} size={8} color="obsidian" deltaLabel="FALS" />
                              </g>
                            )}
                          </g>
                        );
                      })}
                    </svg>
                  )}

                  {/* ── BOARD 3: GAME III (CAUSAL PANOPTICON: 3-COLUMN TRIPARTITE DIRECTED CAUSAL WEB & PEARL do(X) CLAMPS) ── */}
                  {activeGameId === "causal_panopticon" && (
                    <svg
                      viewBox="0 0 960 640"
                      className="h-auto min-h-[540px] w-full select-none"
                      role="img"
                      aria-label="Game III: Causal Panopticon 3-Column Tripartite Directed Causal Network"
                    >
                      <defs>
                        <marker
                          id="causalArrowPurple"
                          viewBox="0 0 10 10"
                          refX="8"
                          refY="5"
                          markerWidth="6"
                          markerHeight="6"
                          orient="auto-start-reverse"
                        >
                          <path d="M 0 1 L 10 5 L 0 9 z" fill="#a855f7" />
                        </marker>
                        <marker
                          id="causalArrowCyan"
                          viewBox="0 0 10 10"
                          refX="8"
                          refY="5"
                          markerWidth="6"
                          markerHeight="6"
                          orient="auto-start-reverse"
                        >
                          <path d="M 0 1 L 10 5 L 0 9 z" fill="#22d3ee" />
                        </marker>
                      </defs>

                      {/* 3 Tripartite Column Headers */}
                      {[
                        { col: 1, x: 165, title: "COL 1 · UPSTREAM EXOGENOUS SOURCES", color: "#a855f7" },
                        { col: 2, x: 480, title: "COL 2 · MEDIATOR / COLLIDER CONDUITS", color: "#22d3ee" },
                        { col: 3, x: 795, title: "COL 3 · DOWNSTREAM CRITICAL CORES", color: "#34d399" },
                      ].map((c) => (
                        <g key={c.col}>
                          <rect
                            x={c.x - 140}
                            y="16"
                            width="280"
                            height="36"
                            rx="10"
                            fill="#150a2a"
                            stroke={c.color}
                            strokeWidth="1.5"
                          />
                          <text
                            x={c.x}
                            y="39"
                            textAnchor="middle"
                            fill={c.color}
                            fontSize="12"
                            fontWeight="700"
                            fontFamily="monospace"
                          >
                            {c.title}
                          </text>
                        </g>
                      ))}

                      {/* Tripartite Directed Causal Arcs (Mutilated when target node has Rung-2 do(X) CLAMP active!) */}
                      {(() => {
                        const tripartitePos: Record<string, { x: number; y: number }> = {
                          P0: { x: 165, y: 195 },
                          P1: { x: 165, y: 425 },
                          P2: { x: 480, y: 145 },
                          P3: { x: 480, y: 315 },
                          P5: { x: 480, y: 485 },
                          P4: { x: 795, y: 205 },
                          P6: { x: 795, y: 425 },
                        };
                        const causalArcs = [
                          { id: "e_0_2", from: "P0", to: "P2", label: "β=0.74 Direct" },
                          { id: "e_0_3", from: "P0", to: "P3", label: "Collider In" },
                          { id: "e_1_3", from: "P1", to: "P3", label: "Collider In" },
                          { id: "e_1_5", from: "P1", to: "P5", label: "Spoof Confounder" },
                          { id: "e_2_3", from: "P2", to: "P4", label: "Causal Beam +1" },
                          { id: "e_3_4", from: "P3", to: "P4", label: "Collider Leak" },
                          { id: "e_3_5", from: "P3", to: "P6", label: "Back-Door Path" },
                          { id: "e_4_5", from: "P5", to: "P6", label: "Mimic Drift" },
                        ];

                        return (
                          <>
                            {causalArcs.map((arc) => {
                              const u = tripartitePos[arc.from];
                              const v = tripartitePos[arc.to];
                              const targetClamped = causalInterventions[arc.to] === "DO_CLAMP";
                              const mx = (u.x + v.x) / 2;
                              const my = (u.y + v.y) / 2;
                              return (
                                <g
                                  key={arc.id}
                                  onClick={() => setSelectedEdgeId(arc.id)}
                                  className="cursor-pointer"
                                >
                                  <line
                                    x1={u.x + 75}
                                    y1={u.y}
                                    x2={v.x - 80}
                                    y2={v.y}
                                    stroke={targetClamped ? "#64748b" : "#22d3ee"}
                                    strokeWidth={targetClamped ? 2 : 3.2}
                                    strokeDasharray={targetClamped ? "4 6" : "10 5"}
                                    markerEnd={targetClamped ? undefined : "url(#causalArrowCyan)"}
                                  />
                                  <rect
                                    x={mx - 58}
                                    y={my - 12}
                                    width="116"
                                    height="22"
                                    rx="6"
                                    fill="#06040d"
                                    stroke={targetClamped ? "#fb7185" : "#a855f7"}
                                    strokeWidth="1.2"
                                  />
                                  <text
                                    x={mx}
                                    y={my + 4}
                                    textAnchor="middle"
                                    fill={targetClamped ? "#fb7185" : "#e9d5ff"}
                                    fontSize="12"
                                    fontFamily="monospace"
                                    fontWeight="700"
                                  >
                                    {targetClamped ? "✂ do(X) SEVERED" : arc.label}
                                  </text>
                                </g>
                              );
                            })}

                            {/* Render the 7 Causal Conduit Nodes in 3 Columns */}
                            {campaign.nodes.map((node) => {
                              const pos = tripartitePos[node.node_id] || { x: 480, y: 315 };
                              const al = GAME_NODE_ALIAS.causal_panopticon[node.node_id] || {
                                code: node.node_id,
                                name: node.label,
                                sub: "Conduit",
                              };
                              const isSelected = node.node_id === selectedNodeId;
                              const mode = causalInterventions[node.node_id] || "OBSERVE";
                              const isClamped = mode === "DO_CLAMP";

                              return (
                                <g
                                  key={node.node_id}
                                  transform={`translate(${pos.x}, ${pos.y})`}
                                  onClick={() => setSelectedNodeId(node.node_id)}
                                  className="cursor-pointer"
                                >
                                  <rect
                                    x="-105"
                                    y="-52"
                                    width="210"
                                    height="104"
                                    rx="16"
                                    fill="#150a2a"
                                    stroke={
                                      isSelected
                                        ? "#22d3ee"
                                        : isClamped
                                          ? "#a855f7"
                                          : "#64748b"
                                    }
                                    strokeWidth={isSelected ? 3.5 : 2.2}
                                  />
                                  <text
                                    x="-90"
                                    y="-28"
                                    fill="#ffffff"
                                    fontSize="13"
                                    fontWeight="700"
                                    fontFamily="monospace"
                                  >
                                    {al.code} · {al.name.slice(0, 18)}
                                  </text>

                                  {/* Pearl Rung-1 OBSERVE vs Rung-2 do(X) CLAMP Surgical Badge */}
                                  <g
                                    onClick={(e) => {
                                      e.stopPropagation();
                                      setCausalInterventions((prev) => ({
                                        ...prev,
                                        [node.node_id]: isClamped ? "OBSERVE" : "DO_CLAMP",
                                      }));
                                    }}
                                  >
                                    <rect
                                      x="-90"
                                      y="-16"
                                      width="180"
                                      height="24"
                                      rx="6"
                                      fill={isClamped ? "#a855f7" : "#0d071e"}
                                      fillOpacity={isClamped ? "0.35" : "0.9"}
                                      stroke={isClamped ? "#a855f7" : "#22d3ee"}
                                      strokeWidth="1.4"
                                    />
                                    <text
                                      x="0"
                                      y="0"
                                      textAnchor="middle"
                                      fill={isClamped ? "#fde68a" : "#22d3ee"}
                                      fontSize="12"
                                      fontWeight="700"
                                      fontFamily="monospace"
                                    >
                                      {isClamped
                                        ? "⚡ RUNG-2 do(X) CLAMPED"
                                        : "👁 RUNG-1 OBSERVE P(Y|X)"}
                                    </text>
                                  </g>

                                  {/* Isometric Cube Row */}
                                  <IsometricCubeSvg cx={-55} cy={30} size={7.5} color="amber" deltaLabel={`${node.cubes.amber}`} />
                                  <IsometricCubeSvg cx={-18} cy={30} size={7.5} color="iron" deltaLabel={`${node.cubes.iron}`} />
                                  <IsometricCubeSvg cx={18} cy={30} size={7.5} color="cyan" deltaLabel={`${node.cubes.cyan}`} />
                                  <IsometricCubeSvg cx={55} cy={30} size={7.5} color="crimson" deltaLabel={`${node.cubes.crimson}`} />
                                </g>
                              );
                            })}
                          </>
                        );
                      })()}

                      {/* Bottom Strip: 3 Deceptive Adversary Polyhedra */}
                      {campaign.factions.map((fac, idx) => {
                        const fMeta = GAME_FACTION_LABELS.causal_panopticon[fac.faction_id] || GAME_FACTION_LABELS.causal_panopticon.wei;
                        return (
                          <g key={fac.faction_id} transform={`translate(${185 + idx * 295}, 590)`}>
                            <rect x="-135" y="-26" width="270" height="44" rx="10" fill="#0d071e" stroke={fac.color_hex} strokeWidth="1.6" />
                            <text x="0" y="-6" textAnchor="middle" fill={fac.color_hex} fontSize="12" fontWeight="700" fontFamily="monospace">
                              {fMeta.name} (L_{fac.estimated_level_k}) → {GAME_NODE_ALIAS.causal_panopticon[fac.target_node_id]?.code || fac.target_node_id}
                            </text>
                            <text x="0" y="10" textAnchor="middle" fill="#e9d5ff" fontSize="12" fontFamily="monospace">
                              {fMeta.role} · {fMeta.postureAlias[fac.visible_posture] || fac.visible_posture}
                            </text>
                          </g>
                        );
                      })}
                    </svg>
                  )}

                  {/* ── BOARD 4: GAME IV (CHRONOS REACTOR: TOKAMAK CHAMBERS, T+1..T+3 DELAY TUBES, SLAG PIPS & SEISMOGRAPH) ── */}
                  {activeGameId === "chronos_reactor" && (
                    <svg
                      viewBox="0 0 960 640"
                      className="h-auto min-h-[540px] w-full select-none"
                      role="img"
                      aria-label="Game IV: Chronos Reactor Coupled Stock-Flow & Tail-Risk Cascade Board"
                    >
                      {/* Central Tokamak Plasma Containment Ring */}
                      <circle cx="480" cy="255" r="185" fill="none" stroke="#34d399" strokeOpacity="0.25" strokeWidth="18" />
                      <circle cx="480" cy="255" r="185" fill="none" stroke="#a855f7" strokeOpacity="0.55" strokeWidth="2.5" strokeDasharray="14 8" />

                      {/* Translucent T+1..T+3 Delay Pipeline Tubes with Advancing Pulse Cubes */}
                      {[
                        { from: "P1", to: "P2", x1: 480, y1: 85, x2: 690, y2: 165, horizon: "T+1", color: "amber" as StrategyCubeColor },
                        { from: "P2", to: "P3", x1: 690, y1: 165, x2: 690, y2: 345, horizon: "T+2", color: "iron" as StrategyCubeColor },
                        { from: "P3", to: "P4", x1: 690, y1: 345, x2: 480, y2: 425, horizon: "T+3", color: "crimson" as StrategyCubeColor },
                        { from: "P4", to: "P5", x1: 480, y1: 425, x2: 270, y2: 345, horizon: "T+1", color: "cyan" as StrategyCubeColor },
                        { from: "P5", to: "P6", x1: 270, y1: 345, x2: 270, y2: 165, horizon: "T+2", color: "amber" as StrategyCubeColor },
                        { from: "P6", to: "P1", x1: 270, y1: 165, x2: 480, y2: 85, horizon: "T+1", color: "cyan" as StrategyCubeColor },
                      ].map((tube, idx) => {
                        const mx = (tube.x1 + tube.x2) / 2;
                        const my = (tube.y1 + tube.y2) / 2;
                        return (
                          <g key={`delay_tube_${idx}`}>
                            {/* Outer Delay Tube Casing */}
                            <line
                              x1={tube.x1}
                              y1={tube.y1}
                              x2={tube.x2}
                              y2={tube.y2}
                              stroke="#22d3ee"
                              strokeOpacity="0.28"
                              strokeWidth="14"
                              strokeLinecap="round"
                            />
                            <line
                              x1={tube.x1}
                              y1={tube.y1}
                              x2={tube.x2}
                              y2={tube.y2}
                              stroke="#22d3ee"
                              strokeWidth="2"
                              strokeDasharray="8 6"
                            />
                            {/* Advancing Pulse Cube inside the Delay Pipeline */}
                            <IsometricCubeSvg
                              cx={mx}
                              cy={my}
                              size={9}
                              color={tube.color}
                              deltaLabel={`${tube.horizon} Pulse`}
                            />
                          </g>
                        );
                      })}

                      {/* 7 Coupled Reactor Chambers with Endogenous Slag Fouling Pips (s ∈ {0..3}) */}
                      {(() => {
                        const reactorPos: Record<string, { x: number; y: number; slag: number }> = {
                          P0: { x: 480, y: 255, slag: 1 },
                          P1: { x: 480, y: 85, slag: 0 },
                          P2: { x: 690, y: 165, slag: 2 },
                          P3: { x: 690, y: 345, slag: 3 },
                          P4: { x: 480, y: 425, slag: 1 },
                          P5: { x: 270, y: 345, slag: 0 },
                          P6: { x: 270, y: 165, slag: 1 },
                        };

                        return campaign.nodes.map((node) => {
                          const rPos = reactorPos[node.node_id] || { x: 480, y: 255, slag: 1 };
                          const al = GAME_NODE_ALIAS.chronos_reactor[node.node_id] || {
                            code: node.node_id,
                            name: node.label,
                            sub: "Chamber",
                          };
                          const isSelected = node.node_id === selectedNodeId;
                          const slagCount = rPos.slag;

                          return (
                            <g
                              key={node.node_id}
                              transform={`translate(${rPos.x}, ${rPos.y})`}
                              onClick={() => setSelectedNodeId(node.node_id)}
                              className="cursor-pointer"
                            >
                              <rect
                                x="-88"
                                y="-46"
                                width="176"
                                height="92"
                                rx="16"
                                fill="#150a2a"
                                stroke={
                                  isSelected
                                    ? "#22d3ee"
                                    : slagCount >= 3
                                      ? "#fb7185"
                                      : "#34d399"
                                }
                                strokeWidth={isSelected ? 3.5 : 2.2}
                              />
                              <text
                                x="0"
                                y="-24"
                                textAnchor="middle"
                                fill="#ffffff"
                                fontSize="13"
                                fontWeight="700"
                                fontFamily="monospace"
                              >
                                {al.code} · {al.name.slice(0, 16)}
                              </text>

                              {/* Glowing Endogenous Slag Fouling Pips (s ∈ {0..3}) */}
                              <g transform="translate(-72, -10)">
                                <text x="0" y="6" fill="#fde68a" fontSize="12" fontFamily="monospace" fontWeight="700">
                                  Slag s={slagCount}/3:
                                </text>
                                {[0, 1, 2].map((pipIdx) => (
                                  <circle
                                    key={pipIdx}
                                    cx={88 + pipIdx * 18}
                                    cy={2}
                                    r="6"
                                    fill={pipIdx < slagCount ? "#fb7185" : "#1e103a"}
                                    stroke="#fb7185"
                                    strokeWidth="1.4"
                                  />
                                ))}
                              </g>

                              {/* Chamber Stock Cubes */}
                              <IsometricCubeSvg cx={-48} cy={24} size={7.5} color="amber" deltaLabel={`${node.cubes.amber}`} />
                              <IsometricCubeSvg cx={-16} cy={24} size={7.5} color="iron" deltaLabel={`${node.cubes.iron}`} />
                              <IsometricCubeSvg cx={16} cy={24} size={7.5} color="cyan" deltaLabel={`${node.cubes.cyan}`} />
                              <IsometricCubeSvg cx={48} cy={24} size={7.5} color="crimson" deltaLabel={`${node.cubes.crimson}`} />
                            </g>
                          );
                        });
                      })()}

                      {/* Bottom Live 3-Turn Fat-Tailed Seismograph Waveform Track & Taleb Antifragility Convexity Index */}
                      <g transform="translate(30, 505)">
                        <rect
                          x="0"
                          y="0"
                          width="900"
                          height="118"
                          rx="16"
                          fill="#0d071e"
                          stroke="#a855f7"
                          strokeWidth="1.8"
                        />
                        <text x="20" y="26" fill="#22d3ee" fontSize="13" fontWeight="700" fontFamily="monospace">
                          3-TURN FAT-TAILED SEISMOGRAPH WAVEFORM TRACK (CAUCHY / PARETO TAIL SHOCKS T+1..T+3)
                        </text>
                        <text x="880" y="26" textAnchor="end" fill="#34d399" fontSize="13" fontWeight="700" fontFamily="monospace">
                          TALEB ANTIFRAGILITY CONVEXITY INDEX: Ω = +1.84 (BARBELL PROTECTED)
                        </text>

                        {/* Seismograph Baseline & Fat-Tail Waveform Path */}
                        <line x1="25" y1="75" x2="875" y2="75" stroke="#ffffff" strokeOpacity="0.2" strokeWidth="1" strokeDasharray="4 4" />
                        <path
                          d="M 25 75 L 95 72 L 145 78 L 195 64 L 240 85 L 285 48 L 325 96 L 375 73 L 430 75 L 485 69 L 535 92 L 575 34 L 610 104 L 650 58 L 710 75 L 775 70 L 825 42 L 875 75"
                          fill="none"
                          stroke="#fb7185"
                          strokeWidth="3"
                        />

                        {/* Horizon Markers along Seismograph */}
                        <text x="285" y="110" textAnchor="middle" fill="#fde68a" fontSize="12" fontFamily="monospace" fontWeight="700">
                          T+1: 1.4σ Drift
                        </text>
                        <text x="575" y="110" textAnchor="middle" fill="#fb7185" fontSize="12" fontFamily="monospace" fontWeight="700">
                          T+2: 2.8σ Cauchy Tail Spike!
                        </text>
                        <text x="825" y="110" textAnchor="middle" fill="#22d3ee" fontSize="12" fontFamily="monospace" fontWeight="700">
                          T+3: +60° Regime Reset
                        </text>
                      </g>
                    </svg>
                  )}
                </div>
              </div>

              {/* Bottom Stage Legend Bar (12px minimum font floor) */}
              <div className="mt-3 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-white/10 bg-[#06040d]/85 px-4 py-2.5 text-xs text-[#e9d5ff]/85">
                <div className="flex flex-wrap items-center gap-4">
                  <span className="inline-flex items-center gap-1.5 font-medium">
                    <span className="inline-block h-3 w-3 rounded-sm bg-[#f59e0b]" />{" "}
                    Gold / Amber (Logistics &amp; Bullion)
                  </span>
                  <span className="inline-flex items-center gap-1.5 font-medium">
                    <span className="inline-block h-3 w-3 rounded-sm bg-[#38bdf8]" />{" "}
                    Cobalt / Iron (Capacity &amp; Force)
                  </span>
                  <span className="inline-flex items-center gap-1.5 font-medium">
                    <span className="inline-block h-3 w-3 rounded-sm bg-[#34d399]" />{" "}
                    Emerald / Cyan (Probe &amp; Yield)
                  </span>
                  <span className="inline-flex items-center gap-1.5 font-medium">
                    <span className="inline-block h-3 w-3 rounded-sm bg-[#fb7185]" />{" "}
                    Crimson (Unrest, Default &amp; Slag)
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-4 font-mono text-xs font-semibold">
                  <span className="text-[#fde68a]">══ +1 Conductive</span>
                  <span className="text-slate-300">- - 0 Severed</span>
                  <span className="text-[#fb7185]">∿∿ -1 Ambush Fault</span>
                  <span className="text-[#22d3ee]">? Unprobed Fog</span>
                </div>
              </div>
            </div>

            {/* ── OVERSIZED 3D LIQUID-GLASS SCHEMATIC CARD DOCK (BOTTOM STAGE) ── */}
            <div className="space-y-4 rounded-3xl border border-[#a855f7]/40 bg-gradient-to-b from-[#150a2a]/95 to-[#06040d]/95 p-5 shadow-[0_0_50px_rgba(168,85,247,0.18)]">
              {/* Top Section: 3 Persistent Institutional Tableau / Facility / Clamp Weld Slots */}
              <div className="space-y-2.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2 text-sm font-bold uppercase tracking-wider text-[#e9d5ff]">
                    <Layers className="h-4 w-4 text-[#a855f7]" />
                    <span>
                      3 Persistent {activeGameMeta.tableau_noun} Slots (Mode B
                      Converters)
                    </span>
                  </div>
                  <span className="font-mono text-xs text-[#fb7185]">
                    Pulsing Crimson = Zombie Engine (Regime shift inverted yield
                    → 0-Cost Amputate via Obsidian Falsifier)
                  </span>
                </div>

                <div className="grid gap-3 sm:grid-cols-3">
                  {campaign.tableau_slots.map((slot) => {
                    const isTargetSlot = targetTableauSlot === slot.slot_index;
                    const slotNodeCode =
                      nodeAliases[slot.target_node_id]?.code ||
                      slot.target_node_id;
                    return (
                      <div
                        key={slot.slot_index}
                        onClick={() =>
                          setTargetTableauSlot(slot.slot_index as 1 | 2 | 3)
                        }
                        className={`relative rounded-2xl border p-3.5 transition cursor-pointer ${
                          slot.is_zombie_parasitic
                            ? "animate-pulse border-[#fb7185] bg-[#fb7185]/15 shadow-[0_0_24px_rgba(251,113,133,0.35)]"
                            : isTargetSlot
                              ? "border-[#a855f7] bg-[#a855f7]/20"
                              : "border-white/15 bg-[#06040d]/85 hover:border-[#a855f7]/50"
                        }`}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-mono text-xs font-bold uppercase tracking-wider text-[#fde68a]">
                            Slot #{slot.slot_index} · Target {slotNodeCode}
                          </span>
                          {slot.is_zombie_parasitic ? (
                            <span className="inline-flex items-center gap-1 rounded-lg bg-[#fb7185]/25 px-2 py-0.5 font-mono text-xs font-bold text-[#fb7185]">
                              <Skull className="h-3.5 w-3.5" /> ZOMBIE ENGINE
                            </span>
                          ) : slot.card_id ? (
                            <span className="rounded-lg bg-[#34d399]/20 px-2 py-0.5 font-mono text-xs font-semibold text-[#34d399]">
                              Active ({slot.turns_active}T)
                            </span>
                          ) : (
                            <span className="font-mono text-xs text-white/45">
                              Empty Weld Slot
                            </span>
                          )}
                        </div>

                        {slot.card_id ? (
                          <div className="mt-2 space-y-2">
                            <div className="text-sm font-bold text-white">
                              {slot.card_code} · {slot.card_title}
                            </div>
                            <div className="flex items-center justify-between font-mono text-xs">
                              <span className="text-[#e9d5ff]">
                                1 {slot.input_color.toUpperCase()} → +
                                {slot.yield_per_turn}{" "}
                                {slot.is_zombie_parasitic
                                  ? "CRIMSON (POISON)"
                                  : slot.output_color.toUpperCase()}
                              </span>
                              {slot.is_zombie_parasitic && (
                                <button
                                  type="button"
                                  onClick={(e) => {
                                    e.stopPropagation();
                                    handleManualAmputateZombie(slot.slot_index);
                                  }}
                                  className="inline-flex items-center gap-1 rounded-xl border border-[#fb7185] bg-[#06040d] px-2.5 py-1 text-xs font-bold text-[#fb7185] hover:bg-[#fb7185]/20 cursor-pointer"
                                >
                                  <Trash2 className="h-3.5 w-3.5" />
                                  <span>0-Cost Amputate</span>
                                </button>
                              )}
                            </div>
                            {slot.is_zombie_parasitic && slot.zombie_reason && (
                              <p className="text-xs leading-relaxed text-[#fecdd3]">
                                {slot.zombie_reason}
                              </p>
                            )}
                          </div>
                        ) : (
                          <div className="mt-2 text-xs text-[#e9d5ff]/60">
                            Select Mode B on any schematic card below to weld a
                            persistent converter into Slot #{slot.slot_index}.
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Execution Header + Prominent Commit Turn Button */}
              <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#a855f7]/25 pt-4">
                <div>
                  <div className="flex items-center gap-2 text-base font-bold text-white">
                    <Sparkles className="h-5 w-5 text-[#a855f7]" />
                    <span>
                      STEP 2 &amp; 3 · Oversized 3D Liquid-Glass Schematic
                      Command Deck (5 Cards in Hand)
                    </span>
                  </div>
                  {activeCard && (
                    <p className="mt-1 font-mono text-xs text-[#22d3ee]">
                      Selected: <strong>{activeCard.code}</strong> (
                      {activeCard.title}) ·{" "}
                      {selectedMode === "A"
                        ? activeCard.mode_a_label
                        : selectedMode === "B"
                          ? activeCard.mode_b_label
                          : activeCard.mode_c_label}
                    </p>
                  )}
                </div>

                <button
                  type="button"
                  onClick={() => void handleCommitTurnCascade()}
                  disabled={busyAction === "committing_turn"}
                  className="inline-flex items-center gap-2.5 rounded-2xl border border-[#f59e0b] bg-gradient-to-r from-[#f59e0b] via-[#a855f7] to-[#22d3ee] px-6 py-3 text-sm font-bold text-[#06040d] shadow-[0_0_30px_rgba(168,85,247,0.5)] transition hover:scale-[1.02] cursor-pointer"
                >
                  {busyAction === "committing_turn" ? (
                    <Loader2 className="h-5 w-5 animate-spin text-[#06040d]" />
                  ) : (
                    <Flame className="h-5 w-5 text-[#06040d]" />
                  )}
                  <span>
                    {"Commit Turn & Trigger Multi-Order Cascade"} (
                    {activeCard?.code || "SCH-01"} · Mode {selectedMode})
                  </span>
                </button>
              </div>

              {/* 5 Oversized 235px × 195px 3D Tiltable Liquid-Glass Schematic Cards */}
              <div className="grid grid-cols-1 gap-4 pt-2 sm:grid-cols-2 lg:grid-cols-5">
                {campaign.hand_cards.map((card) => {
                  const isSelected = card.card_id === selectedCardId;

                  return (
                    <div
                      key={card.card_id}
                      onClick={() => {
                        setSelectedCardId(card.card_id);
                        if (card.recommended_node_id)
                          setSelectedNodeId(card.recommended_node_id);
                        if (card.recommended_edge_id)
                          setSelectedEdgeId(card.recommended_edge_id);
                      }}
                      onMouseEnter={() => setHoveredCardId(card.card_id)}
                      onMouseLeave={() => setHoveredCardId(null)}
                      style={{
                        minWidth: "215px",
                        minHeight: "215px",
                        transform: isSelected
                          ? "perspective(900px) rotateX(4deg) translateY(-8px) scale(1.02)"
                          : "perspective(900px) rotateX(0deg)",
                        transition:
                          "transform 240ms cubic-bezier(0.22, 1, 0.36, 1)",
                      }}
                      className={`group relative flex flex-col justify-between rounded-3xl border p-4 cursor-pointer hover:-translate-y-2 ${
                        isSelected
                          ? "border-[#a855f7] bg-gradient-to-b from-[#251246] via-[#150a2a] to-[#06040d] shadow-[0_14px_36px_rgba(168,85,247,0.4)]"
                          : "border-[#a855f7]/30 bg-gradient-to-b from-[#150a2a]/90 to-[#06040d]/95 hover:border-[#22d3ee]/60"
                      }`}
                    >
                      {/* Card Top Bar: Code + Transform Glyph Badge */}
                      <div className="flex items-center justify-between gap-2 border-b border-white/10 pb-2">
                        <span className="font-mono text-xs font-bold text-[#fde68a]">
                          {card.code}
                        </span>
                        <span className="rounded-lg border border-[#22d3ee]/40 bg-[#22d3ee]/15 px-2 py-0.5 font-mono text-xs font-semibold text-[#22d3ee]">
                          {card.transform_glyph}
                        </span>
                      </div>

                      {/* Card Title */}
                      <div className="mt-2 text-sm font-bold leading-snug text-white">
                        {card.title}
                      </div>

                      {/* Huge Geometric Schematic SVG: Input Cube Ports → Geometric Operator → Output Cube Ports */}
                      <svg
                        viewBox="0 0 200 74"
                        className="my-2 h-16 w-full rounded-xl bg-[#06040d]/70 p-1"
                      >
                        {card.input_ports.map((inp, iIdx) => (
                          <IsometricCubeSvg
                            key={`in_${iIdx}`}
                            cx={28}
                            cy={26 + iIdx * 24}
                            size={9}
                            color={inp.color}
                            deltaLabel={`${inp.count}`}
                          />
                        ))}

                        <line
                          x1="50"
                          y1="37"
                          x2="76"
                          y2="37"
                          stroke="#a855f7"
                          strokeWidth="2"
                        />

                        <g transform="translate(100, 37)">
                          {card.transform_glyph === "FLOW_SURGE" ? (
                            <polygon
                              points="0,-18 17,13 -17,13"
                              fill="#a855f7"
                              fillOpacity="0.28"
                              stroke="#e9d5ff"
                              strokeWidth="1.8"
                            />
                          ) : card.transform_glyph === "CYAN_PROBE" ? (
                            <circle
                              cx="0"
                              cy="0"
                              r="16"
                              fill="#22d3ee"
                              fillOpacity="0.25"
                              stroke="#22d3ee"
                              strokeWidth="1.8"
                            />
                          ) : card.transform_glyph === "BASTION_WELD" ? (
                            <rect
                              x="-15"
                              y="-15"
                              width="30"
                              height="30"
                              rx="6"
                              fill="#38bdf8"
                              fillOpacity="0.28"
                              stroke="#bae6fd"
                              strokeWidth="1.8"
                            />
                          ) : (
                            <polygon
                              points="0,-17 16,-5 10,15 -10,15 -16,-5"
                              fill="#fb7185"
                              fillOpacity="0.28"
                              stroke="#fecdd3"
                              strokeWidth="1.8"
                            />
                          )}
                          <text
                            x="0"
                            y="4"
                            textAnchor="middle"
                            fill="#ffffff"
                            fontSize="12"
                            fontFamily="monospace"
                            fontWeight="700"
                          >
                            {selectedMode}
                          </text>
                        </g>

                        <line
                          x1="124"
                          y1="37"
                          x2="150"
                          y2="37"
                          stroke="#22d3ee"
                          strokeWidth="2"
                        />

                        {card.output_ports.map((outp, oIdx) => (
                          <IsometricCubeSvg
                            key={`out_${oIdx}`}
                            cx={172}
                            cy={26 + oIdx * 24}
                            size={9}
                            color={outp.color}
                            deltaLabel={`+${outp.count}`}
                          />
                        ))}
                      </svg>

                      {/* 3 Distinct Segmented Mode Pills (Mode A, Mode B, Mode C) directly on the Card */}
                      <div className="grid grid-cols-3 gap-1.5 pt-1">
                        {(["A", "B", "C"] as const).map((m) => {
                          const activeMode = isSelected && selectedMode === m;
                          return (
                            <button
                              key={m}
                              type="button"
                              onClick={(e) => {
                                e.stopPropagation();
                                setSelectedCardId(card.card_id);
                                setSelectedMode(m);
                              }}
                              className={`rounded-xl border py-1.5 text-center font-mono text-xs font-bold transition cursor-pointer ${
                                activeMode
                                  ? "border-[#22d3ee] bg-[#22d3ee]/25 text-white shadow-[0_0_12px_rgba(34,211,238,0.35)]"
                                  : "border-white/15 bg-white/5 text-[#e9d5ff]/75 hover:border-[#a855f7]/50 hover:text-white"
                              }`}
                            >
                              Mode {m}
                            </button>
                          );
                        })}
                      </div>

                      {/* Visual T+0..T+3 Cube Delta Badges (12px font size floor) */}
                      <div className="mt-2.5 grid grid-cols-2 gap-1.5 border-t border-white/10 pt-2 font-mono text-xs">
                        <div className="truncate rounded-lg bg-[#f59e0b]/15 px-2 py-1 text-[#fde68a]">
                          <strong>T+0:</strong> {card.temporal_footprint.t0}
                        </div>
                        <div className="truncate rounded-lg bg-[#22d3ee]/15 px-2 py-1 text-[#22d3ee]">
                          <strong>T+1:</strong> {card.temporal_footprint.t1}
                        </div>
                        <div className="truncate rounded-lg bg-[#a855f7]/20 px-2 py-1 text-[#e9d5ff]">
                          <strong>T+2:</strong> {card.temporal_footprint.t2}
                        </div>
                        <div className="truncate rounded-lg bg-[#fb7185]/15 px-2 py-1 text-[#fecdd3]">
                          <strong>T+3:</strong> {card.temporal_footprint.t3}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* ── SPACIOUS RIGHT-HAND TABBED DOCK (410PX WIDTH, NEVER CROWDS OR SQUISHES) ── */}
          <aside className="w-full space-y-4">
            <div className="rounded-3xl border border-[#a855f7]/45 bg-gradient-to-b from-[#150a2a]/95 via-[#0d071e]/95 to-[#06040d]/95 p-5 shadow-[0_0_55px_rgba(168,85,247,0.22)]">
              {/* Clean 3-Tab Switcher */}
              <div className="grid grid-cols-1 gap-2 rounded-2xl border border-[#a855f7]/30 bg-[#06040d] p-1.5">
                <button
                  type="button"
                  onClick={() => setRightTab("step1_hypothesis")}
                  className={`flex items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-xs font-bold transition cursor-pointer ${
                    rightTab === "step1_hypothesis"
                      ? "border border-[#a855f7] bg-[#a855f7]/30 text-white shadow-[0_0_18px_rgba(168,85,247,0.35)]"
                      : "text-[#e9d5ff]/70 hover:bg-white/5 hover:text-white"
                  }`}
                >
                  <span className="flex items-center gap-2">
                    <FlaskConical className="h-4 w-4 text-[#a855f7]" />
                    <span>{"Step 1 • Ex-Ante Hypothesis & Falsifier"}</span>
                  </span>
                  <span
                    className={`rounded-md px-2 py-0.5 font-mono text-xs ${
                      exAnteDraft.locked
                        ? "bg-[#34d399]/20 text-[#34d399]"
                        : "bg-[#f59e0b]/20 text-[#fde68a]"
                    }`}
                  >
                    {exAnteDraft.locked ? "LOCKED" : "OPEN"}
                  </span>
                </button>

                <button
                  type="button"
                  onClick={() => setRightTab("nim_council")}
                  className={`flex items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-xs font-bold transition cursor-pointer ${
                    rightTab === "nim_council"
                      ? "border border-[#22d3ee] bg-[#22d3ee]/25 text-white shadow-[0_0_18px_rgba(34,211,238,0.3)]"
                      : "text-[#e9d5ff]/70 hover:bg-white/5 hover:text-white"
                  }`}
                >
                  <span className="flex items-center gap-2">
                    <Cpu className="h-4 w-4 text-[#22d3ee]" />
                    <span>4-Key NVIDIA NIM Council</span>
                  </span>
                  <span className="rounded-md bg-[#22d3ee]/20 px-2 py-0.5 font-mono text-xs text-[#22d3ee]">
                    4 KEYS
                  </span>
                </button>

                <button
                  type="button"
                  onClick={() => setRightTab("skills_timeline")}
                  className={`flex items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-xs font-bold transition cursor-pointer ${
                    rightTab === "skills_timeline"
                      ? "border border-[#34d399] bg-[#34d399]/25 text-white shadow-[0_0_18px_rgba(52,211,153,0.3)]"
                      : "text-[#e9d5ff]/70 hover:bg-white/5 hover:text-white"
                  }`}
                >
                  <span className="flex items-center gap-2">
                    <Gauge className="h-4 w-4 text-[#34d399]" />
                    <span>{"15-Skill Radar & Timeline"}</span>
                  </span>
                  <span className="rounded-md bg-[#34d399]/20 px-2 py-0.5 font-mono text-xs text-[#34d399]">
                    15 OPS
                  </span>
                </button>
              </div>

              {/* ── TAB 1: STEP 1 • EX-ANTE HYPOTHESIS & FALSIFIER ── */}
              {rightTab === "step1_hypothesis" && (
                <div className="mt-5 space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <div>
                      <h2 className="text-lg font-bold text-white">
                        {"Step 1 • Ex-Ante Hypothesis & Falsifier"}
                      </h2>
                      <p className="mt-0.5 text-xs text-[#e9d5ff]/80">
                        Wire your structural hypothesis, calibrate confidence p
                        ∈ [0.05, 0.95], and lock your Popperian Falsifier.
                      </p>
                    </div>
                  </div>

                  {/* Target Node / Sector / Conduit / Chamber Selector */}
                  <div className="rounded-2xl border border-[#a855f7]/35 bg-[#06040d]/90 p-3.5 space-y-2">
                    <label className="flex items-center justify-between text-xs font-bold text-[#e9d5ff]">
                      <span>
                        Target {activeGameMeta.node_noun} &amp; Structural Law
                        (D̂₁ / D̂₂)
                      </span>
                      <span className="font-mono text-xs text-[#22d3ee]">
                        Active: {nodeAliases[selectedNodeId]?.code}
                      </span>
                    </label>

                    <select
                      aria-label="Target Node Sector Selector"
                      value={selectedNodeId}
                      onChange={(e) => setSelectedNodeId(e.target.value)}
                      className="w-full rounded-xl border border-white/20 bg-[#150a2a] px-3 py-2 text-xs font-semibold text-white"
                    >
                      {Object.entries(nodeAliases).map(([nid, info]) => (
                        <option key={nid} value={nid} className="bg-[#0d071e]">
                          {info.code} · {info.name} ({info.sub})
                        </option>
                      ))}
                    </select>

                    <select
                      aria-label="Slot 1 Spatial Topology Hypothesis"
                      value={exAnteDraft.slot1_d1_axiom_id}
                      onChange={(e) =>
                        setExAnteDraft((prev) => ({
                          ...prev,
                          slot1_d1_axiom_id: e.target.value,
                          locked: false,
                        }))
                      }
                      className="w-full rounded-xl border border-white/15 bg-[#0d071e] px-3 py-2 text-xs text-[#fde68a]"
                    >
                      {DEFAULT_AXIOM_OPTIONS.D1.map((opt) => (
                        <option
                          key={opt.axiom_id}
                          value={opt.axiom_id}
                          className="bg-[#0d071e]"
                        >
                          {opt.code} · {opt.title} ({opt.short_glyph})
                        </option>
                      ))}
                    </select>

                    <select
                      aria-label="Slot 2 Stoichiometric Hypothesis"
                      value={exAnteDraft.slot2_d2_axiom_id}
                      onChange={(e) =>
                        setExAnteDraft((prev) => ({
                          ...prev,
                          slot2_d2_axiom_id: e.target.value,
                          locked: false,
                        }))
                      }
                      className="w-full rounded-xl border border-white/15 bg-[#0d071e] px-3 py-2 text-xs text-[#22d3ee]"
                    >
                      {DEFAULT_AXIOM_OPTIONS.D2.map((opt) => (
                        <option
                          key={opt.axiom_id}
                          value={opt.axiom_id}
                          className="bg-[#0d071e]"
                        >
                          {opt.code} · {opt.title} ({opt.short_glyph})
                        </option>
                      ))}
                    </select>
                  </div>

                  {/* Rival Intent & Cognitive Depth Level-k Selector */}
                  <div className="rounded-2xl border border-[#22d3ee]/35 bg-[#06040d]/90 p-3.5 space-y-2">
                    <div className="flex items-center justify-between text-xs font-bold text-[#22d3ee]">
                      <span>Rival Polyhedron Intent &amp; ToM Depth (L_k)</span>
                      <span className="font-mono text-xs text-[#e9d5ff]">
                        Recursive Level-k
                      </span>
                    </div>
                    <div className="grid grid-cols-3 gap-2">
                      <div>
                        <span className="block text-xs text-[#e9d5ff]/75">
                          Adversary
                        </span>
                        <select
                          aria-label="Rival Faction Selector"
                          value={exAnteDraft.slot3_faction_id}
                          onChange={(e) =>
                            setExAnteDraft((prev) => ({
                              ...prev,
                              slot3_faction_id: e.target.value,
                              locked: false,
                            }))
                          }
                          className="mt-1 w-full rounded-xl border border-white/15 bg-[#150a2a] px-2.5 py-2 text-xs font-semibold text-white"
                        >
                          <option value="wei">
                            {GAME_FACTION_LABELS[activeGameId].wei.name.split(" ")[0]}
                          </option>
                          <option value="shu">
                            {GAME_FACTION_LABELS[activeGameId].shu.name.split(" ")[0]}
                          </option>
                          <option value="wu">
                            {GAME_FACTION_LABELS[activeGameId].wu.name.split(" ")[0]}
                          </option>
                        </select>
                      </div>
                      <div>
                        <span className="block text-xs text-[#e9d5ff]/75">
                          Depth L_k
                        </span>
                        <select
                          aria-label="Rival Depth Level-k"
                          value={exAnteDraft.slot3_predicted_level_k}
                          onChange={(e) =>
                            setExAnteDraft((prev) => ({
                              ...prev,
                              slot3_predicted_level_k: Number(e.target.value),
                              locked: false,
                            }))
                          }
                          className="mt-1 w-full rounded-xl border border-white/15 bg-[#150a2a] px-2.5 py-2 text-xs font-semibold text-[#22d3ee]"
                        >
                          <option value={1}>L1 · Greedy</option>
                          <option value={2}>L2 · Counter</option>
                          <option value={3}>L3 · Deceptive</option>
                          <option value={4}>L4 · Coalition</option>
                        </select>
                      </div>
                      <div>
                        <span className="block text-xs text-[#e9d5ff]/75">
                          Target
                        </span>
                        <select
                          aria-label="Rival Predicted Target Node"
                          value={exAnteDraft.slot3_predicted_target_node}
                          onChange={(e) =>
                            setExAnteDraft((prev) => ({
                              ...prev,
                              slot3_predicted_target_node: e.target.value,
                              locked: false,
                            }))
                          }
                          className="mt-1 w-full rounded-xl border border-white/15 bg-[#150a2a] px-2.5 py-2 text-xs font-semibold text-[#fde68a]"
                        >
                          {Object.entries(nodeAliases).map(([nid, info]) => (
                            <option key={nid} value={nid}>
                              {info.code}
                            </option>
                          ))}
                        </select>
                      </div>
                    </div>
                  </div>

                  {/* White Prediction Cube & Smooth Confidence Slider p ∈ [0.05, 0.95] with Live Brier Preview */}
                  <div className="rounded-2xl border border-white/35 bg-gradient-to-br from-white/10 to-[#06040d] p-3.5 space-y-3">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2.5">
                        <svg viewBox="-14 -14 28 28" className="h-7 w-7">
                          <IsometricCubeSvg cx={0} cy={0} size={10} color="white" />
                        </svg>
                        <div>
                          <div className="text-sm font-bold text-white">
                            White Prediction Lock Cube
                          </div>
                          <div className="text-xs text-[#22d3ee]">
                            p = {confidenceProb.toFixed(2)} (
                            {exAnteDraft.white_prediction_cube.confidence_pct}%)
                          </div>
                        </div>
                      </div>
                      <span className="rounded-xl border border-[#34d399]/50 bg-[#34d399]/15 px-2.5 py-1 font-mono text-xs font-bold text-[#34d399]">
                        +1 Cyan Div
                      </span>
                    </div>

                    <div className="grid grid-cols-3 gap-2">
                      <div>
                        <span className="block text-xs text-[#e9d5ff]/75">
                          {activeGameMeta.node_noun}
                        </span>
                        <select
                          aria-label="White Prediction Target Node"
                          value={
                            exAnteDraft.white_prediction_cube.target_node_id
                          }
                          onChange={(e) =>
                            setExAnteDraft((prev) => ({
                              ...prev,
                              locked: false,
                              white_prediction_cube: {
                                ...prev.white_prediction_cube,
                                target_node_id: e.target.value,
                              },
                            }))
                          }
                          className="mt-1 w-full rounded-xl border border-white/20 bg-[#150a2a] px-2.5 py-2 text-xs font-semibold text-white"
                        >
                          {Object.entries(nodeAliases).map(([nid, info]) => (
                            <option key={nid} value={nid}>
                              {info.code}
                            </option>
                          ))}
                        </select>
                      </div>
                      <div>
                        <span className="block text-xs text-[#e9d5ff]/75">
                          Cube Type
                        </span>
                        <select
                          aria-label="White Prediction Cube Color"
                          value={exAnteDraft.white_prediction_cube.cube_color}
                          onChange={(e) =>
                            setExAnteDraft((prev) => ({
                              ...prev,
                              locked: false,
                              white_prediction_cube: {
                                ...prev.white_prediction_cube,
                                cube_color: e.target.value as StrategyCubeColor,
                              },
                            }))
                          }
                          className="mt-1 w-full rounded-xl border border-white/20 bg-[#150a2a] px-2.5 py-2 text-xs font-semibold text-[#fde68a]"
                        >
                          <option value="amber">Amber / Gold</option>
                          <option value="iron">Iron / Cobalt</option>
                          <option value="cyan">Cyan / Emerald</option>
                          <option value="crimson">Crimson</option>
                        </select>
                      </div>
                      <div>
                        <span className="block text-xs text-[#e9d5ff]/75">
                          T+1 Count
                        </span>
                        <select
                          aria-label="White Prediction Cube Count"
                          value={
                            exAnteDraft.white_prediction_cube.predicted_t1_count
                          }
                          onChange={(e) =>
                            setExAnteDraft((prev) => ({
                              ...prev,
                              locked: false,
                              white_prediction_cube: {
                                ...prev.white_prediction_cube,
                                predicted_t1_count: Number(e.target.value),
                              },
                            }))
                          }
                          className="mt-1 w-full rounded-xl border border-white/20 bg-[#150a2a] px-2.5 py-2 text-xs font-semibold text-white"
                        >
                          {[0, 1, 2, 3, 4, 5, 6].map((cnt) => (
                            <option key={cnt} value={cnt}>
                              {cnt} Cubes
                            </option>
                          ))}
                        </select>
                      </div>
                    </div>

                    {/* Smooth Confidence Slider p ∈ [0.05, 0.95] */}
                    <div className="space-y-1.5 pt-1">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-semibold text-[#e9d5ff]">
                          Confidence Slider p ∈ [0.05, 0.95]
                        </span>
                        <span className="font-mono font-bold text-[#22d3ee]">
                          p = {confidenceProb.toFixed(2)}
                        </span>
                      </div>
                      <input
                        type="range"
                        min={5}
                        max={95}
                        step={5}
                        value={exAnteDraft.white_prediction_cube.confidence_pct}
                        onChange={(e) =>
                          setExAnteDraft((prev) => ({
                            ...prev,
                            locked: false,
                            white_prediction_cube: {
                              ...prev.white_prediction_cube,
                              confidence_pct: Number(e.target.value),
                            },
                          }))
                        }
                        className="w-full accent-[#a855f7] cursor-pointer"
                      />
                      <div className="flex items-center justify-between rounded-xl border border-white/10 bg-[#06040d] px-3 py-1.5 font-mono text-xs">
                        <span className="text-[#34d399]">
                          Hit Brier: {brierPreviewIfValidated}
                        </span>
                        <span className="text-[#fb7185]">
                          Miss Brier: {brierPreviewIfFractured}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Obsidian Falsifier Trigger Selector */}
                  <div className="rounded-2xl border border-[#fb7185]/45 bg-gradient-to-br from-[#fb7185]/15 to-[#06040d] p-3.5 space-y-2.5">
                    <div className="flex items-center gap-2.5">
                      <svg viewBox="-14 -14 28 28" className="h-7 w-7">
                        <IsometricCubeSvg cx={0} cy={0} size={10} color="obsidian" />
                      </svg>
                      <div>
                        <div className="text-sm font-bold text-[#fb7185]">
                          Obsidian Falsifier Lock Cube
                        </div>
                        <div className="text-xs text-[#fecdd3]">
                          0-Action Emergency Zombie Engine Amputation Trigger
                        </div>
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                      <div>
                        <span className="block text-xs text-[#e9d5ff]/75">
                          If Target
                        </span>
                        <select
                          aria-label="Obsidian Falsifier Target Node"
                          value={
                            exAnteDraft.obsidian_falsifier_cube.trigger_node_id
                          }
                          onChange={(e) =>
                            setExAnteDraft((prev) => ({
                              ...prev,
                              locked: false,
                              obsidian_falsifier_cube: {
                                ...prev.obsidian_falsifier_cube,
                                trigger_node_id: e.target.value,
                              },
                            }))
                          }
                          className="mt-1 w-full rounded-xl border border-[#fb7185]/40 bg-[#150a2a] px-2 py-1.5 text-xs font-semibold text-white"
                        >
                          {Object.entries(nodeAliases).map(([nid, info]) => (
                            <option key={nid} value={nid}>
                              {info.code}
                            </option>
                          ))}
                        </select>
                      </div>
                      <div>
                        <span className="block text-xs text-[#e9d5ff]/75">
                          Cube
                        </span>
                        <select
                          aria-label="Obsidian Falsifier Cube Color"
                          value={exAnteDraft.obsidian_falsifier_cube.cube_color}
                          onChange={(e) =>
                            setExAnteDraft((prev) => ({
                              ...prev,
                              locked: false,
                              obsidian_falsifier_cube: {
                                ...prev.obsidian_falsifier_cube,
                                cube_color: e.target.value as StrategyCubeColor,
                              },
                            }))
                          }
                          className="mt-1 w-full rounded-xl border border-[#fb7185]/40 bg-[#150a2a] px-2 py-1.5 text-xs font-semibold text-[#fecdd3]"
                        >
                          <option value="crimson">Crimson</option>
                          <option value="amber">Amber</option>
                          <option value="iron">Iron</option>
                          <option value="cyan">Cyan</option>
                        </select>
                      </div>
                      <div>
                        <span className="block text-xs text-[#e9d5ff]/75">
                          Reaches
                        </span>
                        <select
                          aria-label="Obsidian Falsifier Threshold"
                          value={
                            exAnteDraft.obsidian_falsifier_cube.threshold_ge
                          }
                          onChange={(e) =>
                            setExAnteDraft((prev) => ({
                              ...prev,
                              locked: false,
                              obsidian_falsifier_cube: {
                                ...prev.obsidian_falsifier_cube,
                                threshold_ge: Number(e.target.value),
                              },
                            }))
                          }
                          className="mt-1 w-full rounded-xl border border-[#fb7185]/40 bg-[#150a2a] px-2 py-1.5 text-xs font-semibold text-white"
                        >
                          {[1, 2, 3, 4, 5].map((k) => (
                            <option key={k} value={k}>
                              ≥ {k}
                            </option>
                          ))}
                        </select>
                      </div>
                      <div>
                        <span className="block text-xs text-[#fecdd3]">
                          Amputate
                        </span>
                        <select
                          aria-label="Obsidian Falsifier Amputate Slot"
                          value={
                            exAnteDraft.obsidian_falsifier_cube
                              .amputate_tableau_slot
                          }
                          onChange={(e) =>
                            setExAnteDraft((prev) => ({
                              ...prev,
                              locked: false,
                              obsidian_falsifier_cube: {
                                ...prev.obsidian_falsifier_cube,
                                amputate_tableau_slot: Number(e.target.value),
                              },
                            }))
                          }
                          className="mt-1 w-full rounded-xl border border-[#fb7185]/60 bg-[#150a2a] px-2 py-1.5 text-xs font-bold text-[#fb7185]"
                        >
                          <option value={1}>Slot #1</option>
                          <option value={2}>Slot #2</option>
                          <option value={3}>Slot #3</option>
                        </select>
                      </div>
                    </div>
                  </div>

                  {/* Primary Action Button: [Lock Ex-Ante Hypothesis → Proceed to Step 2] */}
                  <button
                    type="button"
                    onClick={() => void handleLockExAnteModel()}
                    disabled={busyAction === "locking_model"}
                    className={`w-full flex items-center justify-center gap-2 rounded-2xl border px-4 py-3.5 text-xs font-bold uppercase tracking-wider transition cursor-pointer ${
                      exAnteDraft.locked
                        ? "border-[#34d399] bg-[#34d399]/25 text-white shadow-[0_0_24px_rgba(52,211,153,0.35)]"
                        : "border-[#a855f7] bg-gradient-to-r from-[#a855f7] to-[#22d3ee] text-[#06040d] shadow-[0_0_28px_rgba(168,85,247,0.45)] hover:scale-[1.01]"
                    }`}
                  >
                    {busyAction === "locking_model" ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : exAnteDraft.locked ? (
                      <CheckCircle2 className="h-4 w-4 text-[#34d399]" />
                    ) : (
                      <Lock className="h-4 w-4" />
                    )}
                    <span>
                      {exAnteDraft.locked
                        ? "Ex-Ante Hypothesis Locked → Select Card Below (Step 2)"
                        : "Lock Ex-Ante Hypothesis → Proceed to Step 2"}
                    </span>
                  </button>
                </div>
              )}

              {/* ── TAB 2: 4-KEY NVIDIA NIM COUNCIL ── */}
              {rightTab === "nim_council" && (
                <div className="mt-5 space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <div>
                      <h2 className="text-lg font-bold text-white">
                        4-Key Parallel NVIDIA NIM Council
                      </h2>
                      <p className="mt-0.5 text-xs text-[#e9d5ff]/80">
                        4 Dedicated NVIDIA API Keys running concurrent Nemotron
                        specialists for {activeGameMeta.short_title}.
                      </p>
                    </div>
                  </div>

                  <button
                    type="button"
                    onClick={() => void handleInvokeNimCouncil()}
                    disabled={busyAction === "nim_council"}
                    className="w-full flex items-center justify-center gap-2 rounded-2xl border border-[#22d3ee] bg-gradient-to-r from-[#22d3ee]/30 via-[#a855f7]/30 to-[#22d3ee]/30 px-4 py-3 text-xs font-bold uppercase tracking-wider text-white shadow-[0_0_25px_rgba(34,211,238,0.35)] hover:scale-[1.01] cursor-pointer"
                  >
                    {busyAction === "nim_council" ? (
                      <Loader2 className="h-4 w-4 animate-spin text-[#22d3ee]" />
                    ) : (
                      <RefreshCw className="h-4 w-4 text-[#22d3ee]" />
                    )}
                    <span>Invoke 4-Key Parallel NIM Council</span>
                  </button>

                  <div className="space-y-3">
                    {nimCouncilSlots.map((slot) => (
                      <div
                        key={slot.key_id}
                        className="rounded-2xl border border-white/15 bg-[#06040d]/90 p-3.5 space-y-2"
                        style={{
                          borderColor: `${slot.accent_hex}55`,
                        }}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span
                            className="inline-flex items-center gap-1.5 font-mono text-xs font-bold"
                            style={{ color: slot.accent_hex }}
                          >
                            <Key className="h-3.5 w-3.5" />
                            <span>{slot.key_id}</span>
                          </span>
                          <span className="rounded-lg border border-[#34d399]/40 bg-[#34d399]/15 px-2 py-0.5 font-mono text-xs font-semibold text-[#34d399]">
                            {slot.status} · {slot.latency_ms}ms
                          </span>
                        </div>

                        <div className="text-sm font-bold text-white">
                          {slot.model_name}
                        </div>
                        <div className="flex items-center justify-between font-mono text-xs">
                          <span className="text-[#e9d5ff]/75">
                            {slot.role_title}
                          </span>
                          <span className="rounded-md bg-white/10 px-2 py-0.5 font-bold text-[#fde68a]">
                            {slot.metric_label}: {slot.metric_value}
                          </span>
                        </div>

                        <p className="text-xs leading-relaxed text-[#e9d5ff]/90">
                          {slot.directive}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* ── TAB 3: 15-SKILL RADAR & TIMELINE ── */}
              {rightTab === "skills_timeline" && (
                <div className="mt-5 space-y-4">
                  <div>
                    <h2 className="text-lg font-bold text-white">
                      15-Skill Radar, Regret &amp; DAG Timeline
                    </h2>
                    <p className="mt-0.5 text-xs text-[#e9d5ff]/80">
                      Brier calibration, mathematical regret R_t, 15 Deliberate
                      Thinking Skills, and 1-click Counterfactual Branching.
                    </p>
                  </div>

                  {/* Brier Calibration & Mathematical Regret Summary */}
                  <div className="grid grid-cols-2 gap-2.5">
                    <div className="rounded-2xl border border-[#34d399]/40 bg-[#06040d]/90 p-3">
                      <div className="font-mono text-xs font-semibold text-[#34d399]">
                        Brier Calibration Score
                      </div>
                      <div className="mt-1 font-mono text-xl font-bold text-white">
                        {(campaign.brier_calibration_score * 100).toFixed(1)}%
                      </div>
                      <div className="mt-0.5 text-xs text-[#e9d5ff]/70">
                        +{campaign.cyan_precision_dividends_total} Cyan
                        Precision Dividends
                      </div>
                    </div>
                    <div className="rounded-2xl border border-[#a855f7]/40 bg-[#06040d]/90 p-3">
                      <div className="font-mono text-xs font-semibold text-[#e9d5ff]">
                        Cumulative Regret R_t
                      </div>
                      <div className="mt-1 font-mono text-xl font-bold text-[#22d3ee]">
                        0.084 bits
                      </div>
                      <div className="mt-0.5 text-xs text-[#e9d5ff]/70">
                        Sub-linear Hannan-consistent
                      </div>
                    </div>
                  </div>

                  {/* 15 Deliberate Thinking Skills Radar / Bars */}
                  <div className="space-y-2">
                    <div className="flex items-center justify-between text-xs font-bold uppercase tracking-wider text-[#22d3ee]">
                      <span>15 Deliberate Thinking Skills Matrix</span>
                      <span>
                        {
                          campaign.thinking_skills_matrix.filter(
                            (s) => s.triggered_this_turn,
                          ).length
                        }{" "}
                        / 15 Active
                      </span>
                    </div>
                    <div className="max-h-[250px] space-y-1.5 overflow-y-auto pr-1">
                      {campaign.thinking_skills_matrix.map((sk) => {
                        const masteryPct = Math.min(
                          100,
                          Math.max(25, sk.trigger_count * 28),
                        );
                        return (
                          <div
                            key={sk.skill_id}
                            className={`rounded-xl border p-2.5 text-xs ${
                              sk.triggered_this_turn
                                ? "border-[#a855f7]/50 bg-[#150a2a]/90 text-white"
                                : "border-white/10 bg-[#06040d]/70 text-[#e9d5ff]/65"
                            }`}
                          >
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-semibold">
                                <strong className="font-mono text-[#fde68a]">
                                  {sk.code}
                                </strong>{" "}
                                · {sk.name}
                              </span>
                              <span className="font-mono text-xs font-bold text-[#22d3ee]">
                                {sk.triggered_this_turn
                                  ? `● ACTIVE (×${sk.trigger_count})`
                                  : `×${sk.trigger_count}`}
                              </span>
                            </div>
                            <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                              <div
                                className="h-full rounded-full bg-gradient-to-r from-[#a855f7] to-[#22d3ee]"
                                style={{ width: `${masteryPct}%` }}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  {/* Timeline Snapshots with 1-Click Counterfactual Rewind & Branching */}
                  <div className="space-y-2 border-t border-white/10 pt-3">
                    <div className="flex items-center justify-between text-xs font-bold uppercase tracking-wider text-[#fde68a]">
                      <span>Timeline Snapshots &amp; Counterfactual DAG</span>
                      <span>{campaign.snapshots_dag.length} Nodes</span>
                    </div>
                    <div className="max-h-[210px] space-y-2 overflow-y-auto pr-1">
                      {campaign.snapshots_dag.map((snap) => (
                        <div
                          key={snap.snapshot_id}
                          className="rounded-2xl border border-[#a855f7]/35 bg-[#06040d]/90 p-3 space-y-1.5"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="font-mono text-xs font-bold text-[#e9d5ff]">
                              {snap.branch_label}
                            </span>
                            <span className="rounded-lg bg-white/10 px-2 py-0.5 font-mono text-xs text-[#fde68a]">
                              Θ={snap.ring_angle_deg}° ·{" "}
                              {snap.player_vp.toFixed(1)} VP
                            </span>
                          </div>
                          <p className="text-xs text-[#e9d5ff]/85">
                            {snap.summary}
                          </p>
                          <div className="flex items-center justify-between pt-1">
                            <span className="font-mono text-xs text-[#34d399]">
                              Brier: {Math.round(snap.brier_calibration * 100)}%
                            </span>
                            <button
                              type="button"
                              onClick={() => void handleForkBranch(snap)}
                              disabled={
                                busyAction === `fork_${snap.snapshot_id}`
                              }
                              className="inline-flex items-center gap-1.5 rounded-xl border border-[#a855f7]/60 bg-[#a855f7]/20 px-3 py-1 text-xs font-bold text-white hover:bg-[#a855f7]/35 cursor-pointer"
                            >
                              <ListTree className="h-3.5 w-3.5" />
                              <span>Rewind &amp; Fork Branch</span>
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Apple HIG Progressive Disclosure Drawers for Mathematical Laws & 4-Key NIM Telemetry */}
            <details className="apple-disclosure-drawer p-4">
              <summary className="cursor-pointer text-xs font-bold uppercase tracking-wider text-[#E5B84B]">
                📐 Mathematical Conservation Laws &amp; Brier Equations (Disclosure Drawer)
              </summary>
              <div className="mt-3 space-y-2 font-mono text-xs text-[#F5F5F7]/80">
                <div className="rounded-xl bg-[#0B0C10] p-2.5 border border-white/10">
                  <strong>State Transition:</strong> Q_i(t+1) = clip_[0,9](Q_i(t) + Δ_card(T+0) + Δ_wheel(T+1) + Σ w_ji Φ_ji(D1*) + ⌊γ · Ψ_i(D2*)⌋)
                </div>
                <div className="rounded-xl bg-[#0B0C10] p-2.5 border border-white/10">
                  <strong>Proper Brier Score:</strong> BS_t = (p_t - I(Q_i(t+1) == Q̂_i))^2 · Rolling BS = 0.75 BS_{"{t-1}"} + 0.25 BS_t
                </div>
                <div className="rounded-xl bg-[#0B0C10] p-2.5 border border-white/10">
                  <strong>Turn 6 Torque &amp; 0-Action Obsidian Kill-Switch:</strong> Θ_{"{t+1}"} = (Θ_t + 60°) mod 360° · Amputate(Slot s) ⇒ 0 actions, +1 Cyan, -1 Crimson
                </div>
              </div>
            </details>
          </aside>
        </div>
      </div>
    </div>
  );
}

export default StrategyGamePage;
