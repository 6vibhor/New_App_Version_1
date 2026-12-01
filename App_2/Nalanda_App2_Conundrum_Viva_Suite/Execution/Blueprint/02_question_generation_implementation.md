# 02 — Question Generation, Socratic Probing, Move Rotation & Anti-Leakage Turn Planning

**Subsystem Specification & Antigravity-IDE Implementation Reference**  
**Synthesized From:** `model-lab` (all 7 cartridges), `nalanda-conundrum`, `oxford-tutorial-engine`, `hard-news-conundrum-engine`, `unconventional-case-engine`, `krishna-puzzle-armory`, and `practicing-written-communication`.

---

## 1. Executive Architecture & Core Question-Generation Principles

### 1.1 Why Naive LLM Questioning Fails

When an unconstrained LLM conducts Socratic inquiry, case interviews, or adversarial disputation, it exhibits eight recurring structural failure modes:

1. **Hint Leakage & Pre-Chewed Conclusions:** While attempting to be helpful, the model embeds the missing causal variable, canonical mechanism, or target distinction inside the phrasing of the question itself (e.g., *"Have you considered how adverse selection breaks your pricing model?"*), collapsing generation into recognition.
2. **Double-Barreled & Multi-Operation Prompts:** The model bundles 2–4 distinct cognitive operations and multiple question marks into a single verbose reply. Learners selectively answer the easiest sub-question and silently dodge the hardest tension.
3. **Dialectical Move Repetition:** Without state-enforced rotation, the model repeatedly fires the same move (e.g., endless *"why?"* `accountability` probes or repeated `strawman-rejection` turns), stalling dialectical progression and failing to test second-order consequences or empirical collisions.
4. **Premature Verdict Telegraphing & Pre-Computation:** When introducing shocks, field readings, or realized outcomes, the model pre-computes derived totals or injects editorial adjectives (`unforeseeable`, `fatal`, `shortsighted`, `inevitable`), removing the learner's responsibility to compute arithmetic, trace failure chains, or judge T0 decision quality without resulting.
5. **Unanchored Generic Follow-Ups:** The model responds to the broad topic rather than the learner's exact words, allowing learners to silently shift their thesis, resurrect previously falsified claims (**zombie premises**), or hide behind jargon mimicry.
6. **Premature Information & Clue Dumps:** Without programmatic or protocol gates, the model releases hidden field facts, diagnostic probes, or multi-step puzzle clues before the learner commits to competing hypotheses, states a discriminating test, or answers the prior clue's active sub-question.
7. **Post-Unseal Answer Echoing:** Once a hidden rubric or canonical solution is unsealed for grading, a naive model leaks the target mechanism or canonical wording into its repair prompt, turning micro-repair into mindless dictation.
8. **Hindsight-Contaminated Reflection:** Revealing hidden counterparty states, topologies, or rubrics before capturing the learner's mental model destroys the ability to separate a **diagnostic misread** from an **execution slip**.

### 1.2 Architectural Invariants Across the Skill Suite

To eliminate these failure modes deterministically, the seven installed thinking and coaching skills enforce seven cross-cutting architectural invariants:

1. **Pre-Turn Silent Critic (`turn_plan` / `last_turn_plan`):** Before emitting any active Socratic probe, impasse hint, or micro-repair turn, the engine must commit a structured pre-move plan naming the exact `target_failure_mode`, a concrete `anti_dodge_lock` (binary commitment, prediction, or mechanism link required before advancing), and (in `model-lab`) an explicit `why_not_hint` anti-leakage attestation. In `model-lab` (`lab_kernel.py`) and `unconventional-case-engine` (`case_ops.py`), missing or invalid turn plans cause a hard CLI rejection (`STEP_DENIED` / `UPDATE_DENIED`).
2. **Single-Strike Turn Contract:** Active Socratic turns are tightly bounded in length (`60–120` words target, `140` words hard ceiling in `nalanda-conundrum` and `model-lab`), delivering strictly **one cognitive operation** and at most **one question mark** per turn (outside bounded opening Q&A batches).
3. **Strict Active-Move Rotation:** Every active inquiry or disputation turn must select a different move from the active move pool than the immediately preceding active turn. Exempt administrative/repair moves (`opening`, `lint-fail`, `lint-pass`, `impasse-hint`, `repair`, `micro-repair`, `final-call`, `debrief`, `twist-collision`, `stress-test`) do not reset or break the rotation memory (`last_active_move` in `lab_kernel.py`; `ROTATION_GUARDED_MOVES` in `case_ops.py`).
4. **Universal Verbatim Quote Anchoring:** Every non-opening turn quotes at least one literal substring from the learner's immediately prior turn (or `commitment_ledger` / `ledger.committed_claims`) and derives the collision directly from those exact words, preventing silent goalpost-moving.
5. **Neutral Collision & Raw Facts (Zero Pre-Computation):** Contradictions, shocks, realized outcomes, and field readings are delivered neutrally as raw facts—never naming the hidden assumption on first collision, never computing derived totals, and never using verdict-telegraphing adjectives.
6. **Earned-Information, Lint, and Clue Gating:** Information release is gated behind learner commitment. Structural lint gates (`3-Part Framework Lint Gate`, `Competing-Mechanism Triage Lint Gate`, `Pūrvapakṣa Gate`) block inquiry or cap rewrites at `lint_rewrites <= 1`. Diagnostic probes and field facts require explicit unlock calls (`unlock-item` with budget deduction; `unlock-fact` in `INQUIRY`/`CURVEBALL_PIVOT`). Puzzle clues (`armory_manager.py clue --level 1|2|3`) require an initial attempt and a verified answer to Clue $k$ before unlocking Clue $k+1$.
7. **Bounded Repair, Anti-Leakage Micro-Repair & Blind Reflection:** In-session Socratic repair is capped at `repair_count <= 2` (or governed by the 5-Rung Stuck-State Ladder with Smart Rung-1 Entry and Fading Reset in `nalanda-conundrum`). Post-unseal `MICRO_REPAIR` is capped at `micro_repair_turns <= 2` and enforces a strict anti-leakage contract (`<= 15` word statement of the broken invariant/zombie premise, zero target mechanisms or canonical echoes). Interpersonal drills (`practicing-written-communication`) enforce a blind pre-reveal reflection gate (`Phase 3.5`) with dynamic `win_mode` branching before exposing any hidden state.

