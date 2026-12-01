import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity,
  ArrowLeft,
  ArrowRight,
  Award,
  CheckCircle2,
  Compass,
  Cpu,
  Dices,
  Eye,
  Flame,
  FlaskConical,
  Gauge,
  HelpCircle,
  Layers,
  Lightbulb,
  ListTree,
  Lock,
  Play,
  Shield,
  Sparkles,
  Target,
  TrendingUp,
  X,
} from "lucide-react";

export type StrategyGameId =
  | "mandala_mandate"
  | "sovereign_clearinghouse"
  | "causal_panopticon"
  | "chronos_reactor";

export interface TutorialBulletCard {
  icon?: string;
  label: string;
  detail: string;
}

export interface TutorialDeckCard {
  card_number?: number;
  step?: number;
  badge?: string;
  headline?: string;
  title?: string;
  subtitle?: string;
  summary?: string;
  svg_variant?: string;
  bullets?: TutorialBulletCard[];
  try_first_move?: string;
  first_move_callout?: string;
  far_transfer_insight?: string;
  mindware_transfer?: string;
}

export interface TutorialGameTabMeta {
  game_id: StrategyGameId;
  roman: string;
  short_title: string;
  full_title: string;
  subtitle: string;
  accent_hex: string;
  nim_key_slot: string;
  nim_model_id: string;
  cognitive_cluster: string;
  cards: TutorialDeckCard[];
}

export interface TutorialDeckModalProps {
  open: boolean;
  initialGameId?: StrategyGameId | string;
  initialCardIndex?: number;
  apiTutorialDeck?: TutorialDeckCard[] | Record<string, TutorialDeckCard[]> | null;
  onClose: () => void;
  onLaunchGame?: (gameId: StrategyGameId) => void;
}

