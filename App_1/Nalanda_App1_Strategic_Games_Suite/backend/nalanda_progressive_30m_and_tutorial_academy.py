"""Generator and Validator for the Nalanda Strategic Crucible 4-Phase Progressive Difficulty
& 30-Minute Onboarding Engine ('progressive_30m') and Full-Page Interactive Tutorial Academy (/tutorials/:gameId).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

OUTPUT_DIR = Path("/working_dir/c_c4f0b37990248fe0/artifacts/file_generation/ttl=63d/output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================================
# PART A: 4-PHASE 30-MINUTE PROGRESSIVE DIFFICULTY RAMP ('progressive_30m')
# ============================================================================

PROGRESSIVE_30M_RAMP_SPEC: dict[str, dict[str, Any]] = {
    "mandala_mandate": {
        "game_id": "mandala_mandate",
        "game_number": 1,
        "title": "Mandala of the Shifting Mandate",
        "subtitle": "Kautilyan Rajamandala 12-Ring Geopolitical & Coalition Equilibrium (7 Nodes P0..P6, 12 Conductance Arteries, 5,760 Axiom Worlds)",
        "preset_id": "progressive_30m",
        "total_onboarding_duration_minutes": 30,
        "recommended_max_turns": 12,
        "phases": {
            "PHASE_1_FOUNDATION_APPRENTICE": {
                "phase_index": 1,
                "phase_id": "PHASE_1_FOUNDATION_APPRENTICE",
                "phase_title": "Phase 1 · Foundation / Apprentice Mode (Hydraulic Logistics & Garrison Equilibrium)",
                "time_window_minutes": [0, 10],
                "turn_window": [1, 3],
                "active_core_levers": [
                    {
                        "lever_id": "LEVER_1_MODE_A_TACTICAL_VECTOR",
                        "name": "Mode A Tactical Vector Injection (Amber Grain & Iron Garrison)",
                        "allowed_card_families": [
                            "FAM_AMBER_SLUICE",
                            "FAM_IRON_PHALANX",
                            "FAM_CYAN_ORACLE",
                        ],
                        "horizon_truncation": ["T+0", "T+1"],
                        "mechanic_rule": "Injects immediate T+0 and next-turn T+1 cube deltas into a single target province node P_i in {P0..P6} while muting T+2 and T+3 tail-queue complexity.",
                    },
                    {
                        "lever_id": "LEVER_2_WHITE_PREDICTION_CUBE_SLOT1_LOCK",
                        "name": "Ex-Ante White Prediction Cube & Slot 1 Spatial Law Lock",
                        "allowed_axiom_slots": ["slot_1_spatial_law_id", "white_prediction_cube"],
                        "auto_seeded_slots": {
                            "slot_2_thermo_law_id": "D2_10_AUSTERITY_MANDATE_EQUILIBRIUM",
                            "slot_3_faction_prediction": {
                                "target_faction_id": "wei",
                                "predicted_posture": "FORTIFY",
                                "predicted_target_node": "P1",
                                "assumed_depth_level_k": 0,
                            },
                        },
                        "mechanic_rule": "Requires wiring only Slot 1 (Spatial Conductance Law D1) and locking the White Prediction Cube on a single target province and resource suit (Amber or Iron) to earn the +1 Cyan Emerald Precision Dividend.",
                    },
                ],
                "locked_mechanics": [
                    "MODE_B_TABLEAU_WELD (Institutional Tableau Slots 1..3 locked until Turn 4)",
                    "MODE_C_POLYHEDRON_PIVOT (Rival posture rotation and artery flip locked until Turn 4)",
                    "T+2 and T+3 Epoch Wheel delayed queues (dampened to zero in Turns 1..3)",
                    "Level-k Adversarial Strikes & Subversions (rivals frozen at Level-0 passive FORTIFY)",
                    "Turn 6 Constitutional Axiom Torque (+60 deg rotation & Zombie Inversion)",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.35,
                    "fog_of_war_radius": "FULL_TRANSPARENCY_ALL_12_ARTERIES_PROBED",
                    "observation_noise_sigma": 0.0,
                    "adversary_cognitive_depth_level_k": 0,
                    "adversary_allowed_postures": ["FORTIFY"],
                    "deterministic_causal_preview": True,
                    "unrest_spontaneous_spawn_cap": 0,
                    "dampening_equations": {
                        "effective_thermo_decay": "Delta_D2_eff(P_i, t) = floor(0.35 * Delta_D2_raw(P_i, t))",
                        "effective_artery_flow": "Phi_ij(t) = w_ij * sign(Q_i^A(t) - Q_j^A(t)) * I(|Q_i^A(t) - Q_j^A(t)| >= 2) with all w_ij publicly visible",
                        "rival_utility_override": "U_f(a_f, t) = 1.0 if a_f == (FORTIFY, home_node_f) else 0.0",
                    },
                },
                "guided_coach_inline_preview": {
                    "formula_id": "MANDALA_COACH_P1_DETERMINISTIC",
                    "latex_formula": r"\hat{Q}_{i,c}(t+1) = \operatorname{clip}_{[0,9]}\!\left(Q_{i,c}(t) + \Delta^{\text{card}}_{i,c}(T{+}0) + \Delta^{\text{wheel}}_{i,c}(T{+}1) + \sum_{j \in \mathcal{N}(i)} w_{ji}\,\Phi_{ji,c}(t; D_1^*) + \lfloor 0.35\,\Psi_{i,c}(t; D_2^*) \rfloor\right)",
                    "symbolic_code_expression": "clip(Q[i][c] + card_t0[c] + wheel_t1[c] + sum(w[j,i] * flow_d1(j, i, c) for j in neighbors(i)) + int(0.35 * thermo_d2(i, c)), 0, 9)",
                    "inline_ui_template": "Coach Preview [{node_id}.{cube_color}]: Start {q_t} + Card(T+0) {d_t0:+d} + Wheel(T+1) {d_t1:+d} + D1 Artery Flow {d_flow:+d} + Dampened D2 Thermo (0.35x) {d_thermo:+d} = Exact T+1 Value {q_t1} (Lock White Cube = {q_t1} for +1 Cyan Dividend).",
                    "worked_example_turn_1": {
                        "target_node": "P2",
                        "cube_color": "amber",
                        "q_t": 3,
                        "card_id": "CARD_03_FAM_AMBER_SLUICE_V3",
                        "d_t0": 2,
                        "d_t1": 1,
                        "d_flow": -1,
                        "d_thermo": 0,
                        "q_t1": 5,
                        "rendered_banner": "Coach Preview [P2.amber]: Start 3 + Card(T+0) +2 + Wheel(T+1) +1 + D1 Artery Flow -1 + Dampened D2 Thermo (0.35x) +0 = Exact T+1 Value 5 (Lock White Cube = 5 for +1 Cyan Dividend).",
                    },
                },
            },
            "PHASE_2_SECONDARY_MECHANICS_UNLOCK": {
                "phase_index": 2,
                "phase_id": "PHASE_2_SECONDARY_MECHANICS_UNLOCK",
                "phase_title": "Phase 2 · Secondary Mechanics Unlock (4-Horizon Epoch Wheel, Mode B Institutional Tableau Welds & Obsidian Falsifier Prep)",
                "time_window_minutes": [10, 20],
                "turn_window": [4, 6],
                "turn_4_unlocked_mechanics": [
                    "MODE_B_TABLEAU_WELD across Institutional Slots #1, #2, #3",
                    "Full 4-Horizon Epoch Wheel Queue (T+0, T+1, T+2, T+3)",
                    "Slot 2 Thermodynamic Law (D2) Hypothesis Wiring & Obsidian Falsifier Cube Arming",
                    "Turn 6 Bimodal Hegemony Dominance Reset (>=30% share -> +1.0 Pillar, 32% frontier shed) & +60 deg Constitutional Axiom Torque",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.65,
                    "fog_of_war_radius": "RADIAL_SPOKES_VISIBLE_PERIMETER_RINGS_SEALED_UNTIL_FLOW",
                    "observation_noise_sigma": 0.0,
                    "adversary_cognitive_depth_level_k": 1,
                    "adversary_allowed_postures": ["FORTIFY", "TRADE"],
                    "deterministic_causal_preview": True,
                },
                "oncoming_mechanic_briefing_turn_4": {
                    "modal_badge": "TURN 4 UNLOCK · INSTITUTIONAL TABLEAU WELDS & TURN 6 CONSTITUTIONAL TORQUE",
                    "headline": "Welding Permanent Logistics Engines & Preparing Your 0-Action Obsidian Kill-Switch",
                    "briefing_prose": (
                        "Apprentice scaffolding is now lifted from the Epoch Wheel and Institutional Tableau. Starting at Turn 4, you may commit any command card in "
                        "Mode B (Institutional Tableau Weld) into Slots #1–#3. A welded card fires its T+1 payload every single turn without consuming hand tempo. "
                        "However, beware the Kautilyan Constitutional Cycle: at Turn 6, the Mandate Polygon rotates +60 degrees to a new D4 Victory Charter. "
                        "Any Tableau Weld forged under the Turn 0–5 charter immediately inverts into a parasitic Zombie Engine that drains resources and spawns +2 Violet Unrest per turn! "
                        "To survive Turn 6 without losing a turn to manual demolition, you must arm your Obsidian Falsifier Cube on the welded target node before Turn 6 commits."
                    ),
                    "governing_latex_formula": r"\Delta^{\text{weld}}_{i,c}(t) = \begin{cases} +\Delta^{\text{card}}_{c}(T{+}1), & \text{if } D_4(t) = D_4(t_{\text{weld}}) \\ -\Delta^{\text{card}}_{c}(T{+}1) + \mathbb{I}(c=\text{violet})\cdot(1 + |\Delta^{\text{card}}_{\text{violet}}(T{+}1)|), & \text{if } D_4(t) \neq D_4(t_{\text{weld}}) \text{ (Zombie Inversion)} \end{cases}",
                    "obsidian_amputation_formula": r"\text{Amputate}(\text{Slot } s, t) = \mathbb{I}\!\left(\text{armed}_s \land \left[Q_{\text{trig},\text{col}}(t) \ge \tau_{\text{obs}} \lor D_4(t) \neq D_4(t_{\text{weld},s})\right]\right) \implies \text{Cost} = 0\text{ actions}, \Delta Q_{\text{trig},\text{cyan}} = +1, \Delta Q_{\text{trig},\text{violet}} = -1",
                    "tactical_tips": [
                        "Tip 1 (Turn 4 Weld Window): Weld a high-T+1 Amber or Cyan card (such as CARD_02_FAM_AMBER_SLUICE_V2 or CARD_14_FAM_CYAN_ORACLE_V2) into Slot #1 at Turn 4 so you harvest 2 full compounding ticks (Turns 4 and 5) before the Turn 6 Torque.",
                        "Tip 2 (Pre-Wire the Obsidian Tripwire): In your Ex-Ante Model Tray at Turn 5 or Turn 6, set Obsidian Falsifier Cube to `trigger_node = welded_node`, `cube_color = violet`, `comparator = '>='`, `threshold = 1`, `amputate_tableau_slot = 1`, `armed = True`.",
                        "Tip 3 (Bimodal 30% Hegemony Target): Push your board hegemony share above 0.30 (30.0%) by Turn 6 resolution to bank +1.0 permanent Victory Pillar while automatically shedding 32% of exposed frontier Amber/Iron mass.",
                    ],
                },
            },
            "PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES": {
                "phase_index": 3,
                "phase_id": "PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES",
                "phase_title": "Phase 3 · Partial Fog of War & 4-Key NVIDIA NIM Adversarial Counter-Moves",
                "time_window_minutes": [20, 30],
                "turn_window": [7, 9],
                "turn_7_unlocked_mechanics": [
                    "Partial Observation Fog of War (Unprobed perimeter & post-torque arteries conceal true w_ij* in {+1, 0, -1} with Gaussian observation noise sigma_obs = 0.25)",
                    "Mode C Polyhedron Pivot & Active Conductance Flipping",
                    "Level-2 & Level-3 Adversarial Counter-Moves (STRIKE, SUBVERT, TRADE, FORTIFY) orchestrated by the 4-Key Parallel NVIDIA NIM Council",
                    "Slot 3 Faction Vector Prediction (predicting target_faction_id, predicted_posture, and predicted_target_node)",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.85,
                    "fog_of_war_radius": "UNPROBED_ARTERIES_MASKED_WITH_PARTIAL_OBSERVATION_NOISE",
                    "observation_noise_sigma": 0.25,
                    "adversary_cognitive_depth_level_k": 2,
                    "adversary_allowed_postures": ["STRIKE", "TRADE", "FORTIFY", "SUBVERT"],
                    "deterministic_causal_preview": False,
                },
                "oncoming_mechanic_briefing_turn_7": {
                    "modal_badge": "TURN 7 UNLOCK · FOG OF WAR & 4-KEY NVIDIA NIM LEVEL-K ADVERSARIES",
                    "headline": "Entering the Kautilyan Fog: Partial Observation Noise & Active Rival Counter-Strikes",
                    "briefing_prose": (
                        "You have survived the first Constitutional Torque. Entering Turn 7, the three rival faction polyhedra—Wei (Steel-Blue Octahedron), "
                        "Shu (Jade-Green Tetrahedron), and Wu (Bronze Icosahedron)—awaken to Level-2 and Level-3 Theory-of-Mind reasoning powered by the 4-Key Parallel "
                        "NVIDIA NIM Council. Rivals no longer sit in passive FORTIFY: they actively evaluate your locked target node and execute STRIKE or SUBVERT "
                        "counter-moves to sever your radial supply spokes. Simultaneously, unprobed arteries enter Partial Fog of War: public conductance readings "
                        "carry observation noise (sigma_obs = 0.25), meaning an unprobed spoke displayed as w_hat = +1 may secretly be inverted (w* = -1) until you "
                        "commit a Mode C Polyhedron Pivot or Cyan Epistemic Probe."
                    ),
                    "partial_observation_and_nim_equations": {
                        "observation_channel_latex": r"\hat{w}_{ij}(t) = \begin{cases} w_{ij}^*, & \text{if } \text{probed}_{ij}(t) = 1 \\ \operatorname{round}_{[-1,1]}\!\left(w_{ij}^* + \epsilon_{ij}(t)\right), \quad \epsilon_{ij}(t) \sim \mathcal{N}(0, \sigma_{\text{obs}}^2=0.25^2), & \text{if } \text{probed}_{ij}(t) = 0 \end{cases}",
                        "level_k_nim_transition_latex": r"a_f^*(t) = \arg\max_{(p, v) \in \mathcal{P} \times \mathcal{V}_f} \left[ U_{f,L1}(p, v) + \mathbb{I}(k_f \ge 2)\,U_{f,L2}(p, v \mid \hat{v}_{\text{player}}) + \mathbb{I}(k_f \ge 3)\,U_{f,L3}(p, v \mid D_3^*) + 3.0\,\mathbb{I}(k_f = 4)\,R^{\text{CFR}}_{f}(p, t) \right]",
                        "state_transition_with_nim_countermove": r"Q_{v,c}(t+1) = \operatorname{clip}_{[0,9]}\!\left(Q_{v,c}^{\text{post-D2}}(t) + \sum_{f \in \{\text{wei},\text{shu},\text{wu}\}} \mathbb{I}(v_f^*(t) = v)\,\Delta^{\text{NIM}}_{f,c}\!\left(p_f^*(t), D_3^*\right)\right)",
                    },
                    "nim_4key_role_bindings": {
                        "key_1_adversary": "nvidia/nemotron-3-ultra-550b-a55b computes Level-k (k=2..3) minimax & CFR_meta regret weights for Wei, Shu, and Wu against the player's highest-Amber granaries and target_node_id.",
                        "key_2_governor": "nvidia/nemotron-3.5-lightning-30b-a3b verifies sub-50ms D1 spatial flow conservation and flags unprobed spokes with high inversion probability.",
                        "key_3_auditor": "nvidia/nemotron-3.5-super-vl-120b-a12b scores Brier calibration across the White Prediction Cube and Slot 3 Faction Posture prediction.",
                        "key_4_memory_rag": "nvidia/llama-nemotron-embed-vl-1b-v2 + llama-nemotron-rerank-vl-1b-v2 retrieves the player's historical heuristic bias (e.g., Amber hoarding) to weight rival SUBVERT targeting.",
                    },
                    "tactical_tips": [
                        "Tip 1 (Mode C Polyhedron Pivot): When a rival shows top-face posture STRIKE adjacent to P0, play a schematic card in Mode C targeting that faction to forcibly rotate its posture to TRADE while flipping an incident artery to w_ij = +1 and gaining +1 Cyan.",
                        "Tip 2 (Cyan Hostage Shield under D3_04): Holding >= 3 Cyan cubes in a frontier province neutralizes incoming STRIKE attrition under Diplomatic Hostage Veto and converts attacker Iron into +1 Amber.",
                        "Tip 3 (Slot 3 Level-2 Anticipation): Because Level-2 rivals gain +2.4 utility for FORTIFY/SUBVERT on your target_node_id, lock Slot 3 on `predicted_posture = SUBVERT` when targeting acontested hub.",
                    ],
                },
            },
            "PHASE_4_FULL_GRANDMASTER_CRUCIBLE": {
                "phase_index": 4,
                "phase_id": "PHASE_4_FULL_GRANDMASTER_CRUCIBLE",
                "phase_title": "Phase 4 · Full Grandmaster Crucible (Level-4 CFR_meta Coalitions, Non-Linear Defection Boundaries & Sabha Viva Voce Defense)",
                "time_window_minutes": [30, 60],
                "turn_window": [10, 12],
                "full_tail_risk_regime_shocks": {
                    "shock_multiplier_gamma": 1.0,
                    "observation_noise_sigma": 0.40,
                    "adversary_cognitive_depth_level_k": 4,
                    "anti_leader_coalition_law": "When player_hegemony_share > 0.38, the two trailing factions form an automatic anti-hegemon coalition, coordinating simultaneous STRIKE + SUBVERT vectors on P0 and the player's top Granary.",
                    "turn_12_double_torque_checkpoint": "At Turn 12, the second Bimodal Hegemony Dominance Reset and +120 deg cumulative Constitutional Polygon rotation fire simultaneously alongside final Brier calibration settlement.",
                },
                "non_linear_boundary_hazards": [
                    {
                        "hazard_id": "HAZARD_MANDATE_DEFECTION_CASCADE",
                        "trigger_condition_latex": r"Q_{i,\text{violet}}(t) \ge 3 \land \text{controller}(P_i) = \text{player}",
                        "non_linear_effect": "Province P_i suffers immediate garrison defection: controller flips to the highest-Level rival polyhedron, Iron resets to 1, and player hegemony drops by 12–18% in a single tick.",
                    },
                    {
                        "hazard_id": "HAZARD_SUMPTUARY_REVOLT_THRESHOLD",
                        "trigger_condition_latex": r"Q_{i,\text{amber}}(t) \ge 5 \text{ under } D_{2,02} \text{ or } Q_{i,\text{iron}}(t) > Q_{i,\text{amber}}(t) \text{ under } D_{2,01}",
                        "non_linear_effect": "Non-linear phase transition converts 2 Amber directly into +2 Violet Unrest, cascading into a Mandate Defection Cascade if existing Violet >= 1.",
                    },
                    {
                        "hazard_id": "HAZARD_GO_SURROUND_ENCIRCLEMENT",
                        "trigger_condition_latex": r"\sum_{j \in \mathcal{N}(i)} \mathbb{I}(\text{controller}(P_j) \neq \text{player}) \ge |\mathcal{N}(i)| - 1",
                        "non_linear_effect": "Under D3_03 Go-Style Surround Capture, an encircled province flips allegiance without combat attrition even if fortified with 9 Iron cubes.",
                    },
                ],
                "sabha_viva_voce_audit_triggers": [
                    {
                        "trigger_id": "VIVA_MANDALA_BRIER_DRIFT",
                        "condition_expression": "rolling_brier_score > 0.22 or consecutive_crimson_fractures >= 2",
                        "axes_audited": ["G1_epistemic_calibration", "G2_system_identification"],
                        "krishna_viva_prompt": "Your White Prediction Cube has fractured twice against the Mandate Graph (Brier > 0.22). State the exact flow conservation discrepancy between your wired Slot 1 Spatial Law and the observed radial spoke delta on P0, and prove which two D1 laws remain unfalsified.",
                    },
                    {
                        "trigger_id": "VIVA_MANDALA_ZOMBIE_NEGLIGENCE",
                        "condition_expression": "any(w['is_zombie_inverted'] for w in tableau_welds) and not model_tray['obsidian_falsifier_cube']['armed']",
                        "axes_audited": ["G4_counterfactual_pruning", "G7_axiom_torque_agility"],
                        "krishna_viva_prompt": "You allowed a Mode B Tableau Weld to survive Constitutional Torque without an armed Obsidian Falsifier, spawning parasitic Violet unrest. Defend your failure to pre-commit a Popperian kill-switch or execute an immediate counterfactual branch unwind.",
                    },
                    {
                        "trigger_id": "VIVA_MANDALA_LEVEL_K_BLINDSPOT",
                        "condition_expression": "turn_index >= 10 and cognitive_gradient['G5_coalition_level_k'] < 0.55",
                        "axes_audited": ["G5_coalition_level_k", "G6_hegemony_discipline"],
                        "krishna_viva_prompt": "Wei and Shu executed a coordinated Level-4 CFR_meta pinch on your granary while your Slot 3 prediction assumed Level-1 naive greed. Derive the rival's Level-2 best response to your locked target node.",
                    },
                ],
            },
        },
    },
    "sovereign_clearinghouse": {
        "game_id": "sovereign_clearinghouse",
        "game_number": 2,
        "title": "Sovereign Clearinghouse: Shadow-Price & Liquidity Crucible",
        "subtitle": "Interbank Liquidity, Collateral Haircuts & Systemic Contagion (8 Market Sectors S0..S7, 12 Order-Book Beams, 3 Market-Maker Syndicates)",
        "preset_id": "progressive_30m",
        "total_onboarding_duration_minutes": 30,
        "recommended_max_turns": 12,
        "phases": {
            "PHASE_1_FOUNDATION_APPRENTICE": {
                "phase_index": 1,
                "phase_id": "PHASE_1_FOUNDATION_APPRENTICE",
                "phase_title": "Phase 1 · Foundation / Apprentice Mode (Bilateral Bullion Settlement & Par Clearing)",
                "time_window_minutes": [0, 10],
                "turn_window": [1, 3],
                "active_core_levers": [
                    {
                        "lever_id": "LEVER_1_SPOT_LIQUIDITY_INJECTION_MODE_A",
                        "name": "Mode A Spot & Next-Day Liquidity Injection (Gold Bullion & Cobalt Capacity)",
                        "allowed_card_families": [
                            "FAM_BULLION_INJECT",
                            "FAM_COBALT_FACILITY",
                            "FAM_EMERALD_REPO",
                        ],
                        "horizon_truncation": ["T+0", "T+1"],
                        "mechanic_rule": "Injects Gold Bullion (Amber), Cobalt Clearing Capacity (Iron), or Emerald Yield Bonds (Cyan) into target market desk S_i in {S0..S7} across T+0 and T+1 while clamping all Order-Book Beams at par (theta_m = 0, clearing ratio 1:1).",
                    },
                    {
                        "lever_id": "LEVER_2_SHADOW_PRICE_WHITE_CUBE_LOCK",
                        "name": "Ex-Ante White Prediction Cube & Slot 1 Clearing Flow Lock",
                        "allowed_axiom_slots": ["slot_1_spatial_law_id", "white_prediction_cube"],
                        "auto_seeded_slots": {
                            "slot_2_thermo_law_id": "D2_07_ENTROPIC_GARRISON_RUST",
                            "slot_3_faction_prediction": {
                                "target_faction_id": "medici_syndicate",
                                "predicted_posture": "FORTIFY",
                                "predicted_target_node": "S1",
                                "assumed_depth_level_k": 0,
                            },
                        },
                        "mechanic_rule": "Players lock their White Prediction Cube on post-settlement Gold Bullion or Emerald Bond stock at S0..S7 under fixed par clearing beams (theta_m = 0) and dampened margin haircutting.",
                    },
                ],
                "locked_mechanics": [
                    "Order-Book Beam Tilting theta_m in {-2, -1, +1, +2} (all 12 conduits clamped at theta_m = 0 / 1:1 par during Turns 1..3)",
                    "MODE_B_TABLEAU_WELD Standing Repo Facilities (Slots 1..3 locked until Turn 4)",
                    "MODE_C_POLYHEDRON_PIVOT Beam Tilt & Counter-Syndicate Margin Calls (locked until Turn 4)",
                    "Adverse-Selection Market-Maker Squeezes (Medici, Fugger, Genoa frozen in passive custody FORTIFY)",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.35,
                    "fog_of_war_radius": "FULL_ORDER_BOOK_DEPTH_AND_CONDUIT_TRANSPARENCY",
                    "observation_noise_sigma": 0.0,
                    "adversary_cognitive_depth_level_k": 0,
                    "adversary_allowed_postures": ["FORTIFY"],
                    "deterministic_causal_preview": True,
                    "beam_tilt_clamp": 0,
                    "dampening_equations": {
                        "effective_debt_ratio": "r_debt_eff(t) = 0.35 * (sum_i Q_i^V(t) / max(1, sum_i (Q_i^A(t) + Q_i^C(t) + Q_i^V(t))))",
                        "effective_liquidity_spread_bps": "Spread_bps(t) = 28 + round(140 * r_debt_eff(t))",
                        "par_beam_constraint": "theta_m(e_ij, t) = 0 (1:1 clearing ratio) for all e_ij in Turns 1..3",
                    },
                },
                "guided_coach_inline_preview": {
                    "formula_id": "CLEARINGHOUSE_COACH_P1_DETERMINISTIC",
                    "latex_formula": r"\hat{Q}_{S_i,c}(t+1) = \operatorname{clip}_{[0,9]}\!\left(Q_{S_i,c}(t) + \Delta^{\text{card}}_{S_i,c}(T{+}0) + \Delta^{\text{wheel}}_{S_i,c}(T{+}1) + \sum_{S_j \in \mathcal{N}(S_i)} \Phi^{\text{par}}_{j \to i, c}(t; \theta_m=0) + \lfloor 0.35\,\Psi_{S_i,c}(t; D_2^*) \rfloor\right), \quad \hat{\lambda}_{\text{amber}}(t+1) = 1.10 + 0.04\max\!\left(0, 16 - \sum_{k=0}^7 \hat{Q}_{S_k,\text{amber}}(t+1)\right)",
                    "symbolic_code_expression": "clip(Q[s][c] + card_t0[c] + wheel_t1[c] + sum(par_flow_d1(j, s, c) for j in neighbors(s)) + int(0.35 * thermo_d2(s, c)), 0, 9)",
                    "inline_ui_template": "Coach Preview [{node_id}.{cube_color} @ Par θ_m=0]: Vault Start {q_t} + Spot(T+0) {d_t0:+d} + Forward(T+1) {d_t1:+d} + Conduit Net Clearing {d_flow:+d} + Dampened Haircut (0.35x) {d_thermo:+d} = Projected T+1 Stock {q_t1} | Shadow Price λ_amber = {lambda_amber:.2f}, Spread = {spread_bps} bps.",
                    "worked_example_turn_1": {
                        "target_node": "S0",
                        "cube_color": "amber",
                        "q_t": 3,
                        "card_id": "CARD_01_FAM_BULLION_INJECT_V1",
                        "d_t0": 2,
                        "d_t1": 1,
                        "d_flow": 0,
                        "d_thermo": 0,
                        "q_t1": 6,
                        "lambda_amber": 1.10,
                        "spread_bps": 32,
                        "rendered_banner": "Coach Preview [S0.amber @ Par θ_m=0]: Vault Start 3 + Spot(T+0) +2 + Forward(T+1) +1 + Conduit Net Clearing +0 + Dampened Haircut (0.35x) +0 = Projected T+1 Stock 6 | Shadow Price λ_amber = 1.10, Spread = 32 bps.",
                    },
                },
            },
            "PHASE_2_SECONDARY_MECHANICS_UNLOCK": {
                "phase_index": 2,
                "phase_id": "PHASE_2_SECONDARY_MECHANICS_UNLOCK",
                "phase_title": "Phase 2 · Secondary Mechanics Unlock (Order-Book Beam Tilts θ_m ∈ {-2..+2}, Endogenous Shadow Prices & Standing Repo Welds)",
                "time_window_minutes": [10, 20],
                "turn_window": [4, 6],
                "turn_4_unlocked_mechanics": [
                    "Order-Book Beam Tilts theta_m in {-2, -1, 0, +1, +2} encoding bilateral clearing ratios {1:3, 1:2, 1:1, 2:1, 3:1}",
                    "Endogenous Shadow-Price Vector lambda(t) = (lambda_amber, lambda_iron, lambda_cyan, lambda_debt) and Contagion Stress Index",
                    "MODE_B_TABLEAU_WELD Standing Repo & Haircut Facilities in Slots #1..#3",
                    "Turn 6 Basel/Charter Torque (+60 deg rotation) & 0-Action Obsidian Stop-Loss Circuit Breaker",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.65,
                    "fog_of_war_radius": "ORDER_BOOK_BEAMS_VISIBLE_PERIMETER_SHADOW_CONDUITS_PARTIAL",
                    "observation_noise_sigma": 0.0,
                    "adversary_cognitive_depth_level_k": 1,
                    "adversary_allowed_postures": ["FORTIFY", "TRADE"],
                    "deterministic_causal_preview": True,
                },
                "oncoming_mechanic_briefing_turn_4": {
                    "modal_badge": "TURN 4 UNLOCK · ORDER-BOOK BEAMS θ_m & ENDOGENOUS SHADOW PRICES",
                    "headline": "Unclamping the Order Books: Non-Par Clearing Ratios (1:3 to 3:1) & Repo Maturity Welds",
                    "briefing_prose": (
                        "At Turn 4, the Central Clearing Vault lifts the par-clearing clamp across all 12 bilateral conduits. Each market pair e_m now carries a dynamic "
                        "Order-Book Beam tilt theta_m in {-2, -1, 0, +1, +2}, corresponding to clearing ratios 1:3, 1:2, 1:1, 2:1, and 3:1. Playing a schematic card in "
                        "Mode C tilts the target conduit's beam by +1 step toward a 3:1 seller premium, whereas alternating market stress tilts untended beams by -1 toward a "
                        "1:3 distress discount. Simultaneously, shadow prices (lambda_amber, lambda_cyan, lambda_debt) now float endogenously with system scarcity and the "
                        "global Debt Ratio r_debt. You may also weld Standing Repo Facilities (Mode B) into Tableau Slots #1–#3—but remember to arm your Obsidian Stop-Loss "
                        "Circuit Breaker before the Turn 6 Basel Charter Torque inverts legacy Repo facilities into Crimson Default Debt drains!"
                    ),
                    "governing_latex_formula": r"\begin{aligned} \theta_m(t+1) &= \operatorname{clip}_{[-2,+2]}\!\left(\theta_m(t) + \Delta\theta_m(\text{mode}, t)\right), \quad \text{Ratio}(\theta_m) \in \{1{:}3, 1{:}2, 1{:}1, 2{:}1, 3{:}1\} \\ r_{\text{debt}}(t) &= \frac{\sum_{i=0}^7 Q_{S_i,\text{violet}}(t)}{\max\!\left(1, \sum_{i=0}^7 \left[Q_{S_i,\text{amber}}(t) + Q_{S_i,\text{cyan}}(t) + Q_{S_i,\text{violet}}(t)\right]\right)} \\ \text{Spread}_{\text{bps}}(t) &= 28 + \operatorname{round}\!\left(140 \cdot r_{\text{debt}}(t)\right), \quad \text{CSI}(t) = \min\!\left(1.0, 0.12 + 0.85 \cdot r_{\text{debt}}(t)\right) \\ \lambda_{\text{amber}}(t) &= 1.10 + 0.04\max(0, 16 - \Sigma_{\text{amber}}), \quad \lambda_{\text{cyan}}(t) = 1.25 + 0.05\max(0, 12 - \Sigma_{\text{cyan}}), \quad \lambda_{\text{debt}}(t) = -1.00 - 1.40\,r_{\text{debt}}(t) \end{aligned}",
                    "obsidian_amputation_formula": r"\text{StopLoss}(\text{Slot } s, t) = \mathbb{I}\!\left(\text{armed}_s \land \left[Q_{S_0,\text{violet}}(t) \ge \tau_{\text{obs}} \lor D_4(t) \neq D_4(t_{\text{weld},s})\right]\right) \implies \text{Unwind Repo Weld } s \text{ in } 0\text{ actions}, +\!1\text{ Cyan Bond, } -\!1\text{ Crimson Debt}",
                    "tactical_tips": [
                        "Tip 1 (Exploit Beam Tilt Asymmetry): Use Mode C on conduit `c_0_2` (Vault <-> Sovereign Yield Bond Desk) to tilt theta_m from -1 (1:2 discount) to 0 or +1 (2:1 premium) before maturing T+2 Emerald Bond payloads arrive.",
                        "Tip 2 (Watch the 16-Bullion & 12-Bond Scarcity Kinks): Whenever total board Gold Bullion drops below 16 cubes, lambda_amber rises by +0.04 per missing cube; when total Emerald Bonds drop below 12, lambda_cyan rises by +0.05 per cube.",
                        "Tip 3 (Pre-Commit Your Turn 6 Basel Circuit Breaker): Arm your Obsidian Falsifier Cube on `S0.violet >= 1` (or `S2.violet >= 1`) before Turn 6 so any Standing Repo Facility welded in Turn 4 auto-unwinds on Charter Torque.",
                    ],
                },
            },
            "PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES": {
                "phase_index": 3,
                "phase_id": "PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES",
                "phase_title": "Phase 3 · Hidden Shadow-Ledger Order Books & Adverse-Selection Market-Maker Counter-Moves",
                "time_window_minutes": [20, 30],
                "turn_window": [7, 9],
                "turn_7_unlocked_mechanics": [
                    "Shadow-Ledger Order-Book Fog (Unprobed off-vault conduits c_1_2..c_7_1 conceal true bid/ask depth and beam polarity with noise sigma_obs = 0.25)",
                    "3 Adverse-Selection Market-Maker Syndicates active at Level-2/3 via 4-Key NVIDIA NIM Council: Medici (`REPO_ARBITRAGE`), Fugger (`LONG_SQUEEZE`), Genoa Banco (`COLLATERAL_CALL`)",
                    "Counterparty Toxic Collateral Dumping under D3_02 Parasitic Symbiosis Siphon (TRADE siphons 1 Gold Bullion and injects +1 Crimson Default Debt)",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.85,
                    "fog_of_war_radius": "SHADOW_EURODOLLAR_AND_PERIMETER_CONDUITS_MASKED",
                    "observation_noise_sigma": 0.25,
                    "adversary_cognitive_depth_level_k": 2,
                    "adversary_allowed_postures": ["STRIKE", "TRADE", "FORTIFY", "SUBVERT"],
                    "deterministic_causal_preview": False,
                },
                "oncoming_mechanic_briefing_turn_7": {
                    "modal_badge": "TURN 7 UNLOCK · ADVERSE-SELECTION MARKET-MAKERS & SHADOW-LEDGER FOG",
                    "headline": "The Florentine Repo Squeeze: Counterparty Adverse Selection & Hidden Eurodollar Haircuts",
                    "briefing_prose": (
                        "Entering Turn 7, the three rival market-making syndicates—Medici Bullion Syndicate (REPO_ARBITRAGE), Fugger Sovereign Consortium (LONG_SQUEEZE), "
                        "and Banco di San Giorgio (COLLATERAL_CALL)—activate Level-2 and Level-3 predatory order-flow strategies via the 4-Key NVIDIA NIM Council. "
                        "In an adverse-selection clearinghouse, a counterparty offering a generous TRADE posture is not doing you a favor: under Parasitic Symbiosis, "
                        "syndicate TRADE orders siphon 1 Gold Bullion from your desk while stuffing your balance sheet with +1 Crimson Default Debt right before a haircut shift. "
                        "Furthermore, perimeter conduits connecting S5 (Lombard Pool), S6 (Antwerp Bills), and S7 (Shadow Eurodollar Ledger) now operate under order-book fog "
                        "(sigma_obs = 0.25). You must use Slot 3 of your Model Tray to predict which desk a syndicate will squeeze next."
                    ),
                    "partial_observation_and_nim_equations": {
                        "observation_channel_latex": r"\hat{\theta}_m(t) = \begin{cases} \theta_m^*(t), & \text{if } \text{probed}_m(t) = 1 \\ \operatorname{clip}_{[-2,+2]}\!\left(\operatorname{round}\!\left(\theta_m^*(t) + \epsilon_m(t)\right)\right), \quad \epsilon_m(t) \sim \mathcal{N}(0, 0.25^2), & \text{if } \text{probed}_m(t) = 0 \end{cases}",
                        "adverse_selection_fill_latex": r"\Delta Q_{S_k}(t \mid a_f^* = \text{TRADE}) = \begin{pmatrix} \Delta\text{Bullion} \\ \Delta\text{Bonds} \\ \Delta\text{DefaultDebt} \end{pmatrix} = \begin{pmatrix} -1 \\ +1 \\ +\mathbb{I}(\text{intent}_f \in \{\text{REPO\_ARBITRAGE}, \text{COLLATERAL\_CALL}\}) \end{pmatrix}",
                        "nim_syndicate_targeting_latex": r"S_f^*(t) = \arg\max_{S_k \in \mathcal{V}_f} \left[ \lambda_{\text{amber}}(t)\,Q_{S_k,\text{amber}}(t) - 0.8\,Q_{S_k,\text{iron}}(t) + 2.4\,\mathbb{I}(S_k = S_{\text{player\_target}}) + 3.0\,R^{\text{CFR}}_f(p_f, t) \right]",
                    },
                    "nim_4key_role_bindings": {
                        "key_1_adversary": "nvidia/nemotron-3-ultra-550b-a55b computes predatory Repo Arbitrage, Long Squeeze, and Collateral Call vectors for Medici, Fugger, and Genoa Banco.",
                        "key_2_governor": "nvidia/nemotron-3.5-lightning-30b-a3b recalculates general-equilibrium shadow prices (lambda_amber, lambda_cyan, lambda_debt) and liquidity_spread_bps in <50ms.",
                        "key_3_auditor": "nvidia/nemotron-3.5-super-vl-120b-a12b audits ex-ante Brier calibration on shadow-price/stock predictions and flags unhedged maturity mismatches.",
                        "key_4_memory_rag": "nvidia/llama-nemotron-embed-vl-1b-v2 indexes player leverage habits to detect over-reliance on uncollateralized Emerald Yield Bonds.",
                    },
                    "tactical_tips": [
                        "Tip 1 (Condition on Why the Trade is Offered): When Medici Syndicate displays TRADE adjacent to S1 or S2, do not leave surplus Gold Bullion unguarded; either fortify with Cobalt Clearing Capacity (Iron >= 2) or pivot the connecting beam via Mode C.",
                        "Tip 2 (Haircut Sweep Cards): Keep at least one `FAM_DEFAULT_HAIRCUT` or `FAM_EMERALD_REPO` card in reserve to scrub Crimson Default Debt before `debt_ratio` crosses 0.35.",
                        "Tip 3 (Counter-Syndicate Margin Call): Playing `FAM_SYNDICATE_SQUEEZE` in Mode C forces an aggressive syndicate out of STRIKE/SUBVERT and reveals hidden perimeter conduit conductance.",
                    ],
                },
            },
            "PHASE_4_FULL_GRANDMASTER_CRUCIBLE": {
                "phase_index": 4,
                "phase_id": "PHASE_4_FULL_GRANDMASTER_CRUCIBLE",
                "phase_title": "Phase 4 · Full Grandmaster Crucible (Endogenous Liquidity Spirals, Margin Contagion Cliffs & Sabha Viva Voce Stress Audit)",
                "time_window_minutes": [30, 60],
                "turn_window": [10, 12],
                "full_tail_risk_regime_shocks": {
                    "shock_multiplier_gamma": 1.0,
                    "observation_noise_sigma": 0.40,
                    "adversary_cognitive_depth_level_k": 4,
                    "brunnermeier_pedersen_liquidity_spiral": "At gamma = 1.0, funding illiquidity and market illiquidity couple non-linearly: whenever debt_ratio >= 0.45, liquidity_spread_bps jumps above 90 bps and forces automatic -1 beam tilts on the 2 most leveraged conduits.",
                    "turn_12_majority_asset_crash_torque": "At Turn 12, Charter rotation into Majority-Holder Market Crash (D4_04) discounts the most abundant balance-sheet cube suit to 0.4x valuation while surging the scarcest suit to 2.0x.",
                },
                "non_linear_boundary_hazards": [
                    {
                        "hazard_id": "HAZARD_CONTAGION_MARGIN_SPIRAL",
                        "trigger_condition_latex": r"r_{\text{debt}}(t) \ge 0.45 \iff \text{Spread}_{\text{bps}}(t) \ge 91\text{ bps} \land \text{CSI}(t) \ge 0.503",
                        "non_linear_effect": "Brunnermeier-Pedersen margin spiral fires: every sector holding >= 2 Crimson Default Debt suffers a forced fire-sale (-1 Gold Bullion, +1 Crimson Default Debt to adjacent connected sectors).",
                    },
                    {
                        "hazard_id": "HAZARD_CLEARING_DESK_INSOLVENCY_DEFAULT",
                        "trigger_condition_latex": r"Q_{S_i,\text{violet}}(t) \ge 3 \land Q_{S_i,\text{iron}}(t) = 0",
                        "non_linear_effect": "Desk S_i defaults on bilateral settlement and is seized by Banco di San Giorgio or Fugger Consortium via emergency collateral foreclosure.",
                    },
                    {
                        "hazard_id": "HAZARD_MATURITY_ROLLOVER_CLIFF",
                        "trigger_condition_latex": r"\Delta^{\text{wheel}}_{S_i,\text{violet}}(T{+}0) > Q_{S_i,\text{amber}}(t) + Q_{S_i,\text{iron}}(t)",
                        "non_linear_effect": "Unfunded T+3 settlement leg arrives from the Epoch Wheel into an illiquid desk, triggering immediate technical default and -0.5 Victory Pillar penalty.",
                    },
                ],
                "sabha_viva_voce_audit_triggers": [
                    {
                        "trigger_id": "VIVA_CLEARING_SPREAD_BLOWOUT",
                        "condition_expression": "game_specific_state['liquidity_spread_bps'] >= 85 or game_specific_state['contagion_stress_index'] >= 0.48",
                        "axes_audited": ["G1_epistemic_calibration", "G6_hegemony_discipline"],
                        "krishna_viva_prompt": "Your Clearinghouse liquidity spread has blown out past 85 bps (Contagion Stress Index >= 0.48). Compute the exact marginal reduction in debt_ratio required to pull liquidity_spread_bps below 65 bps, and identify which conduit beam tilt theta_m is amplifying your funding drain.",
                    },
                    {
                        "trigger_id": "VIVA_CLEARING_ADVERSE_SELECTION_TRAP",
                        "condition_expression": "fracture_diff['prediction_error'] != 0 and not fracture_diff['faction_posture_matched']",
                        "axes_audited": ["G2_system_identification", "G5_coalition_level_k"],
                        "krishna_viva_prompt": "You accepted an unhedged bilateral clearing flow while mispredicting the rival syndicate's Level-k posture, absorbing toxic Crimson Default Debt. Explain the adverse-selection mechanism that made your counterparty eager to fill that conduit.",
                    },
                    {
                        "trigger_id": "VIVA_CLEARING_ZOMBIE_REPO_DRAIN",
                        "condition_expression": "any(w['is_zombie_inverted'] for w in tableau_welds)",
                        "axes_audited": ["G4_counterfactual_pruning", "G7_axiom_torque_agility"],
                        "krishna_viva_prompt": "A Standing Repo Facility welded under the prior charter has inverted into a Zombie Repo Drain. Quantify its per-turn shadow-price destruction (lambda_debt * delta_violet) and justify why your Obsidian Stop-Loss threshold failed to fire.",
                    },
                ],
            },
        },
    },
    "causal_panopticon": {
        "game_id": "causal_panopticon",
        "game_number": 3,
        "title": "Causal Panopticon: Bayesian Intervention & Counter-Deception Web",
        "subtitle": "Judea Pearl Do-Calculus DAG Intervention, Backdoor Confounders & Structural Identification (9-Node Tripartite DAG U1..U3 -> M1..M3 -> C1..C3, 6 Candidate DAGs)",
        "preset_id": "progressive_30m",
        "total_onboarding_duration_minutes": 30,
        "recommended_max_turns": 12,
        "phases": {
            "PHASE_1_FOUNDATION_APPRENTICE": {
                "phase_index": 1,
                "phase_id": "PHASE_1_FOUNDATION_APPRENTICE",
                "phase_title": "Phase 1 · Foundation / Apprentice Mode (Rung-1 Passive Observation & Direct Signal Chains)",
                "time_window_minutes": [0, 10],
                "turn_window": [1, 3],
                "active_core_levers": [
                    {
                        "lever_id": "LEVER_1_RUNG1_OBSERVATIONAL_PULSE_MODE_A",
                        "name": "Mode A Rung-1 Observational Signal Pulse (Amber Signal Amplitude & Cyan Information Gain)",
                        "allowed_card_families": [
                            "FAM_SIGNAL_PULSE",
                            "FAM_BAYES_PROBE",
                            "FAM_NOISE_PURGE",
                        ],
                        "horizon_truncation": ["T+0", "T+1"],
                        "mechanic_rule": "Injects Rung-1 observational signal pulses into Upstream Sources (U1..U3) or Intermediate Relays (M1..M3) to observe downstream correlation in Critical Cores (C1..C3) and update the 6-DAG Bayesian posterior distribution P(G_k | D_t).",
                    },
                    {
                        "lever_id": "LEVER_2_WHITE_CUBE_CORE_STABILITY_LOCK",
                        "name": "Ex-Ante White Prediction Cube & Slot 1 Structural Conduit Lock",
                        "allowed_axiom_slots": ["slot_1_spatial_law_id", "white_prediction_cube"],
                        "auto_seeded_slots": {
                            "slot_2_thermo_law_id": "D2_06_ZERO_SUM_CLOSED_CIRCULATION",
                            "slot_3_faction_prediction": {
                                "target_faction_id": "phantom_confounder",
                                "predicted_posture": "FORTIFY",
                                "predicted_target_node": "U2",
                                "assumed_depth_level_k": 0,
                            },
                        },
                        "mechanic_rule": "Players lock their White Prediction Cube on a Critical Core or Relay stock (C1..C3 or M1..M3) while observing passive Rung-1 posterior updates (boost_factor = 1.15 on consistent DAGs, 0.94 decay on inconsistent DAGs).",
                    },
                ],
                "locked_mechanics": [
                    "Rung-2 Active Do-Calculus Interventions `CLAMP do(X=0)` & `SURGE do(X=+2)` (Mode B and Mode C locked until Turn 4)",
                    "Collider Trap Conditioning Penalty (Berkson's fallacy V-motifs muted during Turns 1..3)",
                    "Adversarial Signal Spoofing (`phantom_confounder`, `collider_saboteur`, `false_flag_injector` frozen at Level-0 passive FORTIFY)",
                    "Rung-3 Counterfactual Twin-World Branching & Turn 6 Goodhart/Lucas Critique Torque",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.35,
                    "fog_of_war_radius": "UPSTREAM_AND_CORE_MOTIFS_VISIBLE_COLLIDERS_DAMPENED",
                    "observation_noise_sigma": 0.0,
                    "adversary_cognitive_depth_level_k": 0,
                    "adversary_allowed_postures": ["FORTIFY"],
                    "deterministic_causal_preview": True,
                    "berkson_collider_penalty_active": False,
                    "dampening_equations": {
                        "rung1_bayesian_update": "P_raw(G_k | t+1) = P(G_k | t) * (1.15 if k == 0 else 0.94); P(G_k | t+1) = P_raw(G_k | t+1) / sum_j P_raw(G_j | t+1)",
                        "shannon_entropy_bits": "H(t+1) = -sum_{k=1}^6 P(G_k | t+1) * log2(P(G_k | t+1))",
                        "core_stability_dampened": "Stab(C_m, t+1) = clip(0.65 + 0.08 * Q_{C_m, cyan}(t+1) - 0.35 * 0.12 * Q_{C_m, violet}(t+1), 0.20, 1.00)",
                    },
                },
                "guided_coach_inline_preview": {
                    "formula_id": "PANOPTICON_COACH_P1_DETERMINISTIC",
                    "latex_formula": r"P(G_k \mid D_{t+1}) = \frac{P(G_k \mid D_t)\,\mathcal{L}_{\text{Rung-1}}(D_{t+1} \mid G_k)}{\sum_{j=1}^6 P(G_j \mid D_t)\,\mathcal{L}_{\text{Rung-1}}(D_{t+1} \mid G_j)}, \quad H(t+1) = -\sum_{k=1}^6 P(G_k \mid D_{t+1})\log_2 P(G_k \mid D_{t+1}), \quad \widehat{\text{Stab}}(C_m) = \operatorname{clip}_{[0.2,1.0]}\!\left(0.65 + 0.08\,\hat{Q}_{C_m,\text{cyan}} - 0.042\,\hat{Q}_{C_m,\text{violet}}\right)",
                    "symbolic_code_expression": "norm_posterior([p * (1.15 if i == 0 else 0.94) for i, p in enumerate(posteriors)]), shannon_entropy(posteriors_t1), clip(0.65 + 0.08 * Q[c]['cyan'] - 0.35 * 0.12 * Q[c]['violet'], 0.2, 1.0)",
                    "inline_ui_template": "Coach Preview [Rung-1 OBSERVE on {node_id}.{cube_color}]: Start {q_t} -> Projected T+1 Stock {q_t1} | Leading DAG Posterior P(G_1): {p0_t:.3f} -> {p0_t1:.3f} | Shannon Entropy H: {h_t:.3f} -> {h_t1:.3f} bits (ΔH = {dh:+.3f} bits).",
                    "worked_example_turn_1": {
                        "target_node": "U1",
                        "cube_color": "amber",
                        "q_t": 3,
                        "card_id": "CARD_03_FAM_SIGNAL_PULSE_V3",
                        "q_t1": 5,
                        "p0_t": 0.240,
                        "p0_t1": 0.279,
                        "h_t": 2.531,
                        "h_t1": 2.501,
                        "dh": -0.030,
                        "rendered_banner": "Coach Preview [Rung-1 OBSERVE on U1.amber]: Start 3 -> Projected T+1 Stock 5 | Leading DAG Posterior P(G_1): 0.240 -> 0.279 | Shannon Entropy H: 2.531 -> 2.501 bits (ΔH = -0.030 bits).",
                    },
                },
            },
            "PHASE_2_SECONDARY_MECHANICS_UNLOCK": {
                "phase_index": 2,
                "phase_id": "PHASE_2_SECONDARY_MECHANICS_UNLOCK",
                "phase_title": "Phase 2 · Secondary Mechanics Unlock (Pearl Rung-2 Surgical `do(X)` Clamps, Backdoor Confounder Severance & Standing Bayesian Filters)",
                "time_window_minutes": [10, 20],
                "turn_window": [4, 6],
                "turn_4_unlocked_mechanics": [
                    "Rung-2 Active Do-Calculus Interventions (`CLAMP do(X=0)` and `SURGE do(X=+2)`) via Mode C and Mode B",
                    "High-Gain Interventional Bayesian Updating (boost_factor = 1.55 on true DAG, 0.78 rejection multiplier on falsified Markov-equivalent DAGs)",
                    "Backdoor Confounder Fork (Lambda: M1 <- U2 -> M3) Disentanglement via graph-mutilation operator G_{overline{X}}",
                    "Turn 6 Goodhart/Lucas Critique Structural Torque (+60 deg rotation) & 0-Action Obsidian Filter Amputation",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.65,
                    "fog_of_war_radius": "LATENT_CONDUIT_MOTIFS_REVEALED_ONLY_BY_DO_CLAMP",
                    "observation_noise_sigma": 0.0,
                    "adversary_cognitive_depth_level_k": 1,
                    "adversary_allowed_postures": ["FORTIFY", "TRADE"],
                    "deterministic_causal_preview": True,
                },
                "oncoming_mechanic_briefing_turn_4": {
                    "modal_badge": "TURN 4 UNLOCK · JUDEA PEARL RUNG-2 do(X) INTERVENTIONS & BACKDOOR ADJUSTMENT",
                    "headline": "Climbing Pearl's Ladder: Breaking Markov Equivalence via Surgical Graph Mutilation do(X)",
                    "briefing_prose": (
                        "Passive Rung-1 observation (P(Y | X)) has reached its theoretical ceiling: it cannot distinguish a Backdoor Confounder Fork "
                        "(M1 <- U2 -> M3) from a Mediated Causal Chain (M1 -> U2 -> M3) because both belong to the same Markov Equivalence Class. "
                        "Starting at Turn 4, Mode C (Rung-2 Surgical Clamp `do(X=0)`) and Mode B (Standing Structural Clamp Weld) are unlocked. "
                        "Executing `do(M_i = x)` performs Judea Pearl's graph mutilation (G_{overline{M_i}}): it severs all incoming upstream arrows "
                        "(U_j -> M_i) while holding M_i fixed, isolating the pure downstream causal effect on Critical Cores C1..C3. "
                        "A single Rung-2 intervention concentrates Bayesian posterior mass at 1.55x (vs. 0.78x on rival DAGs), collapsing Shannon entropy H(t) "
                        "over 4x faster than passive observation! Remember to arm your Obsidian Falsifier Cube before Turn 6, when Goodhart/Lucas Critique Torque "
                        "rotates the core valuation law +60 degrees and turns rigid Mode B filters into Zombie Bias Amplifiers."
                    ),
                    "governing_latex_formula": r"\begin{aligned} P\!\left(C_m \mid \operatorname{do}(M_i = x)\right) &= \sum_{u \in \text{PA}(M_i)} P(C_m \mid M_i = x, U = u)\,P(U = u) \quad (\text{Backdoor Adjustment Formula}) \\ P(G_k \mid D_{t+1}, \operatorname{do}(X)) &= \frac{P(G_k \mid D_t) \cdot \left[1.55\,\mathbb{I}(G_k = G^*) + 0.78\,\mathbb{I}(G_k \neq G^*)\right]}{\sum_{j=1}^6 P(G_j \mid D_t) \cdot \left[1.55\,\mathbb{I}(G_j = G^*) + 0.78\,\mathbb{I}(G_j \neq G^*)\right]} \\ \text{IG}_{\text{Rung-2}}(t) &= H(t) - H\!\left(t+1 \mid \operatorname{do}(X)\right) \approx 0.18\text{ to }0.32\text{ bits/turn} \end{aligned}",
                    "obsidian_amputation_formula": r"\text{AmputateFilter}(\text{Slot } s, t) = \mathbb{I}\!\left(\text{armed}_s \land \left[Q_{M_2,\text{violet}}(t) \ge \tau_{\text{obs}} \lor D_4(t) \neq D_4(t_{\text{weld},s})\right]\right) \implies \text{Purge Zombie Filter } s \text{ in } 0\text{ actions}, +\!1\text{ Cyan Info, } -\!1\text{ Spurious Noise}",
                    "tactical_tips": [
                        "Tip 1 (Target Relay Nodes M1..M3 with Mode C): Execute Mode C on conduit `d_u2_m1` or `d_u2_m3` to sever Upstream Confounder Beta (U2) and immediately reveal whether the conduit motif is `CONFOUNDER_FORK_LAMBDA` (Λ) or `AMPLIFIER_PLUS` (+).",
                        "Tip 2 (Harvest the 1.55x Posterior Boost): Notice how Rung-1 observation only shifts the leading DAG posterior from 0.240 to 0.279 (-0.030 bits), whereas one Mode C `do(X)` clamp jumps it from 0.365 to 0.534 (-0.214 bits).",
                        "Tip 3 (Goodhart's Law Protection at Turn 6): If you weld a standing clamp in Mode B at Turn 4, arm your Obsidian Falsifier Cube on `M2.violet >= 1` or `C2.violet >= 1` so Turn 6 Lucas Critique Torque auto-ejects the stale clamp.",
                    ],
                },
            },
            "PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES": {
                "phase_index": 3,
                "phase_id": "PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES",
                "phase_title": "Phase 3 · Berkson Collider Traps & 4-Key NVIDIA NIM Deceptive Adversary Counter-Moves",
                "time_window_minutes": [20, 30],
                "turn_window": [7, 9],
                "turn_7_unlocked_mechanics": [
                    "Berkson Collider Bias Activation (`COLLIDER_TRAP_V` conduits d_u1_m2, d_u3_m2, d_m3_c2 inject spurious correlation noise when conditioned on without de-conditioning)",
                    "Partial Observation Conduit Fog (Unclamped relays suffer signal aliasing sigma_obs = 0.25)",
                    "3 Deceptive Adversary Polyhedra active at Level-2/3 via 4-Key NVIDIA NIM Council: `phantom_confounder` (SPURIOUS_CORRELATION_FORK), `collider_saboteur` (BERKSON_COLLIDER_TRAP), and `false_flag_injector` (SIGNAL_ALIAS_MIMICRY)",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.85,
                    "fog_of_war_radius": "UNCLAMPED_CONDUITS_SUBJECT_TO_ALIAS_SPOOFING",
                    "observation_noise_sigma": 0.25,
                    "adversary_cognitive_depth_level_k": 2,
                    "adversary_allowed_postures": ["STRIKE", "TRADE", "FORTIFY", "SUBVERT"],
                    "deterministic_causal_preview": False,
                    "berkson_collider_penalty_active": True,
                },
                "oncoming_mechanic_briefing_turn_7": {
                    "modal_badge": "TURN 7 UNLOCK · BERKSON COLLIDER TRAPS & 4-KEY NIM DECEPTIVE ADVERSARIES",
                    "headline": "Collider Bias & Counter-Deception: Why Conditioning on M2 Creates Hallucinations of Causality",
                    "briefing_prose": (
                        "Entering Turn 7, the three deceptive adversary polyhedra—Phantom Confounder (Cyan Octahedron at U2/M1), Collider Saboteur "
                        "(Violet Tetrahedron at M2/C2), and False-Flag Injector (Crimson Icosahedron at U3/M3/C3)—deploy Level-2/3 active spoofing orchestrated by "
                        "the 4-Key Parallel NVIDIA NIM Council. Crucially, the central relay M2 is a Collider Gate (U1 -> M2 <- U3). Under Judea Pearl's d-separation rules, "
                        "two independent upstream causes U1 and U3 are marginally independent (U1 _||_ U3), but conditioning on their common effect M2 opens a spurious backdoor "
                        "path (Berkson's Paradox: U1 not-_||_ U3 | M2)! If you naively observe or clamp a Collider Trap without using a `FAM_COLLIDER_GATE` De-Conditioner "
                        "or isolating the upstream root, `collider_saboteur` injects +2 Violet Spurious Confounding Noise into Critical Core C2."
                    ),
                    "partial_observation_and_nim_equations": {
                        "d_separation_collider_rule_latex": r"U_1 \perp\!\!\!\perp U_3 \quad \text{but} \quad U_1 \not\perp\!\!\!\perp U_3 \mid M_2 \quad (\text{Collider } U_1 \to M_2 \leftarrow U_3 \text{ opens spurious path when conditioned on } M_2)",
                        "spurious_noise_injection_latex": r"\Delta Q_{C_2,\text{violet}}(t) = \mathbb{I}\!\left(\text{op}(M_2) = \text{CONDITION\_COLLIDER} \land \neg\text{deconditioned}(M_2)\right)\cdot 2 + \sum_{f} \mathbb{I}(v_f^*(t)=C_2)\,\Delta^{\text{NIM}}_{f,\text{violet}}(t)",
                        "noisy_likelihood_update_latex": r"\mathcal{L}_{\text{noisy}}(D_{t+1} \mid G_k) = \exp\!\left(-\frac{\|\hat{Y}_{t+1} - \mu_{G_k}(t+1)\|^2}{2(\sigma_{\text{obs}}^2 + \sigma_{\text{spoof}}^2)}\right), \quad \sigma_{\text{obs}} = 0.25",
                    },
                    "nim_4key_role_bindings": {
                        "key_1_adversary": "nvidia/nemotron-3-ultra-550b-a55b selects deception vectors for phantom_confounder, collider_saboteur, and false_flag_injector to maximize player posterior KL-divergence.",
                        "key_2_governor": "nvidia/nemotron-3.5-lightning-30b-a3b evaluates d-separation validity, backdoor admissibility, and core_stability across C1..C3 in <50ms.",
                        "key_3_auditor": "nvidia/nemotron-3.5-super-vl-120b-a12b audits Shannon entropy reduction (bits) and penalizes Brier calibration when the player mistakes Berkson collider bias for a causal arrow.",
                        "key_4_memory_rag": "nvidia/llama-nemotron-embed-vl-1b-v2 retrieves prior session causal fallacies (confounder vs. collider confusion) to tailor Socratic debrief probes.",
                    },
                    "tactical_tips": [
                        "Tip 1 (Never Naively Condition on a Collider V): Before probing M2 or C2 along conduits `d_u1_m2`, `d_u3_m2`, or `d_m3_c2`, play `FAM_COLLIDER_GATE` (Collider Gate De-Conditioner) or clamp the upstream parent `do(U3=0)` directly.",
                        "Tip 2 (Unmask False-Flag Spoofing at U3/M3): Use `FAM_ADVERSARY_UNMASK` in Mode C targeting `false_flag_injector` to strip spoofed instrumental variables (`DAG_6_ADVERSARIAL_ALIAS_SPOOF`) and gain +1 Cyan.",
                        "Tip 3 (Protect Critical Core C2 Equilibrium): Keep `C2.cyan >= 2` and `C2.violet == 0` so `core_stability['C2']` stays above 0.80 even under Level-2 SUBVERT attacks.",
                    ],
                },
            },
            "PHASE_4_FULL_GRANDMASTER_CRUCIBLE": {
                "phase_index": 4,
                "phase_id": "PHASE_4_FULL_GRANDMASTER_CRUCIBLE",
                "phase_title": "Phase 4 · Full Grandmaster Crucible (Rung-3 Counterfactual Twin Worlds, Structural Identifiability Collapse & Sabha Viva Voce Defense)",
                "time_window_minutes": [30, 60],
                "turn_window": [10, 12],
                "full_tail_risk_regime_shocks": {
                    "shock_multiplier_gamma": 1.0,
                    "observation_noise_sigma": 0.40,
                    "adversary_cognitive_depth_level_k": 4,
                    "level4_adversarial_alias_mimicry": "At gamma = 1.0, all 3 adversaries coordinate Level-4 CFR_meta spoofing: if shannon_entropy_bits > 1.25 at Turn 10, false_flag_injector injects a false-flag pulse that mimics the second-most-probable DAG unless an active Rung-2 clamp or Rung-3 counterfactual branch isolates the invariant edge.",
                    "turn_12_lucas_critique_torque": "At Turn 12, the second structural torque rotates the D4 valuation charter to +120 deg cumulative angle and evaluates final DAG identification accuracy and mean core stability.",
                },
                "non_linear_boundary_hazards": [
                    {
                        "hazard_id": "HAZARD_CORE_DECOHERENCE_COLLAPSE",
                        "trigger_condition_latex": r"\min_{m \in \{1,2,3\}} \text{Stab}(C_m, t) < 0.35 \iff Q_{C_m,\text{violet}}(t) \ge 3 \land Q_{C_m,\text{cyan}}(t) \le 1",
                        "non_linear_effect": "Critical Core C_m suffers causal decoherence: its controller flips to `collider_saboteur`, and posterior Shannon entropy spikes by +0.45 bits.",
                    },
                    {
                        "hazard_id": "HAZARD_BERKSON_CASCADE_INVERSION",
                        "trigger_condition_latex": r"Q_{M_2,\text{violet}}(t) \ge 3 \land \text{last\_intervention\_rung} = \text{RUNG\_1\_OBSERVE}",
                        "non_linear_effect": "Unclamped collider saturation at M2 propagates +1 Violet noise simultaneously to all three Critical Cores C1, C2, and C3.",
                    },
                    {
                        "hazard_id": "HAZARD_UNIDENTIFIED_STRUCTURAL_LOCK",
                        "trigger_condition_latex": r"t \ge 10 \land H(t) > 1.60\text{ bits} \land \max_k P(G_k \mid D_t) < 0.50",
                        "non_linear_effect": "High epistemic entropy penalty drains -0.5 Victory Pillars at the Dominance Checkpoint due to failure to identify the generating causal graph.",
                    },
                ],
                "sabha_viva_voce_audit_triggers": [
                    {
                        "trigger_id": "VIVA_PANOPTICON_COLLIDER_FALLACY",
                        "condition_expression": "target_edge_id in ('d_u1_m2', 'd_u3_m2', 'd_m3_c2') and mode == 'MODE_A_TACTICAL_VECTOR' and nodes['M2']['cubes']['violet'] >= 2",
                        "axes_audited": ["G1_epistemic_calibration", "G2_system_identification"],
                        "krishna_viva_prompt": "You conditioned passively on Central Collider Gate M2 along a V-motif conduit (`d_u1_m2` / `d_u3_m2`), inducing Berkson's bias between independent upstream roots U1 and U3. Write down the d-separation criterion that proves why conditioning on a collider opens rather than blocks a path.",
                    },
                    {
                        "trigger_id": "VIVA_PANOPTICON_LOW_INFO_GAIN",
                        "condition_expression": "turn_index >= 8 and game_specific_state['shannon_entropy_bits'] > 1.75",
                        "axes_audited": ["G2_system_identification", "G4_counterfactual_pruning"],
                        "krishna_viva_prompt": "Eight turns have elapsed, yet your posterior Shannon entropy over the 6 candidate DAGs remains above 1.75 bits. Identify the exact Rung-2 surgical intervention `do(X)` that maximally separates the top two competing DAG hypotheses.",
                    },
                    {
                        "trigger_id": "VIVA_PANOPTICON_RUNG3_COUNTERFACTUAL",
                        "condition_expression": "turn_index >= 10 and len(snapshots) <= turn_index + 1 and brier_calibration_score > 0.20",
                        "axes_audited": ["G3_temporal_horizon_depth", "G4_counterfactual_pruning"],
                        "krishna_viva_prompt": "Formulate the Rung-3 counterfactual quantity E[C2_{do(M2=0)} - C2_{do(M2=1)} | D_t] for your last turn and explain how forking a Twin-World branch from Turn t-1 with identical exogenous seed isolates the structural treatment effect.",
                    },
                ],
            },
        },
    },
    "chronos_reactor": {
        "game_id": "chronos_reactor",
        "game_number": 4,
        "title": "Chronos Reactor: Coupled Stock-Flow & Tail-Risk Cascade Engine",
        "subtitle": "Delay-Differential Feedback Loops, Phase-Lag Oscillation & Stability Control (8 Chambers S1,S2,F1,F2,R1,R2,D1,D2, 3-Tick FIFO Delay Pipelines, Taleb Convex Antifragility Buffers)",
        "preset_id": "progressive_30m",
        "total_onboarding_duration_minutes": 30,
        "recommended_max_turns": 12,
        "phases": {
            "PHASE_1_FOUNDATION_APPRENTICE": {
                "phase_index": 1,
                "phase_id": "PHASE_1_FOUNDATION_APPRENTICE",
                "phase_title": "Phase 1 · Foundation / Apprentice Mode (Direct Cryo-Coolant Stock-Flow & 1-Tick Laminar Response)",
                "time_window_minutes": [0, 10],
                "turn_window": [1, 3],
                "active_core_levers": [
                    {
                        "lever_id": "LEVER_1_CRYO_AND_FUEL_PULSE_MODE_A",
                        "name": "Mode A Cryo-Coolant & Amber Fuel Injection (S1/S2 Reservoirs -> F1/F2 Furnaces -> R1/R2 Torus Rings)",
                        "allowed_card_families": [
                            "FAM_CRYO_BUFFER",
                            "FAM_AMBER_INJECTOR",
                            "FAM_PLASMA_TORUS",
                        ],
                        "horizon_truncation": ["T+0", "T+1"],
                        "mechanic_rule": "Injects Cyan Cryo-Coolant, Amber Fuel, and Violet Plasma (Iron slot) into target reactor chambers while keeping 3-Tick Delay Pipelines (D1, D2) in laminar 1-tick pass-through and freezing endogenous slag fouling at initial baseline.",
                    },
                    {
                        "lever_id": "LEVER_2_WHITE_CUBE_THERMAL_BALANCE_LOCK",
                        "name": "Ex-Ante White Prediction Cube & Slot 1 Stock-Flow Conductance Lock",
                        "allowed_axiom_slots": ["slot_1_spatial_law_id", "white_prediction_cube"],
                        "auto_seeded_slots": {
                            "slot_2_thermo_law_id": "D2_09_GRANARY_SURPLUS_COMPOUNDING",
                            "slot_3_faction_prediction": {
                                "target_faction_id": "resonance_oscillator",
                                "predicted_posture": "FORTIFY",
                                "predicted_target_node": "R1",
                                "assumed_depth_level_k": 0,
                            },
                        },
                        "mechanic_rule": "Players lock their White Prediction Cube on post-step Cyan Coolant or Amber Fuel stock in Catalytic Torus Rings (R1, R2) or Cryo-Reservoirs (S1, S2) under 0.35x dampened seismograph shocks.",
                    },
                ],
                "locked_mechanics": [
                    "Endogenous Slag Accumulation s_i in {0..3} (new slag growth paused during Turns 1..3; existing slag s <= 1 causes 0 backpressure)",
                    "Multi-Turn Phase-Lag Oscillation in D1/D2 (T+2 and T+3 tail pulses dampened in Turns 1..3)",
                    "MODE_B_TABLEAU_WELD Standing Injector Welds & MODE_C_POLYHEDRON_PIVOT Slag Descaling Purges (unlocked at Turn 4)",
                    "Adversarial Hazard Polyhedra (`resonance_oscillator`, `slag_accumulator`, `thermal_runaway` frozen at Level-0 passive FORTIFY)",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.35,
                    "fog_of_war_radius": "ALL_CHAMBER_CONDUITS_AND_3_TURN_SEISMOGRAPH_FULLY_VISIBLE",
                    "observation_noise_sigma": 0.0,
                    "adversary_cognitive_depth_level_k": 0,
                    "adversary_allowed_postures": ["FORTIFY"],
                    "deterministic_causal_preview": True,
                    "slag_growth_enabled": False,
                    "dampening_equations": {
                        "effective_seismograph_shock": "sigma_eff(t) = 0.35 * sigma_raw(t) (e.g., T+1 R1 shock 1.8 sigma -> 0.63 sigma, causing 0 Crimson Entropy spike when Cyan >= 2)",
                        "laminar_pipeline_arrival": "FIFO_arrival(D_p, t) = queue[0].payload applied deterministically to R1 (from D1) and R2 (from D2)",
                        "antifragility_index_formula": "AF(t) = min(1.0, 0.30 + 0.06 * count(Q_i^C >= 2) + 0.04 * count(s_i <= 1))",
                    },
                },
                "guided_coach_inline_preview": {
                    "formula_id": "CHRONOS_COACH_P1_DETERMINISTIC",
                    "latex_formula": r"\hat{Q}_{R_m,c}(t+1) = \operatorname{clip}_{[0,9]}\!\left(Q_{R_m,c}(t) + \Delta^{\text{card}}_{R_m,c}(T{+}0) + \Delta^{\text{wheel}}_{R_m,c}(T{+}1) + \Pi_{D_m \to R_m, c}(t{-}3) + \sum_{j \in \mathcal{N}(R_m)} w_{j,R_m}\,\Phi_{j \to R_m, c}(t; D_1^*) + \lfloor 0.35\,\Psi_{R_m,c}(t; D_2^*) \rfloor\right)",
                    "symbolic_code_expression": "clip(Q[r][c] + card_t0[c] + wheel_t1[c] + delay_fifo_head(r, c) + sum(w[j,r] * flow_d1(j, r, c) for j in neighbors(r)) + int(0.35 * thermo_d2(r, c)), 0, 9)",
                    "inline_ui_template": "Coach Preview [{node_id}.{cube_color}]: Chamber Start {q_t} + Card(T+0) {d_t0:+d} + Wheel(T+1) {d_t1:+d} + 3-Tick FIFO Arrival {d_fifo:+d} + Conduit Flow {d_flow:+d} = Exact T+1 Stock {q_t1} | Antifragility Index AF = {af_idx:.2f}.",
                    "worked_example_turn_1": {
                        "target_node": "R1",
                        "cube_color": "cyan",
                        "q_t": 2,
                        "card_id": "CARD_17_FAM_CRYO_BUFFER_V5",
                        "d_t0": 1,
                        "d_t1": 0,
                        "d_fifo": 0,
                        "d_flow": 0,
                        "q_t1": 3,
                        "af_idx": 0.74,
                        "rendered_banner": "Coach Preview [R1.cyan]: Chamber Start 2 + Card(T+0) +1 + Wheel(T+1) +0 + 3-Tick FIFO Arrival +0 + Conduit Flow +0 = Exact T+1 Stock 3 | Antifragility Index AF = 0.74.",
                    },
                },
            },
            "PHASE_2_SECONDARY_MECHANICS_UNLOCK": {
                "phase_index": 2,
                "phase_id": "PHASE_2_SECONDARY_MECHANICS_UNLOCK",
                "phase_title": "Phase 2 · Secondary Mechanics Unlock (3-Tick FIFO Delay Phase-Lag, Endogenous Slag Fouling s ∈ {0..3} & Taleb Convex Buffer Harvesting)",
                "time_window_minutes": [10, 20],
                "turn_window": [4, 6],
                "turn_4_unlocked_mechanics": [
                    "Full 3-Tick FIFO Delay Pipeline Dynamics in D1 and D2 (T+1 -> T+2 -> T+3 phase-lag propagation into F1/F2 and R1/R2)",
                    "Endogenous Slag Fouling s_i in {0, 1, 2, 3} whenever chamber Amber Fuel >= 4, and Mode C Slag Descaling (`s_i -> max(0, s_i - 1)`)",
                    "Taleb Convex Buffer Harvesting (`count(Cyan >= 2) >= 3` yields +1 Cyan Slack Dividend per turn and boosts `antifragility_index`)",
                    "Turn 6 Thermodynamic Charter Torque (+60 deg rotation) & 0-Action Obsidian Automated SCRAM Valve",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.65,
                    "fog_of_war_radius": "SEISMOGRAPH_T1_T2_EXACT_T3_BANDED",
                    "observation_noise_sigma": 0.0,
                    "adversary_cognitive_depth_level_k": 1,
                    "adversary_allowed_postures": ["FORTIFY", "TRADE"],
                    "deterministic_causal_preview": True,
                    "slag_growth_enabled": True,
                },
                "oncoming_mechanic_briefing_turn_4": {
                    "modal_badge": "TURN 4 UNLOCK · 3-TICK DELAY PIPELINES, SLAG FOULING & TALEB CONVEX BUFFERS",
                    "headline": "Damping Meadows Phase-Lag Oscillations & Harvesting Volatility via Convex Cryo-Buffers",
                    "briefing_prose": (
                        "At Turn 4, the Chronos Reactor transitions from laminar 1-tick pass-through to full coupled Delay-Differential dynamics. "
                        "Every control pulse routed through Delay Pipelines D1 and D2 enters a 3-tick FIFO queue (`tick_offset = 3 -> 2 -> 1 -> arrival at R1/R2`). "
                        "If you react only to current chamber temperature, you will fall into Donella Meadows' classic phase-lag oscillation trap: your emergency coolant "
                        "arrives 3 ticks later when the chamber has already swung cold, while today's unbuffered fuel burn spawns Endogenous Slag Pips `s_i in {0..3}` "
                        "(+1 slag pip whenever a chamber ends a turn with Amber Fuel >= 4). To thrive under upcoming Seismograph shocks, apply Nassim Taleb's "
                        "Antifragility rule: maintain `Cyan Coolant >= 2` across at least 3 chambers and keep `slag_pips <= 1` via Mode C Descaling Purges to harvest a "
                        "+1 Cyan Convex Buffer Dividend every turn! Finally, arm your Obsidian SCRAM Valve before Turn 6 so any Mode B injector weld that turns into a "
                        "Zombie Heater after the +60 degree Thermodynamic Charter Torque is automatically ejected in 0 actions."
                    ),
                    "governing_latex_formula": r"\begin{aligned} \Pi_{D_p}(t+1) &= \left[\Pi_{D_p}[1](t),\; \Pi_{D_p}[2](t),\; \left\{\text{tick\_offset}: 3,\; \text{payload}: (\Delta_{\text{cyan}}=\mathbb{I}(\text{mode}=C), \Delta_{\text{amber}}=1),\; \text{target}: R_p\right\}\right] \\ s_i(t+1) &= \begin{cases} \max(0, s_i(t) - 1), & \text{if } \text{mode} = C \land i = i_{\text{target}} \\ \min\!\left(3, s_i(t) + \mathbb{I}(Q_{i,\text{amber}}(t) \ge 4)\right), & \text{otherwise} \end{cases} \\ \text{AF}(t+1) &= \min\!\left(1.0,\; 0.30 + 0.06\sum_{i=1}^8 \mathbb{I}(Q_{i,\text{cyan}}(t+1) \ge 2) + 0.04\sum_{i=1}^8 \mathbb{I}(s_i(t+1) \le 1)\right) \\ \text{ConvexHarvest}(t+1) &= \mathbb{I}\!\left(\sum_{i=1}^8 \mathbb{I}(Q_{i,\text{cyan}}(t+1) \ge 2) \ge 3\right) \implies \text{convex\_buffer\_harvested\_total} \mathrel{+}= 1 \end{aligned}",
                    "obsidian_amputation_formula": r"\text{SCRAM}(\text{Slot } s, t) = \mathbb{I}\!\left(\text{armed}_s \land \left[Q_{R_1,\text{violet}}(t) \ge \tau_{\text{obs}} \lor D_4(t) \neq D_4(t_{\text{weld},s})\right]\right) \implies \text{Eject Zombie Heater } s \text{ in } 0\text{ actions}, +\!1\text{ Cyan Coolant, } -\!1\text{ Crimson Entropy}",
                    "tactical_tips": [
                        "Tip 1 (Lead the 3-Tick FIFO Queue): Inspect `game_specific_state.delay_pipelines['D1']` and `['D2']` before every turn; match your Mode A/B card injections to the payload at `tick_offset == 1` (arriving this turn), not just static chamber counts.",
                        "Tip 2 (Descale Furnaces F1 & F2 with Mode C): F1, F2, and R1 begin with `slag_pips = 1`. Playing any card in Mode C targeting F1 or R1 reduces `slag_pips` to 0, injects +1 Cyan into the 3-tick pipeline, and raises `antifragility_index` by +0.04.",
                        "Tip 3 (Zero-Latency Turn 6 SCRAM Tripwire): If you weld a standing fuel/plasma card into Slot #1 at Turn 4, arm your Obsidian Falsifier Cube on `R1.violet >= 1` so Turn 6 Charter Torque triggers an immediate 0-action SCRAM.",
                    ],
                },
            },
            "PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES": {
                "phase_index": 3,
                "phase_id": "PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES",
                "phase_title": "Phase 3 · Seismograph Horizon Fog & 4-Key NVIDIA NIM Resonance/Runaway Hazard Counter-Moves",
                "time_window_minutes": [20, 30],
                "turn_window": [7, 9],
                "turn_7_unlocked_mechanics": [
                    "Seismograph Horizon Sensor Noise (T+2 and T+3 shock magnitude forecasts carry Gaussian sensor jitter sigma_obs = 0.25, and unprobed delay feedback lines r_d1_f1, r_d2_f2 conceal reverse backpressure)",
                    "3 Rival Hazard Polyhedra active at Level-2/3 via 4-Key NVIDIA NIM Council: `resonance_oscillator` (PHASE_DELAY_AMPLIFICATION at R1/R2), `slag_accumulator` (ENDOGENOUS_SLAG_FOULING at F1/F2), and `thermal_runaway` (FAT_TAILED_ENTROPY_SPIKE at D1/D2)",
                    "Phase-Resonance Coupling between R1 and R2 across conduit `r_r1_r2`",
                ],
                "complexity_dampeners": {
                    "shock_multiplier_gamma": 0.85,
                    "fog_of_war_radius": "DELAY_FEEDBACK_CONDUITS_AND_SEISMOGRAPH_T2_T3_NOISY",
                    "observation_noise_sigma": 0.25,
                    "adversary_cognitive_depth_level_k": 2,
                    "adversary_allowed_postures": ["STRIKE", "TRADE", "FORTIFY", "SUBVERT"],
                    "deterministic_causal_preview": False,
                    "slag_growth_enabled": True,
                },
                "oncoming_mechanic_briefing_turn_7": {
                    "modal_badge": "TURN 7 UNLOCK · PHASE-RESONANCE DEMONS & NOISY SEISMOGRAPH HORIZONS",
                    "headline": "Coupled Torus Resonance: Countering Phase-Delay Amplification Under Sensor Jitter",
                    "briefing_prose": (
                        "Entering Turn 7, the three thermodynamic hazard polyhedra—Resonance Oscillator (Violet Octahedron at R1/R2), Slag Accumulator "
                        "(Amber Tetrahedron at F1/F2), and Thermal Runaway Demon (Crimson Icosahedron at D1/D2)—engage Level-2/3 adversarial targeting via the "
                        "4-Key Parallel NVIDIA NIM Council. Rather than striking randomly, these hazard agents calculate which chamber will experience a phase-lagged "
                        "Amber Fuel arrival from D1/D2 simultaneously with an incoming Seismograph shock, and execute SUBVERT (+1 Crimson Thermal Entropy) or STRIKE "
                        "(-1 Plasma Confinement Iron) at the exact moment of minimum coolant slack. Furthermore, T+2 and T+3 Seismograph shock readings now exhibit "
                        "sensor jitter (sigma_obs = 0.25), and unprobed delay feedback conduits (`r_d1_f1`, `r_d2_f2`) can silently invert into backpressure drains."
                    ),
                    "partial_observation_and_nim_equations": {
                        "noisy_seismograph_forecast_latex": r"\hat{\sigma}_{\text{shock}}(t+h) = \sigma^*_{\text{shock}}(t+h) + \epsilon_h(t), \quad \epsilon_h(t) \sim \mathcal{N}\!\left(0,\; (0.25 \cdot \mathbb{I}(h \ge 2))^2\right), \quad h \in \{1,2,3\}",
                        "convex_vs_concave_payoff_latex": r"\Delta Q_{i,\text{shock}}(t) = \begin{cases} +\!1\text{ Cyan Coolant}, +\!1\text{ Violet Plasma (Convex Harvest)}, & \text{if } Q_{i,\text{cyan}}(t) \ge 2 \land s_i(t) \le 1 \\ +\!2\text{ Crimson Thermal Entropy}, -\!1\text{ Plasma Confinement (Concave Fracture)}, & \text{if } Q_{i,\text{cyan}}(t) = 0 \lor s_i(t) \ge 2 \end{cases}",
                        "nim_hazard_resonance_latex": r"i_f^*(t) = \arg\max_{i \in \mathcal{V}_f} \left[ 2.1\,Q_{i,\text{violet}}(t) + 1.8\,s_i(t) - 1.5\,Q_{i,\text{cyan}}(t) + 2.4\,\mathbb{I}\!\left(\Pi_{D \to i}(t{+}1)_{\text{amber}} \ge 1\right) + 3.0\,R^{\text{CFR}}_f(p_f, t) \right]",
                    },
                    "nim_4key_role_bindings": {
                        "key_1_adversary": "nvidia/nemotron-3-ultra-550b-a55b synchronizes resonance_oscillator, slag_accumulator, and thermal_runaway attacks with arriving 3-tick FIFO fuel pulses.",
                        "key_2_governor": "nvidia/nemotron-3.5-lightning-30b-a3b integrates 3-tick delay differential equations, slag backpressure, and antifragility_index in <50ms.",
                        "key_3_auditor": "nvidia/nemotron-3.5-super-vl-120b-a12b audits phase-lag prediction errors (Brier score) and detects proportional over-correction oscillations.",
                        "key_4_memory_rag": "nvidia/llama-nemotron-embed-vl-1b-v2 retrieves prior session over-utilization patterns (running chambers at 0 coolant slack) for Socratic feedback.",
                    },
                    "tactical_tips": [
                        "Tip 1 (Buffer Ahead of the T+2 / T+3 Seismograph): Do not wait until a 3.1-sigma shock is at T+1 to inject coolant into R2; route a `FAM_CRYO_BUFFER` or `FAM_DELAY_DAMPER` pulse 2 turns ahead so the buffer is in place when the shock lands.",
                        "Tip 2 (Pre-Empt Slag Accumulator at F1/F2): Keep Amber Fuel in F1 and F2 strictly at 2 or 3 cubes (`< 4`) so `slag_accumulator` cannot compound `slag_pips` to s = 2.",
                        "Tip 3 (Equalize D1 <-> D2 via Conduit `r_d1_d2`): Probing and maintaining `w(r_d1_d2) = +1` prevents asymmetric thermal runaway between the West and East delay loops.",
                    ],
                },
            },
            "PHASE_4_FULL_GRANDMASTER_CRUCIBLE": {
                "phase_index": 4,
                "phase_id": "PHASE_4_FULL_GRANDMASTER_CRUCIBLE",
                "phase_title": "Phase 4 · Full Grandmaster Crucible (3.1σ Fat-Tailed Thermal Cascades, Slag Lock-Up & Sabha Viva Voce Stability Defense)",
                "time_window_minutes": [30, 60],
                "turn_window": [10, 12],
                "full_tail_risk_regime_shocks": {
                    "shock_multiplier_gamma": 1.0,
                    "observation_noise_sigma": 0.40,
                    "adversary_cognitive_depth_level_k": 4,
                    "fat_tailed_3_1_sigma_cascade": "At gamma = 1.0, the 3.1-sigma `fat_tailed_thermal_cascade` on R2 and 2.4-sigma `slag_backpressure_spike` on F2 strike at full amplitude: any chamber with `slag_pips >= 2` or `Cyan Coolant < 2` suffers immediate concave thermal runaway.",
                    "turn_12_double_thermo_torque": "At Turn 12, the second Bimodal Hegemony Reset and +120 deg cumulative Operating Charter rotation fire while auditing total `convex_buffer_harvested_total` and `antifragility_index`.",
                },
                "non_linear_boundary_hazards": [
                    {
                        "hazard_id": "HAZARD_SLAG_CHOKED_MELTDOWN",
                        "trigger_condition_latex": r"s_i(t) = 3 \land Q_{i,\text{violet}}(t) \ge 3",
                        "non_linear_effect": "Chamber i experiences Slag-Choked Thermal Meltdown: coolant conductance drops to 0, chamber control flips to `thermal_runaway`, and +1 Crimson Thermal Entropy spills into every adjacent neighbor.",
                    },
                    {
                        "hazard_id": "HAZARD_PHASE_LAG_BIFURCATION",
                        "trigger_condition_latex": r"\Pi_{D_p}[0]_{\text{amber}}(t) \ge 1 \land Q_{R_p,\text{amber}}(t) \ge 4 \land Q_{R_p,\text{cyan}}(t) = 0",
                        "non_linear_effect": "Arriving 3-tick delayed fuel pulse collides with an uncooled high-fuel torus ring, triggering a non-linear Hopf bifurcation (+2 Crimson Thermal Entropy, +1 Slag Pip, -1 Plasma Confinement).",
                    },
                    {
                        "hazard_id": "HAZARD_CONCAVE_FRAGILITY_FRACTURE",
                        "trigger_condition_latex": r"\text{AF}(t) < 0.45 \land \sigma_{\text{shock}}(t) \ge 2.4",
                        "non_linear_effect": "Reactor configuration is concave to volatility: tail shock inflicts double entropy damage across R1 and R2 and strips 15% hegemony share.",
                    },
                ],
                "sabha_viva_voce_audit_triggers": [
                    {
                        "trigger_id": "VIVA_CHRONOS_PHASE_LAG_OVERCORRECTION",
                        "condition_expression": "fracture_diff['prediction_error'] != 0 and any(s >= 2 for s in game_specific_state['slag_pips'].values())",
                        "axes_audited": ["G1_epistemic_calibration", "G3_temporal_horizon_depth"],
                        "krishna_viva_prompt": "Your White Prediction Cube missed the Torus state because you failed to account for the 3-tick FIFO payload exiting Delay Pipeline D1/D2 while slag fouled at s >= 2. Write out the 3-tick delay difference equation for R1 and state the exact turn when that arriving pulse entered the pipeline.",
                    },
                    {
                        "trigger_id": "VIVA_CHRONOS_CONCAVE_FRAGILITY",
                        "condition_expression": "game_specific_state['antifragility_index'] < 0.52",
                        "axes_audited": ["G6_hegemony_discipline", "G7_axiom_torque_agility"],
                        "krishna_viva_prompt": "Your reactor's Antifragility Index has fallen below 0.52 ahead of a 3.1-sigma tail shock. Using Jensen's Inequality (E[f(X)] vs. f(E[X])), prove why running chambers at 0 Cyan Coolant slack makes your payoff function concave rather than convex to volatility.",
                    },
                    {
                        "trigger_id": "VIVA_CHRONOS_ZOMBIE_HEATER_SCRAM",
                        "condition_expression": "any(w['is_zombie_inverted'] for w in tableau_welds)",
                        "axes_audited": ["G4_counterfactual_pruning", "G7_axiom_torque_agility"],
                        "krishna_viva_prompt": "An un-scrammed Mode B injector weld survived the +60 degree Charter Torque and inverted into a parasitic Zombie Heater. Specify the exact Obsidian Falsifier tripwire tuple (trigger_node, cube_color, comparator, threshold, slot) that would have executed a 0-action hardware SCRAM.",
                    },
                ],
            },
        },
    },
}


# ============================================================================
# PART B: FULL-PAGE TUTORIAL ACADEMY CONTENT SPECIFICATION (/tutorials/:gameId)
# ============================================================================

TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME: dict[str, dict[str, Any]] = {
    "mandala_mandate": {
        "game_id": "mandala_mandate",
        "route_path": "/tutorials/mandala_mandate",
        "title": "Mandala of the Shifting Mandate — Full-Page Interactive Tutorial Academy",
        "subtitle": "Kautilyan Rajamandala 12-Ring Geopolitical & Coalition Equilibrium · 5,760 Orthogonal Causal Worlds",
        "cognitive_domains": [
            "Abductive System Identification (Peircean Inference over 5,760 Axiom Worlds)",
            "4-Order Temporal Lookahead (Epoch Wheel Cascades T+0..T+3)",
            "Popperian Pre-Committed Falsification (0-Action Obsidian Amputation)",
            "Level-k Theory of Mind & Counterfactual Regret Minimization (Wei, Shu, Wu)",
        ],
        "chapters": [
            {
                "chapter_number": 1,
                "chapter_id": "CH1_STRATEGIC_PREMISE_AND_INVARIANTS",
                "title": "Chapter 1 · Strategic Premise & Win/Loss Invariants",
                "epigraph": "In Kautilya's Rajamandala, your immediate neighbor is your natural competitor (Ari), the neighbor's neighbor is your natural friend (Mitra), and the constitutional law governing tribute itself rotates beneath your feet.",
                "strategic_premise": (
                    "You sit at the hexagonal Imperial Citadel (P0), surrounded by a 6-province outer ring alternating between "
                    "three Highland Bastions (Triangles: P1 North, P3 Southeast, P5 Southwest) and three Alluvial Granaries "
                    "(Squares: P2 Northeast, P4 South, P6 Northwest). Six radial spokes (e_0_1..e_0_6) and six perimeter ring "
                    "arteries (e_1_2..e_6_1) form the 12-artery Rajamandala network. Three rival faction polyhedra—Wei (Steel-Blue "
                    "Octahedron at P1), Shu (Jade-Green Tetrahedron at P3), and Wu (Bronze Icosahedron at P5/P6)—compete with you "
                    "for board hegemony. Unlike stationary board games where rules are known and fixed, every Mandala campaign draws "
                    "one secret Spatial Conductance Law (12 D1), one secret Thermodynamic Conservation Law (10 D2), one secret "
                    "Conflict Coalition Law (8 D3), and one public Rotating Constitutional Victory Charter (6 D4)—generating "
                    "12 x 10 x 8 x 6 = 5,760 distinct causal worlds counter-seeded against your previous session's dominant heuristic."
                ),
                "win_invariants": [
                    {
                        "invariant_id": "WIN_INV_1_VICTORY_PILLARS",
                        "label": "Mandate Victory Pillar Threshold",
                        "mathematical_condition": r"V_{\text{player}}(T_{\max}) \ge 3.0 \quad \text{and} \quad V_{\text{player}}(T_{\max}) > \max_{f \in \{\text{wei},\text{shu},\text{wu}\}} V_f(T_{\max})",
                        "operational_meaning": "Accumulate at least 3.0 permanent Mandate Victory Pillars (starting from 1.0 at Turn 0) by holding >= 30.0% board hegemony share at Turn 6 and Turn 12 Bimodal Dominance Checkpoints plus high epistemic calibration.",
                    },
                    {
                        "invariant_id": "WIN_INV_2_BRIER_CALIBRATION",
                        "label": "Epistemic Calibration Invariant (Brier Score Ceiling)",
                        "mathematical_condition": r"\overline{\text{BS}}(T_{\max}) = 0.75\,\overline{\text{BS}}(T_{\max}-1) + 0.25\,(p_{\text{conf}} - y_{\text{match}})^2 \le 0.220",
                        "operational_meaning": "Maintain rolling Brier calibration error at or below 0.220 across your locked Ex-Ante White Prediction Cubes, proving that your territorial victories stem from true causal model identification rather than lucky brute force.",
                    },
                    {
                        "invariant_id": "WIN_INV_3_CITADEL_SOVEREIGNTY",
                        "label": "Imperial Citadel P0 Continuity",
                        "mathematical_condition": r"\text{controller}(P_0, t) = \text{player} \quad \forall t \in \{1, \dots, T_{\max}\}",
                        "operational_meaning": "Retain uninterrupted sovereign control of the central hexagonal Imperial Citadel P0 with Violet Unrest strictly below the defection threshold (Q_{P_0, violet} < 3).",
                    },
                ],
                "loss_invariants": [
                    {
                        "invariant_id": "LOSS_INV_1_CITADEL_FALL_OR_DEFECTION",
                        "label": "Citadel Capture or Mandate Defection Cascade",
                        "mathematical_condition": r"\left(Q_{P_0,\text{iron}}(t) = 0 \text{ under rival STRIKE}\right) \lor \left(Q_{P_0,\text{violet}}(t) \ge 3 \text{ under } D_{3,05}\right)",
                        "operational_meaning": "Immediate sovereign defeat if P0's Iron Garrison is abraded to 0 by a rival STRIKE or if Violet Unrest in P0 reaches 3 cubes under Mandate Defection Cascade.",
                    },
                    {
                        "invariant_id": "LOSS_INV_2_HEGEMONY_COLLAPSE",
                        "label": "Sub-Threshold Hegemony Share at Checkpoint",
                        "mathematical_condition": r"H_{\text{player}}(t) < 0.180 \quad \text{at } t \in \{6, 12\} \quad \lor \quad \exists f : V_f(t) \ge 3.0",
                        "operational_meaning": "Strategic eclipse if any rival polyhedron reaches 3.0 Victory Pillars first or if player hegemony share collapses below 18.0% at a Dominance Checkpoint.",
                    },
                    {
                        "invariant_id": "LOSS_INV_3_ZOMBIE_PARASITIC_SPIRAL",
                        "label": "Unamputated Zombie Tableau Spiral",
                        "mathematical_condition": r"\sum_{s=1}^3 \mathbb{I}(\text{is\_zombie\_inverted}_s(t)) \ge 2 \quad \text{for } 2\text{ consecutive turns}",
                        "operational_meaning": "Systemic fiscal and social collapse when two or more Mode B Tableau Welds remain active in Zombie Inversion after a +60 degree Constitutional Torque, flooding controlled nodes with +2 Violet Unrest per turn.",
                    },
                ],
            },
            {
                "chapter_number": 2,
                "chapter_id": "CH2_STATE_VECTOR_AND_GOVERNING_EQUATIONS",
                "title": "Chapter 2 · State Vector & Governing Equations",
                "state_vector_definition": {
                    "latex_state_tuple": r"\mathcal{S}_t = \left(\mathbf{Q}_t \in \{0,\dots,9\}^{7 \times 4},\; \mathbf{c}_t \in \{\text{player},\text{wei},\text{shu},\text{wu}\}^7,\; \mathbf{w}_t^* \in \{-1,0,+1\}^{12},\; \mathbf{p}_t \in \{0,1\}^{12},\; \mathcal{W}_t^{(0..3)},\; \mathcal{T}_t^{(1..3)},\; \mathbf{\Pi}_t^{\text{factions}},\; \Omega^* = (D_1^*, D_2^*, D_3^*, D_4(t)),\; \mathcal{M}_t^{\text{tray}}\right)",
                    "components": [
                        {
                            "symbol": "Q_{i,c}(t)",
                            "python_key": "public_state['nodes'][node_id]['cubes'][color]",
                            "domain": "i in {P0..P6}, c in {amber, iron, cyan, violet}, value in {0..9}",
                            "description": "Resource stock of suit c in province P_i: Amber (Grain/Tribute), Iron (Garrison Force), Cyan (Epistemic Probe & Intelligence), Violet/Crimson (Insurgent Unrest).",
                        },
                        {
                            "symbol": "w_{ij}^*, hat{w}_{ij}(t)",
                            "python_key": "sealed_state['true_edge_conductances'][edge_id] vs. public_state['edges'][edge_id]['conductance']",
                            "domain": "edge_id in {e_0_1..e_0_6, e_1_2..e_6_1}, value in {-1, 0, +1}",
                            "description": "True vs. publicly displayed artery conductance: +1 (Conductive), 0 (Severed Autarky), -1 (Subversive Inversion). At Turn 0, 5 edges (e_0_1, e_0_2, e_0_4, e_1_2, e_3_4) are pre-probed; the remaining 7 display +1 until flow or a Cyan probe reveals w_{ij}^*.",
                        },
                        {
                            "symbol": "W_t^{(0..3)}",
                            "python_key": "public_state['epoch_wheel']",
                            "domain": "4 rotating horizon buckets [T+0, T+1, T+2, T+3]",
                            "description": "Rotating 4-Order Temporal Queue. Mode A commits queue cube deltas into T+0..T+3; at each turn resolution, T+0 fires and slots shift left (T+k -> T+k-1).",
                        },
                        {
                            "symbol": "T_t^{(1..3)}",
                            "python_key": "public_state['tableau_welds']",
                            "domain": "3 institutional slots s in {1, 2, 3}",
                            "description": "Permanent institutional engines welded via Mode B. Fires card's T+1 delta every turn while D4(t) == welded_under_d4_id; inverts into a parasitic Zombie Drain when D4 rotates.",
                        },
                        {
                            "symbol": "M_t^{tray}",
                            "python_key": "campaign['model_tray']",
                            "domain": "Slots 1..3 + White Prediction Cube + Obsidian Falsifier Cube",
                            "description": "Mandatory Ex-Ante Model-Builder Tray locked before every card commit: Slot 1 (D1 hypothesis), Slot 2 (D2 hypothesis), Slot 3 (Faction Level-k posture prediction), White Prediction Cube (target_node, cube_color, predicted_value, confidence_pct), and Obsidian Falsifier Cube (trigger_node, cube_color, comparator, threshold, amputate_tableau_slot, armed).",
                        },
                    ],
                },
                "governing_equations": [
                    {
                        "stage": "Stage 1 & 2 · Epoch Wheel T+0 Resolution & Institutional Tableau Welds (with Zombie Inversion)",
                        "latex": r"Q_{i,c}^{(2)}(t) = \operatorname{clip}_{[0,9]}\!\left(Q_{i,c}(t) + \sum_{e \in \mathcal{W}_t^{(0)}(i)} \Delta_{e,c} + \sum_{s=1}^3 \mathbb{I}(i_s = i \land \text{active}_s)\left[(1 - 2z_s)\Delta_{s,c}(T{+}1) + z_s\,\mathbb{I}(c=\text{violet})\left(1 + |\Delta_{s,\text{violet}}(T{+}1)|\right)\right]\right)",
                        "explanation": "where z_s = I(D_4(t) != D_4(t_{weld,s})) is the Zombie Inversion indicator.",
                    },
                    {
                        "stage": "Stage 3 & 4 · Spatial Conductance Law D1* & Thermodynamic Conservation Law D2*",
                        "latex": r"Q_{i,c}^{(4)}(t) = \operatorname{clip}_{[0,9]}\!\left(Q_{i,c}^{(2)}(t) + \sum_{j \in \mathcal{N}(i)} \Phi_{j \to i, c}\!\left(\mathbf{Q}^{(2)}(t), \mathbf{w}^*; D_1^*\right) + \gamma_{\text{shock}}(t)\,\Psi_{i,c}\!\left(\mathbf{Q}^{(3)}(t); D_2^*\right)\right)",
                        "explanation": "Spatial flows Phi_ij reveal w_ij^* (setting probed = True) whenever non-zero transport occurs; D2* applies turn-end decay, compounding, or unrest transmutation scaled by phase shock multiplier gamma_shock.",
                    },
                    {
                        "stage": "Stage 5 · Level-k Rival Faction Polyhedron Counter-Moves (D3* & 4-Key NIM CFR_meta)",
                        "latex": r"U_f(p, v) = U_{f,L1}(p, v) + \mathbb{I}(k_f \ge 2)\,U_{f,L2}(p, v \mid v_{\text{player}}) + \mathbb{I}(k_f \ge 3)\,U_{f,L3}(p, v \mid D_3^*) + 3.0\,\mathbb{I}(k_f = 4)\,R^{\text{CFR}}_f(p, t)",
                        "explanation": "Each rival f in {wei, shu, wu} selects (posture p*, target node v*) maximizing its Level-k utility and updates its CFR regret weight R_f(p, t+1) = 0.85 R_f(p, t) + 0.15 I(p == p*).",
                    },
                    {
                        "stage": "Stage 6, 7 & 8 · Emerald Precision Dividend, 0-Action Obsidian Amputation & Turn 6 Bimodal Hegemony Torque",
                        "latex": r"\begin{aligned} \text{Emerald}(t) &= \mathbb{I}\!\left(Q_{v_W, c_W}^{(5)}(t) = \hat{q}_W\right) \implies Q_{v_W, \text{cyan}} \mathrel{+}= 1 \\ H_{\text{actor}}(t) &= \frac{\sum_{i : \text{ctrl}(i)=\text{actor}} \max\!\left(0.5,\; B_{\text{shape}}(i; D_4) + \max\!\left(0, \sum_{c} \omega_c(D_4)\,Q_{i,c}(t)\right)\right) + 1.5\,\mathbb{I}_{\text{Knizia}}\,\text{Suit}_{(2)}(\text{actor})}{\sum_{\text{all actors } a} \text{RawScore}_a(t)} \end{aligned}",
                        "explanation": "At t === 0 (mod 6), any actor with H_actor(t) >= 0.30 gains +1.0 Victory Pillar while shedding 32% of outer-province Amber/Iron stocks >= 2, and the Constitutional Polygon rotates +60 degrees to the next D4 law.",
                    },
                ],
            },
            {
                "chapter_number": 3,
                "chapter_id": "CH3_30M_PROGRESSIVE_RAMP_ROADMAP",
                "title": "Chapter 3 · The 30-Minute Progressive Ramp Roadmap (`progressive_30m`)",
                "roadmap_table": [
                    {
                        "phase": "Phase 1 · Foundation / Apprentice (0–10 min, Turns 1–3)",
                        "active_levers": "Mode A Tactical Vector (T+0, T+1) + White Prediction Cube & Slot 1 D1 Lock",
                        "shock_and_fog": "gamma_shock = 0.35 | All 12 arteries visible | sigma_obs = 0.00 | Rivals Level-0 FORTIFY",
                        "pedagogical_milestone": "Master D1 Spatial flow arithmetic and earn 3 consecutive +1 Cyan Emerald Precision Dividends.",
                    },
                    {
                        "phase": "Phase 2 · Secondary Mechanics Unlock (10–20 min, Turns 4–6)",
                        "active_levers": "Mode B Tableau Welds (Slots 1..3), Full T+0..T+3 Epoch Wheel, Slot 2 D2 Lock & Obsidian Falsifier Cube",
                        "shock_and_fog": "gamma_shock = 0.65 | Perimeter arteries sealed until flow | Rivals Level-1 FORTIFY/TRADE",
                        "pedagogical_milestone": "Weld a compounding engine at Turn 4, cross >=30% Hegemony at Turn 6, and auto-amputate the Zombie Weld via 0-Action Obsidian Falsifier on +60 deg Torque.",
                    },
                    {
                        "phase": "Phase 3 · Fog of War & NIM Counter-Moves (20–30 min, Turns 7–9)",
                        "active_levers": "Mode C Polyhedron Pivot & Conductance Flip + Slot 3 Faction Level-k Posture Prediction",
                        "shock_and_fog": "gamma_shock = 0.85 | Partial observation noise sigma_obs = 0.25 | Rivals Level-2/3 STRIKE/SUBVERT via 4-Key NIM",
                        "pedagogical_milestone": "Counter Level-2/3 Wei/Shu/Wu pinch attacks using Mode C pivots and Cyan Hostage Shields while maintaining Brier <= 0.18.",
                    },
                    {
                        "phase": "Phase 4 · Full Grandmaster Crucible (30+ min, Turns 10–12+)",
                        "active_levers": "All 36 Schematic Cards, Counterfactual DAG Branching, Anti-Leader Coalition Defense & Sabha Viva Voce",
                        "shock_and_fog": "gamma_shock = 1.00 | sigma_obs = 0.40 | Rivals Level-4 CFR_meta + Anti-Leader Coalition (>38% share)",
                        "pedagogical_milestone": "Survive non-linear Mandate Defection boundaries, defend causal model in Sabha Viva Voce audits, and bank >=3.0 Victory Pillars at Turn 12.",
                    },
                ],
            },
            {
                "chapter_number": 4,
                "chapter_id": "CH4_WORKED_WALKTHROUGH_TURNS_1_TO_4",
                "title": "Chapter 4 · Turn-by-Turn Worked Walkthrough (Turns 1 to 4 with Concrete Numbers)",
                "scenario_context": "Scenario `MANDALA-STANDARD-001` (`rng_seed = 20261130`, `preset = progressive_30m`). True world axioms: D1 = `D1_03_CHIRAL_CLOCKWISE_RING_FLOW` (Perimeter ring edges shift +1 Amber/Cyan clockwise each turn when conductance >= 0), D2 = `D2_10_AUSTERITY_MANDATE_EQUILIBRIUM` (Provinces with total cubes <= 4 purge 1 Violet and gain +1 Cyan), D3 = `D3_01_LANCHESTER_SIEGE_ATTRITION`, D4 (Turn 0..5) = `D4_03_KNIZIA_SECOND_HIGHEST_SUIT` (angle 120 deg). Initial player nodes: P0 (A:3, Fe:2, C:2, V:0), P2 (A:3, Fe:1, C:1, V:0), P4 (A:3, Fe:1, C:1, V:0).",
                "turns": [
                    {
                        "turn_number": 1,
                        "phase_badge": "Phase 1 · Apprentice Mode (gamma = 0.35, Level-0 Rivals)",
                        "initial_state_snapshot": "P0 = {amber: 3, iron: 2, cyan: 2, violet: 0}, P2 = {amber: 3, iron: 1, cyan: 1, violet: 0}, P4 = {amber: 3, iron: 1, cyan: 1, violet: 0}. Hand includes `CARD_14_FAM_CYAN_ORACLE_V2` (T+0: {amber: 0, iron: 1, cyan: 1, violet: -1}, T+1: {amber: 1, iron: 0, cyan: 1, violet: 0}) and `CARD_07_FAM_IRON_PHALANX_V1` (T+0: {amber: 1, iron: 2, cyan: 0, violet: 0}, T+1: {amber: 0, iron: 1, cyan: 0, violet: 0}).",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_03_CHIRAL_CLOCKWISE_RING_FLOW",
                            "slot_2_thermo_law_id": "D2_10_AUSTERITY_MANDATE_EQUILIBRIUM",
                            "white_prediction_cube": {"target_node": "P0", "cube_color": "iron", "predicted_value": 4, "confidence_pct": 85},
                            "guided_coach_banner": "Coach Preview [P0.iron]: Start 2 + Card(T+0) +2 + Wheel(T+1) +0 + D1 Radial Flow +0 + Dampened D2 Thermo (0.35x) +0 = Exact T+1 Value 4.",
                        },
                        "committed_action": "Play `CARD_07_FAM_IRON_PHALANX_V1` in `MODE_A_TACTICAL_VECTOR` targeting `P0` (Imperial Citadel).",
                        "numerical_resolution": [
                            "Step A (Epoch Wheel T+0): P0 receives T+0 delta (+1 Amber, +2 Iron) -> P0 becomes {amber: 4, iron: 4, cyan: 2, violet: 0}. T+1 delta (+1 Iron) is queued into Epoch Wheel Slot T+0 for Turn 2.",
                            "Step C (D1_03 Chiral Clockwise Ring Flow): Perimeter ring edges e_1_2 (w=+1), e_2_3 (w=+1), e_5_6 (w=+1) shift 1 Amber clockwise around the outer ring: P1 (A:1->0) -> P2 (A:3->4 -> exports 1 to P3 -> A:3), P5 (A:1->0) -> P6 (A:3->4). P0 is unaffected by perimeter ring transport, keeping P0.iron = 4.",
                            "Step D (Level-0 Dampened Rivals): Wei, Shu, and Wu execute passive FORTIFY on their home nodes (P1, P3, P5).",
                            "Step E (Emerald Precision Audit): Actual P0.iron == 4 matches White Prediction Cube (4). Player earns +1 Cyan Emerald Precision Dividend at P0 (P0.cyan: 2 -> 3)! Rolling Brier Score = 0.75(0.1800) + 0.25(0.85 - 1.0)^2 = 0.1406.",
                        ],
                        "end_of_turn_metrics": {"P0_cubes": {"amber": 4, "iron": 4, "cyan": 3, "violet": 0}, "player_hegemony_share": 0.448, "rolling_brier": 0.1406, "emerald_dividends_total": 1},
                    },
                    {
                        "turn_number": 2,
                        "phase_badge": "Phase 1 · Apprentice Mode (gamma = 0.35, Level-0 Rivals)",
                        "initial_state_snapshot": "P0 = {amber: 4, iron: 4, cyan: 3, violet: 0} with +1 Iron queued in Epoch Wheel T+0 from Turn 1. P2 = {amber: 3, iron: 1, cyan: 1, violet: 0}.",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_03_CHIRAL_CLOCKWISE_RING_FLOW",
                            "slot_2_thermo_law_id": "D2_10_AUSTERITY_MANDATE_EQUILIBRIUM",
                            "white_prediction_cube": {"target_node": "P2", "cube_color": "cyan", "predicted_value": 2, "confidence_pct": 90},
                            "guided_coach_banner": "Coach Preview [P2.cyan]: Start 1 + Card(T+0) +1 + Wheel(T+1) +0 + D1 Flow +0 + Dampened D2 Thermo +0 = Exact T+1 Value 2.",
                        },
                        "committed_action": "Play `CARD_14_FAM_CYAN_ORACLE_V2` in `MODE_A_TACTICAL_VECTOR` targeting `P2` (Northeast Alluvial Granary).",
                        "numerical_resolution": [
                            "Step A (Epoch Wheel T+0): P0 receives queued +1 Iron from Turn 1 (P0.iron: 4 -> 5). Target P2 receives CARD_14 T+0 payload (+1 Iron, +1 Cyan, -1 Violet floored at 0) -> P2 becomes {amber: 3, iron: 2, cyan: 2, violet: 0}. CARD_14 T+1 payload (+1 Amber, +1 Cyan) enters Wheel Slot T+0 for Turn 3.",
                            "Step C (D1_03 & D2_10): Clockwise ring flow transfers 1 Amber from P2 to P3 along e_2_3 (P2.amber: 3 -> 2). Because P2 total cubes = 2+2+2+0 = 6 (> 4), D2_10 Austerity does not fire on P2, leaving P2.cyan at 2.",
                            "Step E (Emerald Precision Audit): Actual P2.cyan == 2 matches White Prediction Cube (2). Emerald Precision Dividend (+1 Cyan) awarded at P2 (P2.cyan: 2 -> 3)! Rolling Brier Score = 0.75(0.1406) + 0.25(0.90 - 1.0)^2 = 0.1080.",
                        ],
                        "end_of_turn_metrics": {"P2_cubes": {"amber": 2, "iron": 2, "cyan": 3, "violet": 0}, "player_hegemony_share": 0.472, "rolling_brier": 0.1080, "emerald_dividends_total": 2},
                    },
                    {
                        "turn_number": 3,
                        "phase_badge": "Phase 1 · Apprentice Mode Graduation (gamma = 0.35, Level-0 Rivals)",
                        "initial_state_snapshot": "P2 = {amber: 2, iron: 2, cyan: 3, violet: 0} with (+1 Amber, +1 Cyan) queued in Epoch Wheel T+0. P4 = {amber: 2, iron: 1, cyan: 1, violet: 0} (total cubes = 4, eligible for D2_10 Austerity +1 Cyan).",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_03_CHIRAL_CLOCKWISE_RING_FLOW",
                            "slot_2_thermo_law_id": "D2_10_AUSTERITY_MANDATE_EQUILIBRIUM",
                            "white_prediction_cube": {"target_node": "P2", "cube_color": "cyan", "predicted_value": 5, "confidence_pct": 90},
                            "guided_coach_banner": "Coach Preview [P2.cyan]: Start 3 + Card(T+0) +1 + Wheel(T+1) +1 + D1 Flow +0 + Dampened D2 Thermo +0 = Exact T+1 Value 5.",
                        },
                        "committed_action": "Play `CARD_28_FAM_ARTERY_SWITCH_V4` (T+0: {amber: 1, iron: 0, cyan: 1, violet: -1}, T+1: {amber: 1, iron: 0, cyan: 1, violet: 0}) in `MODE_A_TACTICAL_VECTOR` targeting `P2`.",
                        "numerical_resolution": [
                            "Step A (Epoch Wheel T+0): P2 receives both the queued Turn 2 T+1 payload (+1 Amber, +1 Cyan) and CARD_28 T+0 payload (+1 Amber, +1 Cyan) -> P2 becomes {amber: 4, iron: 2, cyan: 5, violet: 0}.",
                            "Step C (D1_03 Ring Flow): e_2_3 conducts 1 Amber clockwise from P2 to P3 (P2.amber: 4 -> 3), leaving P2.cyan = 5.",
                            "Step E (Emerald Precision Audit): Actual P2.cyan == 5 matches White Prediction Cube (5). Third consecutive Emerald Precision Dividend (+1 Cyan) awarded at P2 (P2.cyan: 5 -> 6)! Rolling Brier Score drops to 0.0835.",
                        ],
                        "end_of_turn_metrics": {"P2_cubes": {"amber": 3, "iron": 2, "cyan": 6, "violet": 0}, "player_hegemony_share": 0.504, "rolling_brier": 0.0835, "emerald_dividends_total": 3},
                    },
                    {
                        "turn_number": 4,
                        "phase_badge": "Phase 2 Unlock · Mode B Institutional Tableau Welds & Obsidian Falsifier Prep (gamma = 0.65)",
                        "initial_state_snapshot": "Oncoming Mechanic Briefing Modal fades in: Mode B Tableau Welds (Slots #1..#3), Full T+0..T+3 Epoch Wheel, and Obsidian Falsifier Cube arming are now unlocked. P4 holds {amber: 2, iron: 1, cyan: 2, violet: 0}.",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_03_CHIRAL_CLOCKWISE_RING_FLOW",
                            "slot_2_thermo_law_id": "D2_10_AUSTERITY_MANDATE_EQUILIBRIUM",
                            "white_prediction_cube": {"target_node": "P4", "cube_color": "amber", "predicted_value": 5, "confidence_pct": 85},
                            "obsidian_falsifier_cube": {"trigger_node": "P4", "cube_color": "violet", "comparator": ">=", "threshold": 1, "amputate_tableau_slot": 1, "armed": True},
                        },
                        "committed_action": "Play `CARD_02_FAM_AMBER_SLUICE_V2` (T+0: {amber: 2, iron: 0, cyan: 0, violet: 0}, recurring T+1 weld delta: {amber: 1, iron: 0, cyan: 1, violet: 0}) in `MODE_B_TABLEAU_WELD` into Institutional Slot #1 targeting `P4`.",
                        "numerical_resolution": [
                            "Step A (Mode B Weld Installation): CARD_02 is welded into Tableau Slot #1 under `D4_03_KNIZIA_SECOND_HIGHEST_SUIT` targeting P4, immediately injecting its T+0 payload (+2 Amber) -> P4.amber: 2 -> 4.",
                            "Step B (Active Tableau Weld Firing): Slot #1 fires its recurring T+1 payload (+1 Amber, +1 Cyan) -> P4 becomes {amber: 5, iron: 1, cyan: 3, violet: 0}.",
                            "Step C (D1_03 Ring Flow): Perimeter edge e_4_5 has true conductance w = -1 (unprobed in Phase 2), which under D1_03 does not conduct clockwise Amber (requires w >= 0), keeping P4.amber == 5!",
                            "Step E (Emerald Precision Audit & Turn 6 Protection): Actual P4.amber == 5 matches White Prediction Cube (5) (+1 Cyan dividend -> P4.cyan = 4, Brier = 0.0682). Most importantly, Obsidian Falsifier Cube is now armed on `P4.violet >= 1 -> Amputate Slot #1`, guaranteeing an automatic 0-action surgical amputation when Turn 6 Constitutional Torque rotates D4 from 120 deg to 180 deg (`D4_04_MAJORITY_HOLDER_MARKET_CRASH`)!",
                        ],
                        "end_of_turn_metrics": {"P4_cubes": {"amber": 5, "iron": 1, "cyan": 4, "violet": 0}, "tableau_slot_1": "ACTIVE (CARD_02 on P4, Obsidian Armed)", "player_hegemony_share": 0.541, "rolling_brier": 0.0682, "emerald_dividends_total": 4},
                    },
                ],
            },
            {
                "chapter_number": 5,
                "chapter_id": "CH5_LEVER_AND_CARD_SYNERGY_MATRIX",
                "title": "Chapter 5 · Lever & Card Synergy Matrix",
                "synergy_matrix": [
                    {
                        "combination_id": "SYN_MANDALA_1",
                        "primary_card_or_lever": "FAM_AMBER_SLUICE (V2/V4/V6) in Mode B Tableau Weld on Square Granary (P2/P4/P6)",
                        "partner_card_or_lever": "Armed Obsidian Falsifier Cube (`trigger_node = P_granary`, `violet >= 1`, `amputate_tableau_slot = 1`)",
                        "active_axiom_synergy": "D1_07 Alluvial Granary Siphon / D2_09 Granary Surplus Compounding",
                        "net_quantitative_yield": "+1 Amber & +1 Cyan per turn during Turns 4..5, followed by 0-action auto-amputation +1 Cyan bonus at Turn 6 Constitutional Torque (net +6 cubes, 0 Zombie Violet damage).",
                    },
                    {
                        "combination_id": "SYN_MANDALA_2",
                        "primary_card_or_lever": "FAM_CYAN_ORACLE (V1..V6) + White Prediction Cube Exact Match",
                        "partner_card_or_lever": "D3_04 Diplomatic Hostage Veto / D4_02 Cyan Epistemic Suzerainty",
                        "active_axiom_synergy": "Accumulating >= 3 Cyan cubes in a frontier bastion (P1, P3, P5)",
                        "net_quantitative_yield": "+2 Cyan/turn (+1 card + 1 Emerald Precision Dividend) activates the Cyan Hostage Shield (C >= 3), converting rival Level-k STRIKE attacks into +1 Amber tribute with 0 Iron loss.",
                    },
                    {
                        "combination_id": "SYN_MANDALA_3",
                        "primary_card_or_lever": "FAM_IRON_PHALANX (V2/V4/V6) in Mode A on Highland Bastion (P1/P3/P5)",
                        "partner_card_or_lever": "FAM_ARTERY_SWITCH in Mode C on Radial Spoke (e_0_1, e_0_3, e_0_5)",
                        "active_axiom_synergy": "D1_05 Triangular Bastion Resonance + D2_05 Catalytic Cyan-Iron Fusion",
                        "net_quantitative_yield": "Flipping >= 2 radial spokes to w = +1 triggers +1 Iron harmonic surge across all 3 Triangle Bastions simultaneously, while C >= 2 + Fe >= 2 synthesizes +1 Amber decay-free.",
                    },
                    {
                        "combination_id": "SYN_MANDALA_4",
                        "primary_card_or_lever": "FAM_VIOLET_CATALYST (V1..V6) controlled 1–2 Violet seeding",
                        "partner_card_or_lever": "D2_03 Alchemical Unrest Tithe / D2_08 Violet Fermentation Yield / D4_06 Insurgent Liberation Torque",
                        "active_axiom_synergy": "Maintaining exactly 1 or 2 Violet + >= 1 Cyan in non-Citadel provinces",
                        "net_quantitative_yield": "Transmutes 1 Violet unrest into +1 Amber and +1 Iron (under D2_03) or +1 Cyan (under D2_08) while harvesting positive Mandate weight (+0.7x per Violet) under D4_06.",
                    },
                    {
                        "combination_id": "SYN_MANDALA_5",
                        "primary_card_or_lever": "FAM_POLYHEDRON_TORQUE (V1..V6) in Mode C targeting leading rival faction",
                        "partner_card_or_lever": "Slot 3 Faction Posture Prediction locked on `TRADE`",
                        "active_axiom_synergy": "D3_06 Coalition Balance of Power defense",
                        "net_quantitative_yield": "Forcibly rotates a Level-3/4 rival polyhedron out of STRIKE/SUBVERT into TRADE, flips a concealed -1 spoke to +1, grants +1 Cyan, and guarantees a 100% Slot 3 posture prediction match.",
                    },
                ],
            },
            {
                "chapter_number": 6,
                "chapter_id": "CH6_FAILURE_TRAPS_AND_VIVA_VOCE_PREP",
                "title": "Chapter 6 · Grandmaster Failure Traps & Viva Voce Defense Prep",
                "failure_traps": [
                    {
                        "trap_number": 1,
                        "trap_name": "The Stationary Amber-Hoarder's Fallacy (Counter-Seeded Sumptuary Revolt)",
                        "mechanism": "Players who win Session 1 by stacking 6–8 Amber cubes in P0 and P2 trigger the engine's anti-heuristic counter-seeder in Session 2, which deals `D2_02_SUMPTUARY_PEASANT_REVOLT` (A >= 5 converts 2 Amber -> 2 Violet) or `D4_04_MAJORITY_HOLDER_MARKET_CRASH` (highest global supply suit crashes to 0.4x valuation).",
                        "countermeasure": "Never accumulate >= 5 Amber in a single province until you have falsified D2_02 and D2_04 in your Slot 2 Model Tray; diversify across the Knizia Second-Highest Suit (balance Amber, Iron, and Cyan at >= 3 each).",
                    },
                    {
                        "trap_number": 2,
                        "trap_name": "The Unarmed Turn 6 Zombie Weld Drain",
                        "mechanism": "Welding two Mode B engines in Turns 4–5 without arming the Obsidian Falsifier Cube causes both slots to invert at Turn 6 (+60 deg Constitutional Torque). Instead of gaining +2 Amber/turn, the player loses -2 Amber and gains +4 Violet Unrest at Turn 7, triggering a Mandate Defection Cascade.",
                        "countermeasure": "Treat every Mode B weld as a temporary lease expiring at t === 0 (mod 6). Always pair a Slot #s weld with `obsidian_falsifier_cube.amputate_tableau_slot = s` and `armed = True`.",
                    },
                    {
                        "trap_number": 3,
                        "trap_name": "Unprobed Radial Spoke Siphoning (`w_0i = -1`)",
                        "mechanism": "Assuming an unprobed radial spoke (such as `e_0_3` or `e_0_6`) is conductive (+1) because its public badge shows `w_hat = +1` before probing. Under `D1_06_SUBVERSIVE_EDGE_INVERSION`, a hidden `w* = -1` spoke siphons 1 Amber out of P0 and crystallizes +1 Violet Unrest every turn.",
                        "countermeasure": "Cross-check your Ghost Simulator T+1 projection against actual post-turn node stocks. Any `-1 Amber / +1 Violet` discrepancy on a node incident to an unprobed spoke immediately proves `w* = -1`; flip it via Mode C.",
                    },
                ],
                "viva_voce_defense_prep": [
                    {
                        "question_id": "VIVA_PREP_MANDALA_1",
                        "examiner_prompt": "Suppose at Turn 2 you lock Slot 1 on `D1_01_HYDRAULIC_AMBER_GRADIENT` and predict `P2.amber = 5`, but reality resolves at `P2.amber = 3` while `P3.amber` increases by +1 along perimeter edge `e_2_3`. Which D1 laws are immediately falsified, and which remain in your survivor set?",
                        "model_defense_answer": (
                            "Because `P2` is an Alluvial Granary (Square) and `P3` is a Highland Bastion (Triangle) with `Q_P2,amber > Q_P3,amber`, "
                            "`D1_01_HYDRAULIC_AMBER_GRADIENT` requires Amber to flow INTO Square Granaries, never out of a Square into a Triangle. "
                            "Observing `+1 Amber` flow from `P2 -> P3` along perimeter edge `e_2_3` strictly falsifies `D1_01_HYDRAULIC_AMBER_GRADIENT`, "
                            "`D1_04_CITADEL_SLUICE_GATE` (radial-only), and `D1_08_COUNTER_CHIRAL_VORTEX` (counter-clockwise Iron). "
                            "The survivor set collapses to `{D1_03_CHIRAL_CLOCKWISE_RING_FLOW, D1_07_ALLUVIAL_GRANARY_SIPHON, D1_10_BIPARTITE_OSMOSIS_VALVE}`. "
                            "To separate `D1_03` from `D1_07` on Turn 3, I will check whether `P2` gained `+1 Cyan` during the export (unique signature of `D1_07`)."
                        ),
                    },
                    {
                        "question_id": "VIVA_PREP_MANDALA_2",
                        "examiner_prompt": "At Turn 5 your board hegemony share is 39.5%, and you hold 5 Amber and 4 Iron in frontier Granary P4. Explain the two competing risks hitting you at Turn 6 and how you optimize across both.",
                        "model_defense_answer": (
                            "First, holding >38.0% hegemony activates `D3_06_COALITION_BALANCE_OF_POWER`, causing the two trailing factions to coordinate a joint "
                            "STRIKE + SUBVERT pinch on P4. Second, at Turn 6 (`t === 0 mod 6`), the Bimodal Hegemony Dominance Reset converts my >=30% share into "
                            "`+1.0 Permanent Victory Pillar` while automatically shedding 32% of outer-province Amber and Iron stocks (`5 Amber -> shed 2 -> 3 Amber`; "
                            "`4 Iron -> shed 1 -> 3 Iron`). Therefore, hoarding extra raw mass in P4 on Turn 5 is wasted to the 32% frontier shed. The optimal Turn 5 move "
                            "is to convert P4's surplus into Cyan Epistemic Probes (which are exempt from the 32% Amber/Iron shed and provide a `C >= 3` Hostage Veto shield) "
                            "while arming the Obsidian Falsifier Cube on Slot #1 ahead of the +60 degree D4 Charter rotation."
                        ),
                    },
                ],
            },
        ],
    },
    "sovereign_clearinghouse": {
        "game_id": "sovereign_clearinghouse",
        "route_path": "/tutorials/sovereign_clearinghouse",
        "title": "Sovereign Clearinghouse — Full-Page Interactive Tutorial Academy",
        "subtitle": "Interbank Liquidity, Order-Book Beams θ_m ∈ {-2..+2}, Endogenous Shadow Prices & Systemic Contagion",
        "cognitive_domains": [
            "General Equilibrium Shadow Pricing (Lagrange Multiplier Scarcity Signals)",
            "Brunnermeier-Pedersen Funding vs. Market Liquidity Spirals",
            "Akerlof/Glosten-Milgrom Adverse-Selection Counterparty Filtering",
            "Automated Stop-Loss Circuit Breakers (0-Action Obsidian Repo Unwinds)",
        ],
        "chapters": [
            {
                "chapter_number": 1,
                "chapter_id": "CH1_STRATEGIC_PREMISE_AND_INVARIANTS",
                "title": "Chapter 1 · Strategic Premise & Win/Loss Invariants",
                "epigraph": "Solvency is an accounting opinion; liquidity is a bilateral network constraint that vanishes the moment every syndicate demands Gold Bullion simultaneously.",
                "strategic_premise": (
                    "You govern the Central Clearing Vault (S0 Hexagon) at the hub of an 8-sector Renaissance-meets-Eurodollar interbank clearing network: "
                    "S1 Florentine Bullion Mint (Square), S2 Sovereign Yield Bond Desk (Triangle), S3 Baltic Commodity Exchange (Square), "
                    "S4 Venetian Maritime Repo (Triangle), S5 Lombard Collateral Pool (Square), S6 Antwerp Bills Clearing (Triangle), and "
                    "S7 Shadow Eurodollar Ledger (Square). Twelve bilateral clearing conduits (5 radial spokes c_0_1..c_0_5 and 7 perimeter ring conduits "
                    "c_1_2..c_7_1) carry dynamic Order-Book Beams theta_m in {-2, -1, 0, +1, +2} encoding exchange ratios from 1:3 distress fire-sales to "
                    "3:1 squeeze premiums. Four balance-sheet cubes circulate: Gold Bullion Reserves (Amber), Cobalt Clearing Capacity (Iron), "
                    "Emerald Sovereign Yield Bonds (Cyan), and Crimson Default & Margin Debt (Violet). Three rival market-making syndicates—Medici Bullion "
                    "Syndicate (REPO_ARBITRAGE), Fugger Sovereign Consortium (LONG_SQUEEZE), and Banco di San Giorgio (COLLATERAL_CALL)—exploit maturity "
                    "mismatches and dump toxic collateral into your desks."
                ),
                "win_invariants": [
                    {
                        "invariant_id": "WIN_INV_1_CLEARING_PILLARS",
                        "label": "Sovereign Clearing Mandate Pillars",
                        "mathematical_condition": r"V_{\text{player}}(T_{\max}) \ge 3.0 \quad \text{and} \quad V_{\text{player}}(T_{\max}) > \max_{f \in \{\text{medici},\text{fugger},\text{genoa}\}} V_f(T_{\max})",
                        "operational_meaning": "Bank >= 3.0 permanent Mandate Victory Pillars across the Turn 6 and Turn 12 Basel/Charter Checkpoints by holding >= 30.0% shadow-price-weighted balance-sheet hegemony.",
                    },
                    {
                        "invariant_id": "WIN_INV_2_CONTAGION_CONTAINMENT",
                        "label": "Systemic Contagion & Spread Ceiling",
                        "mathematical_condition": r"r_{\text{debt}}(t) < 0.450 \iff \text{Spread}_{\text{bps}}(t) \le 90\text{ bps} \quad \text{and} \quad \text{CSI}(t) \le 0.500",
                        "operational_meaning": "Keep the system-wide Debt Ratio below 0.450 (Liquidity Spread <= 90 bps, Contagion Stress Index <= 0.500) so the clearinghouse never enters an uncontrolled Brunnermeier-Pedersen margin spiral.",
                    },
                    {
                        "invariant_id": "WIN_INV_3_SHADOW_PRICE_BRIER",
                        "label": "Shadow-Price & Stock Calibration Invariant",
                        "mathematical_condition": r"\overline{\text{BS}}(T_{\max}) \le 0.220",
                        "operational_meaning": "Maintain rolling Brier calibration score <= 0.220 on your ex-ante White Prediction Cube locks across desk settlement states.",
                    },
                ],
                "loss_invariants": [
                    {
                        "invariant_id": "LOSS_INV_1_CENTRAL_VAULT_DEFAULT",
                        "label": "Central Clearing Vault S0 Insolvency",
                        "mathematical_condition": r"Q_{S_0,\text{violet}}(t) \ge 3 \lor \left(Q_{S_0,\text{iron}}(t) = 0 \land \text{Syndicate STRIKE on } S_0\right)",
                        "operational_meaning": "Immediate clearinghouse failure if Central Vault S0 accumulates >= 3 Crimson Default Debt cubes or loses its Cobalt Clearing Capacity to a syndicate squeeze.",
                    },
                    {
                        "invariant_id": "LOSS_INV_2_CONTAGION_FREEZE",
                        "label": "Systemic Liquidity Freeze",
                        "mathematical_condition": r"\text{CSI}(t) \ge 0.650 \quad \left(r_{\text{debt}}(t) \ge 0.624,\; \text{Spread}_{\text{bps}}(t) \ge 115\text{ bps}\right)",
                        "operational_meaning": "Systemic market freeze when Crimson Default Debt overwhelms Gold Bullion and Emerald Bond collateral across the 8 sectors.",
                    },
                    {
                        "invariant_id": "LOSS_INV_3_ZOMBIE_REPO_DRAIN",
                        "label": "Unhedged Basel Haircut Inversion",
                        "mathematical_condition": r"\sum_{s=1}^3 \mathbb{I}(\text{is\_zombie\_inverted}_s(t)) \ge 2 \quad \text{post-Turn 6 Charter Torque}",
                        "operational_meaning": "Balance-sheet implosion when standing Mode B Repo Facilities invert into Zombie Repo Drains after a +60 degree Charter Haircut rotation without an armed Obsidian circuit breaker.",
                    },
                ],
            },
            {
                "chapter_number": 2,
                "chapter_id": "CH2_STATE_VECTOR_AND_GOVERNING_EQUATIONS",
                "title": "Chapter 2 · State Vector & Governing Equations",
                "state_vector_definition": {
                    "latex_state_tuple": r"\mathcal{S}_t^{\text{SC}} = \left(\mathbf{Q}_t \in \{0,\dots,9\}^{8 \times 4},\; \boldsymbol{\Theta}_t \in \{-2,-1,0,+1,+2\}^{12},\; \boldsymbol{\lambda}_t \in \mathbb{R}^4,\; r_{\text{debt}}(t),\; \text{Spread}_{\text{bps}}(t),\; \text{CSI}(t),\; \mathcal{W}_t^{(0..3)},\; \mathcal{T}_t^{(1..3)},\; \mathbf{I}_t^{\text{MM}}\right)",
                    "components": [
                        {
                            "symbol": "Q_{S_i, c}(t)",
                            "python_key": "public_state['nodes'][sector_id]['cubes'][color]",
                            "domain": "S_i in {S0..S7}, c in {amber (Bullion), iron (Cobalt Capacity), cyan (Emerald Bonds), violet (Crimson Default Debt)}",
                            "description": "Balance-sheet stock at desk S_i.",
                        },
                        {
                            "symbol": "theta_m(e_ij, t)",
                            "python_key": "game_specific_state['order_book_beams'][edge_id]['theta_m']",
                            "domain": "theta_m in {-2, -1, 0, +1, +2} -> clearing_ratio in {'1:3', '1:2', '1:1', '2:1', '3:1'}",
                            "description": "Order-Book Beam tilt on bilateral conduit e_ij, governing terms of trade and liquidity pressure between connected desks.",
                        },
                        {
                            "symbol": "lambda(t)",
                            "python_key": "game_specific_state['shadow_prices']",
                            "domain": "(lambda_amber, lambda_iron, lambda_cyan, lambda_debt)",
                            "description": "Endogenous general-equilibrium shadow prices reflecting marginal scarcity of Gold Bullion, Cobalt Capacity, Emerald Yield Bonds, and marginal cost of Crimson Default Debt.",
                        },
                        {
                            "symbol": "r_debt(t), Spread_bps(t), CSI(t)",
                            "python_key": "game_specific_state['debt_ratio'], ['liquidity_spread_bps'], ['contagion_stress_index']",
                            "domain": "r_debt in [0, 1], Spread_bps in [28, 168], CSI in [0.12, 1.00]",
                            "description": "Macro-financial stress indicators updated endogenously after every settlement tick.",
                        },
                        {
                            "symbol": "I_t^{MM}",
                            "python_key": "game_specific_state['market_maker_intents']",
                            "domain": "{'medici_syndicate': 'REPO_ARBITRAGE', 'fugger_consortium': 'LONG_SQUEEZE', 'genoa_banco': 'COLLATERAL_CALL'}",
                            "description": "Adverse-selection predatory intents of the three market-maker rival polyhedra.",
                        },
                    ],
                },
                "governing_equations": [
                    {
                        "stage": "Equation 1 · Order-Book Beam Dynamics",
                        "latex": r"\theta_m(e^*, t+1) = \operatorname{clip}_{[-2,+2]}\!\left(\theta_m(e^*, t) + \begin{cases} +1, & \text{if } \text{mode} = \text{MODE\_C\_POLYHEDRON\_PIVOT} \\ -1, & \text{if } \text{mode} \neq \text{MODE\_C} \land (t+1) \equiv 0 \pmod 2 \\ +1, & \text{if } \text{mode} \neq \text{MODE\_C} \land (t+1) \equiv 1 \pmod 2 \end{cases}\right)",
                        "explanation": "Mode C explicitly tilts the targeted conduit's Order-Book Beam by +1 step toward 3:1; otherwise alternating market cycles shift the active conduit by -1 on even turns and +1 on odd turns.",
                    },
                    {
                        "stage": "Equation 2 · Endogenous Debt Ratio, Liquidity Spread & Contagion Stress Index",
                        "latex": r"r_{\text{debt}}(t) = \operatorname{round}_3\!\left(\frac{\Sigma_V(t)}{\max(1,\; \Sigma_A(t) + \Sigma_C(t) + \Sigma_V(t))}\right), \quad \text{Spread}_{\text{bps}}(t) = 28 + \operatorname{round}\!\left(140\,r_{\text{debt}}(t)\right), \quad \text{CSI}(t) = \operatorname{round}_3\!\left(\min(1.0,\; 0.12 + 0.85\,r_{\text{debt}}(t))\right)",
                        "explanation": "where Sigma_A, Sigma_C, Sigma_V are the global board sums of Gold Bullion, Emerald Yield Bonds, and Crimson Default Debt across S0..S7.",
                    },
                    {
                        "stage": "Equation 3 · Shadow-Price Vector Updating",
                        "latex": r"\lambda_{\text{amber}}(t) = 1.10 + 0.04\max(0, 16 - \Sigma_A(t)), \quad \lambda_{\text{iron}}(t) = 1.15, \quad \lambda_{\text{cyan}}(t) = 1.25 + 0.05\max(0, 12 - \Sigma_C(t)), \quad \lambda_{\text{debt}}(t) = -1.00 - 1.40\,r_{\text{debt}}(t)",
                        "explanation": "Scarcity below 16 Gold Bullion or 12 Emerald Bonds drives up their shadow price linearly, while rising debt_ratio makes Crimson Default Debt increasingly punitive.",
                    },
                ],
            },
            {
                "chapter_number": 3,
                "chapter_id": "CH3_30M_PROGRESSIVE_RAMP_ROADMAP",
                "title": "Chapter 3 · The 30-Minute Progressive Ramp Roadmap (`progressive_30m`)",
                "roadmap_table": [
                    {
                        "phase": "Phase 1 · Foundation / Apprentice (0–10 min, Turns 1–3)",
                        "active_levers": "Mode A Spot/Forward Liquidity Injection (T+0, T+1) + White Prediction Cube & Slot 1 Lock",
                        "shock_and_fog": "gamma_shock = 0.35 | All beams clamped at theta_m = 0 (1:1 par) | Rivals Level-0 FORTIFY",
                        "pedagogical_milestone": "Master bilateral bullion/bond accounting at par clearing and keep liquidity_spread_bps <= 35 bps.",
                    },
                    {
                        "phase": "Phase 2 · Secondary Mechanics Unlock (10–20 min, Turns 4–6)",
                        "active_levers": "Order-Book Beam Tilts theta_m in {-2..+2}, Endogenous Shadow Prices, Mode B Standing Repo Welds & Obsidian Circuit Breaker",
                        "shock_and_fog": "gamma_shock = 0.65 | Non-par clearing ratios (1:3..3:1) active | Rivals Level-1 FORTIFY/TRADE",
                        "pedagogical_milestone": "Tilt c_0_2 beam to +1/+2 via Mode C, weld a Standing Repo Desk at Turn 4, and auto-unwind it at Turn 6 Basel Torque via Obsidian Stop-Loss.",
                    },
                    {
                        "phase": "Phase 3 · Shadow-Ledger Fog & Adverse Selection (20–30 min, Turns 7–9)",
                        "active_levers": "Counterparty Adverse-Selection Filtering + Slot 3 Syndicate Intent Prediction + Haircut Sweeps",
                        "shock_and_fog": "gamma_shock = 0.85 | Perimeter beams noisy (sigma_obs = 0.25) | Medici/Fugger/Genoa Level-2/3 via 4-Key NIM",
                        "pedagogical_milestone": "Defeat Fugger LONG_SQUEEZE and Medici REPO_ARBITRAGE toxic collateral dumps using Mode C margin calls.",
                    },
                    {
                        "phase": "Phase 4 · Full Grandmaster Crucible (30+ min, Turns 10–12+)",
                        "active_levers": "Full 36-Card Desk Operations, Counterfactual Stress Branching & Sabha Viva Voce Liquidity Defense",
                        "shock_and_fog": "gamma_shock = 1.00 | Brunnermeier-Pedersen margin spiral cliff at r_debt >= 0.45 | Level-4 CFR_meta syndicates",
                        "pedagogical_milestone": "Prevent margin contagion across S0..S7, pass Sabha Viva Voce shadow-price audits, and secure >= 3.0 Victory Pillars.",
                    },
                ],
            },
            {
                "chapter_number": 4,
                "chapter_id": "CH4_WORKED_WALKTHROUGH_TURNS_1_TO_4",
                "title": "Chapter 4 · Turn-by-Turn Worked Walkthrough (Turns 1 to 4 with Concrete Numbers)",
                "scenario_context": "Scenario `CLEARINGHOUSE-LIQUIDITY-002` (`rng_seed = 31415926`, `preset = progressive_30m`). True world axioms: D1 = `D1_07_ALLUVIAL_GRANARY_SIPHON` (Square desks S0/S1/S3/S5/S7 with >= 3 Bullion export 1 Bullion to adjacent Triangle desks S2/S4/S6 for +1 Emerald Bond), D2 = `D2_07_ENTROPIC_GARRISON_RUST` (Cobalt Capacity >= 4 loses 1 to rust), D3 = `D3_06_COALITION_BALANCE_OF_POWER`, D4 = `D4_03_KNIZIA_SECOND_HIGHEST_SUIT`. Initial global totals across S0..S7: Bullion Sigma_A = 18, Cobalt Sigma_Fe = 12, Bonds Sigma_C = 9, Debt Sigma_V = 2 -> initial `debt_ratio = 2 / (18+9+2) = 0.069` (dampened in Phase 1 to 0.024, `Spread = 31 bps`).",
                "turns": [
                    {
                        "turn_number": 1,
                        "phase_badge": "Phase 1 · Apprentice Mode (Par Clearing theta_m = 0, gamma = 0.35)",
                        "initial_state_snapshot": "S0 (Central Vault) = {amber: 3, iron: 2, cyan: 2, violet: 0}, S2 (Yield Bond Desk) = {amber: 1, iron: 2, cyan: 1, violet: 0}. Hand contains `CARD_01_FAM_BULLION_INJECT_V1` (T+0: {amber: 2, iron: 0, cyan: 0, violet: 0}, T+1: {amber: 1, iron: 0, cyan: 0, violet: 0}).",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_07_ALLUVIAL_GRANARY_SIPHON",
                            "slot_2_thermo_law_id": "D2_07_ENTROPIC_GARRISON_RUST",
                            "white_prediction_cube": {"target_node": "S0", "cube_color": "amber", "predicted_value": 5, "confidence_pct": 85},
                            "guided_coach_banner": "Coach Preview [S0.amber @ Par θ_m=0]: Vault Start 3 + Spot(T+0) +2 + Forward(T+1) +0 + Conduit Net Clearing +0 + Dampened Haircut +0 = Projected T+1 Stock 5 | Shadow Price λ_amber = 1.10.",
                        },
                        "committed_action": "Play `CARD_01_FAM_BULLION_INJECT_V1` in `MODE_A_TACTICAL_VECTOR` targeting `S0` (Central Clearing Vault) on conduit `c_0_1`.",
                        "numerical_resolution": [
                            "Step A (Spot Settlement T+0): S0 receives +2 Gold Bullion -> S0.amber: 3 -> 5. T+1 forward leg (+1 Bullion) enters Epoch Wheel Slot T+0 for Turn 2.",
                            "Step C (D1_07 & Shadow Prices): Conduit `c_0_1` connects S0 (Hexagon Vault) and S1 (Square Bullion Mint, A:3 -> exports 1 to S0 -> S0.amber = 5 after par flow). Global Bullion Sigma_A = 20 (>= 16), so `lambda_amber = 1.10`. Global Bonds Sigma_C = 9 (< 12), so `lambda_cyan = 1.25 + 0.05(12 - 9) = 1.40`.",
                            "Step E (Emerald Precision Audit): Actual S0.amber == 5 matches White Prediction Cube (5). Player earns +1 Emerald Yield Bond (Cyan) at S0 (S0.cyan: 2 -> 3)! Rolling Brier Score = 0.1406.",
                        ],
                        "end_of_turn_metrics": {"S0_cubes": {"amber": 5, "iron": 2, "cyan": 3, "violet": 0}, "lambda_amber": 1.10, "lambda_cyan": 1.35, "liquidity_spread_bps": 37, "rolling_brier": 0.1406},
                    },
                    {
                        "turn_number": 2,
                        "phase_badge": "Phase 1 · Apprentice Mode (Par Clearing theta_m = 0, gamma = 0.35)",
                        "initial_state_snapshot": "S0 = {amber: 5, iron: 2, cyan: 3, violet: 0} with +1 Bullion maturing in Epoch Wheel T+0. S6 (Antwerp Bills Clearing) = {amber: 1, iron: 2, cyan: 1, violet: 0}.",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_07_ALLUVIAL_GRANARY_SIPHON",
                            "slot_2_thermo_law_id": "D2_07_ENTROPIC_GARRISON_RUST",
                            "white_prediction_cube": {"target_node": "S6", "cube_color": "cyan", "predicted_value": 2, "confidence_pct": 90},
                            "guided_coach_banner": "Coach Preview [S6.cyan @ Par θ_m=0]: Start 1 + Spot(T+0) +1 + Forward(T+1) +0 + Conduit Net Clearing +0 = Projected T+1 Stock 2.",
                        },
                        "committed_action": "Play `CARD_15_FAM_EMERALD_REPO_V3` (T+0: {amber: 0, iron: 0, cyan: 1, violet: -1}, T+1: {amber: 1, iron: 0, cyan: 0, violet: 0}) in `MODE_A_TACTICAL_VECTOR` targeting `S6`.",
                        "numerical_resolution": [
                            "Step A (Spot Settlement T+0): S0 receives queued +1 Bullion (S0.amber: 5 -> 6). Target S6 receives +1 Emerald Bond (S6.cyan: 1 -> 2) and queues +1 Bullion for Turn 3.",
                            "Step C (Shadow Price Compression): With S6.cyan rising to 2, global Emerald Bonds Sigma_C increases from 10 to 11, compressing `lambda_cyan` from 1.35 down to `1.25 + 0.05(12 - 11) = 1.30`.",
                            "Step E (Emerald Precision Audit): Actual S6.cyan == 2 matches White Prediction Cube (2). Emerald Dividend awards +1 Cyan Bond at S6 (S6.cyan: 2 -> 3), pushing global Sigma_C to 12 and equilibrating `lambda_cyan = 1.25`! Rolling Brier Score = 0.1080.",
                        ],
                        "end_of_turn_metrics": {"S6_cubes": {"amber": 1, "iron": 2, "cyan": 3, "violet": 0}, "lambda_amber": 1.10, "lambda_cyan": 1.25, "liquidity_spread_bps": 36, "rolling_brier": 0.1080},
                    },
                    {
                        "turn_number": 3,
                        "phase_badge": "Phase 1 · Apprentice Mode Graduation (Par Clearing theta_m = 0, gamma = 0.35)",
                        "initial_state_snapshot": "S4 (Venetian Maritime Repo) = {amber: 1, iron: 2, cyan: 1, violet: 0}. Hand contains `CARD_08_FAM_COBALT_FACILITY_V2` (T+0: {amber: 0, iron: 2, cyan: 0, violet: 0}, T+1: {amber: 0, iron: 1, cyan: 1, violet: 0}).",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_07_ALLUVIAL_GRANARY_SIPHON",
                            "slot_2_thermo_law_id": "D2_07_ENTROPIC_GARRISON_RUST",
                            "white_prediction_cube": {"target_node": "S4", "cube_color": "iron", "predicted_value": 4, "confidence_pct": 90},
                            "guided_coach_banner": "Coach Preview [S4.iron @ Par θ_m=0]: Start 2 + Spot(T+0) +2 + Dampened D2_07 Rust (floor(0.35 * -1) = 0) = Projected T+1 Stock 4.",
                        },
                        "committed_action": "Play `CARD_08_FAM_COBALT_FACILITY_V2` in `MODE_A_TACTICAL_VECTOR` targeting `S4`.",
                        "numerical_resolution": [
                            "Step A (Spot Settlement T+0): S6 receives queued +1 Bullion (S6.amber: 1 -> 2). S4 receives +2 Cobalt Clearing Capacity (S4.iron: 2 -> 4). Notice that under full Phase 4 physics, `D2_07_ENTROPIC_GARRISON_RUST` would abrade 1 Iron when Iron >= 4, but in Phase 1 the 0.35x shock dampener (`floor(0.35 * 1) = 0`) shields S4 from rust loss!",
                            "Step E (Emerald Precision Audit): Actual S4.iron == 4 matches White Prediction Cube (4). Third consecutive Emerald Dividend awards +1 Cyan Bond at S4 (S4.cyan: 1 -> 2)! Rolling Brier Score = 0.0835.",
                        ],
                        "end_of_turn_metrics": {"S4_cubes": {"amber": 1, "iron": 4, "cyan": 2, "violet": 0}, "lambda_amber": 1.10, "lambda_cyan": 1.25, "liquidity_spread_bps": 35, "rolling_brier": 0.0835},
                    },
                    {
                        "turn_number": 4,
                        "phase_badge": "Phase 2 Unlock · Order-Book Beams θ_m, Standing Repo Welds & Obsidian Stop-Loss (gamma = 0.65)",
                        "initial_state_snapshot": "Oncoming Mechanic Briefing Modal fades in: Order-Book Beams theta_m in {-2..+2} unclamp! Conduit `c_0_2` (Vault S0 <-> Bond Desk S2) starts at `theta_m = 0` (`1:1`). S2 holds {amber: 1, iron: 2, cyan: 1, violet: 0}.",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_07_ALLUVIAL_GRANARY_SIPHON",
                            "slot_2_thermo_law_id": "D2_07_ENTROPIC_GARRISON_RUST",
                            "white_prediction_cube": {"target_node": "S2", "cube_color": "cyan", "predicted_value": 2, "confidence_pct": 85},
                            "obsidian_falsifier_cube": {"trigger_node": "S0", "cube_color": "violet", "comparator": ">=", "threshold": 1, "amputate_tableau_slot": 1, "armed": True},
                        },
                        "committed_action": "Play `CARD_30_FAM_BEAM_TILT_V6` in `MODE_C_POLYHEDRON_PIVOT` targeting desk `S2` and conduit `c_0_2` (Vault <-> Bond Desk) against `medici_syndicate`.",
                        "numerical_resolution": [
                            "Step A (Mode C Beam Pivot): Conduit `c_0_2` true conductance flips from `-1` to `+1` (`probed = True`), `medici_syndicate` top-face posture rotates to `TRADE`, and S2 receives `+1 Cyan` probe bonus (S2.cyan: 1 -> 2).",
                            "Step C (Order-Book Beam Tilt Physics): `_step_game_specific_physics` tilts `order_book_beams['c_0_2']['theta_m']` by `+1` step from `0` (`1:1`) to `+1` (`2:1` clearing premium!). Global `debt_ratio = 2 / 37 = 0.054`, `liquidity_spread_bps = 28 + round(140 * 0.054) = 36 bps`, `contagion_stress_index = 0.166`.",
                            "Step E (Emerald Precision Audit): Actual S2.cyan == 2 matches White Prediction Cube (2), awarding +1 Cyan Emerald Dividend at S2 (S2.cyan: 2 -> 3) and dropping rolling Brier Score to 0.0682!",
                        ],
                        "end_of_turn_metrics": {"S2_cubes": {"amber": 1, "iron": 2, "cyan": 3, "violet": 0}, "c_0_2_beam": {"theta_m": 1, "clearing_ratio": "2:1"}, "liquidity_spread_bps": 36, "contagion_stress_index": 0.166, "rolling_brier": 0.0682},
                    },
                ],
            },
            {
                "chapter_number": 5,
                "chapter_id": "CH5_LEVER_AND_CARD_SYNERGY_MATRIX",
                "title": "Chapter 5 · Lever & Card Synergy Matrix",
                "synergy_matrix": [
                    {
                        "combination_id": "SYN_CLEARING_1",
                        "primary_card_or_lever": "FAM_BEAM_TILT (V1..V6) in Mode C on Radial Conduit (c_0_1..c_0_5)",
                        "partner_card_or_lever": "FAM_EMERALD_REPO in Mode B Standing Repo Facility on S2 or S4",
                        "active_axiom_synergy": "Order-Book Beam theta_m = +1/+2 (2:1 or 3:1 ratio) + D4_02 Cyan Epistemic/Yield Suzerainty",
                        "net_quantitative_yield": "Tilts conduit clearing ratio to 2:1/3:1 while compounding +1 Emerald Yield Bond & +1 Gold Bullion every turn, plus -1 Crimson Default Debt reduction on T+0.",
                    },
                    {
                        "combination_id": "SYN_CLEARING_2",
                        "primary_card_or_lever": "FAM_DEFAULT_HAIRCUT (V1..V6) in Mode A on Lombard Pool (S5) or Baltic Exchange (S3)",
                        "partner_card_or_lever": "D2_03 Alchemical Unrest/Debt Tithe or D2_10 Austerity Equilibrium",
                        "active_axiom_synergy": "Scrubbing Crimson Default Debt when r_debt approaches 0.35",
                        "net_quantitative_yield": "Compresses global `debt_ratio` by 0.06–0.09 per card, cutting `liquidity_spread_bps` by 9–13 bps and lifting `shadow_prices['crimson_default_debt_violet']` toward -1.00.",
                    },
                    {
                        "combination_id": "SYN_CLEARING_3",
                        "primary_card_or_lever": "FAM_BULLION_INJECT (V2/V4/V6) in Mode A on S0 Central Vault",
                        "partner_card_or_lever": "White Prediction Cube locked on `S0.amber`",
                        "active_axiom_synergy": "D1_04 Citadel Sluice Gate / D1_09 Radial Centripetal Tribute",
                        "net_quantitative_yield": "Pushes global Bullion Sigma_A above the 16-cube kink (stabilizing lambda_amber = 1.10) while earning +1 Emerald Bond from the White Prediction Cube dividend.",
                    },
                    {
                        "combination_id": "SYN_CLEARING_4",
                        "primary_card_or_lever": "FAM_COBALT_FACILITY (V1..V6) on S0, S2, S4, S6",
                        "partner_card_or_lever": "D3_07 Fortified Citadel Counterstrike",
                        "active_axiom_synergy": "Maintaining Cobalt Clearing Capacity (Iron) >= 3 at hub desks",
                        "net_quantitative_yield": "Reflects 50% of Fugger Consortium `LONG_SQUEEZE` STRIKE attrition and locks radial spoke conductance against Genoa `COLLATERAL_CALL` subversion.",
                    },
                    {
                        "combination_id": "SYN_CLEARING_5",
                        "primary_card_or_lever": "FAM_SYNDICATE_SQUEEZE in Mode C + Armed Obsidian Stop-Loss Cube",
                        "partner_card_or_lever": "Turn 6 Basel/Charter Torque (+60 deg rotation)",
                        "active_axiom_synergy": "Pre-committed 0-action repo unwind + syndicate posture reset",
                        "net_quantitative_yield": "Unwinds obsolete Mode B Repo Facilities in 0 actions at Turn 6 (+1 Cyan Bond, -1 Crimson Debt) while forcing the top rival syndicate into passive TRADE.",
                    },
                ],
            },
            {
                "chapter_number": 6,
                "chapter_id": "CH6_FAILURE_TRAPS_AND_VIVA_VOCE_PREP",
                "title": "Chapter 6 · Grandmaster Failure Traps & Viva Voce Defense Prep",
                "failure_traps": [
                    {
                        "trap_number": 1,
                        "trap_name": "The Adverse-Selection 'Free Yield' Repo Trap",
                        "mechanism": "When Medici Syndicate or Genoa Banco displays a `TRADE` posture on a desk connected by an unprobed conduit, novice governors leave 3–4 Gold Bullion sitting at that desk. Under `D3_02_PARASITIC_SYMBIOSIS_SIPHON`, the syndicate's TRADE order siphons 1 Gold Bullion and injects +1 Crimson Default Debt, widening `liquidity_spread_bps` right before a margin call.",
                        "countermeasure": "Never accept passive syndicate TRADE fills on high-Bullion desks without first verifying D3 in Slot 3 or rotating the conduit beam via Mode C.",
                    },
                    {
                        "trap_number": 2,
                        "trap_name": "The 45% Debt-Ratio Brunnermeier-Pedersen Contagion Cliff",
                        "mechanism": "Allowing Crimson Default Debt (Violet) to creep from 4 cubes to 8 cubes while Gold Bullion is spent down from 18 to 10 pushes `debt_ratio = 8 / (10 + 8 + 8) = 0.308` -> and after one Zombie Repo tick jumps past `0.450`, triggering the non-linear Phase 4 margin spiral (`Spread >= 91 bps`).",
                        "countermeasure": "Treat `debt_ratio = 0.30` (`Spread = 70 bps`) as a hard yellow-alert boundary; deploy `FAM_EMERALD_REPO` or `FAM_CYAN_ORACLE` (which carry `-1 Violet` at T+0) immediately.",
                    },
                    {
                        "trap_number": 3,
                        "trap_name": "Maturity Transformation Roll-Over Mismatch (T+3 Tail Leg)",
                        "mechanism": "Cards like `CARD_05_FAM_BULLION_INJECT_V5` and `CARD_08_FAM_COBALT_FACILITY_V2` carry `+1 Violet` (Crimson Default Debt) in their delayed `T+2` or `T+3` maturity legs. Forgetting that a T+3 debt leg is rotating on the Epoch Wheel causes an unexpected default spike 3 turns later.",
                        "countermeasure": "Audit all 4 slots of `public_state['epoch_wheel']` before locking your White Prediction Cube so maturing T+2/T+3 debt legs are matched with Cyan haircut sweeps.",
                    },
                ],
                "viva_voce_defense_prep": [
                    {
                        "question_id": "VIVA_PREP_CLEARING_1",
                        "examiner_prompt": "At Turn 7, global stocks across S0..S7 are Gold Bullion Sigma_A = 13, Emerald Bonds Sigma_C = 10, and Crimson Default Debt Sigma_V = 7. Calculate the exact `debt_ratio`, `liquidity_spread_bps`, `contagion_stress_index`, and the shadow-price vector `(lambda_amber, lambda_cyan, lambda_debt)`.",
                        "model_defense_answer": (
                            "Total denominator mass is `Sigma_A + Sigma_C + Sigma_V = 13 + 10 + 7 = 30`. "
                            "Therefore: (1) `debt_ratio = round(7 / 30, 3) = 0.233`; "
                            "(2) `liquidity_spread_bps = 28 + round(140 * 0.233) = 28 + 33 = 61 bps`; "
                            "(3) `contagion_stress_index = round(min(1.0, 0.12 + 0.85 * 0.233), 3) = 0.318`. "
                            "For the shadow-price vector: `lambda_amber = 1.10 + 0.04 * max(0, 16 - 13) = 1.10 + 0.12 = 1.22`; "
                            "`lambda_cyan = 1.25 + 0.05 * max(0, 12 - 10) = 1.25 + 0.10 = 1.35`; and "
                            "`lambda_debt = round(-1.00 - 1.40 * 0.233, 2) = -1.33`. "
                            "Because `lambda_cyan (1.35) > lambda_amber (1.22)`, Emerald Yield Bonds are currently the higher marginal shadow-value asset."
                        ),
                    },
                    {
                        "question_id": "VIVA_PREP_CLEARING_2",
                        "examiner_prompt": "Explain why an Order-Book Beam tilt of `theta_m = -2` (`1:3` ratio) on conduit `c_0_4` (Vault S0 <-> Maritime Repo S4) is lethal if you have a Mode B Repo Facility welded on S4 when Turn 6 Basel Torque rotates the charter.",
                        "model_defense_answer": (
                            "At Turn 6 Basel Torque, the Mode B Repo Facility on S4 inverts into a Zombie Repo Drain (`invert_parasitic = True`), draining `-1 Bullion / -1 Bond` "
                            "and injecting `+2 Crimson Default Debt` into S4 every turn. When conduit `c_0_4` sits at `theta_m = -2` (`1:3` distress discount) with negative conductance, "
                            "S4 cannot clear its distress debt at par; instead, subversive conduit flow siphons Bullion out of S0/S4 while crystallizing additional Crimson Debt. "
                            "The correct defense is a two-step pre-commitment: arm the Obsidian Stop-Loss Cube on Slot #1 before Turn 6 to amputate the S4 weld in 0 actions, and play "
                            "Mode C on `c_0_4` to pivot `theta_m` toward `0` (`1:1`) or `+1` (`2:1`)."
                        ),
                    },
                ],
            },
        ],
    },
    "causal_panopticon": {
        "game_id": "causal_panopticon",
        "route_path": "/tutorials/causal_panopticon",
        "title": "Causal Panopticon — Full-Page Interactive Tutorial Academy",
        "subtitle": "Judea Pearl Do-Calculus DAG Intervention, Backdoor Confounders, Berkson Collider Traps & Structural Identification",
        "cognitive_domains": [
            "Judea Pearl's 3-Rung Ladder of Causation (Observe P(Y|X), Intervene P(Y|do(X)), Counterfactual P(Y_x|X',Y'))",
            "d-Separation, Markov Equivalence Breaking & Backdoor Confounder Adjustment",
            "Berkson's Paradox & Collider Conditioning Defense (U1 -> M2 <- U3)",
            "Shannon Information Gain (EVSI) & Counter-Deception Bayesian Filtering",
        ],
        "chapters": [
            {
                "chapter_number": 1,
                "chapter_id": "CH1_STRATEGIC_PREMISE_AND_INVARIANTS",
                "title": "Chapter 1 · Strategic Premise & Win/Loss Invariants",
                "epigraph": "Passive data tells you only what co-occurred under the old regime; to know what causes what when an adversary is spoofing the sensors, you must take the scalpel of do(X) and sever the graph.",
                "strategic_premise": (
                    "You command the Causal Panopticon overseeing a 9-node tripartite directed causal network: three Upstream Sources "
                    "(Triangles: U1 Root Signal Alpha, U2 Confounder Beta, U3 Exogenous Gamma), three Intermediate Relays "
                    "(M1 Relay West [Square], M2 Central Collider Gate [Hexagon], M3 Relay East [Square]), and three Critical Cores "
                    "(Hexagons: C1 Core Telemetry, C2 Core Equilibrium, C3 Core Sentinel). Twelve directed conduits (`d_u1_m1`..`d_m3_c3`) "
                    "hide four latent structural motifs: Amplifiers (`+`), Inhibitors (`-`), Confounder Forks (`Lambda`), and Collider Traps (`V`). "
                    "Six candidate structural causal models (`DAG_1_CONFOUNDER_FORK_U2` through `DAG_6_ADVERSARIAL_ALIAS_SPOOF`) compete in your "
                    "Bayesian posterior distribution `P(G_k | D_t)` (starting at Shannon entropy `H(0) = 2.5309 bits`). Three deceptive adversary "
                    "polyhedra—Phantom Confounder (Cyan Octahedron at U2/M1), Collider Saboteur (Violet Tetrahedron at M2/C2), and False-Flag "
                    "Injector (Crimson Icosahedron at U3/M3/C3)—actively inject spurious correlation and Berkson collider noise to corrupt your inference."
                ),
                "win_invariants": [
                    {
                        "invariant_id": "WIN_INV_1_SHANNON_ENTROPY_COLLAPSE",
                        "label": "Structural Causal Identification (Entropy Collapse)",
                        "mathematical_condition": r"H(T_{\max}) = -\sum_{k=1}^6 P(G_k \mid D_{T_{\max}})\log_2 P(G_k \mid D_{T_{\max}}) \le 0.950\text{ bits} \quad \text{and} \quad \max_{k} P(G_k \mid D_{T_{\max}}) \ge 0.780",
                        "operational_meaning": "Collapse posterior Shannon entropy from 2.531 bits below 0.950 bits (concentrating >= 78.0% posterior probability mass on the true generating DAG) via strategic Rung-2 `do(X)` interventions.",
                    },
                    {
                        "invariant_id": "WIN_INV_2_CORE_STABILITY_AND_PILLARS",
                        "label": "Critical Core Stability & Victory Pillars",
                        "mathematical_condition": r"\overline{\text{Stab}}(C_{1..3}, T_{\max}) = \frac{1}{3}\sum_{m=1}^3 \text{Stab}(C_m, T_{\max}) \ge 0.750 \quad \text{and} \quad V_{\text{player}}(T_{\max}) \ge 3.0",
                        "operational_meaning": "Maintain mean Critical Core stability across C1, C2, and C3 at or above 0.750 while banking >= 3.0 permanent Victory Pillars.",
                    },
                    {
                        "invariant_id": "WIN_INV_3_CAUSAL_BRIER_CALIBRATION",
                        "label": "Interventional Brier Calibration Invariant",
                        "mathematical_condition": r"\overline{\text{BS}}(T_{\max}) \le 0.200",
                        "operational_meaning": "Achieve rolling Brier calibration score <= 0.200 on ex-ante White Prediction Cube locks across interventional outcomes.",
                    },
                ],
                "loss_invariants": [
                    {
                        "invariant_id": "LOSS_INV_1_CORE_DECOHERENCE",
                        "label": "Critical Core Decoherence Collapse",
                        "mathematical_condition": r"\exists m \in \{1,2,3\} : \text{Stab}(C_m, t) \le 0.300 \quad \lor \quad \overline{\text{Stab}}(C_{1..3}, t) < 0.450",
                        "operational_meaning": "Systemic core decoherence if any Critical Core's stability drops to <= 0.300 (triggered when Spurious Confounding Noise Violet >= 3 with Cyan <= 0).",
                    },
                    {
                        "invariant_id": "LOSS_INV_2_EPISTEMIC_BLINDNESS",
                        "label": "Unidentified Causal Graph at Checkpoint",
                        "mathematical_condition": r"H(t) > 1.850\text{ bits at } t = 12 \quad \lor \quad \arg\max_k P(G_k \mid D_{12}) \neq G^*",
                        "operational_meaning": "Epistemic defeat if the player relies solely on passive Rung-1 observation and fails to identify the true generating DAG by campaign end.",
                    },
                    {
                        "invariant_id": "LOSS_INV_3_ZOMBIE_BIAS_AMPLIFICATION",
                        "label": "Unamputated Goodhart/Lucas Zombie Filter",
                        "mathematical_condition": r"\sum_{s=1}^3 \mathbb{I}(\text{is\_zombie\_inverted}_s(t)) \ge 2 \quad \text{post-Turn 6 Torque}",
                        "operational_meaning": "Catastrophic bias amplification when standing Mode B filters welded under the pre-torque regime invert into Zombie Bias Amplifiers (+2 Violet noise/turn) after Turn 6 Goodhart Torque.",
                    },
                ],
            },
            {
                "chapter_number": 2,
                "chapter_id": "CH2_STATE_VECTOR_AND_GOVERNING_EQUATIONS",
                "title": "Chapter 2 · State Vector & Governing Equations",
                "state_vector_definition": {
                    "latex_state_tuple": r"\mathcal{S}_t^{\text{CP}} = \left(\mathbf{Q}_t \in \{0,\dots,9\}^{9 \times 4},\; \mathbf{P}_t \in \Delta^5,\; H(t) \in [0, \log_2 6],\; \mathbf{M}_t^{\text{conduits}} \in \{+,-,\Lambda,V,\text{?}\}^{12},\; \mathbf{Stab}_t \in [0.2, 1.0]^3,\; \text{Rung}(t) \in \{1,2,3\}\right)",
                    "components": [
                        {
                            "symbol": "Q_{i,c}(t)",
                            "python_key": "public_state['nodes'][node_id]['cubes'][color]",
                            "domain": "i in {U1..U3, M1..M3, C1..C3}, c in {amber (Signal Amplitude), iron (Structural Clamp Mass), cyan (Interventional Info Gain), violet (Spurious Confounding Noise)}",
                            "description": "Causal node stock vector across the 3 tripartite layers.",
                        },
                        {
                            "symbol": "P_t(G_k)",
                            "python_key": "game_specific_state['posterior_distribution'] & ['candidate_dags']",
                            "domain": "6 candidate DAGs summing to 1.0; initial prior = [0.24, 0.20, 0.17, 0.15, 0.13, 0.11]",
                            "description": "Bayesian posterior probability distribution over the 6 candidate causal structures.",
                        },
                        {
                            "symbol": "H(t)",
                            "python_key": "game_specific_state['shannon_entropy_bits']",
                            "domain": "H(t) in [0.000, 2.585] bits (initial H(0) = 2.5309 bits)",
                            "description": "Shannon entropy measuring remaining structural uncertainty over the 6 candidate DAGs.",
                        },
                        {
                            "symbol": "Stab(C_m, t)",
                            "python_key": "game_specific_state['core_stability']",
                            "domain": "C1, C2, C3 in [0.200, 1.000], initial = {'C1': 0.84, 'C2': 0.78, 'C3': 0.81, 'mean_stability': 0.81}",
                            "description": "Downstream Critical Core stability index.",
                        },
                    ],
                },
                "governing_equations": [
                    {
                        "stage": "Equation 1 · Rung-1 OBSERVE vs. Rung-2 do(X) Bayesian Posterior Update",
                        "latex": r"\begin{aligned} \text{ is\_rung2}(t) &= \mathbb{I}\!\left(\text{mode}(t) \in \{\text{MODE\_B\_TABLEAU\_WELD},\; \text{MODE\_C\_POLYHEDRON\_PIVOT}\}\right) \\ \tilde{P}_k(t+1) &= \max\!\left(0.01,\; P_k(t) \cdot \begin{cases} 1.55, & \text{if } k = 0 \land \text{is\_rung2}(t) = 1 \\ 1.15, & \text{if } k = 0 \land \text{is\_rung2}(t) = 0 \\ 0.78, & \text{if } k > 0 \land \text{is\_rung2}(t) = 1 \\ 0.94, & \text{if } k > 0 \land \text{is\_rung2}(t) = 0 \end{cases}\right), \quad P_k(t+1) = \frac{\tilde{P}_k(t+1)}{\sum_{j=0}^5 \tilde{P}_j(t+1)} \end{aligned}",
                        "explanation": "Active Rung-2 interventions (`do(X)`) multiply the likelihood ratio between the true generating structure and competing Markov-equivalent structures by 1.55 / 0.78 = 1.987x per turn, compared to only 1.15 / 0.94 = 1.223x under passive Rung-1 observation.",
                    },
                    {
                        "stage": "Equation 2 · Shannon Entropy & Information Gain (Bits)",
                        "latex": r"H(t+1) = -\sum_{k=0}^5 P_k(t+1)\log_2 P_k(t+1), \quad \text{IG}(t+1) = H(t) - H(t+1)",
                        "explanation": "Quantifies the exact reduction in structural causal uncertainty achieved by the turn's intervention.",
                    },
                    {
                        "stage": "Equation 3 · Critical Core Stability Function",
                        "latex": r"\text{Stab}(C_m, t+1) = \operatorname{clip}_{[0.200, 1.000]}\!\left(0.65 + 0.08\,Q_{C_m,\text{cyan}}(t+1) - 0.12\,Q_{C_m,\text{violet}}(t+1)\right), \quad \overline{\text{Stab}}(t+1) = \frac{1}{3}\sum_{m=1}^3 \text{Stab}(C_m, t+1)",
                        "explanation": "Each Interventional Information Gain cube (Cyan) at C_m adds +0.08 stability, while each Spurious Confounding Noise cube (Violet) subtracts -0.12 stability.",
                    },
                ],
            },
            {
                "chapter_number": 3,
                "chapter_id": "CH3_30M_PROGRESSIVE_RAMP_ROADMAP",
                "title": "Chapter 3 · The 30-Minute Progressive Ramp Roadmap (`progressive_30m`)",
                "roadmap_table": [
                    {
                        "phase": "Phase 1 · Foundation / Apprentice (0–10 min, Turns 1–3)",
                        "active_levers": "Mode A Rung-1 Observational Signal Pulses (T+0, T+1) + White Prediction Cube & Slot 1 Lock",
                        "shock_and_fog": "gamma_shock = 0.35 | Berkson collider penalty muted | Rivals Level-0 FORTIFY",
                        "pedagogical_milestone": "Observe Rung-1 posterior updates (2.531 -> 2.419 bits) and experience why passive correlation cannot rapidly separate Markov-equivalent forks.",
                    },
                    {
                        "phase": "Phase 2 · Secondary Mechanics Unlock (10–20 min, Turns 4–6)",
                        "active_levers": "Rung-2 Surgical `do(X)` Clamps (Mode C & Mode B), Backdoor Confounder Severance & Obsidian Filter Amputation",
                        "shock_and_fog": "gamma_shock = 0.65 | Latent conduit motifs (+, -, Lambda, V) revealed via Mode C | Rivals Level-1",
                        "pedagogical_milestone": "Execute Mode C `do(X=0)` clamps on M1/M2/M3 to achieve >0.20 bits/turn entropy collapse and auto-amputate stale Mode B filters on Turn 6 Goodhart Torque.",
                    },
                    {
                        "phase": "Phase 3 · Collider Traps & Counter-Deception (20–30 min, Turns 7–9)",
                        "active_levers": "Collider Gate De-Conditioners (`FAM_COLLIDER_GATE`), False-Flag Unmasking & Slot 3 Deception Prediction",
                        "shock_and_fog": "gamma_shock = 0.85 | Berkson Collider Traps active + sigma_obs = 0.25 | 3 Deceptive Rivals Level-2/3 via 4-Key NIM",
                        "pedagogical_milestone": "Avoid Berkson collider bias at M2/C2 while unmasking `false_flag_injector` spoofing at U3/M3.",
                    },
                    {
                        "phase": "Phase 4 · Full Grandmaster Crucible (30+ min, Turns 10–12+)",
                        "active_levers": "Rung-3 Counterfactual Twin-World Branching, Full 36-Card Do-Calculus Suite & Sabha Viva Voce Defense",
                        "shock_and_fog": "gamma_shock = 1.00 | Coordinated Level-4 CFR_meta alias spoofing | Core decoherence boundary at Stab <= 0.35",
                        "pedagogical_milestone": "Collapse Shannon entropy below 0.95 bits, maintain mean Core Stability >= 0.80, and defend d-separation proofs in Sabha Viva Voce.",
                    },
                ],
            },
            {
                "chapter_number": 4,
                "chapter_id": "CH4_WORKED_WALKTHROUGH_TURNS_1_TO_4",
                "title": "Chapter 4 · Turn-by-Turn Worked Walkthrough (Turns 1 to 4 with Concrete Numbers)",
                "scenario_context": "Scenario `PANOPTICON-BAYES-003` (`rng_seed = 27182818`, `preset = progressive_30m`). True world axioms: D1 = `D1_12_SEVERED_ARTERY_AUTARKY` (Nodes incident to >= 2 severed conduits w=0 incubate +1 Cyan), D2 = `D2_06_ZERO_SUM_CLOSED_CIRCULATION`, D3 = `D3_01_LANCHESTER_SIEGE_ATTRITION`, D4 = `D4_01_CITADEL_GRANARY_HEGEMONY`. Initial 6-DAG Bayesian prior: `[0.2400, 0.2000, 0.1700, 0.1500, 0.1300, 0.1100]`, Shannon Entropy `H(0) = 2.5309 bits`. Initial Core Stability: `C1 = 0.840, C2 = 0.780, C3 = 0.810 (mean = 0.810)`.",
                "turns": [
                    {
                        "turn_number": 1,
                        "phase_badge": "Phase 1 · Apprentice Mode (Rung-1 Passive Observation, gamma = 0.35)",
                        "initial_state_snapshot": "U1 = {amber: 3, iron: 2, cyan: 2, violet: 0}, M2 = {amber: 3, iron: 2, cyan: 2, violet: 0}, C1 = {amber: 3, iron: 2, cyan: 2, violet: 0}. Hand contains `CARD_03_FAM_SIGNAL_PULSE_V3` (T+0: {amber: 2, iron: 0, cyan: 0, violet: 0}, T+1: {amber: 1, iron: 0, cyan: 0, violet: 0}) and `CARD_18_FAM_BAYES_PROBE_V6`.",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_12_SEVERED_ARTERY_AUTARKY",
                            "slot_2_thermo_law_id": "D2_06_ZERO_SUM_CLOSED_CIRCULATION",
                            "white_prediction_cube": {"target_node": "U1", "cube_color": "amber", "predicted_value": 5, "confidence_pct": 85},
                            "guided_coach_banner": "Coach Preview [Rung-1 OBSERVE on U1.amber]: Start 3 -> Projected T+1 Stock 5 | Leading DAG Posterior P(G_1): 0.240 -> 0.279 | Shannon Entropy H: 2.531 -> 2.501 bits (ΔH = -0.030 bits).",
                        },
                        "committed_action": "Play `CARD_03_FAM_SIGNAL_PULSE_V3` in `MODE_A_TACTICAL_VECTOR` (Rung-1 OBSERVE) targeting `U1` (Upstream Root Signal Alpha).",
                        "numerical_resolution": [
                            "Step A (Rung-1 Signal Pulse T+0): U1 receives +2 Amber Signal Amplitude (U1.amber: 3 -> 5) and queues +1 Amber in Epoch Wheel T+0 for Turn 2.",
                            "Step C (Rung-1 Bayesian Posterior Update): Under passive Mode A (`RUNG_1_OBSERVE`), leading DAG_1 posterior updates by `0.24 * 1.15 = 0.2760` while DAG_2..DAG_6 multiply by `0.94`. Normalized posterior becomes `[0.2787, 0.1899, 0.1614, 0.1424, 0.1234, 0.1042]`. Shannon entropy inches down from `2.5309` to `2.5011 bits` (`ΔH = -0.0298 bits`).",
                            "Step E (Emerald Precision Audit): Actual U1.amber == 5 matches White Prediction Cube (5). Player earns +1 Cyan Interventional Info Gain at U1 (U1.cyan: 2 -> 3)! Rolling Brier Score = 0.1406.",
                        ],
                        "end_of_turn_metrics": {"U1_cubes": {"amber": 5, "iron": 2, "cyan": 3, "violet": 0}, "dag_1_posterior": 0.2787, "shannon_entropy_bits": 2.5011, "mean_core_stability": 0.810, "rolling_brier": 0.1406},
                    },
                    {
                        "turn_number": 2,
                        "phase_badge": "Phase 1 · Apprentice Mode (Rung-1 Passive Observation, gamma = 0.35)",
                        "initial_state_snapshot": "C1 (Critical Core Telemetry) = {amber: 3, iron: 2, cyan: 2, violet: 0} (`Stab(C1) = 0.65 + 0.08(2) = 0.810`). Hand contains `CARD_18_FAM_BAYES_PROBE_V6` (T+0: {amber: 0, iron: 0, cyan: 1, violet: -1}, T+1: {amber: 1, iron: 0, cyan: 1, violet: 0}).",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_12_SEVERED_ARTERY_AUTARKY",
                            "slot_2_thermo_law_id": "D2_06_ZERO_SUM_CLOSED_CIRCULATION",
                            "white_prediction_cube": {"target_node": "C1", "cube_color": "cyan", "predicted_value": 3, "confidence_pct": 90},
                            "guided_coach_banner": "Coach Preview [Rung-1 OBSERVE on C1.cyan]: Start 2 -> Projected T+1 Stock 3 | Leading DAG Posterior P(G_1): 0.279 -> 0.321 | Shannon Entropy H: 2.501 -> 2.464 bits (ΔH = -0.037 bits).",
                        },
                        "committed_action": "Play `CARD_18_FAM_BAYES_PROBE_V6` in `MODE_A_TACTICAL_VECTOR` (Rung-1 OBSERVE) targeting `C1`.",
                        "numerical_resolution": [
                            "Step A (Signal Probe T+0): U1 receives queued +1 Amber (U1.amber: 5 -> 6). C1 receives +1 Cyan (C1.cyan: 2 -> 3) and queues (+1 Amber, +1 Cyan) for Turn 3.",
                            "Step C (Bayesian Update & Core Stability): Posterior updates to `[0.3210, 0.1788, 0.1519, 0.1340, 0.1161, 0.0982]`, reducing Shannon entropy to `2.4638 bits` (`ΔH = -0.0373 bits`). C1 stability rises to `0.65 + 0.08(3) = 0.890`.",
                            "Step E (Emerald Precision Audit): Actual C1.cyan == 3 matches White Prediction Cube (3), awarding +1 Cyan Emerald Dividend at C1 (C1.cyan: 3 -> 4, `Stab(C1) = 0.970`)! Rolling Brier Score = 0.1080.",
                        ],
                        "end_of_turn_metrics": {"C1_cubes": {"amber": 3, "iron": 2, "cyan": 4, "violet": 0}, "dag_1_posterior": 0.3210, "shannon_entropy_bits": 2.4638, "mean_core_stability": 0.837, "rolling_brier": 0.1080},
                    },
                    {
                        "turn_number": 3,
                        "phase_badge": "Phase 1 · Apprentice Mode Graduation (Rung-1 Ceiling Demonstration, gamma = 0.35)",
                        "initial_state_snapshot": "C3 (Critical Core Sentinel) = {amber: 3, iron: 2, cyan: 2, violet: 0}. Notice that after 2 turns of passive Rung-1 observation, Shannon entropy has only dropped by 0.067 bits total (2.531 -> 2.464 bits).",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_12_SEVERED_ARTERY_AUTARKY",
                            "slot_2_thermo_law_id": "D2_06_ZERO_SUM_CLOSED_CIRCULATION",
                            "white_prediction_cube": {"target_node": "C3", "cube_color": "cyan", "predicted_value": 3, "confidence_pct": 90},
                            "guided_coach_banner": "Coach Preview [Rung-1 OBSERVE on C3.cyan]: Start 2 -> Projected T+1 Stock 3 | Leading DAG Posterior P(G_1): 0.321 -> 0.366 | Shannon Entropy H: 2.464 -> 2.419 bits (ΔH = -0.045 bits).",
                        },
                        "committed_action": "Play `CARD_25_FAM_COLLIDER_GATE_V1` (T+0: {amber: 1, iron: 0, cyan: 1, violet: -1}) in `MODE_A_TACTICAL_VECTOR` targeting `C3`.",
                        "numerical_resolution": [
                            "Step A (T+0 Resolution): C1 receives queued (+1 Amber, +1 Cyan) -> C1.cyan = 5 (`Stab(C1) = 1.000`). Target C3 receives (+1 Amber, +1 Cyan) -> C3.cyan: 2 -> 3.",
                            "Step C (Rung-1 Update): Posterior reaches `[0.3663, 0.1669, 0.1418, 0.1251, 0.1084, 0.0915]`, Shannon entropy `H(3) = 2.4187 bits`.",
                            "Step E (Emerald Precision Audit): Actual C3.cyan == 3 matches White Prediction Cube (3) (+1 Cyan dividend -> C3.cyan = 4, `Stab(C3) = 0.970`, mean Core Stability = `0.927`, Brier = 0.0835).",
                        ],
                        "end_of_turn_metrics": {"C3_cubes": {"amber": 4, "iron": 2, "cyan": 4, "violet": 0}, "dag_1_posterior": 0.3663, "shannon_entropy_bits": 2.4187, "mean_core_stability": 0.927, "rolling_brier": 0.0835},
                    },
                    {
                        "turn_number": 4,
                        "phase_badge": "Phase 2 Unlock · Judea Pearl Rung-2 Surgical `do(X)` Clamp & Confounder Severance (gamma = 0.65)",
                        "initial_state_snapshot": "Oncoming Mechanic Briefing Modal fades in: Rung-2 Do-Calculus Clamps (`CLAMP do(X=0)` via Mode C & Mode B) unlock! Conduit `d_u2_m1` (U2 Confounder Beta -> M1 Relay West) is currently unprobed (`UNPROBED_LATENT`). M1 holds {amber: 3, iron: 1, cyan: 1, violet: 1}.",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_12_SEVERED_ARTERY_AUTARKY",
                            "slot_2_thermo_law_id": "D2_06_ZERO_SUM_CLOSED_CIRCULATION",
                            "white_prediction_cube": {"target_node": "M1", "cube_color": "cyan", "predicted_value": 2, "confidence_pct": 90},
                            "obsidian_falsifier_cube": {"trigger_node": "M2", "cube_color": "violet", "comparator": ">=", "threshold": 1, "amputate_tableau_slot": 1, "armed": True},
                        },
                        "committed_action": "Play `CARD_11_FAM_STRUCTURAL_CLAMP_V5` in `MODE_C_POLYHEDRON_PIVOT` (`RUNG_2_DO_CLAMP: do(M1=0)`) targeting relay `M1` and conduit `d_u2_m1` against `phantom_confounder`.",
                        "numerical_resolution": [
                            "Step A (Rung-2 Graph Mutilation `do(M1=0)`): Mode C severs the incoming confounder arrow `d_u2_m1` (U2 -> M1), flips its conductance, reveals its true motif `CONFOUNDER_FORK_LAMBDA` (`Λ`), forces `phantom_confounder` into `TRADE`, and injects `+1 Cyan` into M1 (M1.cyan: 1 -> 2).",
                            "Step C (High-Gain Rung-2 Bayesian Posterior Collapse): Because `mode == MODE_C_POLYHEDRON_PIVOT` triggers `RUNG_2_DO_CLAMP`, the Bayesian update applies the `1.55x` interventional boost to `DAG_1_CONFOUNDER_FORK_U2` (`0.3663 * 1.55 = 0.5678`) and `0.78x` rejection multiplier to `DAG_2..DAG_6`! Normalized posterior jumps from `0.3663` to `0.5344`: `[0.5344, 0.1225, 0.1041, 0.0919, 0.0796, 0.0675]`.",
                            "Step C (Shannon Entropy Plunge): In a single Rung-2 surgical intervention, Shannon entropy plunges from `2.4187 bits` down to `2.0834 bits` (`ΔH = -0.3353 bits`—Nearly 9x the information gain of Turn 1's passive Rung-1 observation!).",
                            "Step E (Emerald Precision Audit): Actual M1.cyan == 2 matches White Prediction Cube (2), awarding +1 Cyan Emerald Dividend at M1 (M1.cyan: 2 -> 3) and dropping rolling Brier Score to 0.0651!",
                        ],
                        "end_of_turn_metrics": {"M1_cubes": {"amber": 3, "iron": 1, "cyan": 3, "violet": 1}, "d_u2_m1_motif": "CONFOUNDER_FORK_LAMBDA (CLAMP do(X=0))", "dag_1_posterior": 0.5344, "shannon_entropy_bits": 2.0834, "mean_core_stability": 0.927, "rolling_brier": 0.0651},
                    },
                ],
            },
            {
                "chapter_number": 5,
                "chapter_id": "CH5_LEVER_AND_CARD_SYNERGY_MATRIX",
                "title": "Chapter 5 · Lever & Card Synergy Matrix",
                "synergy_matrix": [
                    {
                        "combination_id": "SYN_PANOPTICON_1",
                        "primary_card_or_lever": "FAM_STRUCTURAL_CLAMP (V1..V6) in Mode C (`CLAMP do(X=0)`) on Relay M1/M3",
                        "partner_card_or_lever": "Conduit `d_u2_m1` or `d_u2_m3` (Backdoor Confounder Fork U2)",
                        "active_axiom_synergy": "Rung-2 1.55x / 0.78x Likelihood Ratio + Confounder Fork Lambda Severance",
                        "net_quantitative_yield": "Collapses Shannon entropy by 0.25–0.34 bits in a single turn, reveals latent conduit motif, and yields +2 Cyan (+1 Mode C probe + 1 Emerald Precision Dividend).",
                    },
                    {
                        "combination_id": "SYN_PANOPTICON_2",
                        "primary_card_or_lever": "FAM_COLLIDER_GATE (V1..V6) in Mode A/C on Central Collider Gate M2 or C2",
                        "partner_card_or_lever": "Conduits `d_u1_m2`, `d_u3_m2`, `d_m3_c2` (`COLLIDER_TRAP_V`)",
                        "active_axiom_synergy": "Berkson's Paradox De-Conditioning + -1 Violet Spurious Noise purge at T+0",
                        "net_quantitative_yield": "Blocks spurious backdoor correlation between U1 and U3 while removing -1 Violet noise and adding +1 Cyan (+0.20 net Core Stability boost on C2).",
                    },
                    {
                        "combination_id": "SYN_PANOPTICON_3",
                        "primary_card_or_lever": "FAM_BAYES_PROBE (V2/V4/V6) in Mode B Standing Bayesian Filter on C1/C2/C3",
                        "partner_card_or_lever": "Armed Obsidian Falsifier Cube (`trigger_node = C2`, `violet >= 1`, `amputate_tableau_slot = 1`)",
                        "active_axiom_synergy": "Continuous Rung-2 posterior concentration + Turn 6 Goodhart/Lucas Critique protection",
                        "net_quantitative_yield": "Triggers Rung-2 1.55x posterior updating every turn while feeding +1 Cyan/turn to Critical Cores (`+0.08 Core Stability/turn`), then auto-amputates in 0 actions at Turn 6 Torque.",
                    },
                    {
                        "combination_id": "SYN_PANOPTICON_4",
                        "primary_card_or_lever": "FAM_ADVERSARY_UNMASK (V1..V6) in Mode C targeting `false_flag_injector` (U3/M3/C3)",
                        "partner_card_or_lever": "Slot 3 Faction Deception Prediction locked on `TRADE`",
                        "active_axiom_synergy": "Eliminating `DAG_6_ADVERSARIAL_ALIAS_SPOOF` posterior mass",
                        "net_quantitative_yield": "Disarms False-Flag Injector spoofing on U3->M3, reveals inhibitory conduit `d_u3_m3` (`INHIBITOR_MINUS`), and guarantees Slot 3 Level-k prediction match.",
                    },
                    {
                        "combination_id": "SYN_PANOPTICON_5",
                        "primary_card_or_lever": "Rung-3 Counterfactual DAG Branching (`/branch` from Turn t-1)",
                        "partner_card_or_lever": "Comparing Mode A (Rung-1) vs. Mode C (Rung-2) under identical `rng_seed`",
                        "active_axiom_synergy": "Exact structural twin-world attribution `Y_{do(x)} - Y_{do(x')}`",
                        "net_quantitative_yield": "Zero-regret verification of unprobed conduit polarity and G4 Counterfactual Pruning skill radar boost (+0.25).",
                    },
                ],
            },
            {
                "chapter_number": 6,
                "chapter_id": "CH6_FAILURE_TRAPS_AND_VIVA_VOCE_PREP",
                "title": "Chapter 6 · Grandmaster Failure Traps & Viva Voce Defense Prep",
                "failure_traps": [
                    {
                        "trap_number": 1,
                        "trap_name": "The Rung-1 Observational Stagnation Trap (Markov Equivalence Paralysis)",
                        "mechanism": "Playing only Mode A Tactical Vector cards for 8+ turns because their immediate T+0 cube payloads (+2 Amber / +2 Iron) look larger than Mode C's +1 Cyan. Under Rung-1 observation (`boost_factor = 1.15 vs. 0.94`), Shannon entropy remains above 1.90 bits at Turn 8, triggering the Phase 4 Epistemic Blindness penalty.",
                        "countermeasure": "Commit at least 3 Rung-2 interventions (Mode C `do(X)` clamps or Mode B structural welds) between Turns 4 and 9 to drive `shannon_entropy_bits` below 0.95 bits.",
                    },
                    {
                        "trap_number": 2,
                        "trap_name": "Berkson's Collider Conditioning Fallacy at M2 (`U1 -> M2 <- U3`)",
                        "mechanism": "Targeting Central Collider Gate M2 with unguarded observational pulses or conditioning filters in Phase 3 while `collider_saboteur` is active at M2/C2. Conditioning on a common effect (collider V) opens a spurious correlation path between independent upstream roots U1 and U3, flooding C2 with +2 Violet noise (`Stab(C2)` drops by -0.24).",
                        "countermeasure": "Never condition on M2 without a `FAM_COLLIDER_GATE` De-Conditioner; instead, intervene directly on the upstream parents `do(U2=0)` or `do(U3=0)`.",
                    },
                    {
                        "trap_number": 3,
                        "trap_name": "Goodhart's Law Zombie Filter Inversion at Turn 6",
                        "mechanism": "Welding a permanent Bayesian filter onto M2 or C2 in Mode B at Turn 4 and leaving it active after the Turn 6 +60 degree Structural Torque. Once the macro valuation law rotates, an unamputated statistical filter becomes a Goodhart Zombie Bias Amplifier (+2 Violet noise/turn).",
                        "countermeasure": "Always arm your Obsidian Falsifier Cube on the welded relay/core node (`violet >= 1`) so Turn 6 Torque triggers a 0-action surgical amputation.",
                    },
                ],
                "viva_voce_defense_prep": [
                    {
                        "question_id": "VIVA_PREP_PANOPTICON_1",
                        "examiner_prompt": "Prove mathematically why Rung-1 passive observation `P(M3 | M1)` cannot distinguish `DAG_1` (Confounder Fork `M1 <- U2 -> M3`) from a direct causal chain `M1 -> U2 -> M3`, and state how the Rung-2 intervention `P(M3 | do(M1 = x))` breaks this symmetry.",
                        "model_defense_answer": (
                            "In both `G_{\\text{fork}}: M_1 \\leftarrow U_2 \\to M_3` and `G_{\\text{chain}}: M_1 \\to U_2 \\to M_3`, the set of conditional independence relations "
                            "is identical: `M_1 \\not\\perp\\!\\!\\!\\perp M_3` marginally, and `M_1 \\perp\\!\\!\\!\\perp M_3 \\mid U_2` (both graphs form the same v-structure-free skeleton and "
                            "belong to the same Markov Equivalence Class, yielding identical observational distributions `P(M_1, U_2, M_3)`). "
                            "However, applying the Rung-2 surgical operator `do(M_1 = x)` mutilates incoming edges into `M_1`: in `G_{\\text{fork}}`, deleting `U_2 \\to M_1` leaves "
                            "`P(M_3 \\mid \\operatorname{do}(M_1 = x)) = P(M_3)` (invariant to `x`, zero causal effect), whereas in `G_{\\text{chain}}`, `U_2` is downstream of `M_1`, so "
                            "`P(M_3 \\mid \\operatorname{do}(M_1 = x)) = P(M_3 \\mid M_1 = x) \\neq P(M_3)`. Thus a single Mode C `do(M_1)` clamp separates the fork from the chain."
                        ),
                    },
                    {
                        "question_id": "VIVA_PREP_PANOPTICON_2",
                        "examiner_prompt": "Critical Core C2 currently holds `Cyan = 1` and `Violet = 2`. Compute `Stab(C2)`, explain why C2 is one adversary SUBVERT away from Core Decoherence Collapse, and specify the exact card play that restores `Stab(C2) >= 0.85` in one turn.",
                        "model_defense_answer": (
                            "Using the Core Stability equation `Stab(C_2) = clip(0.65 + 0.08 * Cyan - 0.12 * Violet, 0.20, 1.00)`, current stability is "
                            "`0.65 + 0.08(1) - 0.12(2) = 0.65 + 0.08 - 0.24 = 0.490`. If `collider_saboteur` executes a Level-2 `SUBVERT` (+1 Violet) on C2, "
                            "Violet reaches 3 and `Stab(C2)` drops to `0.65 + 0.08 - 0.36 = 0.370` (or `0.290` if Cyan is drained), breaching the `< 0.35` Core Decoherence threshold! "
                            "To restore `Stab(C2) >= 0.85` in one turn, I will lock my White Prediction Cube on `C2.cyan` and play `CARD_18_FAM_BAYES_PROBE_V6` (or `CARD_25_FAM_COLLIDER_GATE_V1`) "
                            "targeting C2: its T+0 payload delivers `+1 Cyan` and `-1 Violet` (`Violet: 2 -> 1`, `Cyan: 1 -> 2`), and the White Prediction Cube match awards `+1 Cyan` Emerald Dividend "
                            "(`Cyan: 2 -> 3`), lifting `Stab(C2)` to `0.65 + 0.08(3) - 0.12(1) = 0.770` (or `0.890` if paired with an Obsidian Falsifier `-1 Violet / +1 Cyan` amputation on C2)."
                        ),
                    },
                ],
            },
        ],
    },
    "chronos_reactor": {
        "game_id": "chronos_reactor",
        "route_path": "/tutorials/chronos_reactor",
        "title": "Chronos Reactor — Full-Page Interactive Tutorial Academy",
        "subtitle": "Delay-Differential Feedback Loops, 3-Tick Phase-Lag Oscillation, Endogenous Slag Fouling & Taleb Convex Antifragility Buffers",
        "cognitive_domains": [
            "Donella Meadows Stock-Flow-Delay Dynamics & Phase-Lag Oscillation Damping",
            "Endogenous Slag Fouling s in {0..3} & Non-Linear Conductance Choking",
            "Nassim Taleb Convex Antifragility Buffers vs. Concave Over-Optimization",
            "Zero-Latency Hardware SCRAM Tripwires (0-Action Obsidian Weld Ejection)",
        ],
        "chapters": [
            {
                "chapter_number": 1,
                "chapter_id": "CH1_STRATEGIC_PREMISE_AND_INVARIANTS",
                "title": "Chapter 1 · Strategic Premise & Win/Loss Invariants",
                "epigraph": "A reactor operator who steers by current temperature in a 3-tick delayed loop is not damping the oscillation—he is pumping energy into the resonance until the core shatters.",
                "strategic_premise": (
                    "You are Chief Control Architect of the 8-chamber Chronos Fusion-Fission Reactor: two Cryo-Reservoirs "
                    "(Squares: S1 North, S2 South) feed two High-Pressure Injector Furnaces (Triangles: F1 Alpha, F2 Beta) and two "
                    "Catalytic Torus Rings (Hexagons: R1 Inner Ring, R2 Outer Ring), which recycle through two 3-Tick FIFO Delay "
                    "Pipelines (Squares: D1 West, D2 East). Twelve thermodynamic flow lines (`r_s1_f1`..`r_d1_d2`) couple the chambers. "
                    "Four physical stocks interact in every chamber: Amber Fission Fuel (`amber`), Violet High-Energy Plasma (`iron` slot), "
                    "Cyan Cryo-Coolant Buffer (`cyan`), and Crimson Thermal Entropy & Slag (`violet` slot). Control pulses routed through "
                    "D1 and D2 take 3 full turns (`T+1 -> T+2 -> T+3`) to exit into R1 and R2, while chambers burning `Amber Fuel >= 4` "
                    "accumulate endogenous `slag_pips` `s_i in {0, 1, 2, 3}`. Meanwhile, the `seismograph_horizon` forecasts 3 upcoming "
                    "fat-tailed exogenous shocks (`1.8 sigma` on R1, `2.4 sigma` on F2, `3.1 sigma` on R2), and three rival hazard "
                    "polyhedra—Resonance Oscillator, Slag Accumulator, and Thermal Runaway Demon—exploit unbuffered chambers."
                ),
                "win_invariants": [
                    {
                        "invariant_id": "WIN_INV_1_ANTIFRAGILITY_CONVEXITY",
                        "label": "Taleb Convex Antifragility Threshold",
                        "mathematical_condition": r"\text{AF}(T_{\max}) = \min\!\left(1.0,\; 0.30 + 0.06\sum_{i=1}^8 \mathbb{I}(Q_{i,\text{cyan}} \ge 2) + 0.04\sum_{i=1}^8 \mathbb{I}(s_i \le 1)\right) \ge 0.720 \quad \text{and} \quad \text{ConvexHarvest}_{\text{total}} \ge 6",
                        "operational_meaning": "Maintain Reactor Antifragility Index >= 0.720 and harvest at least 6 cumulative Taleb Convex Buffer Dividends by keeping >= 3 chambers buffered with Cyan Coolant >= 2 and Slag Pips <= 1.",
                    },
                    {
                        "invariant_id": "WIN_INV_2_TORUS_STABILITY_AND_PILLARS",
                        "label": "Catalytic Torus Confinement & Victory Pillars",
                        "mathematical_condition": r"V_{\text{player}}(T_{\max}) \ge 3.0 \quad \text{and} \quad Q_{R_1,\text{violet}}(t) < 3,\; Q_{R_2,\text{violet}}(t) < 3",
                        "operational_meaning": "Bank >= 3.0 permanent Mandate Victory Pillars across the Turn 6 and Turn 12 Operating Charter Checkpoints while preventing thermal meltdown in Torus Rings R1 and R2.",
                    },
                    {
                        "invariant_id": "WIN_INV_3_DELAY_BRIER_CALIBRATION",
                        "label": "3-Tick Delay Lookahead Calibration Invariant",
                        "mathematical_condition": r"\overline{\text{BS}}(T_{\max}) \le 0.220",
                        "operational_meaning": "Maintain rolling Brier calibration score <= 0.220 on your White Prediction Cube locks by accurately accounting for arriving 3-tick FIFO pipeline payloads.",
                    },
                ],
                "loss_invariants": [
                    {
                        "invariant_id": "LOSS_INV_1_TORUS_THERMAL_MELTDOWN",
                        "label": "Catalytic Torus R1/R2 Thermal Runaway",
                        "mathematical_condition": r"\exists R_m \in \{R_1, R_2\} : \left(Q_{R_m,\text{violet}}(t) \ge 3 \land s_{R_m}(t) \ge 2\right) \lor \left(Q_{R_m,\text{iron}}(t) = 0 \text{ under STRIKE}\right)",
                        "operational_meaning": "Catastrophic core meltdown if either Catalytic Torus Ring accumulates >= 3 Crimson Thermal Entropy while fouled at slag >= 2 or loses plasma confinement.",
                    },
                    {
                        "invariant_id": "LOSS_INV_2_SLAG_FOULING_LOCKUP",
                        "label": "Systemic Slag Backpressure Lock-Up",
                        "mathematical_condition": r"\sum_{i=1}^8 \mathbb{I}(s_i(t) = 3) \ge 3 \quad \lor \quad \text{AF}(t) < 0.420",
                        "operational_meaning": "Thermodynamic choking when three or more chambers reach maximum slag fouling (s_i = 3) or Antifragility Index collapses below 0.420 during a >= 2.4-sigma seismograph shock.",
                    },
                    {
                        "invariant_id": "LOSS_INV_3_ZOMBIE_HEATER_RUNAWAY",
                        "label": "Un-Scrammed Zombie Injector Weld",
                        "mathematical_condition": r"\sum_{s=1}^3 \mathbb{I}(\text{is\_zombie\_inverted}_s(t)) \ge 2 \quad \text{post-Turn 6 Charter Torque}",
                        "operational_meaning": "Thermal runaway when standing Mode B fuel/plasma injectors invert into parasitic Zombie Heaters after Turn 6 Charter Torque without an armed Obsidian SCRAM valve.",
                    },
                ],
            },
            {
                "chapter_number": 2,
                "chapter_id": "CH2_STATE_VECTOR_AND_GOVERNING_EQUATIONS",
                "title": "Chapter 2 · State Vector & Governing Equations",
                "state_vector_definition": {
                    "latex_state_tuple": r"\mathcal{S}_t^{\text{CR}} = \left(\mathbf{Q}_t \in \{0,\dots,9\}^{8 \times 4},\; \mathbf{\Pi}_{D_1,t}^{(1..3)},\; \mathbf{\Pi}_{D_2,t}^{(1..3)},\; \mathbf{s}_t \in \{0,1,2,3\}^8,\; \boldsymbol{\Sigma}_t^{\text{seis}},\; \text{AF}(t) \in [0.3, 1.0],\; H_{\text{convex}}(t) \in \mathbb{N}_0\right)",
                    "components": [
                        {
                            "symbol": "Q_{i,c}(t)",
                            "python_key": "public_state['nodes'][chamber_id]['cubes'][color] & game_specific_state['chambers'][chamber_id]",
                            "domain": "i in {S1, S2, F1, F2, R1, R2, D1, D2}, c in {amber (Fission Fuel), iron (Violet Plasma), cyan (Cryo-Coolant), violet (Crimson Thermal Entropy)}",
                            "description": "4-stock thermodynamic state vector in each of the 8 reactor chambers.",
                        },
                        {
                            "symbol": "Pi_{D_1, t}^{(1..3)}, Pi_{D_2, t}^{(1..3)}",
                            "python_key": "game_specific_state['delay_pipelines']['D1'] & ['D2']",
                            "domain": "Each pipeline is a 3-element FIFO list of {tick_offset, payload: {cyan, amber}, target_chamber}",
                            "description": "3-Tick Delay Pipeline queues feeding R1 (via D1) and R2 (via D2). At each turn, the head element pops and applies its payload to target_chamber, while a new tail element (tick_offset=3) is pushed.",
                        },
                        {
                            "symbol": "s_i(t)",
                            "python_key": "game_specific_state['slag_pips'][chamber_id]",
                            "domain": "s_i in {0, 1, 2, 3}; initial s_0 = 1 on {F1, F2, R1} and 0 elsewhere",
                            "description": "Endogenous slag fouling pips choking chamber conductance.",
                        },
                        {
                            "symbol": "Sigma_t^{seis}",
                            "python_key": "game_specific_state['seismograph_horizon']",
                            "domain": "[{horizon: 'T+1', target: 'R1', sigma: 1.8}, {horizon: 'T+2', target: 'F2', sigma: 2.4}, {horizon: 'T+3', target: 'R2', sigma: 3.1}]",
                            "description": "3-turn lookahead forecast of fat-tailed exogenous thermal shocks.",
                        },
                        {
                            "symbol": "AF(t), H_convex(t)",
                            "python_key": "game_specific_state['antifragility_index'] & ['convex_buffer_harvested_total']",
                            "domain": "AF(t) in [0.300, 1.000] (initial = 0.680), H_convex in {0, 1, 2, ...}",
                            "description": "Taleb Antifragility Index and cumulative Convex Buffer Slack Dividends harvested.",
                        },
                    ],
                },
                "governing_equations": [
                    {
                        "stage": "Equation 1 · 3-Tick Delay-Differential FIFO Pipeline Transition",
                        "latex": r"\begin{aligned} Q_{\text{target}(\Pi_{D_p}[0]), c}(t+1) &\mathrel{+}= \Pi_{D_p}[0]_{\text{payload}, c}(t), \quad p \in \{1, 2\} \\ \Pi_{D_p}(t+1) &= \Big[\Pi_{D_p}[1](t),\; \Pi_{D_p}[2](t),\; \big\{\text{tick\_offset}: 3,\; \text{payload}: \{\text{cyan}: \mathbb{I}(\text{mode}=C), \text{amber}: 1\},\; \text{target}: R_p\big\}\Big] \end{aligned}",
                        "explanation": "Every turn, the head packet of D1 lands in R1 (or F1 on Turn 1) and the head packet of D2 lands in R2 (or F2 on Turn 1), while a new 3-tick delayed packet is enqueued at the tail.",
                    },
                    {
                        "stage": "Equation 2 · Endogenous Slag Fouling & Mode C Descaling Purge",
                        "latex": r"s_i(t+1) = \begin{cases} \max\!\left(0,\; s_i(t) - 1\right), & \text{if } \text{mode}(t) = \text{MODE\_C\_POLYHEDRON\_PIVOT} \land i = i_{\text{target}} \\ \min\!\left(3,\; s_i(t) + \mathbb{I}\!\left(Q_{i,\text{amber}}(t+1) \ge 4\right)\right), & \text{otherwise} \end{cases}",
                        "explanation": "Allowing Amber Fuel in any chamber to reach >= 4 without playing a Mode C descaling purge increments slag_pips by +1 up to 3.",
                    },
                    {
                        "stage": "Equation 3 · Taleb Antifragility Index & Convex Buffer Harvesting",
                        "latex": r"N_{\text{cool}}(t) = \sum_{i=1}^8 \mathbb{I}\!\left(Q_{i,\text{cyan}}(t) \ge 2\right), \quad N_{\text{clean}}(t) = \sum_{i=1}^8 \mathbb{I}\!\left(s_i(t) \le 1\right), \quad \text{AF}(t) = \min\!\left(1.0,\; 0.30 + 0.06\,N_{\text{cool}}(t) + 0.04\,N_{\text{clean}}(t)\right)",
                        "explanation": "Whenever N_cool(t) >= 3, the reactor harvests +1 Convex Buffer Dividend (`convex_buffer_harvested_total += 1`).",
                    },
                ],
            },
            {
                "chapter_number": 3,
                "chapter_id": "CH3_30M_PROGRESSIVE_RAMP_ROADMAP",
                "title": "Chapter 3 · The 30-Minute Progressive Ramp Roadmap (`progressive_30m`)",
                "roadmap_table": [
                    {
                        "phase": "Phase 1 · Foundation / Apprentice (0–10 min, Turns 1–3)",
                        "active_levers": "Mode A Cryo-Coolant & Fuel Pulses (T+0, T+1) + White Prediction Cube & Slot 1 Lock",
                        "shock_and_fog": "gamma_shock = 0.35 | Slag growth paused | Seismograph fully visible | Rivals Level-0 FORTIFY",
                        "pedagogical_milestone": "Track 3-tick FIFO pipeline arrivals into F1/F2 and R1/R2 while lifting Antifragility Index from 0.68 to >= 0.78.",
                    },
                    {
                        "phase": "Phase 2 · Secondary Mechanics Unlock (10–20 min, Turns 4–6)",
                        "active_levers": "Endogenous Slag Fouling s in {0..3}, Mode C Slag Descaling, Mode B Standing Injectors & Obsidian SCRAM Valve",
                        "shock_and_fog": "gamma_shock = 0.65 | Slag increments when Amber >= 4 | Rivals Level-1 FORTIFY/TRADE",
                        "pedagogical_milestone": "Descale F1/R1 to s = 0 via Mode C, harvest Convex Buffer Dividends every turn, and auto-SCRAM Mode B welds on Turn 6 Charter Torque.",
                    },
                    {
                        "phase": "Phase 3 · Seismograph Fog & Hazard Demons (20–30 min, Turns 7–9)",
                        "active_levers": "3-Tick Delay Damping (`FAM_DELAY_DAMPER`), Convex Shock Harvesters & Slot 3 Hazard Prediction",
                        "shock_and_fog": "gamma_shock = 0.85 | T+2/T+3 Seismograph noisy (sigma_obs = 0.25) | 3 Hazard Rivals Level-2/3 via 4-Key NIM",
                        "pedagogical_milestone": "Pre-buffer R1 and R2 2 turns ahead of arriving FIFO fuel pulses to defeat `resonance_oscillator` and `thermal_runaway`.",
                    },
                    {
                        "phase": "Phase 4 · Full Grandmaster Crucible (30+ min, Turns 10–12+)",
                        "active_levers": "Full 36-Card Thermodynamic Control, Counterfactual Meltdown Replay & Sabha Viva Voce Defense",
                        "shock_and_fog": "gamma_shock = 1.00 | Full 3.1-sigma fat-tailed thermal cascade on R2 | Level-4 CFR_meta hazard demons",
                        "pedagogical_milestone": "Convert the 3.1-sigma tail shock into convex plasma yield, maintain AF >= 0.78, and pass Sabha Viva Voce delay-differential audits.",
                    },
                ],
            },
            {
                "chapter_number": 4,
                "chapter_id": "CH4_WORKED_WALKTHROUGH_TURNS_1_TO_4",
                "title": "Chapter 4 · Turn-by-Turn Worked Walkthrough (Turns 1 to 4 with Concrete Numbers)",
                "scenario_context": "Scenario `CHRONOS-ANTIFRAGILE-004` (`rng_seed = 16180339`, `preset = progressive_30m`). True world axioms: D1 = `D1_04_CITADEL_SLUICE_GATE` (Radial spokes pull +1 Amber into S1 when w=+1 and push +1 Iron outward when w=-1), D2 = `D2_09_GRANARY_SURPLUS_COMPOUNDING` (Square chambers S1, S2, D1, D2 with >= 2 Amber and 0 Violet compound +1 Amber), D3 = `D3_07_FORTIFIED_CITADEL_COUNTERSTRIKE`, D4 = `D4_05_BALANCED_TRIAD_EQUILIBRIUM`. Initial chambers with Cyan >= 2: S1 (C:2), R1 (C:2), R2 (C:2) -> `N_cool = 3`. Initial slag pips: `F1: 1, F2: 1, R1: 1`, all others `0` -> `N_clean = 8` (`s <= 1` in all 8 chambers). Initial `antifragility_index = min(1.0, 0.30 + 0.06(3) + 0.04(8)) = 0.800` (seeded at 0.680 pre-step).",
                "turns": [
                    {
                        "turn_number": 1,
                        "phase_badge": "Phase 1 · Apprentice Mode (Laminar FIFO & Dampened Shocks, gamma = 0.35)",
                        "initial_state_snapshot": "R1 (Inner Catalytic Torus Ring) = {amber: 3, iron: 2, cyan: 2, violet: 0}, F1 = {amber: 1, iron: 2, cyan: 1, violet: 0}. Delay pipeline D1 head (`tick_offset = 1`) carries `payload = {cyan: 1, amber: 0}` targeting `F1`; D2 head (`tick_offset = 1`) carries `payload = {cyan: 1, amber: 0}` targeting `F2`. Hand contains `CARD_17_FAM_CRYO_BUFFER_V5` (T+0: {amber: 1, iron: 0, cyan: 1, violet: -1}, T+1: {amber: 1, iron: 0, cyan: 0, violet: 0}).",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_04_CITADEL_SLUICE_GATE",
                            "slot_2_thermo_law_id": "D2_09_GRANARY_SURPLUS_COMPOUNDING",
                            "white_prediction_cube": {"target_node": "F1", "cube_color": "cyan", "predicted_value": 3, "confidence_pct": 90},
                            "guided_coach_banner": "Coach Preview [F1.cyan]: Chamber Start 1 + Card(T+0) +1 + Wheel(T+1) +0 + 3-Tick FIFO Arrival (D1->F1) +1 + Conduit Flow +0 = Exact T+1 Stock 3 | Antifragility Index AF = 0.92.",
                        },
                        "committed_action": "Play `CARD_17_FAM_CRYO_BUFFER_V5` in `MODE_A_TACTICAL_VECTOR` targeting `F1` (High-Pressure Injector Furnace Alpha).",
                        "numerical_resolution": [
                            "Step A (Card T+0 Injection): F1 receives CARD_17 T+0 payload (+1 Amber, +1 Cyan, -1 Violet floored at 0) -> F1 becomes {amber: 2, iron: 2, cyan: 2, violet: 0}.",
                            "Step C (3-Tick FIFO Delay Pipeline Pop): D1 pops its `tick_offset = 1` head (`{cyan: 1, amber: 0}` -> `F1`), raising `F1.cyan` from 2 to 3! Simultaneously, D2 pops its head (`{cyan: 1, amber: 0}` -> `F2`), raising `F2.cyan` from 1 to 2. Now 5 chambers (S1, F1, F2, R1, R2) hold `Cyan >= 2` (`N_cool = 5`) and all 8 chambers hold `slag_pips <= 1` (`N_clean = 8`), boosting `antifragility_index` to `0.30 + 0.06(5) + 0.04(8) = 0.920` and harvesting `+1 Taleb Convex Buffer Dividend` (`convex_buffer_harvested_total = 1`)!",
                            "Step E (Emerald Precision Audit): Actual F1.cyan == 3 matches White Prediction Cube (3). Emerald Precision Dividend awards +1 Cyan at F1 (F1.cyan: 3 -> 4)! Rolling Brier Score = 0.1406.",
                        ],
                        "end_of_turn_metrics": {"F1_cubes": {"amber": 2, "iron": 2, "cyan": 4, "violet": 0}, "antifragility_index": 0.920, "convex_buffer_harvested_total": 1, "rolling_brier": 0.1406},
                    },
                    {
                        "turn_number": 2,
                        "phase_badge": "Phase 1 · Apprentice Mode (Tracking T+2 FIFO Arrivals into R1/R2, gamma = 0.35)",
                        "initial_state_snapshot": "Inspect D1 and D2 queues for Turn 2: the new D1 head (originally `tick_offset = 2` at Turn 0) carries `payload = {cyan: 0, amber: 1}` targeting `R1`! And the new D2 head carries `payload = {cyan: 1, amber: 0}` targeting `R2`. Current R1 = {amber: 3, iron: 2, cyan: 2, violet: 0}.",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_04_CITADEL_SLUICE_GATE",
                            "slot_2_thermo_law_id": "D2_09_GRANARY_SURPLUS_COMPOUNDING",
                            "white_prediction_cube": {"target_node": "R1", "cube_color": "iron", "predicted_value": 4, "confidence_pct": 90},
                            "guided_coach_banner": "Coach Preview [R1.iron (Violet Plasma)]: Chamber Start 2 + Card(T+0) +2 + Wheel(T+1) +0 + 3-Tick FIFO Arrival +0 + Conduit Flow +0 = Exact T+1 Stock 4.",
                        },
                        "committed_action": "Play `CARD_10_FAM_PLASMA_TORUS_V4` (T+0: {amber: 0, iron: 2, cyan: 0, violet: 0}, T+1: {amber: 0, iron: 1, cyan: 1, violet: 0}) in `MODE_A_TACTICAL_VECTOR` targeting `R1`.",
                        "numerical_resolution": [
                            "Step A (T+0 Injection): F1 receives queued +1 Amber from Turn 1 (F1.amber: 2 -> 3). Target R1 receives +2 Violet Plasma (Iron slot: 2 -> 4) and queues (+1 Plasma Iron, +1 Cyan Coolant) in Epoch Wheel T+0 for Turn 3.",
                            "Step C (3-Tick FIFO Arrival): D1 pops `{cyan: 0, amber: 1}` into `R1` (R1.amber: 3 -> 4). D2 pops `{cyan: 1, amber: 0}` into `R2` (R2.cyan: 2 -> 3). Because Phase 1 pauses endogenous slag growth, `R1.amber == 4` does not yet increment `slag_pips['R1']` (stays at 1), and `convex_buffer_harvested_total` increments to 2!",
                            "Step E (Emerald Precision Audit): Actual R1.iron == 4 matches White Prediction Cube (4). Second Emerald Precision Dividend awards +1 Cyan Coolant at R1 (R1.cyan: 2 -> 3)! Rolling Brier Score = 0.1080.",
                        ],
                        "end_of_turn_metrics": {"R1_cubes": {"amber": 4, "iron": 4, "cyan": 3, "violet": 0}, "antifragility_index": 0.920, "convex_buffer_harvested_total": 2, "rolling_brier": 0.1080},
                    },
                    {
                        "turn_number": 3,
                        "phase_badge": "Phase 1 · Apprentice Mode Graduation (Pre-Cooling D1/D2 before Turn 4 Slag Unlock, gamma = 0.35)",
                        "initial_state_snapshot": "D1 head (originally `tick_offset = 3` at Turn 0) carries `payload = {cyan: 1, amber: 1}` targeting `R1`; D2 head carries `{cyan: 0, amber: 1}` targeting `R2`. Meanwhile, R1 also has `(+1 Iron, +1 Cyan)` arriving from the Epoch Wheel.",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_04_CITADEL_SLUICE_GATE",
                            "slot_2_thermo_law_id": "D2_09_GRANARY_SURPLUS_COMPOUNDING",
                            "white_prediction_cube": {"target_node": "R1", "cube_color": "cyan", "predicted_value": 5, "confidence_pct": 90},
                            "guided_coach_banner": "Coach Preview [R1.cyan]: Chamber Start 3 + Card(T+0) +0 + Wheel(T+1) +1 + 3-Tick FIFO Arrival (D1->R1) +1 = Exact T+1 Stock 5.",
                        },
                        "committed_action": "Play `CARD_32_FAM_CONVEX_HARVESTER_V2` (T+0: {amber: 0, iron: 2, cyan: 0, violet: 0}, T+1: {amber: 0, iron: 1, cyan: 1, violet: 0}) in `MODE_A_TACTICAL_VECTOR` targeting `D1` (3-Tick Delay Pipeline West).",
                        "numerical_resolution": [
                            "Step A (Epoch Wheel & Card T+0): R1 receives queued `(+1 Iron, +1 Cyan)` from Turn 2 (`R1.iron: 4 -> 5`, `R1.cyan: 3 -> 4`). Target D1 receives `+2 Iron` (`D1.iron: 1 -> 3`).",
                            "Step C (3-Tick FIFO Arrival): D1 pops `{cyan: 1, amber: 1}` into `R1` (`R1.cyan: 4 -> 5`, `R1.amber: 4 -> 5`). Third Convex Buffer Dividend harvested (`convex_buffer_harvested_total = 3`).",
                            "Step E (Emerald Precision Audit): Actual R1.cyan == 5 matches White Prediction Cube (5). Third consecutive Emerald Precision Dividend awards +1 Cyan at R1 (`R1.cyan: 5 -> 6`)! Rolling Brier Score = 0.0835.",
                        ],
                        "end_of_turn_metrics": {"R1_cubes": {"amber": 5, "iron": 5, "cyan": 6, "violet": 0}, "antifragility_index": 0.920, "convex_buffer_harvested_total": 3, "rolling_brier": 0.0835},
                    },
                    {
                        "turn_number": 4,
                        "phase_badge": "Phase 2 Unlock · Endogenous Slag Fouling, Mode C Descaling & Obsidian SCRAM Prep (gamma = 0.65)",
                        "initial_state_snapshot": "Oncoming Mechanic Briefing Modal fades in: Endogenous Slag Fouling `s_i in {0..3}` is now active! Because `R1.amber == 5 (>= 4)`, if we play a Mode A or Mode B card this turn, every chamber with `Amber >= 4` will increment `slag_pips` by +1! Even better, look at `_step_game_specific_physics` for `chronos_reactor`: playing a card in `MODE_C_POLYHEDRON_PIVOT` targeting `R1` (1) descales `slag_pips['R1']` from `1 -> 0`, (2) skips the global slag growth branch for that turn, and (3) enqueues `{cyan: 1, amber: 1}` into both D1 and D2 3-tick delay pipelines!",
                        "ex_ante_model_lock": {
                            "slot_1_spatial_law_id": "D1_04_CITADEL_SLUICE_GATE",
                            "slot_2_thermo_law_id": "D2_09_GRANARY_SURPLUS_COMPOUNDING",
                            "white_prediction_cube": {"target_node": "R1", "cube_color": "cyan", "predicted_value": 7, "confidence_pct": 90},
                            "obsidian_falsifier_cube": {"trigger_node": "R1", "cube_color": "violet", "comparator": ">=", "threshold": 1, "amputate_tableau_slot": 1, "armed": True},
                        },
                        "committed_action": "Play `CARD_24_FAM_SLAG_FLUSH_V6` in `MODE_C_POLYHEDRON_PIVOT` targeting `R1` (Inner Catalytic Torus Ring) and conduit `r_f1_r1` against `resonance_oscillator`.",
                        "numerical_resolution": [
                            "Step A (Mode C Slag Flush & Conduit Pivot): Conduit `r_f1_r1` flips from `-1` to `+1` (`probed = True`), `resonance_oscillator` rotates from `STRIKE` to `TRADE`, and `R1.cyan` increments by `+1` (`6 -> 7`).",
                            "Step C (Slag Descaling & Pipeline Injection): `slag_pips['R1']` drops from `1 -> 0`! Simultaneously, D1 pops its Turn 1 tail packet (`{cyan: 0, amber: 1}` -> `R1`, `R1.amber: 5 -> 6`) while pushing `{tick_offset: 3, payload: {cyan: 1, amber: 1}, target_chamber: 'R1'}` into D1 and `{cyan: 1, amber: 1}` into D2. Fourth Convex Buffer Dividend harvested (`convex_buffer_harvested_total = 4`, `antifragility_index = 0.980`).",
                            "Step E (Emerald Precision Audit): Actual R1.cyan == 7 matches White Prediction Cube (7), awarding +1 Cyan Emerald Dividend (`R1.cyan: 7 -> 8`) and dropping rolling Brier Score to 0.0651! And the Obsidian Automated SCRAM Valve is armed on `R1.violet >= 1` ahead of Turn 6 Torque.",
                        ],
                        "end_of_turn_metrics": {"R1_cubes": {"amber": 6, "iron": 5, "cyan": 8, "violet": 0}, "R1_slag_pips": 0, "antifragility_index": 0.980, "convex_buffer_harvested_total": 4, "rolling_brier": 0.0651},
                    },
                ],
            },
            {
                "chapter_number": 5,
                "chapter_id": "CH5_LEVER_AND_CARD_SYNERGY_MATRIX",
                "title": "Chapter 5 · Lever & Card Synergy Matrix",
                "synergy_matrix": [
                    {
                        "combination_id": "SYN_CHRONOS_1",
                        "primary_card_or_lever": "FAM_SLAG_FLUSH or FAM_DELAY_DAMPER in Mode C targeting R1, F1, or F2",
                        "partner_card_or_lever": "3-Tick Delay Pipelines D1 & D2 (`payload.cyan = 1 if mode == MODE_C`)",
                        "active_axiom_synergy": "Simultaneous Slag Descaling (`s_i -> s_i - 1`), Global Slag Pause & +1 Cyan Pipeline Injection",
                        "net_quantitative_yield": "Reduces target chamber slag by -1, blocks slag growth across all 8 chambers for that turn, injects +1 Cyan immediately, and seeds +1 Cyan into both D1 and D2 for T+3 arrival.",
                    },
                    {
                        "combination_id": "SYN_CHRONOS_2",
                        "primary_card_or_lever": "FAM_CRYO_BUFFER (V1..V6) across >= 3 chambers (S1, S2, R1, R2, F1)",
                        "partner_card_or_lever": "Taleb Convex Buffer Harvester (`count(Cyan >= 2) >= 3`)",
                        "active_axiom_synergy": "Convex Volatility Payoff during 1.8σ–3.1σ Seismograph Shocks",
                        "net_quantitative_yield": "Harvests +1 Convex Buffer Dividend every turn, raises `antifragility_index` above 0.90, and converts incoming tail shocks into +1 Plasma & +1 Cyan instead of +2 Crimson Entropy.",
                    },
                    {
                        "combination_id": "SYN_CHRONOS_3",
                        "primary_card_or_lever": "FAM_PLASMA_TORUS (V2/V4/V6) in Mode B Standing Weld on R1 or R2",
                        "partner_card_or_lever": "Armed Obsidian SCRAM Valve (`trigger_node = R1`, `violet >= 1`, `amputate_tableau_slot = 1`)",
                        "active_axiom_synergy": "Recurring T+1 `(+1 Plasma Iron, +1 Cyan Coolant)` without Amber Fuel slag fouling",
                        "net_quantitative_yield": "Compounds Violet Plasma and Cyan Coolant every turn with 0 Amber Fuel addition (preventing `Amber >= 4` slag fouling), then auto-SCRAMs in 0 actions at Turn 6 Torque.",
                    },
                    {
                        "combination_id": "SYN_CHRONOS_4",
                        "primary_card_or_lever": "FAM_CONVEX_HARVESTER (V1..V6) in Mode C targeting `thermal_runaway` or `resonance_oscillator`",
                        "partner_card_or_lever": "Conduit `r_r1_r2` (Torus Coupling) or `r_d1_d2` (Delay Equalizer)",
                        "active_axiom_synergy": "D3_07 Fortified Citadel Counterstrike + Phase-Resonance Damping",
                        "net_quantitative_yield": "Disarms Level-3/4 hazard demon STRIKE/SUBVERT on R1/R2, flips inverted feedback conduits to +1, and guarantees Slot 3 prediction match.",
                    },
                    {
                        "combination_id": "SYN_CHRONOS_5",
                        "primary_card_or_lever": "Counterfactual Meltdown Replay (`/branch` from Turn t-2)",
                        "partner_card_or_lever": "3-Tick FIFO Delay Queue Alignment",
                        "active_axiom_synergy": "Rewinding 2–3 ticks before a 3.1-sigma tail shock to pre-seed D1/D2 coolant",
                        "net_quantitative_yield": "Eliminates Meadows phase-lag oscillation and boosts `multi_state_lookahead` and `fourth_order_thinking` on the 15-Skill Radar.",
                    },
                ],
            },
            {
                "chapter_number": 6,
                "chapter_id": "CH6_FAILURE_TRAPS_AND_VIVA_VOCE_PREP",
                "title": "Chapter 6 · Grandmaster Failure Traps & Viva Voce Defense Prep",
                "failure_traps": [
                    {
                        "trap_number": 1,
                        "trap_name": "Donella Meadows' 3-Tick Phase-Lag Oscillation Trap",
                        "mechanism": "Injecting `FAM_AMBER_INJECTOR` (+2 Amber at T+0, +1 at T+1, +1 at T+3) into R1 when R1 is already receiving `+1 Amber` every turn from the 3-tick D1 FIFO pipeline. Three ticks later, the delayed T+3 fuel pulse and the pipeline pulse collide at `R1.amber >= 6`, driving `slag_pips['R1']` to `s = 3` and triggering Slag-Choked Thermal Meltdown.",
                        "countermeasure": "Always sum `Epoch_Wheel[T+k].amber + Delay_Pipeline[tick_offset=k].amber` before playing an Amber Injector card; prefer `FAM_PLASMA_TORUS` and `FAM_CRYO_BUFFER` once chamber Amber reaches 3.",
                    },
                    {
                        "trap_number": 2,
                        "trap_name": "Concave Over-Optimization (Running 0 Coolant Slack into a 3.1σ Tail Shock)",
                        "mechanism": "Draining Cyan Coolant in R2 down to 0 or 1 to maximize short-term Amber/Plasma mass right before the `T+3` (`3.1 sigma fat_tailed_thermal_cascade`) Seismograph shock hits R2. With `Cyan < 2` and `slag_pips >= 2`, the reactor's payoff function is concave: the shock inflicts +2 Crimson Thermal Entropy and fractures R2.",
                        "countermeasure": "Never let `Q_{R_1, cyan}` or `Q_{R_2, cyan}` drop below 2 cubes during any turn where `seismograph_horizon` shows a shock >= 1.8 sigma targeting that ring.",
                    },
                    {
                        "trap_number": 3,
                        "trap_name": "Un-Scrammed Turn 6 Zombie Heater Inversion",
                        "mechanism": "Welding an Amber Fuel Injector into Mode B Slot #1 at Turn 4 without arming the Obsidian SCRAM Valve. When the Turn 6 Operating Charter rotates +60 degrees, the weld inverts into a Zombie Heater that drains coolant and pumps +2 Crimson Thermal Entropy into the furnace every turn.",
                        "countermeasure": "Arm the Obsidian Falsifier Cube on the welded chamber (`violet >= 1`, `amputate_tableau_slot = 1`) before committing Turn 6.",
                    },
                ],
                "viva_voce_defense_prep": [
                    {
                        "question_id": "VIVA_PREP_CHRONOS_1",
                        "examiner_prompt": "At Turn 5, 4 of the 8 reactor chambers hold `Cyan Coolant >= 2`, and the slag vector across `(S1, S2, F1, F2, R1, R2, D1, D2)` is `(0, 0, 2, 1, 2, 0, 0, 0)`. Compute the exact `antifragility_index`, and calculate how much `antifragility_index` increases if you play Mode C on `R1`.",
                        "model_defense_answer": (
                            "At Turn 5, `N_cool = 4` (chambers with `Cyan >= 2`) and `N_clean = 6` (chambers with `slag_pips <= 1`, since `F1 = 2` and `R1 = 2` exceed 1). "
                            "Therefore, `AF(5) = min(1.0, 0.30 + 0.06(4) + 0.04(6)) = 0.30 + 0.24 + 0.24 = 0.780`. "
                            "If I play a schematic card in `MODE_C_POLYHEDRON_PIVOT` targeting `R1`, two things happen: (1) `slag_pips['R1']` is descaled from `2 -> 1`, increasing `N_clean` from `6 -> 7` (`+0.04` to AF), "
                            "and (2) Mode C injects `+1 Cyan` into `R1` (plus `+1 Cyan` into the 3-tick delay pipelines D1 and D2). If `R1` already had `Cyan >= 2`, `N_cool` remains 4 (or rises to 5 if R1 was at 1), "
                            "lifting `AF(6)` to `0.820` (or `0.880` if `R1.cyan` crossed from 1 to 2) while preventing any other chamber with `Amber >= 4` from gaining slag on that turn!"
                        ),
                    },
                    {
                        "question_id": "VIVA_PREP_CHRONOS_2",
                        "examiner_prompt": "Explain using control theory and delay-differential equations why a proportional feedback controller `u(t) = -K_p * e(t)` destabilizes the Chronos Reactor when applied across Delay Pipelines D1/D2 (`tau = 3` ticks).",
                        "model_defense_answer": (
                            "In a discrete delay-differential system `Q(t+1) = Q(t) + u(t - tau) + d(t)` with delay `tau = 3` ticks, the characteristic equation of proportional control "
                            "`u(t) = -K_p (Q(t) - Q^*)` is `z^{tau+1} - z^{tau} + K_p = 0` (`z^4 - z^3 + K_p = 0`). Once proportional gain `K_p` exceeds the critical Hopf bifurcation threshold "
                            "(`K_p > 2 cos(pi/7) - 1 \\approx 0.8019`), the closed-loop poles cross outside the unit circle (`|z| > 1`) with phase lag `omega * tau = pi`, causing corrective pulses "
                            "injected at `t` to arrive at `t+3` in phase with the opposite excursion. In the Chronos Reactor, stabilizing a `tau = 3` loop requires model-predictive lead compensation: "
                            "conditioning today's control action `u(t)` on the state prediction `\\hat{Q}(t+3) = Q(t) + \\sum_{k=1}^3 \\Pi_D[k](t) + \\sum_{k=0}^3 \\mathcal{W}^{(k)}(t)` rather than on `Q(t)`."
                        ),
                    },
                ],
            },
        ],
    },
}


# ============================================================================
# PART C: EXECUTABLE ENGINE FUNCTIONS FOR PROGRESSIVE RAMP & TUTORIAL ACADEMY
# ============================================================================

def resolve_progressive_30m_phase(turn_index: int) -> dict[str, Any]:
    """Map 1-based turn_index (or 0 for pre-turn setup) to one of the 4 progressive_30m phases."""
    eff_turn = max(1, int(turn_index))
    if eff_turn <= 3:
        phase_key = "PHASE_1_FOUNDATION_APPRENTICE"
    elif eff_turn <= 6:
        phase_key = "PHASE_2_SECONDARY_MECHANICS_UNLOCK"
    elif eff_turn <= 9:
        phase_key = "PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES"
    else:
        phase_key = "PHASE_4_FULL_GRANDMASTER_CRUCIBLE"
    return {
        "turn_index": eff_turn,
        "phase_key": phase_key,
        "is_unlock_boundary_turn": eff_turn in (1, 4, 7, 10),
    }


def compute_guided_coach_preview(
    *,
    game_id: str,
    turn_index: int,
    node_id: str,
    cube_color: str,
    q_t: int,
    d_t0: int,
    d_t1: int = 0,
    d_flow: int = 0,
    d_thermo_raw: int = 0,
    d_fifo: int = 0,
    extra_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute exact deterministic Guided Coach inline preview for Phase 1..4."""
    norm_gid = game_id if game_id in PROGRESSIVE_30M_RAMP_SPEC else "mandala_mandate"
    phase_info = resolve_progressive_30m_phase(turn_index)
    phase_spec = PROGRESSIVE_30M_RAMP_SPEC[norm_gid]["phases"][phase_info["phase_key"]]
    gamma = float(
        (phase_spec.get("complexity_dampeners") or phase_spec.get("full_tail_risk_regime_shocks") or {}).get(
            "shock_multiplier_gamma", 1.0
        )
    )
    d_thermo = int(math.floor(gamma * d_thermo_raw)) if d_thermo_raw >= 0 else -int(math.floor(gamma * abs(d_thermo_raw)))
    q_t1 = max(0, min(9, int(q_t) + int(d_t0) + int(d_t1) + int(d_fifo) + int(d_flow) + d_thermo))

    ctx = extra_context or {}
    if norm_gid == "sovereign_clearinghouse":
        tot_bullion = int(ctx.get("total_bullion", 18)) + (q_t1 - q_t if cube_color == "amber" else 0)
        tot_bonds = int(ctx.get("total_bonds", 10)) + (q_t1 - q_t if cube_color == "cyan" else 0)
        tot_debt = int(ctx.get("total_debt", 2)) + (q_t1 - q_t if cube_color == "violet" else 0)
        r_debt = round(gamma * (tot_debt / max(1, tot_bullion + tot_bonds + tot_debt)), 3)
        spread_bps = int(28 + round(140 * r_debt))
        lambda_amber = round(1.10 + 0.04 * max(0, 16 - tot_bullion), 2)
        banner = (
            f"Coach Preview [{node_id}.{cube_color} @ γ={gamma:.2f}]: Start {q_t} + Spot(T+0) {d_t0:+d} + "
            f"Forward(T+1) {d_t1:+d} + Conduit Net Clearing {d_flow:+d} + Dampened Haircut {d_thermo:+d} = "
            f"Projected T+1 Stock {q_t1} | Shadow Price λ_amber = {lambda_amber:.2f}, Spread = {spread_bps} bps."
        )
    elif norm_gid == "causal_panopticon":
        is_rung2 = bool(ctx.get("is_rung2", False))
        p_prior = list(ctx.get("posteriors", [0.24, 0.20, 0.17, 0.15, 0.13, 0.11]))
        h_t = -sum(max(1e-9, p) * math.log2(max(1e-9, p)) for p in p_prior)
        boost = 1.55 if is_rung2 else 1.15
        decay = 0.78 if is_rung2 else 0.94
        raw_p = [max(0.01, p * (boost if i == 0 else decay)) for i, p in enumerate(p_prior)]
        s_p = sum(raw_p) or 1.0
        p_t1 = [round(x / s_p, 4) for x in raw_p]
        p_t1[0] = round(1.0 - sum(p_t1[1:]), 4)
        h_t1 = -sum(max(1e-9, p) * math.log2(max(1e-9, p)) for p in p_t1)
        rung_lbl = "Rung-2 do(X)" if is_rung2 else "Rung-1 OBSERVE"
        banner = (
            f"Coach Preview [{rung_lbl} on {node_id}.{cube_color}]: Start {q_t} -> Projected T+1 Stock {q_t1} | "
            f"Leading DAG Posterior P(G_1): {p_prior[0]:.3f} -> {p_t1[0]:.3f} | "
            f"Shannon Entropy H: {h_t:.3f} -> {h_t1:.3f} bits (ΔH = {h_t1 - h_t:+.3f} bits)."
        )
    elif norm_gid == "chronos_reactor":
        n_cool = int(ctx.get("coolant_buffers_count", 4))
        n_clean = int(ctx.get("low_slag_count", 8))
        af_idx = round(min(1.0, 0.30 + 0.06 * n_cool + 0.04 * n_clean), 2)
        banner = (
            f"Coach Preview [{node_id}.{cube_color}]: Chamber Start {q_t} + Card(T+0) {d_t0:+d} + "
            f"Wheel(T+1) {d_t1:+d} + 3-Tick FIFO Arrival {d_fifo:+d} + Conduit Flow {d_flow:+d} = "
            f"Exact T+1 Stock {q_t1} | Antifragility Index AF = {af_idx:.2f}."
        )
    else:
        banner = (
            f"Coach Preview [{node_id}.{cube_color}]: Start {q_t} + Card(T+0) {d_t0:+d} + "
            f"Wheel(T+1) {d_t1:+d} + D1 Artery Flow {d_flow:+d} + Dampened D2 Thermo ({gamma:.2f}x) {d_thermo:+d} = "
            f"Exact T+1 Value {q_t1} (Lock White Cube = {q_t1} for +1 Cyan Dividend)."
        )

    return {
        "game_id": norm_gid,
        "turn_index": turn_index,
        "phase_key": phase_info["phase_key"],
        "shock_multiplier_gamma": gamma,
        "target_node": node_id,
        "cube_color": cube_color,
        "projected_value_t1": q_t1,
        "rendered_coach_banner": banner,
    }