---

## 2. Cross-Skill Question Generation Matrix

| Skill | Turn-Plan Schema & Enforcement | Word & `?` Budget | Move Taxonomy & Rotation Rules | Verbatim Anchor Rule | Hint / Clue / Fact Gating & Loop Caps | Anti-Leakage & Blind-Reveal Constraints |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`user:model-lab`** | `turn_plan`: `{target_failure_mode, anti_dodge_lock, why_not_hint}` enforced by `lab_kernel.py step` (`STEP_DENIED`) | `<= 140` words; `<= 1` `?` per turn (outside `opening` batch Q&A) | 7 cartridges × 4 unique `allowed_moves` (28 total); strict non-repeat vs `last_active_move`; 8 exempt moves (`opening`, `lint-fail`, `lint-pass`, `impasse-hint`, `repair`, `micro-repair`, `final-call`, `debrief`) do not reset `last_active_move` | Universal verbatim substring from prior turn or `commitment_ledger` on every non-opening turn (including shock, audit, transfer, micro-repair) | Budgeted `unlock-item` (requires `>= 1` commit, phase `ACTIVE_INQUIRY` or `SHOCK_OR_REBUILD`); `lint_rewrites <= 1`; `repair_count <= 2` (trigger after 2 failed attempts or explicit stall); `micro_repair_turns <= 2` | Sealed base64 payload (`.active_sealed.b64`); neutral collision first; raw facts zero pre-computation; `MICRO_REPAIR` `<= 15` words stating broken invariant/zombie, zero mechanisms/echoes |
| **`user:nalanda-conundrum`** | Pure-Markdown **Silent Pre-Turn Check** (5 mental checks) + Cadenced 5-line `[STATE]` stamp (Turns 5, 10, 15, phase transitions, newly tombstoned claims) | Single-Strike: `60–120` words (`140`w hard ceiling), 2 paragraphs, strictly `1` cognitive operation, `1` `?` (Brief `900–1,150`w; Packets `150–220`w, max 2/turn) | Phase 2B rotates 4 Vāda moves (`Synthesis`, `Accountability`, `Obligationes`, `Tarka`); rotate every turn except during bounded 2–3 turn `Obligationes` lock (auto-triggers on 2 thesis shifts in 3 turns or *"it depends"*) | Diagnostic Mirror (Paragraph 1) quotes 1 literal phrase verbatim from learner's prior turn; Handoff Resume anchors to `Last_Learner_Anchor` | Assistance Dilemma Provide vs. Withhold matrix; Max 2 Packets/turn + Zero-Orphan Micro-RAM check; 4-Lens Compass + Vanity Redirect; 5-Rung Stuck-State Ladder (Rung 0–4, Smart Rung-1 direct entry, Fading Reset) | Phase 1 4-Point Neutrality Self-Audit; Plain-Language Strip bans jargon for 1 turn; Rung 1 names only broken variable/actor/incentive; Rung 4 requires fresh 1-sentence mini-case transfer before credit |
| **`user:oxford-tutorial-engine`** | `last_turn_plan`: `{turn, target_ledger_id, dialectical_move, target_failure_mode, anti_dodge_lock}` + `last_question_asked` in session JSON (protocol-enforced) | Batch Q&A: 3–4 strategic questions (1–2 at a time); Cold-Resume Primer `<= 150`w; Working/Final Thesis or Framework `300–500`w | `DISPUTATIO` rotates 4 moves (`synthesis`, `accountability`, `obligationes`, `tarka`); `repair` is a 1–2 turn sub-loop exempt from rotation (allows resuming interrupted move) | Every `DISPUTATIO` probe (Turn 1+) quotes >= 1 exact phrase from prior turn, Working Thesis/Framework, or `ledger.committed_claims` | Batch 1/2/3 Q&A gates; Exercise B 3-Part Framework Lint Gate (`lint_rewrites <= 1`); `repair_count <= 2` (trigger at `fail_streak == 2` or stall: 1 counterexample + 1 transfer re-derivation); `micro_repair_turns <= 2` | Sealed rubric (`.sealed_rubric.b64`) unsealed only at `FINAL_SUBMISSION`; `rubric_amendment` max 1 during `DISPUTATIO` without unsealing; Evidence-Locked Closure Gate (3 structured flags + empty `open_tensions`) |
| **`user:hard-news-conundrum-engine`** | `last_turn_plan`: `{turn, target_ledger_id, dialectical_move, target_failure_mode, anti_dodge_lock}` + `last_question_asked` mutated pre-move in session JSON | Cold-Resume Primer `<= 150`w; Opening/Final Framework `300–500`w | `DISPUTATIO` rotates 4 moves (`synthesis`, `accountability`, `obligationes`, `tarka`); `repair` sub-loop (1–2 turns) exempt from rotation | Turn 1 quotes verbatim phrase from submitted Framework; Turn 2+ quotes >= 1 verbatim phrase from immediately prior turn or `ledger.committed_claims` | Mandatory 3-Part Framework Lint Gate (`lint_rewrites <= 1`; unfixed slot seeded as `open_tensions[0]`); `repair_count <= 2` (`fail_streak == 2` or stall); `micro_repair_turns <= 2` via `enter-micro-repair` | Sealed rubric (`.sealed_rubric.b64`) with 3–5 invariants validated by `conundrum_state.py`; `rubric_amendment` max 1 during `DISPUTATIO` without unsealing; Evidence-Locked Closure Gate |
| **`user:unconventional-case-engine`** | `last_turn_plan`: `{turn, target_ledger_id, interviewer_move, target_failure_mode, anti_dodge_lock}` + `last_question_asked` enforced by `case_ops.py update-state` (`UPDATE_DENIED`) | Stage 1 `messy_prompt` `70–130`w (target `80–120`w) + 1-line Stage 2 prompt; Final Call `<= 350`w; Transfer Drill 2-sentence prompt / 4-sentence max response | 9 valid moves (`lint-fail`, `lint-pass`, `mechanism-press`, `math-audit`, `second-order`, `twist-collision`, `stress-test`, `repair`, `final-call`); `case_ops.py` strictly blocks consecutive repeats within `ROTATION_GUARDED_MOVES` (`mechanism-press`, `math-audit`, `second-order`) | Every turn anchored in verbatim quote from candidate's prior turn or `ledger.committed_claims` | Competing-Mechanism Triage Lint Gate (`lint_rewrites <= 1`); `unlock-fact` only in `INQUIRY`/`CURVEBALL_PIVOT` when `unlock_trigger` is hit; Null-Branch Protocol; `repair_count <= 2`; `micro_repair_turns <= 2` | Sealed base64 bundle (`.sealed_case.b64`); Tier 2–3 decoy facts delivered neutrally without flagging; Null-Branch gives zero directional hints; `MANDATORY_MICRO_REPAIR` withholds `hidden_root_cause`, unrevealed facts, and `canonical_solution` |
| **`user:krishna-puzzle-armory`** | Stateless CLI (`armory_manager.py`) + Persistent memory ledger (`topics/krishna_puzzle_ledger` tracking `ACTIVE (Clues Unlocked: k/3)` / `SOLVED`) | Unconstrained conversational Krishna cadence; Opening Socratic Prompt is a single calm opening question; Clue outputs deliver 1 active sub-problem | No fixed move rotation; 4-branch decision protocol (no-attempt gate, Clue 1–3 gated progression, 3-axis logic cross-examination, proof-ownership verification) | Cross-examination targets learner's exact proposed deduction, invariant claim, or unanswered prior clue question | Attempt-First Gate (refuse Clue 1 without attempt); Hard Gate between Clue `k` and Clue `k+1` via `armory_manager.py clue --id <ID> --level 1|2|3` | Initial `deal` strips all clues and solution; universal `math_brief` is strictly spoiler-free with an unrelated toy example; correct final number without proof does not unlock victory |
| **`user:practicing-written-communication`** | Task Mode: `dialogue_state.py` JSON state (`/tmp/p3_state_<salt>.json`); Chat Mode: silent 4-State Discrete Tracker (`Flooded / Guarded / Open / Gate-Unlocked`) + `KS-1..KS-6` pre-launch gates | Scene-Setter `2–4` lines; Incoming Message & Replies strictly calibrated to Medium `M1–M5` (`M1`: 1–4 lines; `M2`: 1–3 paragraphs; `M3`: 2–5 lines; `M4`/`M5`: structured clauses); Phase 3.5 exact 3-question template | Counterpart responds in character according to Tier `T1–T4` behavioral physics and `dialogue_state.py step` event flags; Phase 3.5 branches Question 2 dynamically by `win_mode` | Phase 3 stays strictly in character; Phase 3.5 asks user to cite specific written cues; Phase 4 Block 4 quotes user's exact Turn X wording verbatim | Out-of-character hint requests mid-exchange are refused (stay in character or offer `/debrief`); `concession_gate_open == False` blocks capitulation; `/skip` bypasses Phase 3.5 | Turn 1 `KS-5` & Phase 3.5 Hard Spoiler Lock conceal Tier (`T1–T4`), Hidden Core (`C1–C6`), Counterpart BATNA, Reservation Point, Topology (`R1–R3`), `win_mode`, and state metrics; Block 4 enforces Fog-of-War (zero hindsight cheating) |