export const STRATEGY_GAMES_TUTORIAL_CATALOG: Record<StrategyGameId, TutorialGameTabMeta> = {
  mandala_mandate: {
    game_id: "mandala_mandate",
    roman: "I",
    short_title: "I. Mandala Mandate",
    full_title: "Mandala of the Shifting Mandate",
    subtitle: "Non-Ergodic 7-Node Spatial & Constitutional Torque Strategy Crucible (5,760 Axiom Worlds)",
    accent_hex: "#c084fc",
    nim_key_slot: "NVIDIA_API_KEY (Slot 1)",
    nim_model_id: "qwen/qwen3.5-397b-a17b",
    cognitive_cluster: "Non-Ergodic Spatial Equilibrium, Level-k Theory of Mind & Constitutional Torque",
    cards: [
      {
        card_number: 1,
        badge: "CARD 1 OF 6 • BOARD GEOMETRY & GOAL",
        headline: "7-Node Planar Mandate Graph & 12 Dynamic Arteries",
        subtitle:
          "Command the central Imperial Citadel (P0 Hexagon) surrounded by 3 Highland Bastions (△ P1, P3, P5) and 3 Alluvial Granaries (□ P2, P4, P6).",
        svg_variant: "mandala_geometry",
        bullets: [
          {
            icon: "compass",
            label: "3 Victory Pillars to Win",
            detail:
              "Reach 3.0 Mandate Victory Pillars at Dominance Checkpoints (every 6 turns) while keeping Brier calibration error below 0.22.",
          },
          {
            icon: "layers",
            label: "4 Isometric Resource Cubes",
            detail:
              "Amber (Logistics Grain), Iron (Military Force), Cyan (Epistemic Probes), and Crimson/Violet (Entropy & Unrest).",
          },
          {
            icon: "activity",
            label: "12 Conductance Arteries w_ij ∈ {+1, 0, -1}",
            detail:
              "6 radial spokes and 6 perimeter ring arteries conduct resources, choke to zero, or invert into parasitic drains.",
          },
        ],
        try_first_move:
          "Click Province P0 (Imperial Citadel) on the 3D tabletop to inspect its 4 cube stocks and connected radial spokes e_0_1..e_0_6.",
        far_transfer_insight:
          "Real-world supply chains, capital networks, and geopolitical alliances fail at choke-point edges rather than node averages — mapping topology first prevents structural blind spots.",
      },
      {
        card_number: 2,
        badge: "CARD 2 OF 6 • 5,760 HIDDEN AXIOM WORLDS",
        headline: "4 Orthogonal Axiom Decks (D1 × D2 × D3 × D4)",
        subtitle:
          "Every campaign samples 1 law from each of 4 orthogonal decks (12 × 10 × 8 × 6 = 5,760 causal worlds) with anti-heuristic counter-seeding.",
        svg_variant: "mandala_axioms",
        bullets: [
          {
            icon: "flask",
            label: "D1 Spatial & D2 Thermodynamic Laws",
            detail:
              "Governs how Amber and Iron flow across triangles vs. squares and when hoarding triggers sumptuary revolts or decay.",
          },
          {
            icon: "shield",
            label: "D3 Conflict & D4 Constitutional Torque",
            detail:
              "Determines coalition formation among Wei/Shu/Wu polyhedra and how the outer 12-segment Constitutional Ring rotates every 6 turns.",
          },
          {
            icon: "eye",
            label: "Active Cyan Probing",
            detail:
              "Spend Cyan cubes via Mode-A/C schematic cards to discriminate between rival causal hypotheses instead of guessing blindly.",
          },
        ],
        try_first_move:
          "Select the 'CYAN_PROBE' schematic card in your hand and target an unprobed radial artery to reveal its hidden conductance law.",
        far_transfer_insight:
          "Memorized playbooks from yesterday's regime become toxic when underlying macro or regulatory laws shift — epistemic probing before capital commitment separates strategists from gamblers.",
      },
      {
        card_number: 3,
        badge: "CARD 3 OF 6 • RIVAL FACTION POLYHEDRA & LEVEL-K",
        headline: "Wei, Shu & Wu Level-k MCTS Adversaries",
        subtitle:
          "Three rival polyhedra (Wei Octahedron, Shu Tetrahedron, Wu Icosahedron) display a visible Top-Face Posture while reasoning at hidden Level-k depth.",
        svg_variant: "mandala_polyhedra",
        bullets: [
          {
            icon: "target",
            label: "Visible Posture vs. Hidden Depth (L1→L4)",
            detail:
              "A faction displaying TRADE or FORTIFY may be setting a Level-3 second-order trap if your frontier node is overextended.",
          },
          {
            icon: "flame",
            label: "Bimodal Hegemony Friction",
            detail:
              "Expanding past 30% hegemony before a Dominance Checkpoint triggers automatic coalition counter-strikes and 32% frontier mass shedding.",
          },
          {
            icon: "cpu",
            label: "Mode-C Polyhedron Pivot",
            detail:
              "Play any schematic card in Mode-C to torque a rival polyhedron's posture or force a premature coalition fracture.",
          },
        ],
        try_first_move:
          "Hover over F_Wei (Octahedron) in the upper-right station to inspect its controlled nodes, hegemony share, and estimated Level-k depth.",
        far_transfer_insight:
          "In competitive markets and negotiations, opponents react to your incentives, not your intentions — modeling second-order Level-k responses prevents walking into obvious traps.",
      },
      {
        card_number: 4,
        badge: "CARD 4 OF 6 • TABLEAU WELDS & ZOMBIE ENGINES",
        headline: "3-Slot Engine Tableau & Constitutional Torque",
        subtitle:
          "Welding cards into your 3 Tableau Slots creates recurring per-turn cube engines — until a 60° Constitutional Ring rotation inverts the law.",
        svg_variant: "mandala_tableau",
        bullets: [
          {
            icon: "layers",
            label: "Mode-B Tableau Weld",
            detail:
              "Lock a schematic card into Slot 1, 2, or 3 to transmute input cubes into high-yield Amber, Iron, or Cyan every turn.",
          },
          {
            icon: "alert",
            label: "Parasitic Zombie Inversion",
            detail:
              "When the Constitutional Mandate Ring rotates at Turn 6/12/18, unadapted engines can invert into Zombie parasites that drain your Citadel.",
          },
          {
            icon: "lock",
            label: "0-Action Obsidian Amputation",
            detail:
              "Pre-registering an Obsidian Falsifier Cube automatically amputates a parasitic Tableau slot for 0 action cost the instant its threshold trips.",
          },
        ],
        try_first_move:
          "Configure your Obsidian Falsifier Cube in the Ex-Ante Tray to watch for Crimson/Violet >= 3 on P0 and auto-amputate Tableau Slot 1.",
        far_transfer_insight:
          "Sunk-cost attachment to legacy business models or legacy codebases destroys organizations — pre-committing an objective kill-switch eliminates emotional hesitation.",
      },
      {
        card_number: 5,
        badge: "CARD 5 OF 6 • THE 3-STEP DELIBERATE TURN LOOP",
        headline: "Ex-Ante Model Lock → Ghost Sim → Turn Commit",
        subtitle:
          "Every turn enforces a rigorous 3-step scientific decision loop designed to eradicate impulsive System-1 clicking.",
        svg_variant: "deliberate_loop",
        bullets: [
          {
            icon: "check",
            label: "Step 1: Lock Ex-Ante Causal Model",
            detail:
              "Select your D1/D2 law hypothesis, predict a rival faction's Level-k target, and place your White Prediction & Obsidian Falsifier cubes.",
          },
          {
            icon: "eye",
            label: "Step 2: Run T+1 / T+2 Ghost Trajectory",
            detail:
              "Preview your schematic card's projected cube deltas and Epoch Wheel (T+0..T+3) cascades overlaid directly on the 3D board.",
          },
          {
            icon: "award",
            label: "Step 3: Commit & Harvest Precision Dividend",
            detail:
              "Exact T+1 predictions earn an Emerald Precision Dividend (+1 Cyan Cube); model fractures trigger a Crimson Diff & Socratic Debrief.",
          },
        ],
        try_first_move:
          "Lock your Ex-Ante hypothesis in the right-hand tray first — notice how the Commit Turn button unlocks only after your falsifier is sealed.",
        far_transfer_insight:
          "Separating ex-ante prediction from ex-post rationalization is the single highest-leverage habit for calibrating judgment under radical uncertainty.",
      },
      {
        card_number: 6,
        badge: "CARD 6 OF 6 • 4-KEY NIM COUNCIL & DAG BRANCHING",
        headline: "Counterfactual DAG Rewind & Parallel NIM Arbiter",
        subtitle:
          "Branch any historical turn non-destructively into a parallel timeline and consult the 4-Key NVIDIA NIM Council.",
        svg_variant: "nim_council_dag",
        bullets: [
          {
            icon: "tree",
            label: "Non-Destructive DAG Time-Branching",
            detail:
              "Click any node in the Snapshot DAG to fork a counterfactual timeline ('What if I had probed D2 instead of fortifying P1?').",
          },
          {
            icon: "gauge",
            label: "7-Axis Cognitive Gradient & 15 Skills",
            detail:
              "Tracks Causal Identification, Calibration Brier Score, Level-k Depth, Sunk-Cost Immunity, and Tail-Risk Sensitivity in real time.",
          },
          {
            icon: "cpu",
            label: "4-Key NVIDIA NIM Parallel Council",
            detail:
              "Dedicated API keys drive Qwen-3.5-397B, DeepSeek-V3.2, Mistral-Large-3-675B, and Nemotron-Ultra-253B with zero rate-limit contention.",
          },
        ],
        try_first_move:
          "Click 'Launch Deliberate Campaign →' below to enter the 3D Mandala Tabletop and lock your Turn 1 Ex-Ante Hypothesis!",
        far_transfer_insight:
          "Treating every strategic surprise as a branchable counterfactual experiment transforms painful losses into permanent epistemic upgrades.",
      },
    ],
  },

  sovereign_clearinghouse: {
    game_id: "sovereign_clearinghouse",
    roman: "II",
    short_title: "II. Sovereign Clearinghouse",
    full_title: "Sovereign Clearinghouse · Liquidity Contagion Crucible",
    subtitle: "3D Balance-Beam Interbank Clearing, Collateral Haircut Cascades & Tail-Risk Stress Testing",
    accent_hex: "#f59e0b",
    nim_key_slot: "NVIDIA_API_KEY_2 (Slot 2)",
    nim_model_id: "deepseek-ai/deepseek-v3.2",
    cognitive_cluster: "Endogenous Liquidity Spirals, Balance-Sheet Contagion & Asymmetric Tail-Risk",
    cards: [
      {
        card_number: 1,
        badge: "CARD 1 OF 6 • CLEARINGHOUSE TOPOLOGY & GOAL",
        headline: "3D Balance Beams, Sovereign Gold & Cobalt Debt Cubes",
        subtitle:
          "Stabilize a 7-institution interbank clearing ring where bilateral repo exposures tilt 3D balance beams toward insolvency.",
        svg_variant: "clearing_balance_beam",
        bullets: [
          {
            icon: "compass",
            label: "Prevent Systemic Cascade Collapse",
            detail:
              "Maintain clearinghouse solvency across 12 liquidity epochs while extracting positive carry and surviving endogenous margin spirals.",
          },
          {
            icon: "layers",
            label: "Sovereign Gold vs. Cobalt Leverage Cubes",
            detail:
              "Gold cubes represent Tier-1 HQLA collateral; Cobalt cubes represent short-term runnable repo liabilities; Cyan cubes measure counterparty audit depth.",
          },
          {
            icon: "activity",
            label: "Non-Linear Haircut Thresholds",
            detail:
              "When any clearing node's leverage ratio crosses its hidden covenant boundary, fire-sale liquidations depress collateral prices across all linked beams.",
          },
        ],
        try_first_move:
          "Inspect the central Sovereign Clearing Node P0 and compare its Tier-1 Gold reserve against the aggregate Cobalt repo liabilities on perimeter banks.",
        far_transfer_insight:
          "Financial crises and operational outages propagate through hidden correlation and collateral feedbacks — liquidity is a system property, not an asset property.",
      },
      {
        card_number: 2,
        badge: "CARD 2 OF 6 • HIDDEN LIQUIDITY & HAIRCUT AXIOMS",
        headline: "Discovering Endogenous Margin & Repo Contagion Laws",
        subtitle:
          "Each clearinghouse campaign operates under hidden collateral elasticity, margin procyclicality, and central-bank lender-of-last-resort axioms.",
        svg_variant: "mandala_axioms",
        bullets: [
          {
            icon: "flask",
            label: "Collateral Elasticity (D1 & D2)",
            detail:
              "Test whether fire-sale liquidations follow linear slippage or convex cliff-edge evaporation when two dealers de-lever simultaneously.",
          },
          {
            icon: "shield",
            label: "Counterparty Hoarding & Run Dynamics (D3)",
            detail:
              "Rival clearing houses (Wei Bancorp, Shu Sovereign Fund, Wu Eurodollar Desk) preemptively pull credit lines when perceived tail-risk rises.",
          },
          {
            icon: "eye",
            label: "Balance-Sheet Stress Probes",
            detail:
              "Deploy Cyan audit probes to uncover off-balance-sheet derivatives and shadow re-hypothecation chains before extending overnight liquidity.",
          },
        ],
        try_first_move:
          "Run a Cyan Audit Probe on the highest-yield perimeter conduit to verify whether its collateral is single-pledged or re-hypothecated 3x.",
        far_transfer_insight:
          "High yield in calm regimes often masks short-volatility tail exposure — auditing the liability structure prevents picking up nickels in front of a steamroller.",
      },
      {
        card_number: 3,
        badge: "CARD 3 OF 6 • PREDATORY DEALER POLYHEDRA",
        headline: "Strategic Liquidity Squeezes & Short-Squeeze Traps",
        subtitle:
          "Rival institutional polyhedra actively hunt crowded positions and trigger predatory margin calls when your liquid buffer thins.",
        svg_variant: "mandala_polyhedra",
        bullets: [
          {
            icon: "target",
            label: "Crowded Trade Detection",
            detail:
              "If your Tableau Welds concentrate in the same carry corridor as Wu or Wei, a coordinated repo recall will force distressed liquidation.",
          },
          {
            icon: "flame",
            label: "Bimodal Systemic Surcharge",
            detail:
              "Capturing >30% of clearing volume triggers G-SIB capital surcharges and regulatory ring-fencing at every 6-turn checkpoint.",
          },
          {
            icon: "cpu",
            label: "DeepSeek-V3.2 Arbitrage Adversary",
            detail:
              "Slot 2 (DeepSeek-V3.2) evaluates multi-step collateral cascades and punishes unhedged maturity mismatches.",
          },
        ],
        try_first_move:
          "Check each rival institution's visible posture (STRIKE = Liquidity Squeeze, FORTIFY = Cash Hoarding) before rolling over short-term funding.",
        far_transfer_insight:
          "In strategic markets, your stop-loss and margin thresholds are another player's target — always size positions so you can never be forced to sell at the bottom.",
      },
      {
        card_number: 4,
        badge: "CARD 4 OF 6 • CARRY ENGINES & STOP-LOSS AMPUTATION",
        headline: "Standing Credit Facilities & Auto-Deleveraging Circuit Breakers",
        subtitle:
          "Weld standing repo facilities into your 3 Tableau slots, guarded by an automatic Obsidian Falsifier circuit breaker.",
        svg_variant: "mandala_tableau",
        bullets: [
          {
            icon: "layers",
            label: "Standing Carry & Clearing Welds",
            detail:
              "Generate steady Sovereign Gold spread income by welding liquidity transformation cards across Granary and Bastion nodes.",
          },
          {
            icon: "alert",
            label: "Regime-Shift Rate Shock",
            detail:
              "Every 6 turns, the Monetary Mandate Ring rotates 60°, repricing funding curves and turning negative-convexity carry trades into Zombie drains.",
          },
          {
            icon: "lock",
            label: "Obsidian Circuit Breaker",
            detail:
              "Bind your Obsidian Falsifier Cube to auto-liquidate a carry slot the moment systemic Cobalt stress breaches your pre-committed threshold.",
          },
        ],
        try_first_move:
          "Set your Obsidian Falsifier Cube to trigger if Cobalt stress on P2 or P4 reaches 3 cubes, protecting your Tier-1 Gold core.",
        far_transfer_insight:
          "Pre-committed risk limits executed automatically during market turmoil outperform discretionary committee debates every single time.",
      },
      {
        card_number: 5,
        badge: "CARD 5 OF 6 • EX-ANTE STRESS HYPOTHESIS LOOP",
        headline: "Predict Liquidity Flows → Ghost Stress-Test → Commit",
        subtitle:
          "Lock your ex-ante clearing balance prediction, run the T+1/T+2 Ghost Stress Simulator, and harvest calibration dividends.",
        svg_variant: "deliberate_loop",
        bullets: [
          {
            icon: "check",
            label: "Step 1: Seal Balance-Sheet Hypothesis",
            detail:
              "Commit your forecast of net Gold/Cobalt clearing flows and rival dealer withdrawal vectors in the Ex-Ante Tray.",
          },
          {
            icon: "eye",
            label: "Step 2: Ghost Contagion Simulation",
            detail:
              "Inspect the translucent T+1 and T+2 vector arrows showing how a single node's haircut ripples across the 12 clearing arteries.",
          },
          {
            icon: "award",
            label: "Step 3: Brier-Calibrated Dividend",
            detail:
              "Accurate stress predictions earn +1 Cyan Audit Cube and elevate your Tail-Risk Sensitivity & Calibration scores.",
          },
        ],
        try_first_move:
          "Use the Ghost Simulator to compare a defensive Gold injection on P0 against an aggressive artery severance on e_0_2.",
        far_transfer_insight:
          "Running pre-mortems and reverse stress-tests before deploying capital builds institutional antifragility.",
      },
      {
        card_number: 6,
        badge: "CARD 6 OF 6 • COUNTERFACTUAL CRISIS REPLAY",
        headline: "Branch Crisis Timelines & DeepSeek-V3.2 Forensic Audit",
        subtitle:
          "Rewind any liquidity shock in the Snapshot DAG to test alternative central-bank interventions and compare outcomes.",
        svg_variant: "nim_council_dag",
        bullets: [
          {
            icon: "tree",
            label: "Counterfactual Policy Forking",
            detail:
              "Fork the campaign at Turn 5 (right before a Checkpoint Torque) to test whether ring-fencing or liquidity injection saves more pillars.",
          },
          {
            icon: "gauge",
            label: "15 Deliberate Skills Telemetry",
            detail:
              "Measures Endogenous Risk Modeling, Kelly/Tail-Risk Sizing, Zero-Action Falsification, and Second-Order Game Theory.",
          },
          {
            icon: "cpu",
            label: "DeepSeek-V3.2 Quantitative Debrief",
            detail:
              "Receive razor-sharp quantitative post-mortems isolating the exact collateral link where your ex-ante model diverged from reality.",
          },
        ],
        try_first_move:
          "Click 'Launch Deliberate Campaign →' to open Sovereign Clearinghouse mode on the 3D Strategy Tabletop!",
        far_transfer_insight:
          "Post-crisis counterfactual replay turns near-misses into structural risk rules rather than false relief.",
      },
    ],
  },

  causal_panopticon: {
    game_id: "causal_panopticon",
    roman: "III",
    short_title: "III. Causal Panopticon",
    full_title: "Causal Panopticon · Pearl do(X) & Confounder Crucible",
    subtitle: "Bayesian DAG Surgery, Simpson's Paradox Traps, Backdoor Blocking & Instrumental Variables",
    accent_hex: "#22d3ee",
    nim_key_slot: "NVIDIA_API_KEY_3 (Slot 3)",
    nim_model_id: "mistralai/mistral-large-3-675b-instruct-2512",
    cognitive_cluster: "Judea Pearl Ladder of Causation, do(X) Surgical Clamps & Confounder De-Biasing",
    cards: [
      {
        card_number: 1,
        badge: "CARD 1 OF 6 • CAUSAL DAG GEOMETRY & GOAL",
        headline: "Observational Correlation vs. Surgical do(X) Intervention",
        subtitle:
          "Navigate a 7-node structural causal network where latent confounders make naive observational correlations fatally misleading.",
        svg_variant: "causal_dag_clamp",
        bullets: [
          {
            icon: "compass",
            label: "Climb Pearl's 3-Rung Ladder",
            detail:
              "Ascend from Rung 1 Seeing P(Y|X) to Rung 2 Doing P(Y|do(X)) and Rung 3 Counterfactuals P(Y_x|X',Y') across 5,760 structural worlds.",
          },
          {
            icon: "layers",
            label: "Forks, Colliders & Backdoor Paths",
            detail:
              "Identify whether a node is a Fork confounder (X ← Z → Y), a Mediator chain (X → M → Y), or a dangerous Collider (X → C ← Y).",
          },
          {
            icon: "activity",
            label: "Surgical Edge Clamping",
            detail:
              "Applying a do(X = x) clamp severs incoming parent edges into X, isolating true causal transmission from spurious backdoor correlation.",
          },
        ],
        try_first_move:
          "Inspect the 3 radial spokes entering P0 to spot whether correlation between P1 and P2 is driven by a shared upstream confounder.",
        far_transfer_insight:
          "In medicine, policy, and product analytics, acting on observational correlation without blocking backdoor confounders often reverses the intended outcome.",
      },
      {
        card_number: 2,
        badge: "CARD 2 OF 6 • SIMPSON'S PARADOX & COLLIDER BIAS",
        headline: "Unmasking Hidden Structural Equation Laws (D1–D4)",
        subtitle:
          "Anti-heuristic counter-seeding deliberately embeds Simpson's Paradox and Berkson's Collider traps into the board's flow laws.",
        svg_variant: "mandala_axioms",
        bullets: [
          {
            icon: "flask",
            label: "Simpson's Paradox Reversals",
            detail:
              "An action that boosts Amber in aggregate across the board may simultaneously degrade Amber inside every individual terrain stratum (△ vs. □).",
          },
          {
            icon: "shield",
            label: "Collider Conditioning Trap",
            detail:
              "Conditioning on or locking a common-effect Collider node opens a spurious non-causal path between previously independent rival factions.",
          },
          {
            icon: "eye",
            label: "Cyan d-Separation Probes",
            detail:
              "Use Cyan probes to test conditional independence and verify which minimal adjustment set satisfies Pearl's Backdoor Criterion.",
          },
        ],
        try_first_move:
          "Deploy a Cyan Probe on a perimeter edge before welding a Tableau card to confirm whether the observed surge is direct or confounded.",
        far_transfer_insight:
          "Conditioning on survivorship or selection filters (Collider Bias) creates illusory negative correlations among talent, risk, and performance.",
      },
      {
        card_number: 3,
        badge: "CARD 3 OF 6 • ADVERSARIAL SPOOFING & GOODHART'S LAW",
        headline: "When Rival Agents Game Your Observational Metrics",
        subtitle:
          "Wei, Shu, and Wu polyhedra exploit Goodhart's Law — inflating proxy indicators while hollowing out your true structural mandate.",
        svg_variant: "mandala_polyhedra",
        bullets: [
          {
            icon: "target",
            label: "Goodhart Proxy Spoofing",
            detail:
              "Once you target a purely correlational proxy node, Level-3 adversaries pump decoy cubes into that node to bait your resources.",
          },
          {
            icon: "flame",
            label: "Campbell's Law Torque",
            detail:
              "Every 6 turns, any metric used for Hegemony scoring undergoes structural torque — only invariant causal mechanisms survive.",
          },
          {
            icon: "cpu",
            label: "Mistral-Large-3 Epistemic Arbiter",
            detail:
              "Slot 3 (Mistral-Large-3-675B) audits whether your justification distinguishes structural invariance from curve-fitted coincidence.",
          },
        ],
        try_first_move:
          "Compare a rival faction's visible Top-Face Posture against its actual cube transfers over the last 2 turns to detect proxy spoofing.",
        far_transfer_insight:
          "Any observational KPI that becomes a high-stakes target will be gamed by intelligent agents unless anchored to a causal invariant.",
      },
      {
        card_number: 4,
        badge: "CARD 4 OF 6 • SURGICAL CLAMPS & FALSIFIER GUARDS",
        headline: "Welding Structural Instruments & Falsification Triggers",
        subtitle:
          "Use your 3 Tableau slots as natural experiments and instrumental variable clamps, protected by an Obsidian Falsifier.",
        svg_variant: "causal_dag_clamp",
        bullets: [
          {
            icon: "layers",
            label: "Instrumental Variable Welds",
            detail:
              "Weld an exogenous shock card into an upstream Bastion to identify downstream causal elasticity cleanly.",
          },
          {
            icon: "alert",
            label: "Spurious Engine Collapse",
            detail:
              "Engines built on confounded correlations turn into parasitic Zombie drains as soon as the Constitutional Ring rotates.",
          },
          {
            icon: "lock",
            label: "Popperian Falsifier Cube",
            detail:
              "Specify the exact counterfactual observation that would refute your causal graph and auto-amputate the welded mechanism.",
          },
        ],
        try_first_move:
          "Place your White Prediction Cube on the downstream effect node of a clamped artery to test your structural equation forecast.",
        far_transfer_insight:
          "A strategic thesis without a pre-stated, observable falsifier is not a causal model — it is unfalsifiable ideology.",
      },
      {
        card_number: 5,
        badge: "CARD 5 OF 6 • RUNG-2 INTERVENTION TURN LOOP",
        headline: "Hypothesize DAG → Simulate do(X) Ghost → Commit",
        subtitle:
          "Lock your structural causal hypothesis, preview the do(X) Ghost trajectory, and earn Emerald Precision Dividends.",
        svg_variant: "deliberate_loop",
        bullets: [
          {
            icon: "check",
            label: "Step 1: Lock Structural DAG Hypothesis",
            detail:
              "Commit your identification of the active D1 spatial and D2 thermodynamic causal mechanisms in the Ex-Ante Tray.",
          },
          {
            icon: "eye",
            label: "Step 2: Preview Surgical Ghost Delta",
            detail:
              "Observe how clamping an edge or welding a card alters T+1 and T+2 flows compared to passive observational drift.",
          },
          {
            icon: "award",
            label: "Step 3: Harvest Epistemic Dividend",
            detail:
              "Validated causal interventions award +1 Cyan Probe Cube and sharpen your 7-Axis Causal Identification score.",
          },
        ],
        try_first_move:
          "Toggle the Ghost Simulator between Mode-A (Tactical Clamp) and Mode-B (Structural Weld) to see how incoming parent edges behave.",
        far_transfer_insight:
          "Controlled small-scale interventions (do-calculus experiments) resolve in 2 turns what passive observation cannot untangle in 20.",
      },
      {
        card_number: 6,
        badge: "CARD 6 OF 6 • RUNG-3 COUNTERFACTUAL DAG FORKING",
        headline: "Exact Counterfactual Twin-World Experiments",
        subtitle:
          "Use the Snapshot DAG to run true Rung-3 counterfactuals under identical exogenous noise seeds.",
        svg_variant: "nim_council_dag",
        bullets: [
          {
            icon: "tree",
            label: "Twin-World Structural Replay",
            detail:
              "Branch from any historical snapshot with the exact same world_seed_hash to measure the pure causal treatment effect of an alternative move.",
          },
          {
            icon: "gauge",
            label: "Brier & Causal Gradient Telemetry",
            detail:
              "Track your progression from Rung-1 Associative Guessing to Rung-3 Structural Mastery across all 15 deliberate thinking skills.",
          },
          {
            icon: "cpu",
            label: "4-Key NIM Causal Synthesis",
            detail:
              "Mistral-Large-3 and Nemotron-Ultra-253B contrast your twin branches to extract a portable Transfer Law.",
          },
        ],
        try_first_move:
          "Click 'Launch Deliberate Campaign →' to enter the Causal Panopticon crucible and execute your first surgical do(X) intervention!",
        far_transfer_insight:
          "Holding exogenous randomness fixed while varying a single decision variable is the gold standard of causal learning.",
      },
    ],
  },

  chronos_reactor: {
    game_id: "chronos_reactor",
    roman: "IV",
    short_title: "IV. Chronos Reactor",
    full_title: "Chronos Reactor · Delayed Feedback & Phase-Lag Crucible",
    subtitle: "T+0..T+3 Delay Tubes, PID Over-Correction Oscillations & Non-Stationary Regime Torque",
    accent_hex: "#34d399",
    nim_key_slot: "NVIDIA_API_KEY_4 (Slot 4)",
    nim_model_id: "nvidia/llama-3.1-nemotron-ultra-253b-v1",
    cognitive_cluster: "System Dynamics Phase Lag, Bullwhip Oscillation Damping & Multi-Horizon Control",
    cards: [
      {
        card_number: 1,
        badge: "CARD 1 OF 6 • DELAY TUBES & REACTOR TOPOLOGY",
        headline: "4-Horizon Rotating Epoch Wheel (T+0 → T+1 → T+2 → T+3)",
        subtitle:
          "Every action injects payloads across 4 time horizons simultaneously — today's emergency fix becomes Turn T+3's catastrophic overshoot.",
        svg_variant: "chronos_delay_wave",
        bullets: [
          {
            icon: "compass",
            label: "Dampen Resonance & Hold Equilibrium",
            detail:
              "Keep the 7 reactor provinces within safe thermal and logistical bounds across 12–84 turns while harvesting 3.0 Mandate Pillars.",
          },
          {
            icon: "layers",
            label: "Delayed Pipeline Payloads",
            detail:
              "Schematic cards deliver immediate T+0 impulses alongside delayed T+1, T+2, and T+3 tokens queued on the rotating Epoch Wheel.",
          },
          {
            icon: "activity",
            label: "Phase-Lag Bullwhip Trap",
            detail:
              "Reacting to current node deficits without accounting for in-transit T+1/T+2 tokens causes violent oscillatory blowups.",
          },
        ],
        try_first_move:
          "Inspect the 4-Slot Epoch Wheel strip above the board to see which delayed tokens are already queued to land at T+1, T+2, and T+3.",
        far_transfer_insight:
          "In macroeconomics, supply chains, and engineering control systems, ignoring pipeline delay turns well-intentioned interventions into bullwhip oscillations.",
      },
      {
        card_number: 2,
        badge: "CARD 2 OF 6 • NON-LINEAR THERMODYNAMIC & DECAY LAWS",
        headline: "Half-Life Decay, Thermal Runaway & Capacitive Storage",
        subtitle:
          "Hidden D2 thermodynamic axioms govern how queued cubes decay, compound, or trigger phase transitions when capacity saturates.",
        svg_variant: "mandala_axioms",
        bullets: [
          {
            icon: "flask",
            label: "Radioactive Half-Life vs. Catalytic Surge",
            detail:
              "Determine whether unspent Amber decays by 50% above threshold or catalyzes Iron synthesis when paired with Cyan coolant.",
          },
          {
            icon: "shield",
            label: "6-Turn Constitutional Phase Torque",
            detail:
              "Every 6 turns, the Epoch Wheel's torque angle shifts 60°, altering phase-lag resonant frequencies across the 12 arteries.",
          },
          {
            icon: "eye",
            label: "Lead-Indicator Cyan Probes",
            detail:
              "Place Cyan probes on upstream transmission arteries to read rate-of-change (derivative) signals before node stocks overflow.",
          },
        ],
        try_first_move:
          "Compare the temporal footprint (T+0, T+1, T+2, T+3 badges) across your 5 hand cards before selecting a reactor stabilization move.",
        far_transfer_insight:
          "Steering a delayed system by looking only at current stock levels (proportional control) guarantees overshoot; you must steer by the derivative and pipeline integral.",
      },
      {
        card_number: 3,
        badge: "CARD 3 OF 6 • PARASITIC HARMONIC ADVERSARIES",
        headline: "Rival Polyhedra Injecting Destructive Resonance",
        subtitle:
          "Wei, Shu, and Wu adversaries time their strikes to coincide with your T+2/T+3 Epoch Wheel troughs.",
        svg_variant: "mandala_polyhedra",
        bullets: [
          {
            icon: "target",
            label: "Phase-Locked Rival Strikes",
            detail:
              "Level-3 and Level-4 adversaries compute when your delayed T+2 recoil leaves a Highland Bastion temporarily depleted.",
          },
          {
            icon: "flame",
            label: "Overextension Thermal Shedding",
            detail:
              "Holding >30% hegemony at a Dominance Checkpoint sheds 32% frontier mass while locking in +1.0 permanent Mandate Pillar.",
          },
          {
            icon: "cpu",
            label: "Nemotron-Ultra-253B Control Arbiter",
            detail:
              "Slot 4 (Llama-3.1-Nemotron-Ultra-253B) audits your multi-horizon damping ratio and flags impulsive over-steering.",
          },
        ],
        try_first_move:
          "Check the T+2 slot on the Epoch Wheel alongside F_Wu's target node to see if a delayed recoil aligns with an enemy STRIKE posture.",
        far_transfer_insight:
          "Competitors attack during your transition windows and capital expenditure lags — staggering commitments prevents synchronized vulnerability.",
      },
      {
        card_number: 4,
        badge: "CARD 4 OF 6 • PID DAMPING WELDS & THERMAL SCRAM",
        headline: "Counter-Phase Tableau Welds & Obsidian SCRAM Trips",
        subtitle:
          "Weld counter-phase damping cards into your Tableau and wire an automatic 0-action Obsidian SCRAM trip.",
        svg_variant: "chronos_delay_wave",
        bullets: [
          {
            icon: "layers",
            label: "Counter-Phase Damping Engines",
            detail:
              "Pair a T+0 extraction weld with a T+2 replenishment card to flatten oscillation waves across the central Citadel.",
          },
          {
            icon: "alert",
            label: "Zombie Positive-Feedback Loops",
            detail:
              "After a 60° Axiom Torque rotation, a stabilizing negative-feedback weld can flip sign into a runaway positive-feedback Zombie loop.",
          },
          {
            icon: "lock",
            label: "0-Action Obsidian SCRAM Cube",
            detail:
              "Pre-arm your Obsidian Falsifier Cube to SCRAM (amputate) any runaway Tableau slot the instant Crimson entropy reaches threshold.",
          },
        ],
        try_first_move:
          "Bind your Obsidian Falsifier Cube to P0 Crimson >= 3 → Amputate Slot 2 so a positive-feedback loop can never melt down your Citadel.",
        far_transfer_insight:
          "Every high-leverage automated system requires a hardware-level SCRAM trip independent of the primary control loop.",
      },
      {
        card_number: 5,
        badge: "CARD 5 OF 6 • MULTI-HORIZON GHOST WAVE LOOP",
        headline: "Forecast T+1..T+3 Wave → Ghost Sim → Commit",
        subtitle:
          "Lock your multi-horizon forecast, inspect the T+1/T+2 Ghost Overlay, and harvest Emerald Precision Dividends.",
        svg_variant: "deliberate_loop",
        bullets: [
          {
            icon: "check",
            label: "Step 1: Lock Pipeline Forecast",
            detail:
              "Account for both your new card's T+0/T+1 payload and existing Epoch Wheel tokens when setting your White Prediction Cube.",
          },
          {
            icon: "eye",
            label: "Step 2: Inspect T+1 & T+2 Ghost Vectors",
            detail:
              "Verify on the 3D board that net node stocks remain below sumptuary revolt and capacity overflow ceilings at both T+1 and T+2.",
          },
          {
            icon: "award",
            label: "Step 3: Precision Dividend & Debrief",
            detail:
              "Exact T+1 stock predictions award +1 Cyan Cube; prediction errors highlight whether you missed an Epoch token or an Axiom law.",
          },
        ],
        try_first_move:
          "Click 'Simulate Ghost Trajectory' before committing to see the combined effect of your card and the rotating Epoch Wheel.",
        far_transfer_insight:
          "Explicitly summing in-flight pipeline commitments before adding new orders eliminates 80% of self-inflicted boom-bust cycles.",
      },
      {
        card_number: 6,
        badge: "CARD 6 OF 6 • TEMPORAL DAG BRANCHING & TELEMETRY",
        headline: "Compare Damping Policies Across Branching Timelines",
        subtitle:
          "Fork any turn in the Snapshot DAG to compare aggressive impulse control against patient counter-phase damping.",
        svg_variant: "nim_council_dag",
        bullets: [
          {
            icon: "tree",
            label: "Multi-Horizon Timeline Forking",
            detail:
              "Rewind 3 turns before an oscillation spike and test whether early micro-damping outperforms late emergency intervention.",
          },
          {
            icon: "gauge",
            label: "7-Axis Cognitive Gradient",
            detail:
              "Quantifies Temporal Horizon Depth, Phase-Lag Compensation, Brier Calibration, and Sunk-Cost Immunity.",
          },
          {
            icon: "cpu",
            label: "4-Key NIM Council Synthesis",
            detail:
              "All 4 NVIDIA NIM keys collaborate to benchmark your control policy against optimal information-set MCTS trajectories.",
          },
        ],
        try_first_move:
          "Click 'Launch Deliberate Campaign →' to enter the Chronos Reactor crucible and master multi-horizon phase-lag strategy!",
        far_transfer_insight:
          "Small, early counter-phase adjustments cost a fraction of late emergency bailouts — patience plus pipeline visibility is the essence of grand strategy.",
      },
    ],
  },
};

