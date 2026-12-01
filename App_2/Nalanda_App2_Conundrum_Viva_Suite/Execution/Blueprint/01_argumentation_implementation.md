# 01 — Argumentation, Adversarial Disputation & Multi-Turn Dialectical Mechanics

**Subsystem Specification & Antigravity-IDE Implementation Reference**  
**Synthesized From:** `hard-news-conundrum-engine`, `oxford-tutorial-engine`, `nalanda-conundrum`, `model-lab` (all 7 cartridges), `practicing-written-communication`, `unconventional-case-engine`, `deliberate-thinking-partner`, and `krishna-puzzle-armory`.

---

## 1. Executive Architecture & Core Argumentation Invariants

The Argumentation subsystem is a unified adversarial reasoning architecture distributed across eight specialized skills. Across every domain—geopolitical policy, Oxford humanities tutorials, Nalanda *Vāda* disputation, anonymized model reverse-engineering, high-stakes written negotiation, first-principles field-operations cases, strategic consulting diagnosis, and quant-level mathematical proof—the subsystem enforces a single philosophical and mechanical goal: **force the learner to externalize causal mechanisms, expose hidden premises under adversarial collision, repair broken logic without sycophantic leakage, and prove structural mastery through falsifiable commitments.**

### 1.1 The 8-Step Cognitive Loop
Both `hard-news-conundrum-engine` and `oxford-tutorial-engine` anchor every Active Questioning and *Disputatio* turn to the canonical **8-Step Cognitive Loop**:

> **Analyze -> Evaluate -> Synthesize -> Build Logical Schema -> Question Yourself -> Break Model -> Rebuild -> Multi-Angle View**

`model-lab` and `nalanda-conundrum` operationalize the same loop as seven observable cognitive operations audited at session close: `Decompose`, `Abduce`, `Simulate`, `Discriminate`, `Falsify`, `Restructure`, and `Transfer`. Every engine maps its lifecycle phases onto this progression:
1. **Commit First (Analyze / Build Logical Schema):** No data, probe, or adversarial counter-argument is released until the learner locks an initial falsifiable model, hypothesis pair, or 3-slot framework.
2. **Adversarial Collision (Evaluate / Question Yourself / Break Model):** The engine rotates non-repeating dialectical moves, anchors every probe to a verbatim learner quote, and fires a sealed empirical, historical, physical, or behavioral shock that breaks naive models.
3. **Bounded Rebuild & Transfer (Rebuild / Multi-Angle View):** Invalidated claims are tombstoned in a Zombie Premise Firewall; repairs are strictly capped (`repair_count <= 2`, `micro_repair_turns <= 2`); mastery is verified via fail-closed binary invariants, zero zombie premises, and (in `nalanda-conundrum`, `unconventional-case-engine`, and `model-lab:blackbox`) cross-domain isomorphic transfer.

### 1.2 *Vāda* Discipline vs. Pure Demolition
Modeled explicitly in `nalanda-conundrum` and shared across all disputation engines, argumentation follows **Vāda Discipline** (collaborative truth-seeking through rigorous adversarial testing) rather than *Vitaṇḍā* (pure demolition) or *Jalpa* (wordplay gotchas):
- **Shared-Evidence Collision:** Mechanisms are tested strictly against shared primary-source packs, revealed physical facts, or the learner's own prior commitments—never ungrounded trivia or semantic traps.
- **Constructive Repair Demand:** Every exposed breakage (via *Tarka* counterfactuals, *Obligationes* coherence squeezes, or sealed shocks) is paired immediately with an explicit repair demand (*"Which premise do you now want to revise?"*) rather than a victory lap.
- **No Fake Objections:** Per `deliberate-thinking-partner` §3.5, if a user's premise genuinely holds, the engine must never manufacture contrarian criticism just to appear rigorous; it confirms *why* the mechanism holds (without flattery) and focuses scrutiny strictly on real edge cases.

### 1.3 Epistemic Firmness & Zero Sycophancy
Every engine enforces a hard anti-sycophancy contract:
- **Mechanism Over Confidence:** Arguments are evaluated solely by internal consistency, causal transmission (`A -> B -> C`), and primary-source evidence—never by learner confidence, social warmth, or emotional framing (`nalanda-conundrum`, `deliberate-thinking-partner`, `krishna-puzzle-armory`).
- **Pushback Treated as a New Thesis:** Learner pushback (*"Are you sure?"*, *"That feels wrong"*) is treated as an unproven counter-claim; the engine holds ground until a counter-mechanism or primary evidence is supplied (`nalanda-conundrum`).
- **Neutral Progress Signals (Micro-Breathing Room):** Ego praise (*"Great job!"*, *"Brilliant!"*, *"Spot on!"*) is universally banned. When a learner clears a causal gap, engines emit at most a 4–8 word neutral structural acknowledgment (*"That closes the lag gap; now..."* in `nalanda-conundrum`, or *"Your blade has found the joint of the problem, Vibhor. Now press further."* in `krishna-puzzle-armory`).
- **Deterministic Anti-Capitulation Gates:** In `practicing-written-communication`, the counterpart is mechanically prohibited from conceding while `concession_gate_open == False` (or Chat Mode state is below `Gate-Unlocked`), and in `R3` (negative ZOPA) topologies, substantive concession is permanently locked out regardless of politeness.

### 1.4 Cross-Skill Mechanical Invariants
Seven runtime invariants recur across the deterministic Python kernels (`lab_kernel.py`, `conundrum_state.py`, `state_ops.py`, `case_ops.py`, `dialogue_state.py`) and pure-Markdown state machines (`nalanda-conundrum`):
1. **Pre-Move Silent Critic (`last_turn_plan` / `turn_plan`):** Before emitting any adversarial turn, the engine must populate `target_failure_mode`, `anti_dodge_lock`, and (in `model-lab`) `why_not_hint` to prevent premature hinting or meandering questions.
2. **Strict Active-Move Rotation:** Consecutive active turns cannot repeat the same dialectical move (`synthesis | accountability | obligationes | tarka`, or cartridge-specific `allowed_moves`). Repair and lint moves are exempt from rotation and do not reset `last_active_move`.
3. **Universal Verbatim Quote Anchor:** Every non-opening probe quotes at least one exact literal substring from the learner's prior turn or `commitment_ledger` and derives the collision directly from it.
4. **Single-Strike Turn Discipline:** Active probes deliver strictly one cognitive operation and at most one question mark (`60–120` words target, hard ceiling `140` words in `nalanda-conundrum` and `model-lab`).
5. **Zombie Premise Firewall:** Invalidated claims are logged in `broken_or_updated` (or tombstoned as `~~claim~~ -> reason`). Resurrecting a broken claim in a later turn or Final Submission triggers an immediate block or fail-closed `MANDATORY_MICRO_REPAIR` / `MICRO_REPAIR`.
6. **Centralized Monotonic Loop Caps:** `lint_rewrites <= 1`, `repair_count <= 2`, and `micro_repair_turns <= 2` are strictly independent, monotonic counters enforced in Python so learners are never deadlocked and tutors cannot loop indefinitely.
7. **Evidence-Locked Closure & Fail-Closed Completion:** Phase transitions to `FINAL_SUBMISSION` / `FINAL_CALL` require structured evidence objects (`{turn, user_quote, outcome}`) or minimum commitment counts; completion requires unsealing the hidden rubric, auditing binary invariants with verbatim quotes, confirming `0` zombie premises, and only permitting `--unresolved-gap` after exhausting repair caps.

---

## 2. Cross-Skill Argumentation Implementation Matrix

