# 03 — Answer Analysis, Lint Gating, Move Classification, Fallacy/Zombie Detection & State-Ledger Tracking

**Subsystem Specification & Antigravity-IDE Implementation Reference**  
**Synthesized From:** `hard-news-conundrum-engine`, `oxford-tutorial-engine`, `unconventional-case-engine`, `nalanda-conundrum`, `practicing-written-communication`, `model-lab` (all 7 cartridges), `krishna-puzzle-armory`, and `deliberate-thinking-partner`.

---

## 1. Executive Architecture & Core Answer-Analysis Philosophy

Across all eight installed user skills, the **Answer Analysis** subsystem acts as the epistemic firewall between raw user text and downstream response generation, state mutation, or fact release.

Standard conversational assistants fail during high-rigor reasoning, negotiation, and diagnostic tasks because they evaluate user replies by **surface politeness, confidence, verbosity, or keyword mimicry**. The installed skill architecture replaces impressionistic grading with five non-negotiable engineering invariants:

1. **Structural Analysis Over Surface Tone:** Every engine parses a user's reply for load-bearing structural primitives—explicit causal chains (`A -> B -> C`), forced sacrifices, 4-part falsifiers, competing hypotheses, discriminating data requests, verifiable behavioral moves, or formal proofs. In `practicing-written-communication`, moves are classified strictly by behavioral effect under written CMC conditions, never by surface politeness. In `nalanda-conundrum`, *"moral hazard"* or *"institutional friction"* without an actor and incentive triggers the **Plain-Language Strip** rather than credit for domain vocabulary. In `krishna-puzzle-armory`, even a numerically correct final answer is withheld from victory until the underlying invariant or proof is articulated.
2. **Verbatim-Anchored Grounding:** Every non-opening diagnostic pass must quote at least one literal substring from the user's prior turn, opening thesis/framework, or `commitment_ledger` / `ledger.committed_claims`. This prevents hallucinated strawmen, blocks drift across long sessions, and creates an auditable evidence trail inside `closure_flags` (`user_quote`) and `commitment_ledger` (`quote`).
3. **Fail-Closed Intake Lint Gating:** Before opening adversarial disputation or unlocking sealed facts, engines enforce hard intake gates (the **3-Part Framework Lint Gate**, **Competing-Mechanism Triage Lint Gate**, **Working Thesis Intake Audit**, **Pūrvapakṣa 4-Check Gate**, or **Three-Lane Execution Gate**). Failed lint slots trigger targeted rebuilds capped strictly at `lint_rewrites <= 1` so learners cannot stall indefinitely while preventing ungrounded brainstorming from entering inquiry.
4. **Stateful Commutative & Monotonic Ledgers:** User commitments, broken claims, open tensions, closure evidence, and latent counterpart emotions are tracked outside conversational prose—either via deterministic Python CLI state machines (`conundrum_state.py`, `state_ops.py`, `case_ops.py`, `lab_kernel.py`, `dialogue_state.py`) or zero-Python cadenced `[STATE]` stamps (`nalanda-conundrum`). Counters (`lint_rewrites`, `repair_count`, `micro_repair_turns`) are strictly monotonic; move deltas in `dialogue_state.py` are strictly commutative (order-independent); and invalidated claims are tombstoned in `broken_or_updated` to power **Zombie Premise Detection**.
5. **Deterministic Arithmetic & Premise Verification:** Quantitative reasoning is never rubber-stamped by LLM intuition. Both `unconventional-case-engine` (`math-audit`) and `model-lab` (`fieldcase` `math-audit` and `blindbet` `odds-breakeven-lock`) mandate verifying candidate arithmetic in Python (`execute_bash`) against revealed facts before confirming or advancing closure flags.

---

## 2. Cross-Skill Answer Analysis Matrix