export const STRATEGY_GAME_LIST: TutorialGameTabMeta[] = [
  STRATEGY_GAMES_TUTORIAL_CATALOG.mandala_mandate,
  STRATEGY_GAMES_TUTORIAL_CATALOG.sovereign_clearinghouse,
  STRATEGY_GAMES_TUTORIAL_CATALOG.causal_panopticon,
  STRATEGY_GAMES_TUTORIAL_CATALOG.chronos_reactor,
];

export function normalizeStrategyGameId(raw?: string | null): StrategyGameId {
  const cleaned = (raw || "").trim().toLowerCase();
  if (cleaned === "sovereign_clearinghouse" || cleaned === "clearinghouse" || cleaned === "game2") {
    return "sovereign_clearinghouse";
  }
  if (cleaned === "causal_panopticon" || cleaned === "panopticon" || cleaned === "game3") {
    return "causal_panopticon";
  }
  if (cleaned === "chronos_reactor" || cleaned === "chronos" || cleaned === "game4") {
    return "chronos_reactor";
  }
  return "mandala_mandate";
}

function renderBulletIcon(iconKey?: string) {
  switch ((iconKey || "").toLowerCase()) {
    case "compass":
      return <Compass className="h-4 w-4 text-[#c084fc]" />;
    case "layers":
      return <Layers className="h-4 w-4 text-[#f59e0b]" />;
    case "activity":
      return <Activity className="h-4 w-4 text-[#22d3ee]" />;
    case "flask":
      return <FlaskConical className="h-4 w-4 text-[#c084fc]" />;
    case "shield":
      return <Shield className="h-4 w-4 text-[#f59e0b]" />;
    case "eye":
      return <Eye className="h-4 w-4 text-[#22d3ee]" />;
    case "target":
      return <Target className="h-4 w-4 text-[#fb7185]" />;
    case "flame":
      return <Flame className="h-4 w-4 text-[#f59e0b]" />;
    case "cpu":
      return <Cpu className="h-4 w-4 text-[#22d3ee]" />;
    case "alert":
      return <Flame className="h-4 w-4 text-[#fb7185]" />;
    case "lock":
      return <Lock className="h-4 w-4 text-[#c084fc]" />;
    case "check":
      return <CheckCircle2 className="h-4 w-4 text-[#34d399]" />;
    case "award":
      return <Award className="h-4 w-4 text-[#f59e0b]" />;
    case "tree":
      return <ListTree className="h-4 w-4 text-[#c084fc]" />;
    case "gauge":
      return <Gauge className="h-4 w-4 text-[#34d399]" />;
    default:
      return <Sparkles className="h-4 w-4 text-[#c084fc]" />;
  }
}