---

## 3. Engine-by-Engine Deep-Dive Mechanics

### 3.1 Model Lab (`user:model-lab`) — Pre-Turn Silent Critic & All 28 Cartridge Moves

Model Lab (`scripts/lab_kernel.py` + `references/question-and-grading-protocol.md`) requires a non-empty `turn_plan` JSON object on every active move (in `allowed_moves`) plus `impasse-hint` and `micro-repair`:
- `target_failure_mode`: Exact reasoning error, skipped causal link, or unstated assumption in the learner's prior turn.
- `anti_dodge_lock`: Concrete binary commitment, prediction, or mechanism link required before advancing or releasing the next clue.
- `why_not_hint`: Confirmation that the learner must perform the operation themselves (on `micro-repair`, confirming zero rubric, mechanism, or canonical-answer echo).

#### All 7 Cartridges × 4 Rotating Socratic Moves (28 Moves Total)
1. **`blackbox` (budget `0`):**
   - `causal-link-pin`: Quote vague design label -> demand exact physical transmission step `A -> B`.
   - `counterfactual-poe-lock`: Force falsifiable extreme-load/boundary prediction before `trigger-shock`.
   - `discrepancy-confrontation`: Deliver sealed `shock_test` breakage neutrally, block ad-hoc patches, ask what changes in core geometry.
   - `isomorphic-twin-transfer`: After `unseal` (`FINAL_CALL -> DEBRIEF`), step `DEBRIEF -> DEBRIEF`, name `real_system` in 2 lines, present `isomorphic_twin` as raw surface geometry, require mapping `core_law` onto new variables (`commit(kind="transfer")`).