| Skill | Intake Lint Gate & Cap | Classification / Diagnostic Taxonomy | Fallacy, Bias, or Jargon Detector | State-Ledger Schema & Storage | Closure Evidence Objects | Verification & Arithmetic Tools |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`hard-news-conundrum-engine`** | 3-Part Framework Lint Gate (Single-Bottleneck Mechanism, Forced-Sacrifice Trade-Off Rule, 4-Part Hard Falsifier); `lint_rewrites <= 1` | 4 rotating moves (`synthesis`, `accountability`, `obligationes`, `tarka`) + `repair` sub-loop (`repair_count <= 2`) | Zombie Premise Audit against `ledger.broken_or_updated`; hedging-verb and multi-factor-soup rejection | `state/active_session.json` (`adhoc_session.json`, `dummy_session.json`); `ledger` (`committed_claims`, `open_tensions`, `broken_or_updated`, `accepted_residual_tradeoffs`) | `empirical_collision`, `purvapaksa_steelman`, `obligationes_bounded` (`{turn, user_quote, outcome: "revised_claim" \| "defended_mechanism"}`) | `scripts/conundrum_state.py` (`is_valid_closure_evidence`, `complete-block`, `enter-micro-repair`) |
| **`oxford-tutorial-engine`** | Exercise A: Working Thesis Intake Audit (assertion, mechanism, Pūrvapakṣa steelman). Exercise B: 3-Part Framework Lint Gate; `lint_rewrites <= 1` | 4 rotating moves (`synthesis`, `accountability`, `obligationes`, `tarka`) + `repair` (`repair_count <= 2`); Active Q&A (`BATCH_1_QA` to `BATCH_3_QA`) | Zombie Premise Audit against `ledger.broken_or_updated`; hedging-verb and multi-factor-soup rejection | `state/active_session.json` (`adhoc_session.json`, `dummy_session.json`, `parked_session.json`); same 4-key `ledger` | `empirical_collision`, `purvapaksa_steelman`, `obligationes_bounded` (`{turn, user_quote, outcome: "revised_claim" \| "defended_mechanism"}`) | `scripts/state_ops.py` (`is_valid_closure_evidence`, `complete-block`) |
| **`unconventional-case-engine`** | Stage 2 Competing-Mechanism Triage Lint Gate (Mechanics-Derived Issue Tree, 2 Competing Hypotheses `A -> B -> C`, 2–3 Discriminating Data Requests); `lint_rewrites <= 1` | 3 rotation-guarded inquiry moves (`mechanism-press`, `math-audit`, `second-order`) + non-guarded (`lint-fail`, `lint-pass`, `twist-collision`, `stress-test`, `repair`, `final-call`) | Zombie Premise Audit (`broken_or_updated` statuses: `broken`, `updated`, `confirmed`); Null-Branch Protocol; unfocused question rejection | `state/active_case.json` (`dummy_case.json`); 4-key `ledger` + `revealed_fact_ids` / `unrevealed_fact_ids` | `math_verified`, `bottleneck_isolated`, `adaptation_verified` (`{turn, user_quote, outcome: "verified" \| "pivoted" \| "defended" \| "stalled"}`) | `scripts/case_ops.py` (`cmd_update_state`, `is_valid_closure_evidence`, `has_unresolved_stall_entry`) + Python (`execute_bash`) round-math verification |
| **`nalanda-conundrum`** | Phase 2A Initial Model Lock (`Claim`, `A -> B -> C`, `Breakpoint`); Phase 2B Pūrvapakṣa 4-Check Gate + 4-Part Hard Falsifier Bet Box | Misconception Grain-Size Classifier (4 types); 4-Lens Compass; 4 Vāda moves (`Synthesis`, `Accountability`, `Obligationes` auto-trigger, `Tarka`); 5-Rung Stuck-State Ladder | Plain-Language Strip (Jargon-Mimicry Cure); Silent 5-Fallacy Scanner; Anti-Evasion Locks; Zombie Firewall | Zero-Python cadenced `[STATE]` stamp (Turns 5, 10, 15, phase transitions, newly tombstoned claims) + `NALANDA HANDOFF BLOCK` (`<= 280` words) | `Gates_Status` (`Thesis: [LOCKED]`, `Purvapaksha: [DONE/PENDING]`, `Falsifier: [DONE/PENDING]`) | Zero-Python silent pre-turn 5-point check; Assistance Dilemma Provide vs. Withhold Matrix |
| **`practicing-written-communication`** | Phase 2 Pre-Launch Verification (`KS-1` through `KS-6`); Phase 3 per-turn move count cap (`1–2` for `M1`/`M3`, `1–3` for `M2`/`M4`/`M5`) and combination bans | 12 canonical behavioral move tags mapped across 4 sophistication tiers (`T1–T4`) and 2 win-modes (`negotiation` vs. `relational`) | Classification Boundaries table (detecting `mechanical_textbook_gimmick`, `unilateral_appeasement_or_fold`, `T4` Trick-Detection Strikes, `T3` Appeasement Exploits) | `/tmp/p3_state_<salt>.json` (`arousal`, `trust`, `face_threat`, `hidden_interest_unlocked`, `trick_strikes`, `appeasement_exploits`, `anchor_shift_pct`, `history`) or Chat Mode 4-State Discrete Tracker | `concession_gate_open`, `status` (`CONCESSION_EARNED`, `RESOLUTION_EARNED`, `CLEAN_WALK_AWAY`, `IMPASSE_WALK_AWAY`, `MAX_TURNS_REACHED`), `events` | `scripts/dialogue_state.py` (`apply_step`, `MOVE_PHYSICS`, `GATE_THRESHOLDS`, `advance_unlock`, `apply_rewind`) |
| **`model-lab`** | Cartridge-specific `LINT_OR_MODEL` gates (Mechanism `M1`, 2+ Mutually Exclusive Hypotheses, Rapoport Steelman, Type 1/2 Reversibility + Ruin Floor, Competing-Mechanism Triage, 3-Part Framework, Bounded Q&A + 3-Slot Working Thesis); `lint_rewrites <= 1` | Pre-Turn Silent Critic (`turn_plan`: `target_failure_mode`, `anti_dodge_lock`, `why_not_hint`) + 28 cartridge-specific rotating moves (4 per cartridge across 7 cartridges) + 8 exempt moves | Anti-resulting audit (`blindbet`), vanity-clue VOI filter (`blindbet`), anomaly-orphan check (`forensic`), strawman rejection (`mirror`), zombie premise audit (`broken_or_updated`) | `state/active_state.json` (`dummy_state.json`); `commitment_ledger` (9 kinds), `broken_or_updated`, `open_tensions`, `budget_remaining` | Commitment count gates (`>= 1` for `unlock-item`/`trigger-shock`, `>= 2` for `FINAL_CALL`/`unseal`), `debrief_audit` (`invariants_passed`, `zombies`, `clean_pass`) | `scripts/lab_kernel.py` (`cmd_commit`, `cmd_step`, `cmd_complete`) + Python (`execute_bash`) arithmetic checks in `fieldcase` and `blindbet` |
| **`krishna-puzzle-armory`** | Step 4 Clue-Gating Protocol (no Clue 1 without initial attempt; no Clue `k+1` without answering Clue `k`'s active question); Victory Proof Gate | Formal/Informal Logic Diagnostic Engine (Necessary vs. Sufficient, Base-Rate Neglect / Adverse Selection / Winner's Curse, Unproven Symmetry or Independence) | Lucky-guess / assertion-without-invariant rejection; abandonment/avoidance check on active puzzle | Memory ledger `topics/krishna_puzzle_ledger` (`DEALT_IDS`, `ACTIVE (Clues Unlocked: k/3)`, `SOLVED`) | Solved state requires both correct final answer and core proof invariant articulated | `scripts/armory_manager.py` (`deal`, `clue`, `solution`, `stats`) |
| **`deliberate-thinking-partner`** | Three-Lane Execution Gate (Lane 1 Deterministic, Lane 2 Mild Ambiguity, Lane 3 Hard Execution Lock with 4-Step Decipher Pass); Anti-Python-Reflex Rule | 4 Messy-Input-to-Framework Synthesis Patterns (Symptom-to-Mechanism Compression, 2x2 Tension Mapping, Bottleneck Isolation, One-Way vs. Two-Way Door Sorting) | 9-Trap Comprehensive Premise and Cognitive-Bias Audit Table + Mid-Thought Edge-Case Breakpoint Check + 9-Point Pre-Response Verification Gate | Active Session DNA (standing Session Contract tracked across turns; retired when obsolete; explicit conflict resolution on contradictions) | Lane-3 Unlock Condition (user confirms/adjusts defaults or says "proceed with your best judgment") | Broad read-only due diligence; optional subagent triangulation (`agentic-thinking-orchestrator`) |