function TutorialHeroSvg({
  variant,
  cardIndex,
  accentHex,
}: {
  variant: string;
  cardIndex: number;
  accentHex: string;
}) {
  // Determine visual archetype from variant or cardIndex (0..5)
  const effectiveVariant =
    variant ||
    [
      "mandala_geometry",
      "mandala_axioms",
      "mandala_polyhedra",
      "mandala_tableau",
      "deliberate_loop",
      "nim_council_dag",
    ][cardIndex % 6];

  return (
    <div className="relative h-[230px] w-full overflow-hidden rounded-2xl border border-[#c084fc]/30 bg-gradient-to-b from-[#150a2a]/90 via-[#0d071e]/95 to-[#06040d]/95 shadow-inner">
      <svg
        viewBox="0 0 780 230"
        className="h-full w-full select-none"
        role="img"
        aria-label={`Interactive 3D tutorial illustration ${cardIndex + 1}`}
      >
        <defs>
          <radialGradient id="tutAuraPurple" cx="50%" cy="45%" r="55%">
            <stop offset="0%" stopColor={accentHex} stopOpacity="0.28" />
            <stop offset="60%" stopColor="#a855f7" stopOpacity="0.08" />
            <stop offset="100%" stopColor="#06040d" stopOpacity="0" />
          </radialGradient>
          <linearGradient id="tutGoldCube" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#fde68a" />
            <stop offset="50%" stopColor="#f59e0b" />
            <stop offset="100%" stopColor="#b45309" />
          </linearGradient>
          <linearGradient id="tutCyanCube" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#a5f3fc" />
            <stop offset="50%" stopColor="#22d3ee" />
            <stop offset="100%" stopColor="#0e7490" />
          </linearGradient>
          <linearGradient id="tutAmethystCube" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#f3e8ff" />
            <stop offset="50%" stopColor="#c084fc" />
            <stop offset="100%" stopColor="#6b21a8" />
          </linearGradient>
        </defs>

        {/* Background Nebula Glow & Perspective Grid */}
        <rect width="780" height="230" fill="url(#tutAuraPurple)" />
        <g stroke="rgba(192,132,252,0.12)" strokeWidth="1">
          <line x1="60" y1="195" x2="720" y2="195" />
          <line x1="110" y1="160" x2="670" y2="160" />
          <line x1="160" y1="128" x2="620" y2="128" />
          <line x1="240" y1="128" x2="150" y2="195" />
          <line x1="390" y1="115" x2="390" y2="195" />
          <line x1="540" y1="128" x2="630" y2="195" />
        </g>

        {effectiveVariant === "clearing_balance_beam" ? (
          <g>
            {/* 3D Fulcrum & Tilting Liquidity Balance Beam */}
            <polygon
              points="390,128 362,192 418,192"
              fill="rgba(168,85,247,0.28)"
              stroke="#c084fc"
              strokeWidth="2"
            />
            <g transform="rotate(-7 390 128)">
              <rect
                x="145"
                y="120"
                width="490"
                height="10"
                rx="5"
                fill="url(#tutAmethystCube)"
                stroke="#f3e8ff"
                strokeWidth="1.2"
              />
              {/* Left Pan: Sovereign Gold HQLA Cubes */}
              <g className="animate-floating-cube" transform="translate(185, 72)">
                <polygon points="0,12 20,0 40,12 20,24" fill="#fde68a" />
                <polygon points="0,12 20,24 20,46 0,34" fill="#f59e0b" />
                <polygon points="40,12 20,24 20,46 40,34" fill="#b45309" />
                <text x="20" y="-8" textAnchor="middle" fill="#fde68a" fontSize="11" fontWeight="700">
                  TIER-1 GOLD HQLA (+4)
                </text>
              </g>
              {/* Right Pan: Cobalt Repo Liabilities & Haircut Stress */}
              <g className="animate-floating-cube" transform="translate(545, 68)">
                <polygon points="0,12 20,0 40,12 20,24" fill="#93c5fd" />
                <polygon points="0,12 20,24 20,46 0,34" fill="#3b82f6" />
                <polygon points="40,12 20,24 20,46 40,34" fill="#1d4ed8" />
                <text x="20" y="-8" textAnchor="middle" fill="#93c5fd" fontSize="11" fontWeight="700">
                  COBALT REPO DEBT (3.2x)
                </text>
              </g>
            </g>
            {/* Contagion Conduit Pulse */}
            <path
              d="M 225 110 Q 390 45 555 95"
              fill="none"
              stroke="#22d3ee"
              strokeWidth="2.5"
              className="animate-conduit-pulse"
            />
            <rect
              x="275"
              y="26"
              width="230"
              height="28"
              rx="14"
              fill="rgba(13,7,30,0.9)"
              stroke="#f59e0b"
              strokeWidth="1.4"
            />
            <text x="390" y="44" textAnchor="middle" fill="#fde68a" fontSize="11.5" fontWeight="700">
              HAIRCUT SPIRAL MONITOR • w_ij = +1
            </text>
          </g>
        ) : effectiveVariant === "causal_dag_clamp" ? (
          <g>
            {/* Bayesian DAG Fork Confounder Z -> X and Z -> Y with Pearl do(X) Surgical Clamp */}
            <path
              d="M 390 56 L 210 148"
              stroke="#fb7185"
              strokeWidth="2.5"
              strokeDasharray="6 5"
            />
            {/* Surgical Clamp Scissor Symbol severing Z -> X */}
            <circle cx="295" cy="104" r="16" fill="#0d071e" stroke="#fb7185" strokeWidth="2" />
            <text x="295" y="108" textAnchor="middle" fill="#fda4af" fontSize="11" fontWeight="800">
              ✂
            </text>
            <path
              d="M 390 56 L 570 148"
              stroke="#c084fc"
              strokeWidth="2.5"
              className="animate-conduit-pulse"
            />
            <path
              d="M 245 154 L 535 154"
              stroke="#22d3ee"
              strokeWidth="3.2"
              className="animate-conduit-pulse"
            />

            {/* Confounder Node Z */}
            <g transform="translate(390, 48)">
              <polygon
                points="0,-24 24,0 0,24 -24,0"
                fill="rgba(168,85,247,0.3)"
                stroke="#c084fc"
                strokeWidth="2"
              />
              <text x="0" y="4" textAnchor="middle" fill="#faf5ff" fontSize="11" fontWeight="700">
                Z
              </text>
              <text x="0" y="-30" textAnchor="middle" fill="#e9d5ff" fontSize="11" fontWeight="700">
                LATENT CONFOUNDER (FORK)
              </text>
            </g>

            {/* Clamped Node do(X) */}
            <g transform="translate(205, 154)">
              <rect
                x="-48"
                y="-24"
                width="96"
                height="48"
                rx="12"
                fill="rgba(34,211,238,0.22)"
                stroke="#22d3ee"
                strokeWidth="2.2"
              />
              <text x="0" y="-2" textAnchor="middle" fill="#67e8f9" fontSize="12" fontWeight="800">
                do(X = x₀)
              </text>
              <text x="0" y="14" textAnchor="middle" fill="#ecfeff" fontSize="10" fontWeight="600">
                SURGICAL CLAMP
              </text>
            </g>

            {/* Target Outcome Node Y */}
            <g transform="translate(575, 154)">
              <rect
                x="-48"
                y="-24"
                width="96"
                height="48"
                rx="12"
                fill="rgba(52,211,153,0.22)"
                stroke="#34d399"
                strokeWidth="2.2"
              />
              <text x="0" y="-2" textAnchor="middle" fill="#6ee7b7" fontSize="12" fontWeight="800">
                P(Y | do(X))
              </text>
              <text x="0" y="14" textAnchor="middle" fill="#ecfdf5" fontSize="10" fontWeight="600">
                TRUE CAUSAL LIFT
              </text>
            </g>
          </g>
        ) : effectiveVariant === "chronos_delay_wave" ? (
          <g>
            {/* 4-Horizon Delay Tubes (T+0, T+1, T+2, T+3) & Damped Sine Seismograph */}
            {[
              { x: 145, label: "T+0 IMPULSE", val: "+2 AMBER", color: "#f59e0b" },
              { x: 308, label: "T+1 PIPELINE", val: "+1 CYAN", color: "#22d3ee" },
              { x: 472, label: "T+2 RECOIL", val: "-1 IRON", color: "#c084fc" },
              { x: 635, label: "T+3 TORQUE", val: "60° SHIFT", color: "#34d399" },
            ].map((slot, i) => (
              <g key={slot.label} transform={`translate(${slot.x}, 54)`}>
                <rect
                  x="-64"
                  y="-24"
                  width="128"
                  height="48"
                  rx="12"
                  fill="rgba(21,10,42,0.88)"
                  stroke={slot.color}
                  strokeWidth="1.8"
                />
                <text x="0" y="-4" textAnchor="middle" fill={slot.color} fontSize="10.5" fontWeight="800">
                  {slot.label}
                </text>
                <text x="0" y="13" textAnchor="middle" fill="#faf5ff" fontSize="11.5" fontWeight="700">
                  {slot.val}
                </text>
                {i < 3 && (
                  <line
                    x1="66"
                    y1="0"
                    x2="96"
                    y2="0"
                    stroke={slot.color}
                    strokeWidth="2"
                    className="animate-conduit-pulse"
                  />
                )}
              </g>
            ))}

            {/* Undamped Crimson Oscillation vs. Damped Emerald Trajectory */}
            <path
              d="M 90 162 Q 165 92, 240 162 T 390 162 T 540 162 T 690 162"
              fill="none"
              stroke="rgba(251,113,133,0.55)"
              strokeWidth="2.2"
              strokeDasharray="5 5"
            />
            <path
              d="M 90 162 Q 165 118, 240 162 Q 315 182, 390 162 Q 465 154, 540 162 L 690 162"
              fill="none"
              stroke="#34d399"
              strokeWidth="3.2"
              className="animate-conduit-pulse"
            />
            <text x="390" y="212" textAnchor="middle" fill="#6ee7b7" fontSize="11.5" fontWeight="700">
              SOLID EMERALD: COUNTER-PHASE PID DAMPING • DASHED CRIMSON: NAIVE BULLWHIP OVERSHOOT
            </text>
          </g>
        ) : effectiveVariant === "mandala_axioms" ? (
          <g>
            {/* 4 Orthogonal Axiom Deck Pillars (12 x 10 x 8 x 6 = 5,760 Worlds) */}
            {[
              { x: 140, code: "DECK D1", count: "12 LAWS", sub: "Spatial Conductance", color: "#c084fc" },
              { x: 306, code: "DECK D2", count: "10 LAWS", sub: "Cube Thermodynamics", color: "#f59e0b" },
              { x: 472, code: "DECK D3", count: "8 LAWS", sub: "Coalition & Friction", color: "#22d3ee" },
              { x: 638, code: "DECK D4", count: "6 LAWS", sub: "Mandate Torque", color: "#34d399" },
            ].map((d) => (
              <g key={d.code} transform={`translate(${d.x}, 102)`} className="animate-floating-cube">
                <rect
                  x="-66"
                  y="-58"
                  width="132"
                  height="112"
                  rx="16"
                  fill="rgba(21,10,42,0.9)"
                  stroke={d.color}
                  strokeWidth="2"
                />
                <text x="0" y="-30" textAnchor="middle" fill={d.color} fontSize="11" fontWeight="800">
                  {d.code}
                </text>
                <text x="0" y="-4" textAnchor="middle" fill="#faf5ff" fontSize="16" fontWeight="800">
                  {d.count}
                </text>
                <text x="0" y="18" textAnchor="middle" fill="rgba(245,240,255,0.75)" fontSize="10.5" fontWeight="600">
                  {d.sub}
                </text>
                <rect
                  x="-44"
                  y="28"
                  width="88"
                  height="16"
                  rx="8"
                  fill="rgba(168,85,247,0.2)"
                  stroke={d.color}
                  strokeWidth="1"
                />
                <text x="0" y="39" textAnchor="middle" fill="#faf5ff" fontSize="9.5" fontWeight="700">
                  PROBED VIA CYAN
                </text>
              </g>
            ))}
            <text x="390" y="206" textAnchor="middle" fill="#fde68a" fontSize="12" fontWeight="700">
              12 × 10 × 8 × 6 = 5,760 ORTHOGONAL CAUSAL WORLDS • ZERO MEMORIZED SOLVES
            </text>
          </g>
        ) : effectiveVariant === "mandala_polyhedra" ? (
          <g>
            {/* 3 Rival Faction Polyhedra (Wei Octahedron, Shu Tetrahedron, Wu Icosahedron) */}
            {[
              {
                x: 175,
                name: "F_WEI • OCTAHEDRON",
                posture: "POSTURE: STRIKE",
                depth: "Level-3 MCTS",
                color: "#60a5fa",
                pts: "0,-36 34,0 0,36 -34,0",
              },
              {
                x: 390,
                name: "F_SHU • TETRAHEDRON",
                posture: "POSTURE: FORTIFY",
                depth: "Level-2 Minimax",
                color: "#34d399",
                pts: "0,-36 36,28 -36,28",
              },
              {
                x: 605,
                name: "F_WU • ICOSAHEDRON",
                posture: "POSTURE: SUBVERT",
                depth: "Level-4 CFR_meta",
                color: "#f59e0b",
                pts: "0,-36 32,-14 24,28 -24,28 -32,-14",
              },
            ].map((f) => (
              <g key={f.name} transform={`translate(${f.x}, 105)`}>
                <circle r="54" fill="rgba(21,10,42,0.75)" stroke={f.color} strokeWidth="1.6" strokeDasharray="4 4" />
                <polygon
                  points={f.pts}
                  fill={`${f.color}33`}
                  stroke={f.color}
                  strokeWidth="2.4"
                  className="animate-floating-cube"
                />
                <text x="0" y="-64" textAnchor="middle" fill={f.color} fontSize="11.5" fontWeight="800">
                  {f.name}
                </text>
                <text x="0" y="72" textAnchor="middle" fill="#faf5ff" fontSize="11" fontWeight="700">
                  {f.posture} • {f.depth}
                </text>
              </g>
            ))}
          </g>
        ) : effectiveVariant === "mandala_tableau" ? (
          <g>
            {/* 3 Tableau Weld Slots + 0-Action Obsidian Falsifier Amputation */}
            {[
              { x: 165, title: "SLOT 1 • WELDED", sub: "2 Amber → +2 Iron", status: "ACTIVE ENGINE", color: "#34d399" },
              {
                x: 390,
                title: "SLOT 2 • ZOMBIE INVERTED",
                sub: "Axiom Torque Drain (-2 A)",
                status: "AUTO-AMPUTATED (0 COST)",
                color: "#fb7185",
              },
              { x: 615, title: "SLOT 3 • OBSIDIAN GUARD", sub: "Trigger: Violet ≥ 3 on P0", status: "FALSIFIER ARMED", color: "#c084fc" },
            ].map((s) => (
              <g key={s.title} transform={`translate(${s.x}, 110)`}>
                <rect
                  x="-92"
                  y="-54"
                  width="184"
                  height="108"
                  rx="16"
                  fill="rgba(13,7,30,0.92)"
                  stroke={s.color}
                  strokeWidth="2"
                />
                <text x="0" y="-26" textAnchor="middle" fill={s.color} fontSize="11" fontWeight="800">
                  {s.title}
                </text>
                <text x="0" y="2" textAnchor="middle" fill="#faf5ff" fontSize="12.5" fontWeight="700">
                  {s.sub}
                </text>
                <rect
                  x="-72"
                  y="20"
                  width="144"
                  height="22"
                  rx="11"
                  fill={`${s.color}22`}
                  stroke={s.color}
                  strokeWidth="1.2"
                />
                <text x="0" y="35" textAnchor="middle" fill="#faf5ff" fontSize="10" fontWeight="800">
                  {s.status}
                </text>
              </g>
            ))}
          </g>
        ) : effectiveVariant === "deliberate_loop" ? (
          <g>
            {/* 3-Step Deliberate Turn Loop Diagram */}
            {[
              {
                x: 155,
                step: "STEP 1 • EX-ANTE LOCK",
                title: "Seal Hypothesis & Falsifier",
                sub: "White + Obsidian Cubes",
                color: "#c084fc",
              },
              {
                x: 390,
                step: "STEP 2 • GHOST SIMULATOR",
                title: "Preview T+1 / T+2 Deltas",
                sub: "Zero-Risk Trajectory Probe",
                color: "#22d3ee",
              },
              {
                x: 625,
                step: "STEP 3 • COMMIT & DIFF",
                title: "Harvest +1 Cyan Dividend",
                sub: "Or Amputate Fractured Slot",
                color: "#34d399",
              },
            ].map((st, idx) => (
              <g key={st.step} transform={`translate(${st.x}, 112)`}>
                <rect
                  x="-94"
                  y="-52"
                  width="188"
                  height="104"
                  rx="18"
                  fill="rgba(21,10,42,0.92)"
                  stroke={st.color}
                  strokeWidth="2.2"
                />
                <text x="0" y="-24" textAnchor="middle" fill={st.color} fontSize="10.5" fontWeight="800">
                  {st.step}
                </text>
                <text x="0" y="2" textAnchor="middle" fill="#faf5ff" fontSize="13" fontWeight="800">
                  {st.title}
                </text>
                <text x="0" y="24" textAnchor="middle" fill="rgba(245,240,255,0.75)" fontSize="11" fontWeight="600">
                  {st.sub}
                </text>
                {idx < 2 && (
                  <line
                    x1="96"
                    y1="0"
                    x2="138"
                    y2="0"
                    stroke="#f59e0b"
                    strokeWidth="2.5"
                    className="animate-conduit-pulse"
                  />
                )}
              </g>
            ))}
          </g>
        ) : effectiveVariant === "nim_council_dag" ? (
          <g>
            {/* 4-Key NVIDIA NIM Council & Counterfactual Snapshot DAG */}
            <path d="M 110 115 L 235 115 L 365 72" fill="none" stroke="#c084fc" strokeWidth="2.5" />
            <path
              d="M 235 115 L 365 158"
              fill="none"
              stroke="#22d3ee"
              strokeWidth="2.5"
              className="animate-conduit-pulse"
            />
            {[
              { x: 110, y: 115, label: "T1", color: "#c084fc" },
              { x: 235, y: 115, label: "T2 • FORK", color: "#f59e0b" },
              { x: 365, y: 72, label: "Branch A", color: "#fb7185" },
              { x: 365, y: 158, label: "Branch B (+1C)", color: "#34d399" },
            ].map((n) => (
              <g key={n.label} transform={`translate(${n.x}, ${n.y})`}>
                <circle r="20" fill="#150a2a" stroke={n.color} strokeWidth="2.4" />
                <text x="0" y="34" textAnchor="middle" fill="#faf5ff" fontSize="10.5" fontWeight="700">
                  {n.label}
                </text>
              </g>
            ))}

            {/* 4-Key NIM Council Box on Right */}
            <g transform="translate(595, 114)">
              <rect
                x="-135"
                y="-68"
                width="270"
                height="136"
                rx="16"
                fill="rgba(13,7,30,0.94)"
                stroke="#c084fc"
                strokeWidth="2"
              />
              <text x="0" y="-44" textAnchor="middle" fill="#fde68a" fontSize="11" fontWeight="800">
                4-KEY PARALLEL NVIDIA NIM COUNCIL
              </text>
              <text x="-118" y="-18" fill="#c084fc" fontSize="10.5" fontWeight="700">
                • Key 1: Qwen-3.5-397B (Mandala Arbiter)
              </text>
              <text x="-118" y="4" fill="#f59e0b" fontSize="10.5" fontWeight="700">
                • Key 2: DeepSeek-V3.2 (Clearinghouse)
              </text>
              <text x="-118" y="26" fill="#22d3ee" fontSize="10.5" fontWeight="700">
                • Key 3: Mistral-Large-3-675B (Panopticon)
              </text>
              <text x="-118" y="48" fill="#34d399" fontSize="10.5" fontWeight="700">
                • Key 4: Nemotron-Ultra-253B (Chronos)
              </text>
            </g>
          </g>
        ) : (
          /* Default: Mandala 7-Node Isometric 3D Graph */
          <g>
            {/* Outer Rotating Constitutional Ring */}
            <ellipse
              cx="390"
              cy="115"
              rx="185"
              ry="84"
              fill="none"
              stroke="rgba(192,132,252,0.32)"
              strokeWidth="2"
              strokeDasharray="10 6"
            />
            {/* Radial Spokes & Perimeter Arteries */}
            {[
              [390, 115, 390, 42],
              [390, 115, 535, 72],
              [390, 115, 535, 158],
              [390, 115, 390, 188],
              [390, 115, 245, 158],
              [390, 115, 245, 72],
            ].map(([x1, y1, x2, y2], idx) => (
              <line
                key={idx}
                x1={x1}
                y1={y1}
                x2={x2}
                y2={y2}
                stroke={idx % 2 === 0 ? "#22d3ee" : "#c084fc"}
                strokeWidth="2.4"
                className="animate-conduit-pulse"
              />
            ))}

            {/* 6 Outer Nodes (Triangles & Squares) */}
            {[
              { id: "P1", x: 390, y: 42, shape: "tri", color: "#22d3ee" },
              { id: "P2", x: 535, y: 72, shape: "sq", color: "#f59e0b" },
              { id: "P3", x: 535, y: 158, shape: "tri", color: "#c084fc" },
              { id: "P4", x: 390, y: 188, shape: "sq", color: "#f59e0b" },
              { id: "P5", x: 245, y: 158, shape: "tri", color: "#22d3ee" },
              { id: "P6", x: 245, y: 72, shape: "sq", color: "#34d399" },
            ].map((n) => (
              <g key={n.id} transform={`translate(${n.x}, ${n.y})`}>
                {n.shape === "tri" ? (
                  <polygon points="0,-17 17,13 -17,13" fill="#150a2a" stroke={n.color} strokeWidth="2.2" />
                ) : (
                  <rect x="-15" y="-15" width="30" height="30" rx="6" fill="#150a2a" stroke={n.color} strokeWidth="2.2" />
                )}
                <text x="0" y="4" textAnchor="middle" fill="#faf5ff" fontSize="10.5" fontWeight="800">
                  {n.id}
                </text>
              </g>
            ))}

            {/* Central P0 Imperial Citadel Hexagon + Floating 3D Cube */}
            <g transform="translate(390, 115)" className="animate-floating-cube">
              <polygon
                points="0,-28 25,-14 25,14 0,28 -25,14 -25,-14"
                fill="rgba(168,85,247,0.38)"
                stroke="#fde68a"
                strokeWidth="2.6"
              />
              <text x="0" y="4" textAnchor="middle" fill="#fde68a" fontSize="12" fontWeight="900">
                P0
              </text>
            </g>
          </g>
        )}
      </svg>
    </div>
  );
}