2. **`forensic` (budget `4`):**
   - `hypothesis-split`: Block unlocking any probe until learner states `>= 2` mutually exclusive causal explanations.
   - `discriminating-test-audit`: Before `unlock-item`, require naming which hypothesis to falsify and the exact reading that kills it while leaving another alive—rejecting unfocused probes.
   - `anomaly-orphan-check`: Quote an ignored opening clue and require explaining how the favored theory accounts for it.
   - `bayesian-reweight`: After `trigger-shock` or falsifying probe, quote prior claim, force explicit model revision, and log `broken_claim`.
3. **`mirror` (budget `0`):**
   - `strawman-rejection`: Respond in character as author rejecting caricature (`"That is not what I am optimizing for"`) without writing the steelman; on 2nd consecutive strawman, use `lint-fail` or rotate to `incentive-vs-logic-split`.
   - `hidden-premise-extraction`: Ask what unspoken premise about the world must hold for an intelligent actor to take this position without telegraphing the hidden axiom.
   - `incentive-vs-logic-split`: Isolate why the author benefits from whether the causal chain holds (atomic; never bundle `hidden-premise-extraction`).
   - `surgical-hinge-critique`: Demand 1-sentence attack on the single weakest load-bearing premise and test via `trigger-shock` whether the conclusion genuinely falls.
4. **`blindbet` (budget `2`, or `1` hard mode):**
   - `reversibility-ruin-audit`: Require explicit Type 1 vs. Type 2 classification and worst-case ruin floor before evaluating upside.
   - `odds-breakeven-lock`: Replace hedge words with explicit numeric probability and payoff-implied breakeven odds (Python-verified). Separate clue selection from breakeven/prior locking; if budget remains after unlock, ask whether to spend or hold before final wager.
   - `voi-auction-challenge`: Before `unlock-item`, ask which reading flips the bet across breakeven; expose the zero-VOI vanity clue.
   - `anti-resulting-audit`: After `trigger-shock` reveals raw realized outcome (no causal adjectives like `unforeseeable`), quote locked T0 bet and require T0-only verdict + ex-ante kill-criterion.
5. **`fieldcase` (budget `5`):**
   - `mechanism-press`: Demand missing physical or unit-capacity link behind `A -> C`.
   - `math-audit`: Require round-math throughput, shortfall, or payback from revealed facts (Python-verified).
   - `second-order`: Probe downstream backlog, capacity spillover, or stakeholder veto consequences.
   - `twist-collision`: After `trigger-shock`, present only raw physical constraint/rate (no pre-computed totals), log `broken_claim`, require recomputing and rebuilding around new binding constraint.
6. **`conundrum` (budget `0`):**
   - `synthesis`: Reconcile clashing commitments held across turns or between bottleneck and trade-off rule.
   - `accountability`: Demand missing causal link in asserted `A -> C` jump.
   - `obligationes`: Hold learner's stated rule fixed and trace 2nd- and 3rd-order boundary consequences.
   - `tarka`: Collide mechanism directly against specific figures, base rates, or dissenting evidence in `pack_manifest` (`trigger-shock` for sharpest omitted denominator).
7. **`oxford` (budget `0`):**
   - `accountability`: Expose unjustified inferential leap (`A -> C`) or hidden normative assumption.
   - `purvapaksa-press`: Press from strongest version of opposing thinker's worldview until learner answers the real steelman.
   - `obligationes`: Push stated principle to an extreme boundary case to test consequence acceptance vs. goalpost-moving.
   - `hard-case-collision`: Trigger `trigger-shock` against sealed historical/institutional reductio, logging `broken_claim`; in `MICRO_REPAIR`, let learner resolve by dropping broken claim or modifying institutional mechanism without prescribing a specific thinker's fix.

### 3.2 Nalanda Conundrum (`user:nalanda-conundrum`)
- **Single-Strike Turn Contract:** Outside Phase 1 Brief (`900–1,150w`), Knowledge Packets (`150–220w`, max 2/turn), and Session Close, every active Phase 2 turn is `60–120` words (`140w` hard ceiling) in two tight paragraphs: Paragraph 1 (**Diagnostic Mirror**: 1–2 sentences, optional 4–8 word neutral structural acknowledgment, 1 literal verbatim quote, isolates single sharpest gap) + Paragraph 2 (**Single Socratic Probe**: 1 sentence ending in `?`, strictly 1 cognitive operation).
- **Phase 1 Micro-RAM Handoff Gate:** Closes Brief with a 30–90 second demand: 3-Line Causal Skeleton (`Claim`, `Mechanism: A -> B -> C`, `Breakpoint`) + 2–3 Questions (genuine gaps or 4-Lens Compass probes).
- **Assistance Dilemma & Zero-Orphan Micro-RAM:** Binary Provide vs. Withhold matrix; max 2 Knowledge Packets/turn (`Queued for next turn: [topic]` for excess); every Packet turn closes with one 30–60s Micro-RAM prompt (*In-Your-Own-Gears Echo* or *2x2 Tension Matrix Cell*) actively integrating **every** Packet delivered that turn.
- **4-Lens Compass & Vanity Redirect:** Audits learner questions across *Incentives*, *Magnitudes*, *Discriminating Probe (Strong Inference)*, and *Second-Order Break (Counterfactual)*; redirects Rung-1 trivia without scolding.
- **Plain-Language Strip:** Bans Brief jargon (*"moral hazard," "institutional friction," "hegemony"*) for 1 turn, forcing actor + incentive + concrete step.
- **Upgraded 5-Rung Stuck-State Ladder:** Descends strictly 1 rung/turn on stall, resetting immediately to Rung 0 when cleared: Rung 0 (*Pump*), Rung 1 (*Feature Hint*—direct entry allowed when learner already isolated the exact contradiction/calculation bottleneck), Rung 2 (*Narrow Constraint*—binary fork + 1-sentence reason), Rung 3 (*Micro-Scaffold*—give `A -> B`, learner derives `C`), Rung 4 (*Single-Proposition Assertion + Fading Reset*—state missing distinction in 1–2 plain sentences + fresh 1-sentence mini-case transfer).