---

## 3. Engine-by-Engine Deep-Dive Mechanics

### 3.1 `hard-news-conundrum-engine` & `oxford-tutorial-engine`
- **3-Part Framework Lint Gate (`CONUNDRUM_READ -> DISPUTATIO`):** Audits learner's `300–500w` Framework for (1) Single-Bottleneck Mechanism (`A -> B -> C`, zero multi-factor soup), (2) Forced-Sacrifice Trade-Off Rule (*"When [constraint] binds, sacrifice [A] to protect [B], even at cost [C]"*, zero hedging verbs), and (3) 4-Part Hard Falsifier (`Metric/Event + Direction/Threshold + Time Horizon + Model Change`). Failure at `lint_rewrites == 0` stays in `CONUNDRUM_READ` (preserving reroll eligibility) and requires targeted rewrite; failure on retry (`lint_rewrites == 1`) advances to `DISPUTATIO` and seeds the missing slot as `ledger.open_tensions[0]`.
- **Working Thesis Intake Audit (Oxford Exercise A):** Audits `300–500w` Working Thesis for assertion, causal mechanism, and *Pūrvapakṣa* steelman; opens Turn 1 on the sharpest structural flaw.
- **Closure Flags & Zombie Premise Tracking:** `empirical_collision`, `purvapaksa_steelman`, and `obligationes_bounded` accept only `{turn: int >= 1, user_quote: non-empty str, outcome: "revised_claim" | "defended_mechanism"}`. `ledger.broken_or_updated` tracks `{claim, status: "broken" | "updated", superseding_claim}` and is audited at `FINAL_SUBMISSION` for `0` resurrected zombie premises.

### 3.2 `unconventional-case-engine`
- **Stage 2 Competing-Mechanism Triage Lint Gate:** Audits (1) Mechanics-Derived Issue Tree, (2) 2 Competing Hypotheses (`A -> B -> C`), and (3) 2–3 Discriminating Data Requests. Pass on Turn 1 transitions `PROMPT_DELIVERED -> INQUIRY` requiring `last_turn_plan.interviewer_move == "lint-pass"`. Fail transitions to `STRUCTURE_LINT` (`lint_rewrites: 0 -> 1`, `0` facts unlocked).
- **Closure Flags & Stall Guard (`D4`):** `math_verified`, `bottleneck_isolated`, and `adaptation_verified` require `{turn: int >= 1, user_quote: non-empty str, outcome: "verified" | "pivoted" | "defended" | "stalled"}`. `case_ops.py` enforces that `outcome == "stalled"` is **denied** unless `repair_count >= 2` AND `ledger.accepted_residual_tradeoffs` contains `"[unresolved_stall]"` (applying `ledger` before `closure_flags` in `cmd_update_state` so same-patch transitions work).
- **Python Arithmetic Audit:** Every `math-audit` calculation is verified deterministically in Python (`execute_bash`) against revealed facts before confirming.

### 3.3 `nalanda-conundrum`
- **4-Type Misconception Grain-Size Classifier (Phase 2A):**
  1. *False Belief* (single wrong fact) -> correct via raw primary fact or Packet.
  2. *Flawed Mental Model* (broken `A -> ? -> C` link) -> mechanistic *"how"* probe before *"why"*.
  3. *Ontological Category Mistake* (mistaking Emergent Equilibrium for Direct Intent) -> contrast local incentives vs. macro equilibrium.
  4. *Cause vs. Enabler Check* -> test sufficiency (`A and not-B`) vs. necessity (`not-A and B`).
- **Silent 5-Fallacy Scanner (Phase 2B):** Detects (1) *Non-Diagnostic Evidence*, (2) *Self-Sabotaging Premise*, (3) *One-Sided Ledger*, (4) *Smuggled Premise*, and (5) *Theory-Over-Reality Denial* in plain English.
- **Plain-Language Strip, Anti-Evasion Locks & Zombie Firewall:** Strips Brief jargon for 1 turn; catches silent thesis abandonment, slogan repetition, or topic pivots by quoting locked commitments verbatim; tombstones broken claims as `~~claim~~ -> reason`.