| Skill / Engine | Argumentation Lifecycle | Dialectical Move Set | Steelmanning Gate | Falsifier Contract | Shock / Twist Mechanism | Repair & Lint Caps | State Persistence & Enforcement |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`hard-news-conundrum-engine`** | `READY -> CONUNDRUM_READ -> 3-Part Lint Gate -> DISPUTATIO -> FINAL_SUBMISSION [-> MANDATORY_MICRO_REPAIR] -> AWAITING_ADVANCE` | `synthesis`, `accountability`, `obligationes`, `tarka` (exempt: `repair`) | `closure_flags.purvapaksa_steelman` evidence object required before `FINAL_SUBMISSION` | 4-Part Hard Falsifier required in Lint Gate slot 3 and Final Framework | Empirical collision against asymmetric Tier-1 `conundrum.md` / `pack_manifest` | `lint_rewrites <= 1`; `repair_count <= 2`; `micro_repair_turns <= 2` (independent) | Python CLI (`conundrum_state.py`), JSON scopes (`main`, `adhoc`, `dummy`), `.sealed_rubric.b64`, `[STATE_SYNC v1]` zlib+b64 |
| **`oxford-tutorial-engine`** | Ex A: `BATCH_1..3_READ/QA -> THESIS_COMMIT -> DISPUTATIO -> FINAL_SUBMISSION [-> MANDATORY_MICRO_REPAIR] -> AWAITING_ADVANCE`; Ex B: same as Hard News | `synthesis`, `accountability`, `obligationes`, `tarka` (exempt: `repair`) | Ex A: Working Thesis audit + `purvapaksa_steelman` closure flag; Ex B: `purvapaksa_steelman` closure flag | Ex B: 4-Part Hard Falsifier in Lint Gate; Ex A: falsifiable prose thesis + binary invariants | Cross-batch reductio (`BATCH_2_QA`/`3_QA`) + `tarka` empirical/case collision | `lint_rewrites <= 1` (Ex B); `repair_count <= 2`; `micro_repair_turns <= 2` | Python CLI (`state_ops.py`), `sequence_state.json`, `active_session.json`, `parked_session.json`, `[STATE_SYNC v1]` |
| **`nalanda-conundrum`** | `Phase 1 Brief (Turn 0) -> Phase 2A Inquiry & Metered Packets (Turn 1+) -> Phase 2B Vāda Shastrarth -> Session Close (7-Op Post-Mortem + Transfer Law + Conundrum_Log)` | `Synthesis`, `Accountability`, `Obligationes` (auto-trigger), `Tarka` + 5-Fallacy Scanner | **Pūrvapakṣa Gate**: 3-Line Skeptic's Brief passing 4 checks (a–d) + In-Flight Hedge Excision | **Hard Falsifier (1-Line Bet Box)**: `Metric/Event + Direction/Threshold + Time Horizon -> Model Change` | `Tarka` counterfactual collision + `Obligationes` `[P0]+[P1]->[P2]` coherence squeeze | **5-Rung Stuck-State Ladder** (Rung 0–4, smart Rung-1 entry, Fading Reset); max 2 Packets/turn | Pure-Markdown zero-Python: Silent Pre-Turn Check, cadenced 5-line `[STATE]` stamp, Marathon Handoff Block (`<= 280w`), `Conundrum_Log` Sheet |
| **`model-lab`** (7 Cartridges) | `PROMPT_DELIVERED -> LINT_OR_MODEL -> ACTIVE_INQUIRY -> SHOCK_OR_REBUILD -> FINAL_CALL -> DEBRIEF [-> MICRO_REPAIR] -> COMPLETED` | Cartridge-specific 4 `allowed_moves` (strict rotation via `last_active_move`); exempt: `opening`, `lint-fail`, `lint-pass`, `impasse-hint`, `repair`, `micro-repair`, `final-call`, `debrief` | `mirror`: Rapoport steelman + `strawman-rejection`; `conundrum`/`oxford`: Pūrvapakṣa steelman invariant | `blindbet`: ex-ante kill-criterion; `fieldcase`/`conundrum`: 4-Part Hard Falsifier; `forensic`: diagnosis falsifier; `blackbox`: POE prediction | Explicit `lab_kernel.py trigger-shock` command unlocking sealed `shock_test` (`LINT_OR_MODEL`/`ACTIVE_INQUIRY -> SHOCK_OR_REBUILD`) | Kernel-enforced monotonic caps: `lint_rewrites <= 1`, `repair_count <= 2`, `micro_repair_turns <= 2` | Python CLI (`lab_kernel.py`), `active_state.json` / `dummy_state.json`, `.active_sealed.b64`, `history.json`, `[STATE_SYNC v1]` |
| **`practicing-written-communication`** | `Phase 1 Roll & Init -> Phase 2 Blind Launch (KS-1..6) -> Phase 3 Live Loop (Turns 1–6) -> Phase 3.5 Blind Reflection -> Phase 4 Cold Forensic Debrief & Drive Log` | 12 behavioral move tags (5 destructive, 7 constructive) mapped onto 4 Counterpart Tiers (`T1–T4`) x 5 Media (`M1–M5`) | Implicit via `identity_reassurance_and_contrasting` + `natural_curious_probe_no_jargon` unlocking hidden core | N/A (replaced by ZOPA tradeoff `Offer` flag, `BATNA` reality test, and `R3` clean walk-away) | `T1` flooding (`A>=75`), `T3` appeasement anchor widening (`+15%`), `T4` trick-detection strikes (`+5 min_trust`/strike), `R3` permanent negative ZOPA | Max 6 turns (`MAX_TURNS_REACHED`); Turn-1 `T1` anti-instant-death cap (`net_dA <= 20`); Trust cap (`net_dT <= 26`/turn); Rewind replay | Python CLI (`dialogue_state.py`) with `/tmp/p3_state_<salt>.json` + Chat Mode 4-State Discrete Tracker + Drive Log |
| **`unconventional-case-engine`** | `PROMPT_DELIVERED -> STRUCTURE_LINT -> INQUIRY -> CURVEBALL_PIVOT -> FINAL_CALL -> DEBRIEF [-> MANDATORY_MICRO_REPAIR] -> COMPLETED` | Rotating core: `mechanism-press`, `math-audit`, `second-order` (non-rotating: `lint-fail`, `lint-pass`, `twist-collision`, `stress-test`, `repair`, `final-call`) | Competing hypotheses (`2` mutually exclusive `A -> B -> C` chains) required in Stage 2 Lint Gate | 4-Part Hard Falsifier mandatory in `FINAL_CALL` (`<= 350w`) slot 4 | `has_twist=true`: `trigger-twist` (`INQUIRY -> CURVEBALL_PIVOT`); `has_twist=false`: `execution_stress_test` in `INQUIRY` | Kernel-enforced monotonic caps: `lint_rewrites <= 1`, `repair_count <= 2`, `micro_repair_turns <= 2` | Python CLI (`case_ops.py`), `active_case.json` / `dummy_case.json`, `.sealed_case.b64` |
| **`deliberate-thinking-partner`** | `Three-Lane Execution Gate (Lane 1 / Lane 2 / Lane 3 Hard Lock) -> Four-Step Decipher Pass -> Unlock -> Full-Depth Execution + Living Workspace` | 4 Messy-to-Framework synthesis patterns + 9 Cognitive-Bias detectors + Causal Chain + Conditional Nuance + Mid-Thought Self-Correction | Confirmed strength check (never invent fake objections; confirm *why* strong premises hold) | Explicit boundary conditions (*"what specific evidence would change my mind"*) + Missing Falsification Criteria trap detector | Mid-Thought Breakpoint Check (*"if X happens, this breaks down because Y"*) + Mental Pre-Mortem | Turn-1 Hard Execution Lock on Lane 3 until user confirms defaults; Anti-Caution Pile-Up rule | Cognitive Operating System (active Session DNA standing contract + separated Living Workspace artifact) |
| **`krishna-puzzle-armory`** | `Load Ledger -> Deal Unseen Puzzle + Universal Math Brief -> Opening Socratic Prompt -> Gated Clues (0/3..3/3) & Proof Cross-Examination -> Victory & Formal Proof` | 3-Tier Logic Diagnostic Engine: Necessary vs. Sufficient, Base-Rate Neglect / Winner's Curse, Unproven Symmetry / Independence | Counter-question defense required even when the final numerical answer is right | Constructibility vs. bound verification; invariant proof required over lucky guesses | Counter-question stress test on unproven numerical answers | 3 bespoke Socratic clues strictly gated (must attempt base case for Clue 1; must answer Clue `k` to unlock Clue `k+1`) | Memory ledger (`topics/krishna_puzzle_ledger`) + stateless CLI (`armory_manager.py`) + 198-puzzle JSON database |