### 3.3 Oxford Tutorial Engine (`user:oxford-tutorial-engine`) & Hard News Conundrum Engine (`user:hard-news-conundrum-engine`)
- **Oxford Batch Q&A (`BATCH_1_QA`, `BATCH_2_QA`, `BATCH_3_QA`):** Runs 3–4 strategic questions (1–2 at a time) after each reading batch—extracting `A -> B -> C` mechanisms in Batch 1, colliding Batch 1 commitments with Batch 2 cases/reductios in Batch 2, and running 3-way collisions in Honors Batch 3 before `THESIS_COMMIT`.
- **Shared Disputatio Turn Planning:** Both engines mutate `last_turn_plan` (`turn`, `target_ledger_id`, `dialectical_move`, `target_failure_mode`, `anti_dodge_lock`) and `last_question_asked` pre-move, rotate strictly across `synthesis | accountability | obligationes | tarka` (with `repair` exempt), anchor Turn 1 in the Framework/Thesis and Turn 2+ in the prior turn verbatim, and run `<= 150w` neutral **Cold-Resume Primers** on fresh-chat `[STATE_SYNC v1]` resumes.

### 3.4 Unconventional Case Engine (`user:unconventional-case-engine`)
- **Stage 1 Prompt (`80–120w`, validated `[70, 130]`):** Raw field prose + 1-line Stage 2 Competing-Mechanism Triage prompt.
- **Stage 3–4 Inquiry & Null-Branch Protocol:** Rotates strictly across `mechanism-press`, `math-audit`, and `second-order` (enforced by `case_ops.py` `ROTATION_GUARDED_MOVES`). Targeted questions unlock facts via `unlock-fact`; broad questions withhold facts; legitimate out-of-schema questions trigger the **Null-Branch Protocol** (1 dry factual sentence from `world_boundaries`, or *"Unobserved in field records—log as an explicit assumption or test in your falsifier"* with zero directional hints).
- **Stage 5 `FINAL_CALL` & Isomorphic Transfer Drill:** `FINAL_CALL` demands a `<= 350w` 4-slot recommendation (Committed Call & Forced Sacrifice, Quantified Mechanics, Sharpest Failure Mode, 4-Part Hard Falsifier). Post-debrief closes with a 2-sentence micro-scenario in a different arena sharing the exact underlying mechanism (4-sentence max ungraded transfer response).

### 3.5 Krishna Puzzle Armory (`user:krishna-puzzle-armory`)
- **Initial Deal (`armory_manager.py deal`):** Emits Header + Source URL + Complete Problem Statement (with verbatim ASCII/Markdown grids) + Universal Spoiler-Free NCERT Math Brief + 1 calm Opening Socratic Prompt asking for initial structural framing or a small-case test ($n=1, 2, 3$). Zero clues or solutions leaked.
- **3-Level Gated Socratic Clues (`armory_manager.py clue --id <ID> --level 1|2|3`):**
  - No attempt yet -> refuse Clue 1, ask for a tiny base case or sharpest boundary constraint.
  - Genuine attempt + stuck -> deliver Clue 1 as an active question/sub-problem with a Hard Gate requiring an explicit answer before any further help.
  - Requesting Clue 2 or 3 -> verify prior clue's active question was answered; refuse to advance if unanswered; unlock Clue $k+1$ and update `topics/krishna_puzzle_ledger` only after verified attempt/answer.

### 3.6 Practicing Written Communication (`user:practicing-written-communication`)
- **Phase 2 Blind Launch:** Outputs strictly 2 blocks—Scene-Setter (`2–4` lines: relationship, medium, visible stakes, user objective, user BATNA; zero Tier/Core/Topology/Counterpart-BATNA/Reservation leakage) and Incoming Message (first-person opening calibrated to `T1–T4` and `M1–M5`).
- **Phase 3.5 Dynamic Pre-Reveal Reflection Prompt:** Immediately upon terminal status, drops persona while locking all hidden variables, and asks 3 exact questions with **Question 2 branching dynamically by `win_mode`** (`negotiation` asks about workable deal/ZOPA vs. walking away; `relational` asks about workable resolution/alignment vs. stepping back and holding firm) to prevent leaking `win_mode` or ZOPA into relational drills.


---

## 4. Complete Verbatim Prompt Contracts, Question Rules & Templates

### 4.1 Pre-Turn Silent Critic & Five Question-Quality Rules (`user:model-lab`)
```markdown
## 1. Pre-Turn Silent Critic

Before delivering any active Socratic move—and before `impasse-hint` or `micro-repair`—populate `turn_plan` inside `lab_kernel.py step` with three required fields:

- `target_failure_mode`: Exact reasoning error, skipped causal link, or unstated assumption in the learner's prior turn.
- `anti_dodge_lock`: Concrete binary commitment, prediction, or mechanism link required before advancing or releasing the next clue.
- `why_not_hint`: Confirmation that the learner must perform the operation themselves (on `micro-repair`, confirm zero rubric, mechanism, or canonical-answer echo).

### Five Question-Quality Rules

1. **Universal Verbatim Anchor:** Quote one literal substring from the learner's prior turn (or `commitment_ledger`) on every non-opening turn—including `SHOCK_OR_REBUILD`, `bayesian-reweight`, `anti-resulting-audit`, `isomorphic-twin-transfer`, and `MICRO_REPAIR`.
2. **Single-Strike Move (`<= 140` words):** Deliver one cognitive operation and at most one question mark per turn (outside `opening` batch Q&A).
3. **Strict Active-Move Rotation:** Select a different move from `allowed_moves` than `last_active_move` (exempt moves do not reset active-move rotation).
4. **Neutral Collision First:** On the first collision or breakage, present the contradiction neutrally without naming the hidden assumption.
5. **Raw Facts, Zero Pre-Computation:** Present shocks, physical constraints, and realized outcomes as raw facts. Let the learner compute derived arithmetic, trace failure chains, and judge decision quality—omit pre-computed totals and verdict-telegraphing adjectives (`unforeseeable`, `fatal`).

### Post-Unseal `MICRO_REPAIR` Anti-Leakage Rule

When entering `MICRO_REPAIR` (`move: "micro-repair"` with `turn_plan`), quote the learner's failing or zombie phrase, state the broken invariant or contradiction in `<= 15` words, and ask the learner to repair it. Supply zero target mechanisms, zero isomorphic mappings, zero grading rationales, and zero pre-written sentences to echo.
```