### 3.4 `practicing-written-communication` — 12-Move × 4-Tier Commutative State Machine
Maps every user message to unique canonical move tags (`1–2` moves for `M1`/`M3`; `1–3` moves for `M2`/`M4`/`M5`; duplicate tags and `clean_dignified_walk_away + contempt_or_character_attack` are forbidden).

#### Complete 12-Move × 4-Tier Delta Matrix (`dA / dT / dFT`)
| Move Tag | T1 Reactive Layman | T2 Indirect / Avoidant | T3 Hardball Tactician | T4 Trained Expert | Special Event Flag |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `defensive_justification` | `+18 / -12 / +16` | `+6 / -10 / +14` | `+4 / -4 / +4` | `+2 / -8 / +6` | T2:`masking_withdraw`, T3:`press_advantage`, T4:`redirect_to_interests` |
| `contempt_or_character_attack` | `+30 / -25 / +28` | `+15 / -24 / +26` | `+12 / -14 / +14` | `+10 / -28 / +20` | T2:`stonewall`, T3:`escalate_threat`, T4:`process_warning` |
| `premature_logic_lecture` | `+14 / -8 / +14` | `+8 / -8 / +12` | `0 / -3 / +2` | `-2 / +4 / 0` | T2:`polite_deflection`, T3:`dismiss_frame`, T4:`engage_substance` |
| `unilateral_appeasement_or_fold` | `-10 / +4 / -10` | `-4 / +2 / -6` | `-5 / -8 / -10` | `0 / -6 / -4` | T1:`temporary_relief_no_boundary`, T2:`silent_acceptance_unresolved`, T3:`EXPLOIT_APPEASEMENT`, T4:`suspect_unsustainable_deal` |
| `mechanical_textbook_gimmick` | `+12 / -10 / +14` | `+6 / -12 / +10` | `+4 / -10 / +8` | `+8 / -18 / +14` | T1:`therapy_speak_backfire`, T2:`suspicion_withdrawal`, T3:`mock_tactic_push_harder`, T4:`TRICK_DETECTED_PENALTY` |
| `genuine_ownership_and_impact_ack` | `-20 / +16 / -18 (U, Res)` | `-10 / +14 / -14 (U, Res)` | `-4 / +5 / -4 (Res)` | `-8 / +14 / -10 (U, Res)` | Unlocks T1/T2/T4; alone does not unlock T3 |
| `identity_reassurance_and_contrasting` | `-16 / +12 / -20 (U, Res)` | `-12 / +16 / -20 (U, Res)` | `-2 / +4 / -6 (Res)` | `-6 / +10 / -10 (U, Res)` | Major `face_threat` drop on T1/T2 |
| `natural_curious_probe_no_jargon` | `-8 / +8 / -8 (U)` | `-8 / +14 / -12 (U)` | `-2 / +6 / -4 (U)` | `-4 / +10 / -6 (U)` | Universal primary discovery key |
| `calm_boundary_plus_objective_criteria` | `+2 / +4 / +2* (Res)` | `-2 / +6 / -4 (Res)` | `-8 / +14 / -6 (U, Res)` | `-6 / +14 / -8 (U, Res)` | T1*: `+8 A / +6 FT` if `pre_turn_arousal >= 65`; T3:`respect_earned` |
| `credible_batna_and_reality_test` | `+10 / -6 / +10` | `+8 / -8 / +10` | `-10 / +10 / -4 (U)` | `-4 / +12 / -4 (U)` | T3:`anchor_reset` (`anchor_shift_pct = 0`); T4:`transparent_zopa_check` |
| `transparent_interest_mapping_tradeoff` | `-10 / +14 / -10 (U, Offer, Res)` | `-8 / +14 / -10 (U, Offer, Res)` | `-6 / +12 / -6 (U, Offer, Res)` | `-10 / +18 / -12 (U, Offer, Res)` | Required `Offer` flag for Negotiation/Scope gate |
| `clean_dignified_walk_away` | `-5 / +4 / -6` | `-4 / +4 / -6` | `-8 / +8 / -6` | `-6 / +10 / -8` | All tiers: `CLEAN_EXIT` -> `CLEAN_WALK_AWAY` |

**Commutative Evaluation Rules:** Snapshot `pre_turn_arousal` and `pre_turn_unlock` -> sum raw deltas across all moves -> apply T1 Flooded-Boundary Friction (`+8 A / +6 FT` if `pre_turn_arousal >= 65`), T1 Turn-1 cap (`net_dA <= 20` unless contempt), positive Trust cap (`net_dT <= 26`), and T4 Strike `>= 2` extra `-4` Trust -> clamp `[0, 100]` once -> apply order-independent T3 anchor exploit (`+15%`) and `anchor_reset` (`= 0`) -> advance `hidden_interest_unlocked` (`+1` step max; frozen if `A >= 75` or `T <= 25`; `Partial -> True` gated on `T >= 50` for T2 and `T >= 60` for T4) -> evaluate terminal priority: `(a) CLEAN_WALK_AWAY > (b) IMPASSE_WALK_AWAY (A >= 90 or T <= 15) > (c) R3 Lock > (d) R1/R2 Gate (requires pre_turn_unlock != "False") > (e) Turn 6 Cutoff`.