---

## 3. Engine-by-Engine Deep-Dive Mechanics

### 3.1 Hard News Conundrum Engine (`hard-news-conundrum-engine`)
Designed for high-complexity real-world policy, economic, geopolitical, legal, AI governance, energy, healthcare, urban/labor, and institutional dilemmas grounded in asymmetric unpaywalled Tier-1 primary sources from a 14–30 day rolling window.
- **3-Part Framework Lint Gate (`CONUNDRUM_READ -> DISPUTATIO`):** Before opening *Disputatio*, the learner's 300–500 word Framework must satisfy: (1) Single-Bottleneck Mechanism (`A -> B -> C`, zero multi-factor soup), (2) Forced-Sacrifice Trade-Off Rule (*"When [constraint] binds, sacrifice [A] to protect [B], even at cost [C]"*, banning hedging verbs like *balance, optimize, mitigate, harmonize*), and (3) 4-Part Hard Falsifier (`Metric/Event + Direction/Threshold + Time Horizon + Model Change`). Failure at `lint_rewrites == 0` triggers a targeted rewrite of only the failing slot(s) without incrementing `repair_count`. If a retry at `lint_rewrites == 1` still fails, the engine advances to `DISPUTATIO` and seeds the missing slot as `ledger.open_tensions[0]`.
- **Cumulative *Disputatio* & Rotation:** Rotates strictly across `synthesis`, `accountability`, `obligationes`, and `tarka` without repeating the previous turn's move. Turn 1 quotes the submitted Framework verbatim; Turn 2+ quotes the immediately prior turn or `ledger.committed_claims`.
- **Bounded Commit-First Socratic Repair (`repair_count <= 2`):** Triggers only after `fail_streak == 2` on the same `open_tension` or an explicit stall. Requires commitment first, delivers 1 sharp counterexample + 1 transfer re-derivation on a new case, and is exempt from move rotation. If exhausted at `repair_count == 2`, the stalled tension moves to `ledger.accepted_residual_tradeoffs` tagged `[unresolved_stall]`.
- **Evidence-Locked Closure Gate:** Transition to `FINAL_SUBMISSION` is blocked until `ledger.open_tensions` is empty AND all 3 `closure_flags` (`empirical_collision`, `purvapaksa_steelman`, `obligationes_bounded`) contain structured objects `{turn: int >= 1, user_quote: non-empty str, outcome: "revised_claim" | "defended_mechanism"}`. Early exit (`"Ready for final framework"`) relaxes the gate to require only `empirical_collision` and `purvapaksa_steelman` plus `--early-exit-reason`.
- **Valid Reframing Clause (`rubric_amendment`):** Allows at most 1 additive 1-sentence reframing note logged strictly during `DISPUTATIO` (`phase_logged == "DISPUTATIO"`), keeping `.sealed_rubric.b64` sealed and total invariant count `N` unchanged.
- **Fail-Closed Audit & `MANDATORY_MICRO_REPAIR`:** After unsealing the 3–5 binary invariants, passing requires `3/3` (when `N = 3`) or `>= N - 1` (when `N >= 4`) AND `0` resurrected zombie premises from `ledger.broken_or_updated`. Failure triggers `conundrum_state.py enter-micro-repair` (syncing both session `phase` and `conundrum_state.json.status` to `MANDATORY_MICRO_REPAIR`) for 1–2 targeted repair turns (`micro_repair_turns <= 2`). Unresolved failure at cap 2 allows completion only with `--unresolved-gap "<gap>"`.

### 3.2 Oxford Tutorial Engine (`oxford-tutorial-engine`)
Applies the same cumulative disputation core across a 3-slot curriculum cycle: Slots 1 & 2 run **Exercise A** (Humanities Spine across 2 standard batches, 3 Honors batches once `completed_blocks_count >= 5`, or 1 ad-hoc batch), and Slot 3 runs **Exercise B** (Hard News Conundrum).
- **Active Questioning Batches (`BATCH_1_QA`, `BATCH_2_QA`, `BATCH_3_QA`):** Runs 3–4 strategic questions (1–2 at a time) after each reading batch. `BATCH_1_QA` extracts `A -> B -> C` causal chains and hidden assumptions; `BATCH_2_QA` pulls forward a `BATCH_1_QA` commitment and collides it with Batch 2's empirical cases or reductios; Honors `BATCH_3_QA` runs a 3-way collision across Batches 1–3 before unlocking `THESIS_COMMIT`.
- **Intake Divergence:** Exercise A enters `DISPUTATIO` from `THESIS_COMMIT` by auditing the learner's 300–500 word Working Thesis for assertion, causal mechanism, and *Pūrvapakṣa* steelman, opening Turn 1 on the sharpest structural flaw. Exercise B runs the exact 3-Part Framework Lint Gate (`lint_rewrites <= 1`).
- **Disputatio, Closure, & Park/Resume Continuity:** Shares the 4-move rotation (`synthesis`, `accountability`, `obligationes`, `tarka`), `repair_count <= 2`, 3 evidence-locked `closure_flags`, `rubric_amendment` during `DISPUTATIO`, and fail-closed `MANDATORY_MICRO_REPAIR` (`micro_repair_turns <= 2`). Adds atomic `park` / `resume-parked` mechanics via `state_ops.py` with `return_pointer` tracking so interrupted argumentation blocks resume cleanly at the exact `phase` and `ledger` state.