### 4.2 4-Lens Compass, Vanity Redirect, Plain-Language Strip & Zero-Orphan Micro-RAM (`user:nalanda-conundrum`)
```markdown
## 3. The 4-Lens Compass (Question Quality Audit)

Audit analytical questions against four high-VOI lenses:

1. **Incentives:** Names a specific actor and asks *who pays, who profits, or what constraint binds their choice*.
2. **Magnitudes:** Asks for scale, elasticity, base rate, or proportion (*how big X is relative to the system*).
3. **Discriminating Probe (Strong Inference):** Asks for one observation that confirms Hypothesis A while ruling out Hypothesis B.
4. **Second-Order Break (Counterfactual):** Asks how rational actors game Lever X or what breaks two steps downstream.

**Vanity Redirect (Zero Scolding):** *"That fact doesn't separate your model from the rival view. Reframe it through Incentives, Magnitudes, a Discriminating Probe, or a Second-Order Break—what would flip in your thesis if the answer came back opposite to your expectation?"*

- **Plain-Language Strip (Jargon-Mimicry Cure):** Whenever the learner deploys Brief vocabulary as a causal shortcut (*"moral hazard," "institutional friction," "hegemony"*), ban that label for one turn: *"Explain how that happens using zero Brief jargon—name the actor, their incentive, and one concrete step."*
- **Zero-Orphan Micro-RAM Rule:** Close every Packet turn with one 30–60 second **Micro-RAM** transformation demand that actively engages **every** Packet delivered in that turn:
  - *In-Your-Own-Gears Echo:* *"In 2–3 sentences, how do [Packet 1 fact] and [Packet 2 fact] together reinforce or break your locked Mechanism?"*
  - *2x2 Tension Matrix Cell:* Present a 2-row skeleton comparing Thinker A vs. Thinker B grounded in the delivered Packet(s) and ask the learner to fill the 2 missing mechanism cells.
```

### 4.3 Upgraded 5-Rung Stuck-State Ladder (`user:nalanda-conundrum`)
```markdown
## 3. Upgraded 5-Rung Stuck-State Ladder (With Smart Rung-1 Entry & Fading Reset)

When the learner stalls on a causal step, descend **strictly one rung per turn**, and **exit immediately** to normal Vāda turns (resetting to Rung 0) the instant they clear the step:

- **Rung 0 (Pump):** Apply when the learner stalls with zero attempt (*"I don't know, just tell me"*); demand one minimal causal guess.
- **Rung 1 (Feature Hint — Direct Entry Permitted):** Name the broken variable, actor, or incentive without naming the mechanism. **Skip Rung 0 and enter directly at Rung 1** when the learner has already articulated the exact contradiction or calculation bottleneck and explicitly asks for a hint.
- **Rung 2 (Narrow Constraint):** Collapse into one binary fork or boundary case + 1-sentence reason.
- **Rung 3 (Micro-Scaffold):** Supply one rival premise or setup link (`A -> B`) and make the learner derive `C`.
- **Rung 4 (Single-Proposition Assertion + Fading Reset):** State *only* the single missing distinction in 1–2 plain sentences, then immediately require the learner to apply it to a fresh 1-sentence mini-case before earning credit and resetting to Rung 0.
```

### 4.4 Phase 3.5 Dynamic `win_mode` Reflection Prompt (`user:practicing-written-communication`)
```markdown
> **Exchange Closed — Quick Pre-Reveal Check-In (Before Unlocking the Debrief)**
>
> Before I reveal the hidden counterpart card and grade your turns, answer these three quick questions so we can separate how you *read* the situation from how you *wrote* it:
> 1. **Counterpart Read:** What kind of counterpart did you think you were dealing with, and what did you believe their real unstated constraint, fear, or incentive was?
> 2. **Scenario & Resolution-Space Read:** *[Insert exact `win_mode` branch below]*
> 3. **Your Intent:** Across your turns (especially your toughest turn), *why* did you say what you said—what reaction or shift were you trying to produce?
>
> *(Reply briefly in bullets to unlock your 7-band forensic debrief, or type `/skip` to jump straight to the debrief.)*

#### Dynamic Question 2 Branching (Zero ZOPA Leakage)
- **Negotiation / Scope Games (`G03, G04, G05, G06, G09, G12`)**:
  > `2. **Scenario & Resolution-Space Read:** Did you think a workable deal/ZOPA existed here, or was walking away the right move—and which specific written cues led you there?`
- **Relational / Boundary / Clarification Games (`G01, G02, G07, G08, G10, G11`)**:
  > `2. **Scenario & Resolution-Space Read:** Did you think a workable resolution or alignment existed here, or was stepping back and holding firm the right move—and which specific written cues led you there?`
```

---

## 5. Complete, Unabridged Executable Code & Schemas

### 5.1 Complete `case_ops.py` Turn-Plan Validation, Fact Listing & Earned Fact Unlocking
Verbatim from `user:unconventional-case-engine/scripts/case_ops.py`:

```python
VALID_INTERVIEWER_MOVES = (
    "lint-fail",
    "lint-pass",
    "mechanism-press",
    "math-audit",
    "second-order",
    "twist-collision",
    "stress-test",
    "repair",
    "final-call",
)
ROTATION_GUARDED_MOVES = ("mechanism-press", "math-audit", "second-order")
UNLOCK_ALLOWED_PHASES = ("INQUIRY", "CURVEBALL_PIVOT")


def validate_turn_plan(plan, prior_plan):
    if not isinstance(plan, dict):
        return "last_turn_plan must be an object or null"
    for k in ("turn", "target_ledger_id", "interviewer_move", "target_failure_mode", "anti_dodge_lock"):
        if k not in plan:
            return f"last_turn_plan missing key '{k}'"
    if not is_strict_int(plan["turn"]) or plan["turn"] < 1:
        return "last_turn_plan.turn must be an integer >= 1"
    for str_k in ("target_ledger_id", "target_failure_mode", "anti_dodge_lock"):
        if not non_empty_str(plan[str_k]):
            return f"last_turn_plan.{str_k} must be a non-empty string"
    move = plan["interviewer_move"]
    if move not in VALID_INTERVIEWER_MOVES:
        return (
            f"last_turn_plan.interviewer_move '{move}' invalid; "
            f"allowed: {', '.join(VALID_INTERVIEWER_MOVES)}"
        )
    if isinstance(prior_plan, dict):
        prior_move = prior_plan.get("interviewer_move")
        if prior_move in ROTATION_GUARDED_MOVES and move in ROTATION_GUARDED_MOVES and prior_move == move:
            return (
                f"last_turn_plan.interviewer_move cannot repeat '{move}' on consecutive turns; "
                "rotate moves"
            )
    return None


def cmd_list_facts(args):
    case_path, sealed_path = scope_paths(args.scope)
    if not os.path.exists(case_path):
        print(f"LIST_DENIED: no active case in scope={args.scope}", file=sys.stderr)
        sys.exit(1)
    state = load_json(case_path)
    sealed = read_sealed(sealed_path)
    revealed = set(state.get("revealed_fact_ids", []))
    out = []
    for f_item in sealed["fact_sheet"]["facts"]:
        out.append(
            {
                "id": f_item["id"],
                "branch_key": f_item["branch_key"],
                "summary_label": f_item["summary_label"],
                "unlock_trigger": f_item["unlock_trigger"],
                "is_decoy": bool(f_item.get("is_decoy", False)),
                "revealed": f_item["id"] in revealed,
            }
        )

    has_twist = bool(state.get("has_twist", True))
    if has_twist:
        twist = sealed["fact_sheet"]["twist"]
        twist_or_stress = {
            "kind": "twist",
            "triggered": bool(state.get("twist_triggered")),
            "trigger_condition": twist["trigger_condition"],
        }
    else:
        stress = sealed["fact_sheet"]["execution_stress_test"]
        twist_or_stress = {
            "kind": "execution_stress_test",
            "trigger_condition": stress["trigger_condition"],
            "focus_constraint": stress["focus_constraint"],
        }
        if state.get("phase") not in ("PROMPT_DELIVERED", "STRUCTURE_LINT"):
            twist_or_stress["content"] = stress["content"]

    print(
        json.dumps(
            {
                "facts": out,
                "world_boundaries": sealed["fact_sheet"]["world_boundaries"],
                "has_twist": has_twist,
                "twist_or_stress": twist_or_stress,
            },
            indent=2,
            ensure_ascii=False,
        )
    )


def cmd_unlock_fact(args):
    case_path, sealed_path = scope_paths(args.scope)
    if not os.path.exists(case_path):
        print(f"UNLOCK_DENIED: no active case in scope={args.scope}", file=sys.stderr)
        sys.exit(1)
    state = load_json(case_path)
    if state.get("phase") not in UNLOCK_ALLOWED_PHASES:
        print(
            f"UNLOCK_DENIED: Cannot unlock facts while phase is {state.get('phase')}. "
            f"Allowed phases: {', '.join(UNLOCK_ALLOWED_PHASES)}.",
            file=sys.stderr,
        )
        sys.exit(1)

    sealed = read_sealed(sealed_path)
    target = None
    for f_item in sealed["fact_sheet"]["facts"]:
        if f_item["id"] == args.id:
            target = f_item
            break
    if target is None:
        print(f"UNLOCK_DENIED: Unknown fact id '{args.id}'", file=sys.stderr)
        sys.exit(1)

    revealed = state.get("revealed_fact_ids", [])
    unrevealed = state.get("unrevealed_fact_ids", [])
    if args.id not in revealed:
        revealed.append(args.id)
    if args.id in unrevealed:
        unrevealed.remove(args.id)
    state["revealed_fact_ids"] = revealed
    state["unrevealed_fact_ids"] = unrevealed
    atomic_write_json(case_path, state)
    print(json.dumps({"status": "UNLOCKED", "fact": target}, indent=2, ensure_ascii=False))
```

### 5.2 Complete `lab_kernel.py` Budgeted Item Listing & Unlock (`cmd_list_items`, `cmd_unlock_item`)
Verbatim from `user:model-lab/scripts/lab_kernel.py`:

```python
def cmd_list_items(args):
    state_path, sealed_path = scope_paths(args.scope)
    if not os.path.exists(state_path):
        fail(f"LIST_DENIED: no active session in scope={args.scope}")
    state = load_json(state_path)
    sealed = read_sealed(sealed_path)
    revealed = set(state.get("revealed_item_ids", []))
    out = []
    for it in sealed.get("items", []):
        out.append(
            {
                "id": it.get("id"),
                "label": it.get("label", ""),
                "unlock_trigger": it.get("unlock_trigger", ""),
                "cost": int(it.get("cost", 1)),
                "revealed": it.get("id") in revealed,
            }
        )
    print(json.dumps({"items": out, "has_shock": bool(sealed.get("shock_test"))}, indent=2, ensure_ascii=False))


def cmd_unlock_item(args):
    state_path, sealed_path = scope_paths(args.scope)
    if not os.path.exists(state_path):
        fail(f"UNLOCK_DENIED: no active session in scope={args.scope}")
    state = load_json(state_path)
    if state["phase"] not in ("ACTIVE_INQUIRY", "SHOCK_OR_REBUILD"):
        fail(f"UNLOCK_DENIED: cannot unlock items during phase={state['phase']}")
    if len(state["commitment_ledger"]) < 1:
        fail("UNLOCK_DENIED: log at least 1 learner commitment before unlocking sealed items")

    sealed = read_sealed(sealed_path)
    target = next((it for it in sealed.get("items", []) if it.get("id") == args.id), None)
    if target is None:
        fail(f"UNLOCK_DENIED: unknown item id '{args.id}'")

    cost = parse_nonneg_int(target.get("cost", 1), "cost", "UNLOCK")
    if args.id not in state["revealed_item_ids"]:
        if state["budget_remaining"] - cost < 0:
            fail(f"UNLOCK_DENIED: insufficient budget (need {cost}, have {state['budget_remaining']})")
        state["budget_remaining"] -= cost
        state["revealed_item_ids"].append(args.id)
        if args.id in state["unrevealed_item_ids"]:
            state["unrevealed_item_ids"].remove(args.id)
        atomic_write_json(state_path, state)
    print(json.dumps({"status": "UNLOCKED", "budget_remaining": state["budget_remaining"], "item": target}, indent=2, ensure_ascii=False))
```

### 5.3 Complete `armory_manager.py` Gated Clue Delivery (`cmd_clue`)
Verbatim from `user:krishna-puzzle-armory/scripts/armory_manager.py`:

```python
def cmd_clue(args):
    db = load_db()
    target = next((p for p in db if p["id"].upper() == args.id.strip().upper()), None)
    if not target:
        print(f"ERROR: Puzzle ID '{args.id}' not found.")
        sys.exit(1)
    clues = target.get("socratic_clues", [])
    lvl = args.level
    if lvl < 1 or lvl > len(clues):
        print(f"ERROR: Clue level must be between 1 and {len(clues)}.")
        sys.exit(1)
    print(f"=== [{target['id']}] {target['title']} - SOCRATIC CLUE {lvl} OF {len(clues)} ===")
    print(clues[lvl - 1])
    print("\n[HARD GATE: Demand Vibhor's concrete answer to this active question before unlocking the next clue or confirming the solution.]")
```

### 5.4 Canonical `step` Stdin JSON Schema (`lab_kernel.py`)
```json
{
  "phase": "ACTIVE_INQUIRY",
  "move": "discriminating-test-audit",
  "turn_plan": {
    "target_failure_mode": "Learner requested a background sensor log that survives both Hypothesis A and Hypothesis B.",
    "anti_dodge_lock": "Require learner to state which exact reading kills Hypothesis A while leaving Hypothesis B alive before unlocking P3.",
    "why_not_hint": "Learner must derive the discriminating test themselves; zero mention of the pressure-drop anomaly."
  },
  "question": "You asked to check \"the intake temperature log\"—what specific reading in that log would kill your valve-jam theory while keeping your pump-cavitation theory alive?",
  "open_tensions": ["Unverified discriminating criterion for P3"]
}
```

---

## 6. Antigravity IDE Implementation & Integration Blueprint

### 6.1 Unified Question Generation Pipeline
```mermaid
flowchart TD
    A["Learner Prior Turn + State JSON"] --> B["Pre-Turn Silent Critic (turn_plan)<br/>target_failure_mode + anti_dodge_lock + why_not_hint"]
    B --> C{"Move Selection & Rotation Check"}
    C -->|Move == last_active_move| B
    C -->|Valid rotated or exempt move| D["Verbatim Anchor Extraction<br/>(Quote literal substring from prior turn / ledger)"]
    D --> E{"Stall / Impasse?"}
    E -->|No| F["Single-Strike Generator<br/>(<=140w, 1 cognitive op, <=1 '?')"]
    E -->|Yes, repair_count < 2| G["5-Rung Ladder / Impasse Hint<br/>(Name fixed variable only; require re-derivation)"]
    E -->|Yes, post-unseal| H["Anti-Leakage Micro-Repair<br/>(<=15w broken invariant; zero mechanism echo)"]
    F --> I["Pre-Emit Linter<br/>(Word count, '?' count, no verdict adjectives, no pre-computed math)"]
    G --> I
    H --> I
    I --> J["Commit State (step / update-state) & Emit Question"]
```

### 6.2 Automated Anti-Leakage & Quality Linter Checks (To Implement in IDE)
1. **Word Ceiling & Question-Mark Count:** Assert `word_count <= 140` and `question.count("?") <= 1` on all Single-Strike active probes.
2. **Verbatim Substring Check:** Assert at least one quoted substring (`"..."`) in the generated probe appears case-insensitively in the learner's prior turn or `commitment_ledger`.
3. **Banned Verdict-Telegraphing Adjectives:** Reject outputs containing `unforeseeable`, `fatal`, `shortsighted`, `inevitable`, `naively`, or `obviously` during shock/raw-fact turns.
4. **Post-Unseal Leakage Guard:** During `MICRO_REPAIR`, verify the emitted prompt shares zero multi-word n-grams (`>= 4` words) with `sealed_payload.hidden_mechanism`, `canonical_solution.committed_call`, or `isomorphic_twin`.
5. **Phase 3.5 `win_mode` Branch Test:** Verify relational games (`G01, G02, G07, G08, G10, G11`) never emit the substring `"ZOPA"` or `"deal"` in Question 2.