def get_tutorial_academy_payload(game_id: str | None = None) -> dict[str, Any]:
    """Return full-page Tutorial Academy chapters and progressive_30m ramp specification."""
    if game_id and game_id in TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME:
        return {
            "game_id": game_id,
            "route_path": f"/tutorials/{game_id}",
            "progressive_30m_ramp": PROGRESSIVE_30M_RAMP_SPEC[game_id],
            "tutorial_academy": TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME[game_id],
        }
    return {
        "valid_game_ids": list(TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME.keys()),
        "progressive_30m_by_game": PROGRESSIVE_30M_RAMP_SPEC,
        "tutorial_academy_by_game": TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME,
    }


if __name__ == "__main__":
    # Verify all 4 games have all 4 phases and all 6 chapters with zero empty fields
    for gid in ("mandala_mandate", "sovereign_clearinghouse", "causal_panopticon", "chronos_reactor"):
        assert gid in PROGRESSIVE_30M_RAMP_SPEC, f"Missing {gid} in PROGRESSIVE_30M_RAMP_SPEC"
        phases = PROGRESSIVE_30M_RAMP_SPEC[gid]["phases"]
        assert len(phases) == 4, f"Expected 4 phases for {gid}"
        assert "oncoming_mechanic_briefing_turn_4" in phases["PHASE_2_SECONDARY_MECHANICS_UNLOCK"]
        assert "oncoming_mechanic_briefing_turn_7" in phases["PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES"]
        assert "sabha_viva_voce_audit_triggers" in phases["PHASE_4_FULL_GRANDMASTER_CRUCIBLE"]

        acad = TUTORIAL_ACADEMY_6CHAPTERS_BY_GAME[gid]
        assert len(acad["chapters"]) == 6, f"Expected 6 chapters for {gid}"
        walkthrough_turns = acad["chapters"][3]["turns"]
        assert len(walkthrough_turns) == 4, f"Expected 4 worked turns for {gid}"

    # Export production JSON specification
    json_out_path = OUTPUT_DIR / "nalanda_progressive_30m_and_tutorial_academy_spec.json"
    with open(json_out_path, "w", encoding="utf-8") as f:
        json.dump(get_tutorial_academy_payload(), f, indent=2, ensure_ascii=False)

    print("Verified and exported JSON spec to:", json_out_path, "size:", json_out_path.stat().st_size, "bytes")
    for gid in ("mandala_mandate", "sovereign_clearinghouse", "causal_panopticon", "chronos_reactor"):
        preview = compute_guided_coach_preview(
            game_id=gid,
            turn_index=1,
            node_id="P2" if gid == "mandala_mandate" else ("S0" if gid == "sovereign_clearinghouse" else ("U1" if gid == "causal_panopticon" else "F1")),
            cube_color="amber" if gid != "chronos_reactor" else "cyan",
            q_t=3 if gid != "chronos_reactor" else 1,
            d_t0=2 if gid != "chronos_reactor" else 1,
            d_t1=1 if gid == "mandala_mandate" else 0,
            d_flow=-1 if gid == "mandala_mandate" else 0,
            d_fifo=1 if gid == "chronos_reactor" else 0,
        )
        print(f"[{gid}] {preview['rendered_coach_banner']}")