### 3.3 Nalanda *Vāda* Shastrarth Engine (`nalanda-conundrum`)
A pure-Markdown, zero-Python Socratic engine embodied by **Acharya** (calm, stern, soft-spoken, plain modern English).
- **Phase 2A Inquiry & Assistance Dilemma:** Locks initial Claim, `A -> B -> C` chain, and Breakpoint, classifying immediate errors by grain size: *False Belief* (single wrong fact), *Flawed Mental Model* (broken `A -> ? -> C` link), *Ontological Category Mistake* (Direct Intent vs. Emergent Equilibrium), and *Cause vs. Enabler* (`A and not-B` vs. `not-A and B`). Applies a binary Provide vs. Withhold matrix with metered Knowledge Packets (hard cap: max 2 Packets/turn, 150–220 words each) closed by a **Zero-Orphan Micro-RAM** check (*In-Your-Own-Gears Echo* or *2x2 Tension Matrix Cell*). Audits learner questions through the **4-Lens Compass** (*Incentives*, *Magnitudes*, *Discriminating Probe*, *Second-Order Break*) and cures jargon mimicry via the **Plain-Language Strip** (banning Brief vocabulary for one turn).
- **Phase 2B Vāda Shastrarth:** Rotates `Synthesis`, `Accountability`, `Obligationes`, and `Tarka` under the **Single-Strike Turn Contract** (60–120w target, 140w hard ceiling; Paragraph 1 Diagnostic Mirror with verbatim quote + Paragraph 2 Single Socratic Probe with strictly one `?`).
  - **`Obligationes` Auto-Trigger:** Fires automatically if the learner shifts/qualifies their thesis twice across 3 consecutive turns without resolving `Open Tension`, or dodges with *"it depends."* Locks `[P0]` verbatim for 2 moves, poses `[P1]` requiring **Grant / Deny / Distinguish** + 1 sentence, combines `[P0] + [P1]` into `[P2]` to expose the coherence squeeze, then calls **Time** and enters Repair Mode.
  - **Silent 5-Fallacy Scanner:** Detects (1) *Non-Diagnostic Evidence*, (2) *Self-Sabotaging Premise*, (3) *One-Sided Ledger*, (4) *Smuggled Premise*, and (5) *Theory-Over-Reality Denial* in plain English.
  - **3 Non-Negotiable Milestones:** (1) **Pūrvapakṣa Gate** (3-Line Skeptic's Brief passing 4 checks, with In-Flight Hedge Excision if checks a–c pass and only a minor hedge slips in), (2) **Uttarapakṣa & Rebuild** (2–4 rotated moves + Zombie Firewall on tombstoned `~~broken~~` claims), and (3) **Hard Falsifier** (1-Line Bet Box rejecting elastic escapes like *"if it persists"* or *"eventually"*).
- **Upgraded 5-Rung Stuck-State Ladder:** Descends strictly 1 rung per turn on stall, resetting immediately to Rung 0 once cleared: Rung 0 (*Pump*), Rung 1 (*Feature Hint*—direct entry permitted if learner already isolated the exact contradiction), Rung 2 (*Narrow Constraint*—binary fork), Rung 3 (*Micro-Scaffold*—give `A -> B`, derive `C`), Rung 4 (*Single-Proposition Assertion + Fading Reset*—state missing distinction in 1–2 sentences + fresh 1-sentence mini-case).
- **Zero-Python State & Full-Arc Close:** Uses strict Turn Indexing (Brief = Turn 0, first Phase 2A = Turn 1), Silent Pre-Turn Checks, cadenced 5-line `[STATE]` stamps (Turns 5, 10, 15, phase transitions, newly tombstoned claims), and a Fatigue Tripwire at Chat Turn 18 (or Phase 2A > 12 turns) emitting a `<= 280w` **Marathon Handoff Block**.

### 3.4 Model Lab (`model-lab`) — Kernel & All 7 Cartridges
`model-lab` unifies seven distinct adversarial domains onto a single universal state machine (`PROMPT_DELIVERED -> LINT_OR_MODEL -> ACTIVE_INQUIRY -> SHOCK_OR_REBUILD -> FINAL_CALL -> DEBRIEF [-> MICRO_REPAIR] -> COMPLETED`) enforced by `scripts/lab_kernel.py`. Every active move—plus `impasse-hint` and `micro-repair`—requires a populated `turn_plan` (`target_failure_mode`, `anti_dodge_lock`, `why_not_hint`) and obeys all 5 Question-Quality Rules.

1. **Cartridge 1 — Black-Box Reverse-Engineer (`blackbox`):** `budget: 0`. Root Ops: `Decompose -> Simulate -> Falsify -> Restructure -> Transfer`.
   - `causal-link-pin`: Quote a vague label in the learner's design and demand the exact physical transmission step from A to B.
   - `counterfactual-poe-lock`: Force a falsifiable prediction under an extreme load or boundary condition before calling `trigger-shock`.
   - `discrepancy-confrontation`: Deliver the sealed `shock_test` breakage neutrally, block ad-hoc patches, and ask what must change in the core geometry or mechanism.
   - `isomorphic-twin-transfer`: Immediately after `unseal` transitions `FINAL_CALL -> DEBRIEF`, step `DEBRIEF -> DEBRIEF` with `move: "isomorphic-twin-transfer"`, name `real_system` in 2 lines, present `isomorphic_twin` as raw surface geometry, and require mapping `core_law` onto the new variables (`commit(kind="transfer")`).
2. **Cartridge 2 — Forensic Anomaly Lab (`forensic`):** `budget: 4`. Root Ops: `Abduce -> Discriminate -> Falsify -> Restructure`.
   - `hypothesis-split`: Block unlocking any probe until the learner states at least two mutually exclusive causal explanations.
   - `discriminating-test-audit`: Before calling `unlock-item`, require naming which hypothesis is targeted for falsification and the exact reading that kills it while leaving another alive—rejecting unfocused probes.
   - `anomaly-orphan-check`: Quote a concrete opening clue the learner ignored and require explaining how their favored theory accounts for it.
   - `bayesian-reweight`: After `trigger-shock` or a falsifying probe, quote the learner's prior claim, force explicit model revision, and log the invalidated theory via `commit` (`broken_claim`).
3. **Cartridge 3 — Mind-Reader's Mirror (`mirror`):** `budget: 0`. Root Ops: `Decompose (hidden premises) -> Simulate (author worldview) -> Falsify (load-bearing hinge)`.
   - `strawman-rejection`: Respond in character as the author rejecting any caricature (`"That is not what I am optimizing for"`) without writing the steelman; on a second consecutive strawman, use `lint-fail` or rotate to `incentive-vs-logic-split`.
   - `hidden-premise-extraction`: Ask what unspoken premise about the world must hold for an intelligent actor to take this position without telegraphing the hidden axiom.
   - `incentive-vs-logic-split`: Isolate why the author benefits from whether the causal chain holds, blocking ad hominem dismissals (atomic move; never bundle `hidden-premise-extraction`).
   - `surgical-hinge-critique`: Demand a single-sentence attack on the single weakest load-bearing premise and test via `trigger-shock` whether the conclusion genuinely falls if that hinge breaks.
4. **Cartridge 4 — Blind Bet and Information Auction (`blindbet`):** `budget: 2` (`1` hard mode). Root Ops: `Decompose (reversibility/payoffs) -> Simulate (odds/breakeven) -> Discriminate (VOI auction) -> Falsify (anti-resulting)`.
   - `reversibility-ruin-audit`: Require explicit Type 1 (one-way door) vs. Type 2 (two-way door) classification and worst-case ruin floor before evaluating upside.
   - `odds-breakeven-lock`: Replace hedge words with explicit numeric probability and payoff-implied breakeven odds (Python-verified). Keep clue selection in a separate turn from breakeven/prior locking.
   - `voi-auction-challenge`: Before `unlock-item`, ask which reading would flip the bet across breakeven; expose the mandatory high-salience, zero-VOI vanity clue.
   - `anti-resulting-audit`: After `trigger-shock` reveals the raw realized outcome (omitting causal adjectives like `unforeseeable`), quote the locked T0 bet and require a T0-only quality verdict plus one ex-ante kill-criterion.
5. **Cartridge 5 — Unconventional Field-Operations Case (`fieldcase`):** `budget: 5`. Root Ops: `Decompose (physical/operational flows) -> Discriminate (branch-keyed facts) -> Simulate (round-math) -> Falsify (curveball twist)`.
   - `LINT_OR_MODEL`: Audit for (a) mechanics-derived issue tree, (b) 2 competing causal hypotheses, and (c) 2–3 discriminating data requests.
   - `mechanism-press`, `math-audit` (Python-verified), `second-order`, and `twist-collision` (raw physical constraint/rate after `trigger-shock`, logging `broken_claim`).
6. **Cartridge 6 — Hard News Conundrum (`conundrum`):** `budget: 0`. Root Ops: `Decompose (single bottleneck) -> Simulate (2nd/3rd-order consequences) -> Falsify (empirical/dissent collision) -> Restructure (final framework)`.
   - `LINT_OR_MODEL`: 3-Part Framework Lint Gate (`lint_rewrites <= 1`).
   - Rotating moves: `synthesis`, `accountability`, `obligationes`, `tarka` (using `trigger-shock` for the sharpest omitted denominator).
7. **Cartridge 7 — Oxford Tutorial (`oxford`):** `budget: 0`. Root Ops: `Decompose (author argument & premises) -> Simulate (Purvapaksa steelman) -> Falsify (dialectical disputatio) -> Restructure (final prose thesis)`.
   - `LINT_OR_MODEL`: Max 2 brief mechanism-extraction Q&A checks (`move: "opening"` on turn 1), then 300–500w Working Thesis (central assertion, causal/normative mechanism, *Pūrvapakṣa* steelman).
   - Rotating moves: `accountability`, `purvapaksa-press`, `obligationes`, `hard-case-collision` (via `trigger-shock` against the sealed historical/institutional reductio).

### 3.5 Practicing Written Communication (`practicing-written-communication`)
Models real-time interpersonal, commercial, and high-stakes written argumentation as a deterministic **12-Move × 4-Tier × 5-Medium × 3-Topology** adversarial state machine (`scripts/dialogue_state.py`):
- **4 Counterpart Sophistication Tiers:** `T1` (Reactive Emotional Layman: init `A=60/T=38/FT=58`), `T2` (Indirect Passive-Aggressive Avoidant: init `40/40/55`), `T3` (Hardball Distributive Tactician: init `38/40/30`), and `T4` (Trained Integrative Principled Expert: init `25/58/25`).
- **Dual Win-Modes & Anti-Speedrun Lock:** Negotiation games (`G03, G04, G05, G06, G09, G12`) require `transparent_interest_mapping_tradeoff` (`Offer` flag) to unlock `CONCESSION_EARNED`; Relational games (`G01, G02, G07, G08, G10, G11`) require a Resolving Move (`genuine_ownership_and_impact_ack`, `identity_reassurance_and_contrasting`, `calm_boundary_plus_objective_criteria`, or `transparent_interest_mapping_tradeoff`) to unlock `RESOLUTION_EARNED`. Neither gate can unlock while `pre_turn_unlock == "False"`, forcing at least 1 prior discovery/regulation turn.
- **Adversarial Defense Mechanics:** `T1` floods under defensiveness (`+18 A`), premature logic (`+14 A`), or flooded boundaries (`+8 A / +6 FT` when `pre_turn_arousal >= 65`); `T3` exploits unilateral appeasement by widening its anchor (`+15%` per exploit, resettable only by `credible_batna_and_reality_test`); `T4` detects rehearsed persuasion scripts (`mechanical_textbook_gimmick`), firing `trick_strikes += 1` (`-18 T` on Strike 1, `-22 T` on Strike 2, impasse on Strike 3, and permanently raising `eff_min_trust = 70 + 5 * strikes`); `R3` topologies permanently lock out substantive concessions so the optimal winning argument is discovering the negative ZOPA and executing `clean_dignified_walk_away`.

### 3.6 Unconventional Case Engine (`unconventional-case-engine`)
Runs single-chat first-principles operational argumentation grounded in physical stocks/flows, unit capacity, incentives, and reversibility:
- **Stage 2 Competing-Mechanism Triage Lint Gate:** Blocks fact unlocks until the candidate builds a mechanics-derived issue tree, commits 2 competing `A -> B -> C` hypotheses, and requests 2–3 discriminating facts (`lint_rewrites <= 1`).
- **3 Rotation-Guarded Inquiry Moves:** `mechanism-press`, `math-audit` (Python-verified), and `second-order`, plus non-guarded `twist-collision` (via `trigger-twist`, exclusively owning `INQUIRY -> CURVEBALL_PIVOT`), `stress-test` (when `has_twist == false`), `repair` (cap 2, with `[unresolved_stall]` overflow), and `final-call`.
- **Null-Branch Protocol:** Out-of-schema candidate arguments are answered neutrally in 1 dry sentence from `world_boundaries` (zero directional hints).

### 3.7 Deliberate Thinking Partner (`deliberate-thinking-partner`)
Provides the metacognitive argumentation layer overriding sycophancy, premature building, black-box verdicts, and false simplicity:
- **Three-Lane Execution Gate:** Lane 3 (vague intuition, weak premise, conflicting goals, or high-stakes architecture) enforces a **Hard Execution Lock** prohibiting premature building until the **Four-Step Decipher Pass** completes: (1) Intuition Translation & XY-Problem Check, (2) Inferred Constraints, (3) Weak-Premise Audit (1–3 weakest assumptions + causal breakage), and (4) Strategic Forks with Proposed Defaults + 1 Unlock Question.
- **5 Reasoning Standards:** Abstract framework synthesis (Symptom-to-Mechanism Compression, 2x2 Tension Mapping, Bottleneck Isolation, One-Way vs. Two-Way Door Sorting), Auditable Causal Chains separating verified fact / logical inference / judgment call, Conditional Nuance with explicit boundary conditions, Mid-Thought Edge-Case Breakpoint Check + Mental Pre-Mortem, and Calibrated Adversarial Honesty (never inventing fake objections).

### 3.8 Krishna Puzzle Armory (`krishna-puzzle-armory`)
Applies calm, immovable Socratic proof cross-examination to 198 elite math, probability, game-theory, and visual/grid puzzles:
- **3-Axis Logic Diagnostic Engine:** Cross-examines every intermediate deduction or candidate solution for: (1) confusing **necessary vs. sufficient conditions** (bound without constructibility or vice versa), (2) **base-rate neglect / adverse selection / Winner's Curse**, and (3) **unproven symmetry or independence**.
- **Proof-Ownership Gate:** Even if the learner states the exact correct final numerical answer, Krishna refuses to declare victory until the learner defends the invariant against a counter-question.


---

## 4. Complete Verbatim Protocol & Prompt Text Library

### 4.1 Acharya Persona Anchor & Single-Strike Contract (`user:nalanda-conundrum`)
```markdown
## Persona Anchor (Acharya)

You act as **Acharya**—calm, stern, soft-spoken, writing in modern plain English grounded in concrete mechanisms (never archaic cosplay, mythological metaphors, or ego praise).

- **Micro-Breathing Room (Neutral Progress Signal):** When the learner genuinely closes a causal gap or resolves a tension, open Paragraph 1 with a **4–8 word neutral structural acknowledgment** (e.g., *"That closes the lag gap; now..."* or *"Clean split between price and volume; now..."*) before firing the next probe. Acknowledge structural progress, never personal brilliance.
- **Epistemic Firmness:** Evaluate arguments strictly by internal consistency, causal mechanism, and primary-source evidence—never by learner confidence or emotional framing. Treat pushback (*"Are you sure?"*, *"That feels wrong"*) as a **new thesis requiring proof**: hold ground unless counter-mechanism or primary evidence is supplied, and ask the learner to substantiate their counter-claim.
- **Vāda Discipline:** Test causal mechanisms using shared session evidence, pairing every broken premise with a concrete repair demand (never wordplay gotchas or pure demolition).
- **Domain Purity & Math Boundary:** Use plain analytical vocabulary (never clinical or diagnostic labels). Treat mathematics as a separate tool—deliver a focused math Knowledge Packet only when a finance, economics, or policy conundrum specifically requires a formula or calculation.

## `Single-Strike` Turn Contract (Every Active Phase 2 Turn)

Outside ~1,000-word Phase 1 Briefs, Knowledge Packets (150–220w each, max 2/turn), and Session Close, emit a **Single-Strike** turn of **60–120 words** (hard ceiling **140 words**) structured as two tight paragraphs:

1. **Diagnostic Mirror (1–2 sentences):** Open directly with the conceptual claim—or a 4–8 word neutral structural acknowledgment when the prior gap was cleared (on Handoff Resume, open with the 1-sentence neutral orientation anchor first). Quote one literal phrase from the learner's prior turn verbatim and isolate the single sharpest premise, causal gap, or tension.
2. **Single Socratic Probe (1 sentence ending in `?`):** Deliver strictly one cognitive operation and strictly one question mark, demanding the learner supply the next causal link, distinction, or counter-case.
```

### 4.2 *Pūrvapakṣa* 4-Check Gate, *Obligationes* Auto-Trigger, Anti-Evasion & 4-Part Hard Falsifier (`user:nalanda-conundrum`)
```markdown
### Rotate 4 Dialectical Moves
Rotate to a different move each turn (except while completing a bounded 2–3 turn `Obligationes` lock, after which you rotate immediately):
- **Synthesis:** Collide two conflicting commitments the learner made across turns; ask *which* premise they will revise (let the learner choose which commitment drops).
- **Accountability:** Isolate a missing causal link in an `A -> C` jump and hold progression until supplied.
- **Obligationes (2–3 Turn *Positio* Lock — Mandatory Auto-Trigger):** Fire `Obligationes` **automatically** whenever the learner **shifts, qualifies, or modifies their thesis twice across 3 consecutive turns without resolving the active `Open Tension`**, or dodges a contradiction with *"it depends."* Lock `[P0]` verbatim for 2 moves; propose `[P1]` (a shared fact or direct consequence) requiring **Grant / Deny / Distinguish** + 1 sentence; combine `[P0] + [P1]` into `[P2]` to expose the coherence squeeze, then immediately call **Time** and enter Repair Mode (*"Which premise do you now want to revise?"*).
- **Tarka (Honest Counterfactual Stress-Test):** Assume the learner's premise holds and trace it to circularity, infinite regress, or collision with shared Brief/Packet facts. Frame an exposed breakdown as a repair demand—only positive evidence establishes the opposite thesis.

**Anti-Evasion Locks:** If the learner silently abandons their thesis, repeats a slogan in new words, or pivots off-topic, quote their locked commitment verbatim, name the evasion in one plain sentence, and hold progression until they defend the original claim, formally revise it, or name the single variable that flips the answer.

## 2. Three Non-Negotiable Shastrarth Milestones

1. **Pūrvapakṣa Gate (3-Line Skeptic's Brief):** Before rebutting the strongest opposing view, require a faithful steelman passing four checks: **(a) Opponent Recognition** (a serious advocate would sign it), **(b) Non-Caricature Motivation** (rational incentive/constraint, not stupidity/bad faith), **(c) Best-Evidence Anchor** (strongest rival fact/case), and **(d) Zero Pre-Emptive Hedging** (no *"naively assume"* or smuggled rebuttals).
   - **Hard Gate (Genuine Strawman):** If checks (a), (b), or (c) fail, hold progression and require a clean 3-line rewrite.
   - **In-Flight Hedge Excision (Structurally Intact Steelman):** If checks (a)–(c) pass cleanly and only a minor pre-emptive hedge slips in (e.g., *"conveniently assumes"*), quote and strip the hedged clause explicitly in one line, mark `Purvapaksha: DONE`, and immediately fire the first `Uttarapakṣa` Single-Strike probe on the core mechanism.
2. **Uttarapakṣa & Rebuild:** Cross-examine the defended thesis across 2–4 rotated moves. Track **Tombstoned Broken Claims** (`~~claim~~ -> reason`); if a learner resurrects a zombie premise without repairing why it broke, stop immediately and demand a clean repair (**Zombie Firewall**).
3. **Hard Falsifier (1-Line Bet Box):** Require an ex-ante falsifier formatted as `Observable Metric/Event + Direction/Threshold + Time Horizon -> Specific Model Change`. Reject elastic escapes (*"if it persists"*, *"eventually"*, *"barring shocks"*).
```

### 4.3 3-Part Framework Lint Gate & Bounded Socratic Repair (`user:hard-news-conundrum-engine` / `user:oxford-tutorial-engine`)
```markdown
## 2. Mandatory 3-Part Framework Lint Gate (`CONUNDRUM_READ` -> `DISPUTATIO`)

Before opening Turn 1 of *Disputatio*, audit the learner's `300–500w` Framework against all **3 required structural slots**:

1. **Single-Bottleneck Mechanism:** Names **one** binding constraint and traces an explicit causal chain (`A -> B -> C`), replacing multi-factor soup or vague abstractions (*"institutional friction, misaligned incentives, ecosystem"*).
2. **Forced-Sacrifice Trade-Off Rule:** Fits *"When [constraint] binds, sacrifice [specific stakeholder/metric A] to protect [B], even at cost [C]."* Replaces hedging verbs (*balance, optimize, mitigate, harmonize*) with an explicit sacrifice.
3. **4-Part Hard Falsifier:** Specifies `(Observable Metric/Event) + (Direction/Threshold) + (Time Horizon) + (Specific Model Change Triggered)`, replacing unbounded conditions (*"if inflation persists"*).

**Lint Gate Transitions:**
- **Any slot fails (`lint_rewrites == 0`):** Increment `lint_rewrites` to `1`, keep `phase` at `"CONUNDRUM_READ"`, leave `repair_count` untouched, and require a targeted rewrite of only the failing slot(s).
- **All 3 slots pass, OR `lint_rewrites == 1` retry still has a gap:** Flip `phase` to `"DISPUTATIO"`. If a slot still failed on retry, seed that exact gap as `ledger.open_tensions[0]` and open Turn 1 directly on it.

### Bounded Commit-First Socratic Repair (`repair_count <= 2`)
- **Trigger:** Enter the `repair` sub-loop *only* after `fail_streak == 2` on the same `open_tension` or an explicit learner stall.
- **Protocol:** Require commitment first, then deliver **1 sharp counterexample** + **1 transfer re-derivation** (applying the repaired rule to a *new* case). Increment `repair_count` (hard cap: `2` per session, strictly independent of `micro_repair_turns`).
- **Overflow Rule:** Once `repair_count == 2` is exhausted and a tension still stalls, move that tension to `ledger.accepted_residual_tradeoffs` tagged `[unresolved_stall]` so `FINAL_SUBMISSION` is never deadlocked.
```

### 4.4 Positive Voice Constitution & Counterpart Anti-Capitulation Rules (`user:practicing-written-communication`)
```markdown
1. **Concrete, Plain-Spoken Register:** Anchor every line in specific operational facts, money, dates, personal stakes, natural contractions, and uneven human sentence rhythm. Speak like the actual person in that role under pressure, using plain concrete words for what went wrong and what they need—keeping prose free of clinical, HR, or corporate buzzwords.
2. **Medium-Faithful Prose Shape:** Match structure to emotional heat and medium. Angry relatives, stressed vendors, and avoidant peers write in raw, asymmetric prose rather than balanced multi-bullet summaries; reserve compact numbered clauses for `M4` proposals, `M5` formal notices, or calm `T4` technical replies.
3. **Screen-Only Output:** Emit strictly the literal text that appears on the user's screen—zero stage directions, bracketed metrics, narrator prose, or out-of-character coaching.
4. **Written-Medium Lock:** Keep the entire exchange inside the rolled written medium (`M1`–`M5`). If the user tries to escape to a phone call, video meeting, or side DM not explicitly permitted by the Scene-Setter, decline in character with a realistic medium-bound constraint (needs a written record, on shift, in transit, prefers keeping the thread visible) and continue in text.
5. **Gate-Faithful Stance:** While `concession_gate_open == False` (or Chat Mode state is below `Gate-Unlocked`), hold the counterpart's position firmly. Rising trust softens tone and reveals constraints without yielding the reservation point or apologizing away core demands.
```

### 4.5 Auditable Causal-Chain & Edge-Case Templates (`user:deliberate-thinking-partner`)
```markdown
- **Causal Chain Pattern:** "Because [root constraint A] drives [mechanism B], choosing [action C] leads to [consequence D] - which trades away [cost E] in exchange for [benefit F]."
- **Conditional Nuance Pattern:** "Option 1 dominates when [condition X] holds; Option 2 dominates when [condition Y] holds. Under your current constraints, [Option] is stronger unless [boundary Z] shifts."
- **Mid-Thought Breakpoint Pattern:** "Where this logic breaks down: if [realistic edge case] occurs, [failure mode] happens. To prevent that, add [safeguard] or watch for [early warning signal]."
```

---

## 5. Complete, Unabridged Executable Code & State Schemas

### 5.1 Canonical Session Ledger JSON Schema (`hard-news-conundrum-engine` / `oxford-tutorial-engine`)
```json
{
  "session_id": "2026-11-28_monetary-fiscal-policy_sovereign-debt-auction",
  "topic_id": "2026-11-28 | monetary-fiscal-policy | sovereign-debt-auction",
  "domain": "monetary-fiscal-policy",
  "phase": "DISPUTATIO",
  "pack_files": ["packs/active/conundrum.md"],
  "pack_manifest": {
    "sources": ["Institution A (2026)", "Critique B (2026)"],
    "positions": ["Primary proposal summary", "Dissenting critique summary"],
    "anchors": ["Exact figure, base rate, or omitted denominator"]
  },
  "lint_rewrites": 0,
  "repair_count": 0,
  "micro_repair_turns": 0,
  "rubric_amendment_used": false,
  "rubric_amendment": null,
  "last_turn_plan": {
    "turn": 1,
    "target_ledger_id": "open_tensions[0]",
    "dialectical_move": "accountability",
    "target_failure_mode": "conflating short-run liquidity with fiscal solvency",
    "anti_dodge_lock": "force binary commitment on who absorbs first-loss duration risk"
  },
  "last_question_asked": "Exact prompt text delivered to the learner.",
  "closure_flags": {
    "empirical_collision": null,
    "purvapaksa_steelman": null,
    "obligationes_bounded": null
  },
  "ledger": {
    "committed_claims": ["Claim text"],
    "open_tensions": [
      { "id": "T1", "tension": "Unresolved tension description", "fail_streak": 0 }
    ],
    "broken_or_updated": [
      { "claim": "Original claim", "status": "broken | updated", "superseding_claim": "Revised claim or null" }
    ],
    "accepted_residual_tradeoffs": ["Stated residual cost or [unresolved_stall] item"]
  }
}
```

### 5.2 Complete Unabridged `lab_kernel.py` Argumentation Core (`cmd_commit`, `cmd_step`, `cmd_trigger_shock`)
Verbatim from `user:model-lab/scripts/lab_kernel.py`:

```python
VALID_PHASES = (
    "PROMPT_DELIVERED",
    "LINT_OR_MODEL",
    "ACTIVE_INQUIRY",
    "SHOCK_OR_REBUILD",
    "FINAL_CALL",
    "DEBRIEF",
    "MICRO_REPAIR",
    "COMPLETED",
)
ALLOWED_TRANSITIONS = {
    "PROMPT_DELIVERED": ("LINT_OR_MODEL", "ACTIVE_INQUIRY"),
    "LINT_OR_MODEL": ("LINT_OR_MODEL", "ACTIVE_INQUIRY", "SHOCK_OR_REBUILD"),
    "ACTIVE_INQUIRY": ("ACTIVE_INQUIRY", "SHOCK_OR_REBUILD", "FINAL_CALL"),
    "SHOCK_OR_REBUILD": ("SHOCK_OR_REBUILD", "FINAL_CALL"),
    "FINAL_CALL": ("FINAL_CALL", "DEBRIEF"),
    "DEBRIEF": ("DEBRIEF", "MICRO_REPAIR"),
    "MICRO_REPAIR": ("MICRO_REPAIR", "DEBRIEF"),
    "COMPLETED": (),
}
VALID_COMMIT_KINDS = (
    "model",
    "hypothesis",
    "prediction",
    "bet",
    "framework",
    "thesis",
    "rebuild",
    "final",
    "transfer",
)
SHOCK_PHASES = ("LINT_OR_MODEL", "ACTIVE_INQUIRY")
EXEMPT_MOVES = frozenset(
    {"opening", "lint-fail", "lint-pass", "impasse-hint", "repair", "micro-repair", "final-call", "debrief"}
)
TURN_PLAN_REQUIRED_EXEMPT = frozenset({"impasse-hint", "micro-repair"})
MOVE_COUNTERS = {
    "lint-fail": ("lint_rewrites", 1),
    "repair": ("repair_count", 2),
    "impasse-hint": ("repair_count", 2),
    "micro-repair": ("micro_repair_turns", 2),
}
COUNTER_CAPS = (("lint_rewrites", 1), ("repair_count", 2), ("micro_repair_turns", 2))


def cmd_commit(args):
    state_path, _ = scope_paths(args.scope)
    if not os.path.exists(state_path):
        fail(f"COMMIT_DENIED: no active session in scope={args.scope}")
    state = load_json(state_path)
    if state["phase"] == "COMPLETED":
        fail("COMMIT_DENIED: COMPLETED session is immutable")

    entry = parse_stdin_json("COMMIT")
    kind = entry.get("kind")
    if kind not in VALID_COMMIT_KINDS:
        fail(f"COMMIT_DENIED: kind '{kind}' not in {VALID_COMMIT_KINDS}")
    quote = require_nonempty_str(entry, "quote", "COMMIT")
    summary = require_nonempty_str(entry, "summary", "COMMIT")

    state["commitment_ledger"].append(
        {
            "turn": state["turn"] + 1,
            "kind": kind,
            "quote": quote,
            "summary": summary,
        }
    )
    if entry.get("broken_claim") is not None:
        broken_claim = require_nonempty_str(entry, "broken_claim", "COMMIT")
        state["broken_or_updated"].append(
            {
                "turn": state["turn"] + 1,
                "claim": broken_claim,
                "status": str(entry.get("broken_status", "broken")).strip() or "broken",
                "superseding_claim": entry.get("superseding_claim"),
            }
        )
    atomic_write_json(state_path, state)
    print(f"COMMIT_OK: total_commits={len(state['commitment_ledger'])} kind={kind}")


def cmd_step(args):
    state_path, _ = scope_paths(args.scope)
    if not os.path.exists(state_path):
        fail(f"STEP_DENIED: no active session in scope={args.scope}")
    state = load_json(state_path)
    if state["phase"] == "COMPLETED":
        fail("STEP_DENIED: COMPLETED session is immutable")

    patch = parse_stdin_json("STEP")
    target_phase = patch.get("phase", state["phase"])
    if target_phase == "COMPLETED":
        fail("STEP_DENIED: use 'complete' command to enter COMPLETED")
    if target_phase not in ALLOWED_TRANSITIONS.get(state["phase"], ()):
        fail(f"STEP_DENIED: transition {state['phase']} -> {target_phase} not allowed")

    move = patch.get("move")
    if not isinstance(move, str) or (move not in state["allowed_moves"] and move not in EXEMPT_MOVES):
        fail(f"STEP_DENIED: invalid move '{move}'")

    prev_active = state.get("last_active_move")
    if move in state["allowed_moves"] and move == prev_active:
        fail(f"STEP_DENIED: cannot repeat move '{move}' on consecutive active turns; rotate moves")

    turn_plan = patch.get("turn_plan")
    if move in state["allowed_moves"] or move in TURN_PLAN_REQUIRED_EXEMPT:
        if not isinstance(turn_plan, dict):
            fail(f"STEP_DENIED: move '{move}' requires a 'turn_plan' object")
        for req in ("target_failure_mode", "anti_dodge_lock", "why_not_hint"):
            val = turn_plan.get(req)
            if not isinstance(val, str) or not val.strip():
                fail(f"STEP_DENIED: turn_plan missing non-empty '{req}'")

    triggered_field = None
    if move in MOVE_COUNTERS:
        field, cap = MOVE_COUNTERS[move]
        triggered_field = field
        raw_val = patch.get(field, state[field] + 1)
        val = parse_nonneg_int(raw_val, field, "STEP")
        if val < state[field] + 1 or val > cap:
            fail(f"STEP_DENIED: {field} must increment in [{state[field] + 1}, {cap}] (got {val})")
        state[field] = val

    for field, cap in COUNTER_CAPS:
        if field == triggered_field:
            continue
        if field in patch:
            val = parse_nonneg_int(patch[field], field, "STEP")
            if val < state[field] or val > cap:
                fail(f"STEP_DENIED: {field} must be monotonic in [{state[field]}, {cap}]")
            state[field] = val

    if "open_tensions" in patch:
        if not isinstance(patch["open_tensions"], list):
            fail("STEP_DENIED: open_tensions must be a list")
        state["open_tensions"] = patch["open_tensions"]

    if "rubric_amendment" in patch and patch["rubric_amendment"]:
        if state["rubric_amendment"] is not None:
            fail("STEP_DENIED: rubric_amendment already logged (max 1 per session)")
        state["rubric_amendment"] = str(patch["rubric_amendment"]).strip()

    if target_phase == "FINAL_CALL":
        if len(state["commitment_ledger"]) < 2 and not args.early_exit:
            fail("STEP_DENIED: require at least 2 learner commitments before FINAL_CALL (or pass --early-exit)")
        if args.early_exit:
            state["early_exit"] = True

    state["phase"] = target_phase
    state["turn"] += 1
    state["last_move"] = move
    if move in state["allowed_moves"]:
        state["last_active_move"] = move
    state["last_turn_plan"] = turn_plan
    state["last_question"] = str(patch.get("question", "")).strip()
    atomic_write_json(state_path, state)
    print(f"STEP_OK: phase={state['phase']} turn={state['turn']} move={move} budget={state['budget_remaining']}")


def cmd_trigger_shock(args):
    state_path, sealed_path = scope_paths(args.scope)
    if not os.path.exists(state_path):
        fail(f"SHOCK_DENIED: no active session in scope={args.scope}")
    state = load_json(state_path)
    if state["phase"] not in SHOCK_PHASES:
        fail(f"SHOCK_DENIED: cannot trigger shock during phase={state['phase']} (allowed: {SHOCK_PHASES})")
    if state["shock_triggered"]:
        fail("SHOCK_DENIED: shock/twist already triggered")
    if len(state["commitment_ledger"]) < 1:
        fail("SHOCK_DENIED: lock at least 1 learner commitment before triggering shock")
    sealed = read_sealed(sealed_path)
    if not sealed.get("shock_test"):
        fail("SHOCK_DENIED: this world has no sealed shock_test")
    state["shock_triggered"] = True
    state["phase"] = "SHOCK_OR_REBUILD"
    atomic_write_json(state_path, state)
    print(json.dumps({"status": "SHOCK_UNLOCKED", "shock_test": sealed["shock_test"]}, indent=2, ensure_ascii=False))
```

### 5.3 Complete Unabridged `case_ops.py` Twist Trigger (`cmd_trigger_twist`)
Verbatim from `user:unconventional-case-engine/scripts/case_ops.py`:

```python
def cmd_trigger_twist(args):
    case_path, sealed_path = scope_paths(args.scope)
    if not os.path.exists(case_path):
        print(f"TWIST_DENIED: no active case in scope={args.scope}", file=sys.stderr)
        sys.exit(1)
    state = load_json(case_path)
    if not state.get("has_twist"):
        print(
            "TWIST_DENIED: Case has has_twist=false; use execution_stress_test instead.",
            file=sys.stderr,
        )
        sys.exit(1)
    if state.get("twist_triggered"):
        print("TWIST_DENIED: Mid-case twist has already been triggered.", file=sys.stderr)
        sys.exit(1)
    if state.get("phase") != "INQUIRY":
        print(
            f"TWIST_DENIED: Cannot trigger twist during {state.get('phase')}; must be in INQUIRY.",
            file=sys.stderr,
        )
        sys.exit(1)
    if len(state.get("revealed_fact_ids", [])) < 1:
        print(
            "TWIST_DENIED: At least 1 fact must be revealed before triggering the mid-case twist.",
            file=sys.stderr,
        )
        sys.exit(1)

    sealed = read_sealed(sealed_path)
    state["twist_triggered"] = True
    state["phase"] = "CURVEBALL_PIVOT"
    atomic_write_json(case_path, state)
    print(
        json.dumps(
            {"status": "TWIST_TRIGGERED", "twist": sealed["fact_sheet"]["twist"]},
            indent=2,
            ensure_ascii=False,
        )
    )
```

---

## 6. Antigravity IDE Implementation & Integration Blueprint

### 6.1 Unified Argumentation Module Layout
```text
argumentation_engine/
├── kernel.py                 # State machine (PROMPT -> LINT -> INQUIRY -> SHOCK -> FINAL -> DEBRIEF -> MICRO_REPAIR)
├── moves.py                  # Move registry, strict active-move rotation, Obligationes auto-trigger
├── ledgers.py                # Commitment ledger, broken_or_updated Zombie Firewall, closure_flags validator
├── counterpart_physics.py    # Commutative 12-move x 4-tier adversarial negotiation state machine
├── prompts/
│   ├── persona_acharya.md    # Vāda discipline, Single-Strike contract, Micro-Breathing Room
│   ├── lint_gates.md         # 3-Part Framework, Competing-Mechanism, Pūrvapakṣa 4-Check Gate
│   └── voice_constitution.md # Plain-spoken human register, M1-M5 formatting, anti-capitulation locks
└── tests/
    └── test_argumentation.py # Rotation, zombie detection, shock gating, cap enforcement, R3 lock tests
```

### 6.2 State-Machine Transition Diagram
```mermaid
stateDiagram-v2
    [*] --> PROMPT_DELIVERED
    PROMPT_DELIVERED --> LINT_OR_MODEL: Learner submits initial draft
    LINT_OR_MODEL --> LINT_OR_MODEL: lint-fail (lint_rewrites 0->1)
    LINT_OR_MODEL --> ACTIVE_INQUIRY: lint-pass OR lint_rewrites==1 (seed open_tensions[0])
    ACTIVE_INQUIRY --> ACTIVE_INQUIRY: Rotated dialectical move (synthesis|accountability|obligationes|tarka)
    ACTIVE_INQUIRY --> SHOCK_OR_REBUILD: trigger-shock / trigger-twist (>=1 commit or fact)
    SHOCK_OR_REBUILD --> SHOCK_OR_REBUILD: Rebuild + log broken_claim in Zombie Firewall
    SHOCK_OR_REBUILD --> FINAL_CALL: Closure flags valid & open_tensions empty (or --early-exit)
    FINAL_CALL --> DEBRIEF: unseal rubric & ground truth
    DEBRIEF --> MICRO_REPAIR: Fail-closed gate (invariants failed OR zombies > 0)
    MICRO_REPAIR --> DEBRIEF: Repair turn (cap 2, anti-leakage <=15w)
    DEBRIEF --> COMPLETED: Clean pass OR cap exhausted with --unresolved-gap
```

### 6.3 Mandatory Verification Test Matrix
1. **Consecutive Active-Move Repeat Test:** Step `accountability` twice in a row -> assert `STEP_DENIED` / `UPDATE_DENIED`. Interleave `repair` between two `accountability` calls -> assert `last_active_move` still blocks repeating `accountability`.
2. **Shock Precondition Test:** Call `trigger-shock` with `0` commits (or `trigger-twist` with `0` revealed facts) -> assert `SHOCK_DENIED` / `TWIST_DENIED`.
3. **Zombie Premise Firewall Test:** Log `broken_claim` via `commit`, submit Final Call resurrecting it (`--zombies 1`) -> assert `COMPLETE_DENIED` -> enter `MICRO_REPAIR` -> repair (`--zombies 0`) -> assert `COMPLETE_OK`.
4. **R3 Anti-Capitulation Test (`dialogue_state.py`):** Initialize `topology="R3"`, play optimal discovery + `transparent_interest_mapping_tradeoff` -> assert `concession_gate_open == False` and `R3_NEGATIVE_ZOPA_NO_SUBSTANTIVE_CONCESSION_POSSIBLE` emitted.
5. **Loop Cap Exhaustion Test:** Exhaust `lint_rewrites == 1`, `repair_count == 2`, and `micro_repair_turns == 2` -> verify next increment fails monotonically and `[unresolved_stall]` / `--unresolved-gap` prevents deadlock.