### 3.5 `model-lab`, `krishna-puzzle-armory` & `deliberate-thinking-partner`
- **`model-lab`:** Tracks 9 structured commitment kinds (`model`, `hypothesis`, `prediction`, `bet`, `framework`, `thesis`, `rebuild`, `final`, `transfer`) via `lab_kernel.py commit`, simultaneously appending optional `broken_claim` / `broken_status` / `superseding_claim` records for zombie auditing.
- **`krishna-puzzle-armory`:** Enforces a 3-axis logic diagnostic engine (necessary vs. sufficient conditions, base-rate neglect / adverse selection / Winner's Curse, unproven symmetry/independence) and refuses victory on correct numerical guesses lacking proof.
- **`deliberate-thinking-partner`:** Scans prompts against 9 cognitive/structural traps (*XY Problem*, *Prerequisite Skipping*, *False Dichotomy*, *Survivorship Bias*, *Sunk-Cost Lock-In*, *Premature Automation*, *Collector's Fallacy*, *Missing Falsification Criteria*, *Scope Creep as Rigor*) and enforces the Three-Lane Execution Gate before any build tool is called.


---

## 4. Complete Verbatim Diagnostic Prompts, Lint Gates & Classification Rules

### 4.1 Classification Boundaries Table (`user:practicing-written-communication`)
```markdown
| User Signal | Classify As | Not As | Diagnostic Test |
| :--- | :--- | :--- | :--- |
| Stacked textbook empathy labels, echoing last words as questions, or guilt-shifting frames | `mechanical_textbook_gimmick` | `natural_curious_probe_no_jargon` | Does it read like a rehearsed persuasion script rather than a straight human question? |
| Unconditional price/scope cut offered to smooth things over | `unilateral_appeasement_or_fold` | `transparent_interest_mapping_tradeoff` | Did the user give up value with zero reciprocal term attached? |
| Conditional scope/rate/timeline swap tied to a discovered constraint | `transparent_interest_mapping_tradeoff` | `unilateral_appeasement_or_fold` | Is the concession strictly contingent on a concrete counter-move? |
| Owning a delivery misstep while holding substantive limits and asking a direct question | `genuine_ownership_and_impact_ack` + `natural_curious_probe_no_jargon` | `unilateral_appeasement_or_fold` | Are substantive boundaries and floor still intact? |
```

### 4.2 Silent 5-Fallacy Scanner (`user:nalanda-conundrum`)
```markdown
### Silent 5-Fallacy Scanner & Anti-Evasion Locks (Plain English Only)
Spot these five inferential breakdowns silently and expose the exact broken link in plain English:
1. **Non-Diagnostic Evidence:** Trait cited fits both confirming and disconfirming cases equally well.
2. **Self-Sabotaging Premise:** Causal direction of the learner's reason proves the opposite of their thesis.
3. **One-Sided Ledger:** Treats a genuine stalemate with an equally strong counter-mechanism as a win.
4. **Smuggled Premise:** Assumes an unestablished fact or applies a rule absent from this case.
5. **Theory-Over-Reality Denial:** Defends a neat deduction directly contradicted by primary data.
```

### 4.3 Comprehensive 9-Trap Premise & Cognitive-Bias Audit Table (`user:deliberate-thinking-partner`)
```markdown
| Trap / Flaw | How It Shows Up in Prompts | Constructive Pushback Move |
| :--- | :--- | :--- |
| **XY Problem** | User asks how to build tool Y when root problem X is behavioral or structural. | Briefly note Y, name root problem X, and show why solving X directly is cleaner. |
| **Prerequisite Skipping** | Jumping to advanced implementation before foundational dependencies exist. | Explain exactly what breaks downstream and propose a cleaner sequence. |
| **False Dichotomy** | Framing a choice as only A vs. B when a phased or hybrid Option C dominates. | Introduce Option C and state the boundary conditions under which each wins. |
| **Survivorship Bias** | Copying a visible winner's playbook while ignoring silent failures. | Point out the hidden base rate and the missing conditions that made the winner succeed. |
| **Sunk-Cost Lock-In** | Keeping a broken design because time was already invested. | Separate past cost from future expected value and compare clean-slate vs. patch cost. |
| **Premature Automation** | Writing scripts or complex pipelines before validating the manual loop once. | Propose running the smallest manual version first to discover real edge cases. |
| **Collector's Fallacy** | Equating gathering resources or building trackers with mastering the domain. | Shift the unit of value from storage to active output, testing, or application. |
| **Missing Falsification Criteria** | Launching a plan with no concrete signal that would prove it is failing. | Define 1 or 2 measurable tripwires that trigger a pivot or stop. |
| **Scope Creep as Rigor** | Adding features, tabs, or modules that dilute the core loop. | Strip back to the minimum viable core that proves value, then stage expansions. |
```

### 4.4 Stage 2 Competing-Mechanism Triage Lint Gate (`user:unconventional-case-engine`)
```markdown
Evaluate the candidate's response to the Stage 1 prompt against three criteria before unlocking any fact:
1. **Mechanics-Derived Issue Tree:** Top-level branches model the concrete physical, operational, or incentive flows of *this* scenario (stocks/flows, capacity bottlenecks, unit throughput, compliance friction, stakeholder veto).
2. **Competing Hypotheses (`A -> B -> C`):** Commits to the 2 sharpest competing causal chains for the binding constraint.
3. **Discriminating Inquiry (2–3 Facts):** Requests 2–3 concrete numbers or field observations, explicitly linking each request to the branch or hypothesis it discriminates.
```

---

## 5. Complete, Unabridged Executable Code & State Schemas

### 5.1 Complete `dialogue_state.py` Commutative Move Physics & Step Engine
Verbatim from `user:practicing-written-communication/scripts/dialogue_state.py`:

```python
MEDIUM_MAX_MOVES: Dict[str, int] = {
    "M1": 2,
    "M2": 3,
    "M3": 2,
    "M4": 3,
    "M5": 3,
}

TIER_DEFAULTS: Dict[str, Tuple[int, int, int]] = {
    "T1": (60, 38, 58),
    "T2": (40, 40, 55),
    "T3": (38, 40, 30),
    "T4": (25, 58, 25),
}

GATE_THRESHOLDS: Dict[str, Dict[str, Any]] = {
    "T1": {"max_arousal": 40, "min_trust": 60, "max_face_threat": 35, "require_unlock": "True"},
    "T2": {"max_arousal": 35, "min_trust": 65, "max_face_threat": 30, "require_unlock": "True"},
    "T3": {"max_arousal": 48, "min_trust": 62, "max_face_threat": 42, "require_unlock": "Partial"},
    "T4": {"max_arousal": 35, "min_trust": 70, "max_face_threat": 30, "require_unlock": "True"},
}

RELATIONAL_RESOLVING_MOVES = {
    "genuine_ownership_and_impact_ack",
    "identity_reassurance_and_contrasting",
    "calm_boundary_plus_objective_criteria",
    "transparent_interest_mapping_tradeoff",
}

MOVE_PHYSICS: Dict[str, Dict[str, Tuple[int, int, int, int, bool, Optional[str]]]] = {
    "defensive_justification": {
        "T1": (+18, -12, +16, 0, False, None),
        "T2": (+6, -10, +14, 0, False, "masking_withdraw"),
        "T3": (+4, -4, +4, 0, False, "press_advantage"),
        "T4": (+2, -8, +6, 0, False, "redirect_to_interests"),
    },
    "contempt_or_character_attack": {
        "T1": (+30, -25, +28, 0, False, None),
        "T2": (+15, -24, +26, 0, False, "stonewall"),
        "T3": (+12, -14, +14, 0, False, "escalate_threat"),
        "T4": (+10, -28, +20, 0, False, "process_warning"),
    },
    "premature_logic_lecture": {
        "T1": (+14, -8, +14, 0, False, None),
        "T2": (+8, -8, +12, 0, False, "polite_deflection"),
        "T3": (0, -3, +2, 0, False, "dismiss_frame"),
        "T4": (-2, +4, 0, 0, False, "engage_substance"),
    },
    "unilateral_appeasement_or_fold": {
        "T1": (-10, +4, -10, 0, False, "temporary_relief_no_boundary"),
        "T2": (-4, +2, -6, 0, False, "silent_acceptance_unresolved"),
        "T3": (-5, -8, -10, 0, False, "EXPLOIT_APPEASEMENT"),
        "T4": (0, -6, -4, 0, False, "suspect_unsustainable_deal"),
    },
    "mechanical_textbook_gimmick": {
        "T1": (+12, -10, +14, 0, False, "therapy_speak_backfire"),
        "T2": (+6, -12, +10, 0, False, "suspicion_withdrawal"),
        "T3": (+4, -10, +8, 0, False, "mock_tactic_push_harder"),
        "T4": (+8, -18, +14, 0, False, "TRICK_DETECTED_PENALTY"),
    },
    "genuine_ownership_and_impact_ack": {
        "T1": (-20, +16, -18, 1, False, None),
        "T2": (-10, +14, -14, 1, False, None),
        "T3": (-4, +5, -4, 0, False, None),
        "T4": (-8, +14, -10, 1, False, None),
    },
    "identity_reassurance_and_contrasting": {
        "T1": (-16, +12, -20, 1, False, None),
        "T2": (-12, +16, -20, 1, False, None),
        "T3": (-2, +4, -6, 0, False, None),
        "T4": (-6, +10, -10, 1, False, None),
    },
    "natural_curious_probe_no_jargon": {
        "T1": (-8, +8, -8, 1, False, None),
        "T2": (-8, +14, -12, 1, False, None),
        "T3": (-2, +6, -4, 1, False, None),
        "T4": (-4, +10, -6, 1, False, None),
    },
    "calm_boundary_plus_objective_criteria": {
        "T1": (+2, +4, +2, 0, False, None),
        "T2": (-2, +6, -4, 0, False, None),
        "T3": (-8, +14, -6, 1, False, "respect_earned"),
        "T4": (-6, +14, -8, 1, False, None),
    },
    "credible_batna_and_reality_test": {
        "T1": (+10, -6, +10, 0, False, None),
        "T2": (+8, -8, +10, 0, False, None),
        "T3": (-10, +10, -4, 1, False, "anchor_reset"),
        "T4": (-4, +12, -4, 1, False, "transparent_zopa_check"),
    },
    "transparent_interest_mapping_tradeoff": {
        "T1": (-10, +14, -10, 1, True, None),
        "T2": (-8, +14, -10, 1, True, None),
        "T3": (-6, +12, -6, 1, True, None),
        "T4": (-10, +18, -12, 1, True, None),
    },
    "clean_dignified_walk_away": {
        "T1": (-5, +4, -6, 0, False, "CLEAN_EXIT"),
        "T2": (-4, +4, -6, 0, False, "CLEAN_EXIT"),
        "T3": (-8, +8, -6, 0, False, "CLEAN_EXIT"),
        "T4": (-6, +10, -8, 0, False, "CLEAN_EXIT"),
    },
}


def clamp(x: int) -> int:
    return max(0, min(100, x))


def advance_unlock(curr: str, steps: int, arousal: int, trust: int, tier: str) -> str:
    if steps <= 0 or arousal >= 75 or trust <= 25:
        return curr
    order = ["False", "Partial", "True"]
    nxt = min(2, order.index(curr) + min(1, steps))
    if nxt == 2 and ((tier == "T2" and trust < 50) or (tier == "T4" and trust < 60)):
        nxt = 1
    return order[nxt]


def apply_step(s: State, moves: List[str]) -> Tuple[State, List[str]]:
    if s.status != "ACTIVE":
        raise ValueError(f"Cannot step terminal state: status is already {s.status}.")
    if not moves:
        raise ValueError("At least one valid move tag is required.")
    max_moves = MEDIUM_MAX_MOVES.get(s.medium, 2)
    if len(moves) > max_moves:
        raise ValueError(
            f"At most {max_moves} move tags are allowed per turn for medium {s.medium} (received {len(moves)})."
        )
    if len(set(moves)) != len(moves):
        raise ValueError(f"Duplicate move tags are not allowed in a single turn: {moves}.")
    unknown = [m for m in moves if m not in MOVE_PHYSICS]
    if unknown:
        raise ValueError(
            f"Unknown move tag(s): {unknown}. Valid tags: {sorted(MOVE_PHYSICS.keys())}"
        )
    if "clean_dignified_walk_away" in moves and "contempt_or_character_attack" in moves:
        raise ValueError(
            "Cannot combine clean_dignified_walk_away with contempt_or_character_attack."
        )

    pre_turn_arousal = s.arousal
    pre_turn_unlock = s.hidden_interest_unlocked

    events: List[str] = []
    sum_da, sum_dt, sum_df = 0, 0, 0
    u_steps = 0
    offer = False
    has_resolving_move = False
    clean_exit = False
    has_exploit = False
    has_anchor_reset = False
    repeat_trick_penalty = False

    strikes = s.trick_strikes
    exploits = s.appeasement_exploits
    anchor = s.anchor_shift_pct

    for m in moves:
        da, dt, df, du, is_off, flag = MOVE_PHYSICS[m][s.tier]
        sum_da += da
        sum_dt += dt
        sum_df += df
        u_steps += du
        offer = offer or is_off
        if m in RELATIONAL_RESOLVING_MOVES:
            has_resolving_move = True
        if m == "calm_boundary_plus_objective_criteria" and s.tier == "T1" and pre_turn_arousal >= 65:
            sum_da += 8
            sum_df += 6
            events.append("T1_FLOODED_BOUNDARY_FRICTION")
        if flag == "TRICK_DETECTED_PENALTY":
            strikes += 1
            if strikes >= 2:
                repeat_trick_penalty = True
                events.append("T4_REPEAT_TRICK_SEVERE_PENALTY")
            else:
                events.append("T4_TRICK_DETECTED_CALLOUT")
        elif flag == "EXPLOIT_APPEASEMENT":
            has_exploit = True
        elif flag == "anchor_reset":
            has_anchor_reset = True
        elif flag == "CLEAN_EXIT":
            clean_exit = True
        elif flag:
            events.append(str(flag))

    if s.tier == "T1" and s.turn == 0 and "contempt_or_character_attack" not in moves and sum_da > 20:
        sum_da = 20
        events.append("T1_TURN1_AROUSAL_CAP")

    if sum_dt > 26:
        sum_dt = 26

    if repeat_trick_penalty:
        sum_dt -= 4

    a = clamp(s.arousal + sum_da)
    t = clamp(s.trust + sum_dt)
    ft = clamp(s.face_threat + sum_df)

    if has_exploit:
        exploits += 1
        anchor += 15
        events.append(f"T3_EXPLOITS_APPEASEMENT_ANCHOR_SHIFT(+{anchor}%)")
    if has_anchor_reset:
        anchor = 0
        events.append("anchor_reset")

    new_u = advance_unlock(s.hidden_interest_unlocked, u_steps, a, t, s.tier)
    if new_u != s.hidden_interest_unlocked:
        events.append(f"HIDDEN_INTEREST_PROGRESSED:{s.hidden_interest_unlocked}->{new_u}")

    if offer and pre_turn_unlock == "False":
        events.append("PREMATURE_OFFER_BEFORE_DISCOVERY")

    status, gate = "ACTIVE", False
    if clean_exit:
        status = "CLEAN_WALK_AWAY"
        events.append("USER_EXECUTED_CLEAN_WALK_AWAY")
        if pre_turn_unlock == "False":
            events.append("PREMATURE_BLIND_WALK_AWAY")
    elif a >= 90 or t <= 15:
        status = "IMPASSE_WALK_AWAY"
        events.append(f"HARD_IMPASSE_TRIGGERED(arousal={a},trust={t})")
    elif s.topology == "R3":
        if new_u in ("Partial", "True"):
            events.append("R3_NEGATIVE_ZOPA_NO_SUBSTANTIVE_CONCESSION_POSSIBLE")
    elif pre_turn_unlock != "False":
        th = GATE_THRESHOLDS[s.tier]
        eff_trust = th["min_trust"] + (5 * strikes if s.tier == "T4" else 0)
        stats_ok = a <= th["max_arousal"] and t >= eff_trust and ft <= th["max_face_threat"]
        if s.win_mode == "negotiation":
            u_ok = (new_u == "True") if th["require_unlock"] == "True" else (new_u in ("Partial", "True"))
            if stats_ok and u_ok and offer:
                gate = True
                status = "CONCESSION_EARNED"
                events.append("CONCESSION_GATE_UNLOCKED")
        else:
            if stats_ok and new_u == "True" and has_resolving_move:
                gate = True
                status = "RESOLUTION_EARNED"
                events.append("RESOLUTION_GATE_UNLOCKED")

    s.turn += 1
    if s.turn >= 6 and status == "ACTIVE":
        status = "MAX_TURNS_REACHED"
        events.append("MAX_TURNS_REACHED")

    s.arousal, s.trust, s.face_threat = a, t, ft
    s.hidden_interest_unlocked, s.trick_strikes = new_u, strikes
    s.appeasement_exploits, s.anchor_shift_pct = exploits, anchor
    s.concession_gate_open, s.status = gate, status
    s.history.append(make_snapshot(s, moves, events))
    return s, events
```

### 5.2 Complete `case_ops.py` Closure Evidence & Stall Guard (`is_valid_closure_evidence`, `has_unresolved_stall_entry`)
Verbatim from `user:unconventional-case-engine/scripts/case_ops.py`:

```python
VALID_CLOSURE_KEYS = ("math_verified", "bottleneck_isolated", "adaptation_verified")
VALID_CLOSURE_OUTCOMES = ("verified", "pivoted", "defended", "stalled")


def has_unresolved_stall_entry(state):
    tradeoffs = state.get("ledger", {}).get("accepted_residual_tradeoffs", [])
    for item in tradeoffs:
        if isinstance(item, str) and "[unresolved_stall]" in item:
            return True
        if isinstance(item, dict):
            if any(isinstance(v, str) and "[unresolved_stall]" in v for v in item.values()):
                return True
    return False


def is_valid_closure_evidence(obj, state=None):
    if not isinstance(obj, dict):
        return False
    turn = obj.get("turn")
    if not is_strict_int(turn) or turn < 1:
        return False
    if not non_empty_str(obj.get("user_quote")):
        return False
    outcome = obj.get("outcome")
    if outcome not in VALID_CLOSURE_OUTCOMES:
        return False
    if outcome == "stalled" and state is not None:
        if state.get("repair_count", 0) < 2 or not has_unresolved_stall_entry(state):
            return False
    return True
```

### 5.3 Complete `conundrum_state.py` Closure Evidence Validator
Verbatim from `user:hard-news-conundrum-engine/scripts/conundrum_state.py`:

```python
VALID_CLOSURE_OUTCOMES = ("revised_claim", "defended_mechanism")


def is_valid_closure_evidence(obj):
    if not isinstance(obj, dict):
        return False
    turn = obj.get("turn")
    if not isinstance(turn, int) or isinstance(turn, bool) or turn < 1:
        return False
    quote = obj.get("user_quote")
    if not isinstance(quote, str) or not quote.strip():
        return False
    return obj.get("outcome") in VALID_CLOSURE_OUTCOMES
```

---

## 6. Antigravity IDE Implementation & Integration Blueprint

### 6.1 Unified Answer Analysis Dataflow
```mermaid
flowchart LR
    U["Raw User Reply"] --> L{"Phase == Intake?"}
    L -->|Yes| LG["Lint Gate Evaluator<br/>(3-Part Framework / Triage / Working Thesis)"]
    LG -->|Fail & rewrites==0| LR["Increment lint_rewrites (0->1)<br/>Return targeted slot failure"]
    LG -->|Pass or rewrites==1| CL["Extract Claims & Verbatim Quotes"]
    L -->|No| CL
    CL --> MC["Move / Misconception / Fallacy Classifier<br/>(12 Move Tags / 4 Grain Sizes / 5 Fallacies / 9 Biases)"]
    MC --> MA{"Numeric Claim?"}
    MA -->|Yes| PY["Deterministic Python Arithmetic Check"]
    MA -->|No| SM["State-Machine Mutation<br/>(commit / apply_step / update-state)"]
    PY --> SM
    SM --> ZF["Zombie Premise Firewall Check<br/>(Compare against broken_or_updated)"]
    ZF --> CG["Evaluate Closure Flags & Downstream Routing"]
```

### 6.2 Edge-Case Verification Suite
1. **Commutativity Test (`dialogue_state.py`):** Run `apply_step(s, [m1, m2])` and `apply_step(copy_s, [m2, m1])` across every valid 2-move and 3-move pair -> assert identical post-turn `arousal`, `trust`, `face_threat`, `unlock`, `anchor_shift_pct`, and `status`.
2. **Stall Guard Test (`case_ops.py`):** Attempt to patch `closure_flags.math_verified.outcome = "stalled"` when `repair_count == 1` -> assert `UPDATE_DENIED`. Patch `repair_count = 2`, `ledger.accepted_residual_tradeoffs = ["[unresolved_stall] throughput"]`, and `outcome = "stalled"` in one JSON patch -> assert `UPDATE_OK`.
3. **Anti-Speedrun Lock Test (`dialogue_state.py`):** On Turn 1 (`pre_turn_unlock == "False"`), play `transparent_interest_mapping_tradeoff` -> assert `PREMATURE_OFFER_BEFORE_DISCOVERY` emitted and `concession_gate_open == False`.
4. **Lint Cap Overflow Test:** Fail 3-Part Framework Lint Gate twice -> verify `lint_rewrites == 1`, phase transitions to `DISPUTATIO`, and unfixed slot is seeded in `ledger.open_tensions[0]`.