export function TutorialDeckModal({
  open,
  initialGameId = "mandala_mandate",
  initialCardIndex = 0,
  apiTutorialDeck,
  onClose,
  onLaunchGame,
}: TutorialDeckModalProps) {
  const [selectedGameId, setSelectedGameId] = useState<StrategyGameId>(() =>
    normalizeStrategyGameId(initialGameId),
  );
  const [cardIndex, setCardIndex] = useState<number>(initialCardIndex);

  useEffect(() => {
    if (open) {
      setSelectedGameId(normalizeStrategyGameId(initialGameId));
      setCardIndex(Math.min(5, Math.max(0, initialCardIndex)));
    }
  }, [open, initialGameId, initialCardIndex]);

  // Merge built-in rich 6-card deck with any backend-supplied tutorial_deck
  const activeGameMeta = useMemo(() => {
    const base =
      STRATEGY_GAMES_TUTORIAL_CATALOG[selectedGameId] ||
      STRATEGY_GAMES_TUTORIAL_CATALOG.mandala_mandate;

    let apiCards: TutorialDeckCard[] | undefined;
    if (Array.isArray(apiTutorialDeck) && apiTutorialDeck.length > 0 && selectedGameId === "mandala_mandate") {
      apiCards = apiTutorialDeck;
    } else if (
      apiTutorialDeck &&
      !Array.isArray(apiTutorialDeck) &&
      Array.isArray(apiTutorialDeck[selectedGameId])
    ) {
      apiCards = apiTutorialDeck[selectedGameId];
    }

    if (!apiCards || apiCards.length === 0) {
      return base;
    }

    const mergedCards = base.cards.map((fallbackCard, idx) => {
      const incoming = apiCards?.[idx];
      if (!incoming) return fallbackCard;
      return {
        ...fallbackCard,
        ...incoming,
        headline: incoming.headline || incoming.title || fallbackCard.headline,
        subtitle: incoming.subtitle || incoming.summary || fallbackCard.subtitle,
        bullets:
          Array.isArray(incoming.bullets) && incoming.bullets.length > 0
            ? incoming.bullets
            : fallbackCard.bullets,
        try_first_move:
          incoming.try_first_move || incoming.first_move_callout || fallbackCard.try_first_move,
        far_transfer_insight:
          incoming.far_transfer_insight ||
          incoming.mindware_transfer ||
          fallbackCard.far_transfer_insight,
      };
    });

    return {
      ...base,
      cards: mergedCards,
    };
  }, [selectedGameId, apiTutorialDeck]);

  const totalCards = activeGameMeta.cards.length || 6;
  const safeIndex = Math.min(totalCards - 1, Math.max(0, cardIndex));
  const currentCard = activeGameMeta.cards[safeIndex] || activeGameMeta.cards[0];

  const handleSelectGameTab = useCallback((gid: StrategyGameId) => {
    setSelectedGameId(gid);
    setCardIndex(0);
  }, []);

  useEffect(() => {
    if (!open) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        setCardIndex((prev) => Math.min(totalCards - 1, prev + 1));
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        setCardIndex((prev) => Math.max(0, prev - 1));
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [open, onClose, totalCards]);

  if (!open) return null;

  const badgeText =
    currentCard.badge || `CARD ${safeIndex + 1} OF ${totalCards} • DELIBERATE STRATEGY BRIEFING`;
  const headlineText = currentCard.headline || currentCard.title || "Strategy Crucible Mechanics";
  const subtitleText = currentCard.subtitle || currentCard.summary || "";
  const bullets = currentCard.bullets || [];
  const tryFirstMove =
    currentCard.try_first_move ||
    currentCard.first_move_callout ||
    "Lock your Ex-Ante hypothesis in the right-hand tray and run a Ghost Simulation before committing your turn.";
  const farTransfer =
    currentCard.far_transfer_insight ||
    currentCard.mindware_transfer ||
    "Separating ex-ante causal modeling from ex-post outcome noise trains calibrated strategic judgment.";

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#06040d]/85 p-3 sm:p-6 backdrop-blur-xl"
      role="dialog"
      aria-modal="true"
      aria-label="Interactive 6-Card Strategy Tutorial Deck"
    >
      {/* 3D Depth Stack Container (860px x min 580px) */}
      <div className="relative w-full max-w-[860px] board-3d-stage">
        {/* Background 3D Depth Stack Layers */}
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -inset-x-3 -bottom-4 top-4 rounded-[28px] border border-[#c084fc]/15 bg-[#150a2a]/45 blur-[1px] transition-transform duration-300"
          style={{ transform: "translateY(14px) scale(0.955)" }}
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -inset-x-1.5 -bottom-2 top-2 rounded-[26px] border border-[#c084fc]/25 bg-[#150a2a]/70 transition-transform duration-300"
          style={{ transform: "translateY(7px) scale(0.98)" }}
        />

        {/* Active Foreground 3D Liquid-Glass Tutorial Card */}
        <div
          key={`${selectedGameId}-card-${safeIndex}`}
          className="liquid-purple-glass animate-tutorial-card relative flex min-h-[580px] flex-col justify-between rounded-[26px] p-5 sm:p-6 text-[#f5f0ff]"
        >
          {/* Top Bar: Game Selector Tabs + Close Button */}
          <div className="space-y-3.5">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#c084fc]/20 pb-3">
              <div className="flex flex-wrap items-center gap-1.5" role="tablist" aria-label="Select Strategy Game Tutorial">
                {STRATEGY_GAME_LIST.map((g) => {
                  const isActive = g.game_id === selectedGameId;
                  return (
                    <button
                      key={g.game_id}
                      type="button"
                      role="tab"
                      aria-selected={isActive}
                      onClick={() => handleSelectGameTab(g.game_id)}
                      className={`rounded-xl px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                        isActive
                          ? "nav-active text-[#faf5ff]"
                          : "border border-[#c084fc]/20 bg-[#150a2a]/60 text-[#e9d5ff]/75 hover:border-[#c084fc]/45 hover:text-[#faf5ff]"
                      }`}
                    >
                      {g.short_title}
                    </button>
                  );
                })}
              </div>

              <button
                type="button"
                onClick={onClose}
                aria-label="Skip or close tutorial modal"
                className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold text-[#e9d5ff] hover:text-white cursor-pointer"
              >
                <span>Skip / Close</span>
                <X className="h-3.5 w-3.5" />
              </button>
            </div>

            {/* Progress Pill Bar: Badge + 6 Clickable Step Dots */}
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <span className="pill pill-violet uppercase tracking-wider">
                  <HelpCircle className="h-3.5 w-3.5 text-[#c084fc]" />
                  <span>{badgeText}</span>
                </span>
                <span className="hidden sm:inline-flex pill pill-amber">
                  <Cpu className="h-3 w-3" />
                  <span>{activeGameMeta.nim_model_id.split("/").pop()}</span>
                </span>
              </div>

              {/* 6 Clickable Step Dots */}
              <div className="flex items-center gap-1.5" role="navigation" aria-label="Tutorial card steps">
                {activeGameMeta.cards.map((_, idx) => {
                  const active = idx === safeIndex;
                  const passed = idx < safeIndex;
                  return (
                    <button
                      key={idx}
                      type="button"
                      onClick={() => setCardIndex(idx)}
                      aria-label={`Card ${idx + 1} of ${totalCards}`}
                      aria-current={active ? "step" : undefined}
                      className={`h-2.5 rounded-full transition-all cursor-pointer ${
                        active
                          ? "w-8 bg-gradient-to-r from-[#c084fc] to-[#f59e0b] shadow-[0_0_12px_rgba(192,132,252,0.8)]"
                          : passed
                            ? "w-2.5 bg-[#c084fc]/70 hover:bg-[#c084fc]"
                            : "w-2.5 bg-white/20 hover:bg-white/40"
                      }`}
                      title={`Card ${idx + 1} of ${totalCards}`}
                    />
                  );
                })}
                <span className="ml-1.5 text-xs font-semibold text-[#e9d5ff]/80 stat-number">
                  Card {safeIndex + 1} of {totalCards}
                </span>
              </div>
            </div>

            {/* Hero Animated SVG Diagram Canvas (230px height) */}
            <TutorialHeroSvg
              variant={currentCard.svg_variant || ""}
              cardIndex={safeIndex}
              accentHex={activeGameMeta.accent_hex}
            />

            {/* Spacious Instructional Content: 22px Headline + 14px Subtitle */}
            <div className="space-y-1 pt-1">
              <h2 className="text-[22px] font-bold leading-snug tracking-tight text-[#faf5ff]">
                {headlineText}
              </h2>
              <p className="text-[14px] leading-relaxed text-[#e9d5ff]/85">
                {subtitleText}
              </p>
            </div>

            {/* 3 Scannable Icon Cards (13.5px text, zero wall of text) */}
            <div className="grid gap-3 sm:grid-cols-3 pt-1">
              {bullets.slice(0, 3).map((b, i) => (
                <div
                  key={i}
                  className="rounded-2xl border border-[#c084fc]/25 bg-[#150a2a]/75 p-3.5 shadow-sm transition hover:border-[#c084fc]/50"
                >
                  <div className="mb-1.5 flex items-center gap-2">
                    <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-[#c084fc]/30 bg-[#a855f7]/15">
                      {renderBulletIcon(b.icon)}
                    </span>
                    <span className="text-[13.5px] font-bold leading-tight text-[#fde68a]">
                      {b.label}
                    </span>
                  </div>
                  <p className="text-[13.5px] leading-snug text-[#f5f0ff]/85">
                    {b.detail}
                  </p>
                </div>
              ))}
            </div>

            {/* Interactive "Try This First Move" Amber Glass Callout + "Far-Transfer Mindware Insight" Amethyst Footer */}
            <div className="grid gap-3 sm:grid-cols-2 pt-1">
              <div className="rounded-2xl border border-[#f59e0b]/40 bg-gradient-to-r from-[#f59e0b]/15 via-[#150a2a]/80 to-[#150a2a]/90 px-4 py-3">
                <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-[#fde68a]">
                  <Lightbulb className="h-3.5 w-3.5 text-[#f59e0b]" />
                  <span>Try This First Move</span>
                </div>
                <p className="mt-1 text-[13.5px] leading-snug text-[#faf5ff]/90">
                  {tryFirstMove}
                </p>
              </div>

              <div className="rounded-2xl border border-[#c084fc]/40 bg-gradient-to-r from-[#a855f7]/20 via-[#150a2a]/85 to-[#22d3ee]/10 px-4 py-3">
                <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-[#e9d5ff]">
                  <TrendingUp className="h-3.5 w-3.5 text-[#22d3ee]" />
                  <span>Far-Transfer Mindware Insight</span>
                </div>
                <p className="mt-1 text-[13.5px] leading-snug text-[#faf5ff]/90">
                  {farTransfer}
                </p>
              </div>
            </div>
          </div>

          {/* Interactive Footer Navigation */}
          <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-[#c084fc]/20 pt-3.5">
            <button
              type="button"
              onClick={() => setCardIndex((prev) => Math.max(0, prev - 1))}
              disabled={safeIndex === 0}
              className="btn-ghost inline-flex items-center gap-1.5 rounded-xl px-4 py-2 text-xs font-semibold disabled:opacity-35 cursor-pointer"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              <span>← Previous Card</span>
            </button>

            <div className="hidden md:flex items-center gap-2 text-xs text-[#e9d5ff]/70">
              <Dices className="h-3.5 w-3.5 text-[#c084fc]" />
              <span>Use ← / → Arrow Keys to flip cards • Esc to close</span>
            </div>

            {safeIndex < totalCards - 1 ? (
              <button
                type="button"
                onClick={() => setCardIndex((prev) => Math.min(totalCards - 1, prev + 1))}
                className="btn-amethyst inline-flex items-center gap-2 rounded-xl px-5 py-2.5 text-xs font-bold cursor-pointer"
              >
                <span>Next Card →</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            ) : (
              <button
                type="button"
                onClick={() => {
                  if (onLaunchGame) {
                    onLaunchGame(selectedGameId);
                  }
                  onClose();
                }}
                className="btn-gold inline-flex items-center gap-2 rounded-xl px-5 py-2.5 text-xs font-bold cursor-pointer"
              >
                <Play className="h-3.5 w-3.5" />
                <span>Launch Deliberate Campaign →</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default TutorialDeckModal;
