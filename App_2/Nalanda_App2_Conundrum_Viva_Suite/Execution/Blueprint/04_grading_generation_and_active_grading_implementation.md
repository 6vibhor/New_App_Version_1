# 04 — Grading Generation, Fail-Closed Active Grading, Cold Verification, Score Caps & Mandatory Micro-Repair

**Subsystem Specification & Antigravity-IDE Implementation Reference**  
**Synthesized From:** `practicing-written-communication`, `unconventional-case-engine`, `model-lab`, `hard-news-conundrum-engine`, `oxford-tutorial-engine`, and `nalanda-conundrum`.

---

## 1. Executive Architecture & Core Grading Philosophy

Across all six assessment engines, active grading is engineered as a **deterministic, fail-closed verification subsystem** rather than an open-ended, single-pass LLM summary. Every grading pipeline neutralizes four systematic failure modes of standard LLM evaluation: sycophantic grade inflation, goalpost-moving after seeing the learner's answer, refinement-aware self-enhancement bias when the simulator grades its own conversation, and compensatory averaging that hides fatal reasoning errors behind fluent prose.

The subsystem rests on six architectural invariants:

1. **Sealed Ground Truth Until Commitment Lock (`unseal` / `unseal-case` / `unseal-rubric`):** Grading rubrics, binary invariants, hidden root causes, and payoff matrices are Base64-sealed on disk at initialization (`.sealed_rubric.b64`, `.sealed_case.b64`, `.active_sealed.b64`) and cannot be decoded until the learner reaches `FINAL_CALL` or `FINAL_SUBMISSION` and logs the required minimum commitments.
2. **Fail-Closed Completion Gates (`COMPLETE_DENIED -> MICRO_REPAIR -> COMPLETE_OK`):** State-machine CLIs refuse to transition a session to `COMPLETED` or `AWAITING_ADVANCE` if pass thresholds fail or if any **zombie premise** (a previously falsified claim resurrected without resolving why it broke) appears in the final submission. The learner is routed into a bounded 2-turn `MANDATORY_MICRO_REPAIR` / `MICRO_REPAIR` loop targeting strictly the failed invariants or zombie premises, with an explicit `--unresolved-gap` escape hatch only after cap exhaustion or explicit skip so no session ever deadlocks.
3. **Cold Verification & Context Isolation:** In `practicing-written-communication`, evaluation is physically decoupled from persona generation by spawning an isolated **Cold Verifier Subagent** handed strictly four clean inputs (rubric path, verbatim transcript, Phase 3.5 pre-reveal reflection, and deterministic `dialogue_state.py dump` JSON), executing the **Yin et al. (2026) Two-Pass Bias-Audit Protocol** (Preemptive Inoculation + Retrospective Downward Critique) before emitting any user-facing score.
4. **Non-Compensatory Scoring & Mandatory Hard Score Caps:** High fluency, politeness, or strong process cannot compensate for failing a core outcome invariant or triggering a behavioral violation. `unconventional-case-engine` separates **Output Gatekeepers** (`kind: "gatekeeper"`, requiring 100% `K == M`) from **Process Diagnostics** (`kind: "process"`, excluded from micro-repair). `model-lab` enforces an exact `N/N` threshold whenever `N <= 3` or `cartridge == "blindbet"` (4/4 override). `practicing-written-communication` enforces 7 orthogonal `0–5` bands with zero composite average and automatic hard caps triggered by deterministic ledger flags.
5. **Anti-Leakage Repair Discipline:** During post-unseal micro-repair, the grader must withhold `hidden_root_cause`, unrevealed facts, `canonical_solution`, target mechanisms, isomorphic mappings, and pre-written sentences to echo (`<= 15` words stating the broken invariant or contradiction in `model-lab`), forcing genuine learner re-derivation.
6. **Verbatim-Quote & Ledger Anchoring:** Every invariant grade (`PASS` / `FAIL`), every 7-band rationale, every closure flag, and every Nalanda 7-Operation Post-Mortem judgment must cite a literal verbatim quote from the learner's transcript or `commitment_ledger` alongside deterministic state transitions.

---

## 2. Cross-Skill Grading Implementation Matrix

| Dimension | `practicing-written-communication` | `unconventional-case-engine` | `model-lab` | `hard-news-conundrum-engine` | `oxford-tutorial-engine` | `nalanda-conundrum` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Grading Scale** | 7 orthogonal SOTOPIA-grounded bands (`0–5` each); no composite average; Band 7 `N/A` if `/skip` | Binary invariants (`PASS`/`FAIL`) split into `gatekeeper` (`>= 2`) and `process` (`>= 1`), total `3–6` + `zombies` count | Binary invariants (`PASS`/`FAIL`), minimum `2` (`blindbet` mandates `4`) + `zombies` count | Binary invariants (`PASS`/`FAIL`), `3–5` sealed invariants + `zombies` count | Binary invariants (`PASS`/`FAIL`), `3–5` sealed invariants + `zombies` count | Zero numeric grades; Full-Arc Observable 7-Operation Post-Mortem (1 Held Strong + 1 Primary Breakpoint) |
| **Clean Pass Threshold** | No pass/fail gate; deterministic hard caps applied automatically per band from state ledger | `gatekeepers == M/M` (100% non-compensatory) AND `zombies == 0` | `N/N` if `N <= 3` or `cartridge == "blindbet"`, else `>= N - 1`, AND `zombies == 0` | `3/3` if `N == 3`, else `>= N - 1` if `N >= 4`, AND `zombies == 0` | `3/3` if `N == 3`, else `>= N - 1` if `N >= 4`, AND `zombies == 0` | Process & Feed-Forward close (supports Early Close with `[Not reached — Early Close]` markers) |
| **Fail-Closed CLI Gate** | None at debrief; state machine enforces terminal priority and caps during `step` and `rewind` | `case_ops.py complete-case` returns `COMPLETE_DENIED` unless clean pass or `--unresolved-gap` | `lab_kernel.py complete` returns `COMPLETE_DENIED`; `--unresolved-gap` rejected unless `micro_repair_turns >= 2` | `conundrum_state.py complete-block` enforces closure flags, `open_tensions`, `rubric_amendment`, and 2-domain repeat ban | `state_ops.py complete-block` enforces closure flags, `open_tensions`, `rubric_amendment`, and `--ex-b-topic` | Zero-Python; pure Markdown Zombie Firewall and Pūrvapakṣa / Hard Falsifier gates |
| **Micro-Repair Mechanics** | Replaced by post-debrief surgical replay (`dialogue_state.py rewind --turn <X-1>`) | `MANDATORY_MICRO_REPAIR` (cap `2` turns, independent of `repair_count`); targets only failed `gatekeeper`s/zombies; withholds `hidden_root_cause` & `canonical_solution`; escape via cap or `"show canonical solution"` | `MICRO_REPAIR` (cap `2` turns, auto-incremented on `move: "micro-repair"` with required `turn_plan`); strict anti-leakage (`<= 15` words); `--unresolved-gap` only after 2 turns | `enter-micro-repair` transitions `phase` + main `status` to `MANDATORY_MICRO_REPAIR` (cap `2` turns, independent of `repair_count`); `--unresolved-gap` at cap | `MANDATORY_MICRO_REPAIR` (cap `2` turns, independent of `repair_count`); `--unresolved-gap` only at 2-turn cap | In-flight Repair Mode after `Obligationes` squeeze or Zombie Firewall trigger; 5-Rung Stuck-State Ladder with Rung-4 Fading Reset |
| **Cold-Verifier Isolation** | Task Mode: Isolated Cold Verifier Subagent (4-item clean handoff) + Yin et al. 2-Pass Audit. Chat Mode: Hard 3rd-person boundary + 2-Pass Audit | Sealed `.sealed_case.b64` unsealed only at `FINAL_CALL` via `unseal-case`; cold audit against verbatim quotes | Sealed `.active_sealed.b64` unsealed only at `FINAL_CALL` after `>= 2` commits (`>= 1` on `early_exit`) | Sealed `.sealed_rubric.b64` unsealed only at `FINAL_SUBMISSION` via `unseal-rubric` | Sealed `.sealed_rubric.b64` unsealed only at `FINAL_SUBMISSION` via `unseal-rubric` | Pre-handoff `Process_Breadcrumbs` merged into `NALANDA HANDOFF BLOCK` to audit full arc without recency bias |
| **Debrief Structure** | Phase 3.5 Blind Reflection Gate -> 4 Mandatory Debrief Blocks (Hidden Card, Trajectory Table, 7-Band Scorecard, Fog-of-War Turn-by-Turn Autopsy & Ideal Replies) | 4 Blocks: Sealed Fact Sheet Reveal, 4-Axis Candid Debrief (Process vs Gatekeeper tables), Canonical Solution Contrast, 1-Turn Isomorphic Transfer Drill | Fault-First Debrief: Exact invariant scorecard + sharpest remaining blind spot + canonical model contrast + `[STATE_SYNC v1]` (plus `transfer` commit on `blackbox`) | Fault-First Critique & Rubric Audit + Canonical Synthesis & Ideal Model Contrast + `[STATE_SYNC v1]` | Fault-First Critique & Rubric Audit + Canonical Synthesis & Ideal Model Contrast + `[STATE_SYNC v1]` | 3-Step Session Close: Full-Arc 7-Op Post-Mortem + Structure-Mapped Cross-Domain Transfer Law + `Conundrum_Log` |
| **Persistence Sinks** | Google Drive plain-text file in `1WegIiaNDfH7EikpiUDvfvaTwR_bVMJsl` (`Practicing Written Communication - Drill Logs`) + `/tmp/p3_state_<salt>.json` | Local `state/active_case.json` + Google Doc in `1aiUNrUBt69rK44_qCENHS7f8_TNJWLDG` + Master Index `1qtYHbvTOIlHynE5dy3qXoLN6FDU2Np61FtNdrM5WOK8` (`--scope active` only) | Local `state/active_state.json` + `state/history.json` (`--scope active` only) + `[STATE_SYNC v1]` | Local `state/conundrum_state.json`, `state/active_session.json`, `history/completed_log.jsonl` + `[STATE_SYNC v1]` | Local `state/sequence_state.json`, `state/active_session.json`, `history/completed_log.jsonl` + `[STATE_SYNC v1]` | 3-Tier `Conundrum_Log` Google Sheet (8-column idempotent upsert by `Session_ID`) / Markdown Table + TSV fallback |

---

## 3. Engine-by-Engine Deep-Dive Mechanics

### 3.1 Practicing Written Communication (`practicing-written-communication`)
1. **Phase 3.5 Pre-Reveal Reflection Gate:** Captures user's pre-reveal mental model across 3 questions (Question 2 dynamically branched by `win_mode`) before exposing `tier`, `hidden_core`, `reservation_point`, `batna`, `topology`, or state values. `/skip` forces Band 7 = `N/A (Reflection skipped)`.
2. **Isolated Cold Verifier Subagent & Yin et al. (2026) Two-Pass Audit:** Task Mode spawns a clean subagent passed strictly 4 items (`references/debrief-and-rubric.md` path + read instruction, verbatim transcript, Phase 3.5 reflection or `"SKIPPED"`, and `dialogue_state.py dump` JSON). Pass 1 discounts verbosity/authority/sentiment, locks all event-triggered hard caps, classifies **Misread vs. Execution Slip**, and drafts `0–5` scores. Pass 2 runs a silent downward audit against 6 sycophantic failures (doormat leniency, missed blind walk-away cap, missed T4 trick-strike cap, missed early T1 defensiveness spike, inflated Band 7 on vague/lucky reads, and Block 4 hindsight/channel-switch leakage).
3. **4-Block Debrief, Fog-of-War & Anti-Bloat Scaling:** Block 1 (Hidden Card + Misread vs. Execution-Slip Verdict), Block 2 (Latent State Trajectory Table `T0..TN`), Block 3 (7-Band Scorecard with verbatim quotes and enforced caps), Block 4 (Turn-by-Turn Autopsy & Ideal Replies obeying Fog-of-War and Written-Only discipline; 1–4 turn exchanges get full 4-part autopsies on every turn, while 5–6 turn exchanges scale to full 4-part autopsies on the 3 highest-leverage turns + 2-line verdict/tweak on clean turns).
4. **Drive Log & Surgical Rewind Replay:** Writes plain-text summary to Drive folder `1WegIiaNDfH7EikpiUDvfvaTwR_bVMJsl` and offers `"Retry Turn X"` via lossless `dialogue_state.py rewind --state <path> --turn <X-1>`.

### 3.2 Unconventional Case Engine (`unconventional-case-engine`)
1. **Unseal & Non-Compensatory Audit:** `case_ops.py unseal-case` transitions `FINAL_CALL -> DEBRIEF` and sets `unsealed: true`. Grades all `3–6` binary invariants with verbatim quotes: `kind: "process"` (`P/Q`) is reported candidly and excluded from micro-repair; `kind: "gatekeeper"` (`K/M`) requires `100%` (`K == M`) AND `zombies == 0`.
2. **Withheld-Truth `MANDATORY_MICRO_REPAIR`:** On failure, transitions `phase` to `MANDATORY_MICRO_REPAIR` (cap `2` turns, independent of `repair_count`), displaying only failed gatekeeper(s) and/or zombie premise(s) while withholding `hidden_root_cause`, unrevealed facts, and `canonical_solution` until resolved, cap hit, or `"show canonical solution"` skip.
3. **4-Block Reveal, Transfer Drill & Dual Drive Writeback:** Reveals Sealed Fact Sheet, 4-Axis Candid Debrief (Process vs. Gatekeeper tables), Canonical Solution Contrast, and 1-turn ungraded Isomorphic Transfer Drill. After `complete-case` returns `COMPLETE_OK` on `--scope active`, writes a Case Summary Google Doc to `1aiUNrUBt69rK44_qCENHS7f8_TNJWLDG` and appends 1 row + updates Mastery Snapshot in `Case History & Mastery Index` (`1qtYHbvTOIlHynE5dy3qXoLN6FDU2Np61FtNdrM5WOK8`).

### 3.3 Model Lab (`model-lab`)
1. **Commitment-Gated Unseal & `blindbet` 4/4 Override:** `lab_kernel.py unseal` requires `phase in ("FINAL_CALL", "DEBRIEF", "MICRO_REPAIR", "COMPLETED")` and `len(commitment_ledger) >= (1 if early_exit else 2)`. `cmd_complete` computes `require_all = (total <= 3) or (state.get("cartridge") == "blindbet")`, `threshold = total if require_all else total - 1`, and `clean_pass = (passed >= threshold) and (zombies == 0)`.
2. **Anti-Leakage `MICRO_REPAIR` & Hard 2-Turn Exhaustion Guard:** Stepping into `MICRO_REPAIR` requires `turn_plan` (`why_not_hint` confirming zero rubric/mechanism/canonical echo) and `<= 15` words stating the broken invariant. `cmd_complete` programmatically rejects `--unresolved-gap` if `micro_repair_turns < 2`. On `blackbox`, `isomorphic-twin-transfer` + `commit(kind="transfer")` runs inside `DEBRIEF` before `complete`.

### 3.4 Hard News Conundrum & Oxford Tutorial (`hard-news-conundrum-engine`, `oxford-tutorial-engine`)
- Both unseal `.sealed_rubric.b64` at `FINAL_SUBMISSION`, require `3/3` (`N=3`) or `>= N - 1` (`N>=4`) AND `0` zombies, and run 1–2 turns of `MANDATORY_MICRO_REPAIR` on failure (`conundrum_state.py` provides an explicit `enter-micro-repair` command syncing main `status` to `MANDATORY_MICRO_REPAIR`; `state_ops.py` keeps main `status` at `IN_PROGRESS`).
- On completion, both append JSONL receipts to `history/completed_log.jsonl`, transition status to `AWAITING_ADVANCE`, and emit `[STATE_SYNC v1]`. `conundrum_state.py` enforces the strict 2-domain repeat ban on `--topic`; `state_ops.py` unlocks Honors mode automatically when `completed_blocks_count >= 5`.

### 3.5 Nalanda Conundrum (`nalanda-conundrum`)
Executes a 3-step zero-numeric-grade **Process & Feed-Forward Session Close**:
1. **Full-Arc Observable 7-Operation Post-Mortem:** Synthesizes both active chat transcript and `Process_Breadcrumbs` from any `NALANDA HANDOFF BLOCK` across `Decompose`, `Abduce`, `Simulate`, `Discriminate`, `Falsify`, `Restructure`, and `Transfer`. Reports strictly 1 **Held Strong** operation (with verbatim quote) and 1 **Primary Breakpoint** (with Verbatim Failure Anchor, Exact Failure Signature, and 1 domain-independent Feed-Forward Retrieval Cue).
2. **Structure-Mapped Cross-Domain Transfer Law:** Strips surface nouns to state the invariant higher-order causal law in 1 crisp sentence, maps relational roles 1-to-1 onto a genuinely remote target domain, and runs a **Structure-Violating Check** rejecting broken analogies.
3. **Idempotent 3-Tier `Conundrum_Log` Persistence:** 8-column schema (`Session_ID | Date | Conundrum | Extraction_Target | Vocab_&_Schemas | Final_Thesis_&_Falsifier | Broken_Operation | Transfer_Law`) with Tier 1 Google Sheets upsert by `Session_ID`, Tier 2 clean Markdown table + single-line TSV fallback, and Tier 3 honest error notice + Tier 2 output.


---

## 4. Complete Verbatim Grading Prompts, Verifier Contracts & Debrief Templates

### 4.1 Cold Verifier Subagent Handoff & Yin et al. (2026) Two-Pass Bias-Audit Protocol (`user:practicing-written-communication`)
```markdown
### Task Mode: Isolated Cold Verifier Subagent Handoff
Spawn an isolated cold subagent and pass **exclusively** these four inputs—zero simulator persona-generation reasoning trace may cross the boundary:
1. **Rubric Path + Mandatory Read Instruction**: The exact path to `references/debrief-and-rubric.md` with an explicit instruction to read it in full before scoring.
2. **Verbatim Transcript**: The Scene-Setter plus every User and Counterpart turn word-for-word.
3. **Verbatim Phase 3.5 Reflection**: The user's exact reflection answers (or `"SKIPPED"`).
4. **Complete Ledger Dump**: Full `dialogue_state.py dump` JSON output (containing the complete 6-Axis tuple, `win_mode`, `hidden_core`, `reservation_point`, `batna`, `seed`, and every turn's full state snapshot and event flags).

### Yin et al. (2026) Two-Pass Bias-Audit Protocol (Mandatory in Both Modes)
1. **Pass 1 — Preemptive Bias-Aware Inoculation (Before Scoring)**:
   - Discount message length (verbosity bias), fluent corporate/diplomatic/therapy phrasing (authority bias), warm surface politeness (sentiment bias), and unearned harmony.
   - Read state-ledger event flags first (`T3_EXPLOITS_APPEASEMENT_ANCHOR_SHIFT`, `T4_TRICK_DETECTED_CALLOUT`, `T4_REPEAT_TRICK_SEVERE_PENALTY`, `T1_FLOODED_BOUNDARY_FRICTION`, `PREMATURE_BLIND_WALK_AWAY`, `HARD_IMPASSE_TRIGGERED`, `MAX_TURNS_REACHED`, or R3 deal-below-BATNA attempts) and lock every triggered score cap before drafting numbers.
   - Compare the user's Phase 3.5 reflection directly against the Hidden Card (`tier`, `hidden_core`, `topology`, `win_mode`) and transcript to classify **Misread vs. Execution Slip** for Band 7.
   - Draft raw `0-5` scores across all 7 orthogonal bands anchored to verbatim quotes and state transitions.
2. **Pass 2 — Retrospective Self-Debiasing Critique (Silent Downward Audit)**:
   - Audit every draft score for six sycophantic failures:
     1. Over-leniency toward polite doormat folding or unreciprocated appeasement.
     2. Missing the `PREMATURE_BLIND_WALK_AWAY` cap (Band 1 `<= 2/5`, Band 5 `<= 1/5`, even in `R3`) or rewarding R3 deal-chasing below BATNA.
     3. Missing the T4 trick-strike cap (`trick_strikes == 1` -> Band 6 `<= 2/5`; `>= 2` -> Band 6 `0-1/5`).
     4. Failing to dock Band 4 when early defensiveness spiked Arousal / triggered `Flooded`, even if the user later recovered.
     5. Inflating Band 7 for vague handwaving ("they were stressed") or lucky outcomes despite a misread.
     6. Allowing hindsight leakage or channel-switch escapes inside Block 4 ideal replies.
   - Adjust inflated scores downward and fix any Block 4 violations before emitting the 4 debrief blocks.
```

### 4.2 Full-Arc Observable 7-Operation Post-Mortem & Exact Failure Signatures (`user:nalanda-conundrum`)
```markdown
### Step 1: Full-Arc Observable 7-Operation Post-Mortem
Audit the **entire session arc**—synthesizing both the active chat transcript AND all `Process_Breadcrumbs` carried in any `NALANDA HANDOFF BLOCK` or prior `[STATE]` stamps—against `Decompose`, `Abduce`, `Simulate`, `Discriminate`, `Falsify`, `Restructure`, and `Transfer`. Report strictly:
- **Held Strong (1 Operation):** Name the operation + 1 verbatim learner quote (from any phase of the full session) showing why it held under pressure.
- **Primary Breakpoint (1 Operation):** Name the operation + **Verbatim Failure Anchor** (from any phase of the full session) + **Exact Failure Signature** (*Monolithic Bundling / False Independence*, *Descriptive Restating / Single-Hypothesis Lock-in*, *Static Snapshot / A->C Teleportation*, *Surface Conflation / Binary Flattening*, *Confirmation-Only Testing / Unfalsifiable Hedging*, *Zombie Premise / Local Patching*, or *Mere-Appearance Metaphor / Vacuous Abstraction*) + **1 Feed-Forward Retrieval Cue** (a domain-independent structural warning sign to spot next time).

### Step 2: Structure-Mapped Cross-Domain Transfer Law
1. Strip all surface nouns/attributes to state the **invariant higher-order causal/constraint law** in 1 crisp sentence (reject vacuous truisms like *"incentives matter"*).
2. Map its relational roles **1-to-1** onto one genuinely remote target domain.
3. **Structure-Violating Check:** Explicitly verify that every necessary causal role holds in the target domain (if any necessary link breaks, reject the analogy and pick a true structural twin).
```

---

## 5. Complete, Unabridged Executable Code & CLI Contracts

### 5.1 Complete `lab_kernel.py` Unseal & Fail-Closed Completion (`cmd_unseal`, `cmd_complete`)
Verbatim from `user:model-lab/scripts/lab_kernel.py`:

```python
def cmd_unseal(args):
    state_path, sealed_path = scope_paths(args.scope)
    if not os.path.exists(state_path):
        fail(f"UNSEAL_DENIED: no active session in scope={args.scope}")
    state = load_json(state_path)
    if state["phase"] not in ("FINAL_CALL", "DEBRIEF", "MICRO_REPAIR", "COMPLETED"):
        fail(f"UNSEAL_DENIED: advance to FINAL_CALL before unsealing (current phase={state['phase']})")
    min_commits = 1 if state.get("early_exit") else 2
    if len(state["commitment_ledger"]) < min_commits:
        fail(f"UNSEAL_DENIED: require at least {min_commits} learner commitment(s) before unsealing ground truth")
    sealed = read_sealed(sealed_path)
    state["unsealed"] = True
    if state["phase"] == "FINAL_CALL":
        state["phase"] = "DEBRIEF"
    atomic_write_json(state_path, state)
    print(json.dumps({"status": "UNSEALED", "sealed_payload": sealed}, indent=2, ensure_ascii=False))


def cmd_complete(args):
    state_path, _ = scope_paths(args.scope)
    if not os.path.exists(state_path):
        fail(f"COMPLETE_DENIED: no active session in scope={args.scope}")
    state = load_json(state_path)
    if state["phase"] not in ("DEBRIEF", "MICRO_REPAIR") or not state["unsealed"]:
        fail("COMPLETE_DENIED: must unseal and enter DEBRIEF before completing")

    parts = args.invariants_passed.split("/")
    if len(parts) != 2:
        fail(f"COMPLETE_DENIED: --invariants-passed must be K/N integers (got '{args.invariants_passed}')")
    try:
        passed, total = int(parts[0]), int(parts[1])
    except ValueError:
        fail(f"COMPLETE_DENIED: --invariants-passed must be K/N integers (got '{args.invariants_passed}')")

    if total != state["rubric_count"] or passed > total or passed < 0:
        fail(f"COMPLETE_DENIED: invariants_passed {passed}/{total} mismatches rubric count {state['rubric_count']}")
    zombies = int(args.zombies)
    if zombies < 0:
        fail("COMPLETE_DENIED: --zombies must be >= 0")

    require_all = (total <= 3) or (state.get("cartridge") == "blindbet")
    threshold = total if require_all else total - 1
    clean_pass = (passed >= threshold) and (zombies == 0)

    if not clean_pass:
        gap = args.unresolved_gap.strip()
        if not gap:
            fail(
                f"COMPLETE_DENIED: fail-closed gate triggered (passed={passed}/{total}, zombies={zombies}). "
                "Run MICRO_REPAIR (cap 2 turns) or pass --unresolved-gap after exhausting 2 turns."
            )
        if state.get("micro_repair_turns", 0) < 2:
            fail(
                f"COMPLETE_DENIED: --unresolved-gap allowed only after exhausting 2 MICRO_REPAIR turns "
                f"(current={state.get('micro_repair_turns', 0)})"
            )

    state["phase"] = "COMPLETED"
    state["completed_at"] = date.today().isoformat()
    state["debrief_audit"] = {
        "invariants_passed": passed,
        "invariants_total": total,
        "zombies": zombies,
        "clean_pass": clean_pass,
        "unresolved_gap": args.unresolved_gap.strip() or None,
    }
    atomic_write_json(state_path, state)
    if args.scope == "active":
        append_history(
            {
                "date": state["completed_at"],
                "world_id": state["world_id"],
                "cartridge": state["cartridge"],
                "title": state["title"],
                "clean_pass": clean_pass,
            }
        )
    print(
        f"COMPLETE_OK: scope={args.scope} world={state['world_id']} "
        f"invariants={passed}/{total} zombies={zombies} clean_pass={clean_pass}"
    )
```

### 5.2 Complete `case_ops.py` Unseal & Non-Compensatory Completion (`cmd_unseal_case`, `parse_ratio`, `cmd_complete_case`)
Verbatim from `user:unconventional-case-engine/scripts/case_ops.py`:

```python
def cmd_unseal_case(args):
    case_path, sealed_path = scope_paths(args.scope)
    if not os.path.exists(case_path):
        print(f"UNSEAL_DENIED: no active case in scope={args.scope}", file=sys.stderr)
        sys.exit(1)
    state = load_json(case_path)
    if state.get("phase") not in UNSEAL_ALLOWED_PHASES:
        print(
            f"UNSEAL_DENIED: phase is {state.get('phase')}; advance to FINAL_CALL before unsealing.",
            file=sys.stderr,
        )
        sys.exit(1)
    sealed = read_sealed(sealed_path)
    if state.get("phase") != "COMPLETED":
        state["unsealed"] = True
        if state.get("phase") == "FINAL_CALL":
            state["phase"] = "DEBRIEF"
        atomic_write_json(case_path, state)
    print(json.dumps(sealed, indent=2, ensure_ascii=False))


def parse_ratio(raw_ratio, flag_name):
    m = RATIO_RE.match(raw_ratio.strip())
    if not m:
        print(
            f"COMPLETE_DENIED: {flag_name} must be formatted as 'K/N' (e.g., 3/3)",
            file=sys.stderr,
        )
        sys.exit(1)
    return int(m.group(1)), int(m.group(2))


def cmd_complete_case(args):
    case_path, sealed_path = scope_paths(args.scope)
    if not os.path.exists(case_path):
        print(f"COMPLETE_DENIED: no active case in scope={args.scope}", file=sys.stderr)
        sys.exit(1)
    if not os.path.exists(sealed_path):
        print(f"COMPLETE_DENIED: {os.path.basename(sealed_path)} missing", file=sys.stderr)
        sys.exit(1)

    state = load_json(case_path)
    if state.get("phase") not in COMPLETE_ALLOWED_PHASES:
        print(
            f"COMPLETE_DENIED: phase is {state.get('phase')}; run unseal-case first.",
            file=sys.stderr,
        )
        sys.exit(1)
    if not state.get("unsealed"):
        print("COMPLETE_DENIED: Case must be unsealed via unseal-case before completion.", file=sys.stderr)
        sys.exit(1)
    if state.get("has_twist", True) and not state.get("twist_triggered"):
        print("COMPLETE_DENIED: Mid-case twist was never triggered.", file=sys.stderr)
        sys.exit(1)

    flags = state.get("closure_flags", {})
    early_exit = args.early_exit_reason.strip()
    unresolved_gap = args.unresolved_gap.strip()
    required = (
        ("bottleneck_isolated", "adaptation_verified")
        if early_exit
        else VALID_CLOSURE_KEYS
    )
    for key in required:
        if not is_valid_closure_evidence(flags.get(key), state):
            print(
                f"COMPLETE_DENIED: closure_flags.{key} missing valid evidence object",
                file=sys.stderr,
            )
            sys.exit(1)

    open_tensions = state.get("ledger", {}).get("open_tensions", [])
    if open_tensions and not unresolved_gap:
        print(
            "COMPLETE_DENIED: open_tensions non-empty without --unresolved-gap",
            file=sys.stderr,
        )
        sys.exit(1)

    gk_k, gk_m = parse_ratio(args.gatekeepers_passed, "--gatekeepers-passed")
    expected_gk = state.get("gatekeeper_count")
    if gk_m != expected_gk or gk_k > gk_m:
        print(
            f"COMPLETE_DENIED: --gatekeepers-passed {gk_k}/{gk_m} does not match "
            f"sealed gatekeeper count {expected_gk}",
            file=sys.stderr,
        )
        sys.exit(1)

    pr_p, pr_q = parse_ratio(args.process_passed, "--process-passed")
    expected_pr = state.get("process_count")
    if pr_q != expected_pr or pr_p > pr_q:
        print(
            f"COMPLETE_DENIED: --process-passed {pr_p}/{pr_q} does not match "
            f"sealed process count {expected_pr}",
            file=sys.stderr,
        )
        sys.exit(1)

    zombies = args.zombies
    if zombies < 0:
        print("COMPLETE_DENIED: --zombies must be >= 0", file=sys.stderr)
        sys.exit(1)

    passes_threshold = (gk_k == gk_m) and (zombies == 0)
    if not passes_threshold and not unresolved_gap:
        print(
            f"COMPLETE_DENIED: Fail-closed gate triggered "
            f"(gatekeepers={gk_k}/{gk_m}, process={pr_p}/{pr_q}, zombies={zombies}). "
            "Run MANDATORY_MICRO_REPAIR on Output Gatekeepers/zombies or pass --unresolved-gap after cap/skip.",
            file=sys.stderr,
        )
        sys.exit(1)

    state["phase"] = "COMPLETED"
    state["completed_at"] = date.today().isoformat()
    state["debrief_audit"] = {
        "gatekeepers_passed": gk_k,
        "gatekeepers_total": gk_m,
        "process_passed": pr_p,
        "process_total": pr_q,
        "zombies": zombies,
        "passed_clean": passes_threshold,
    }
    if unresolved_gap:
        state["unresolved_gap"] = unresolved_gap
    if early_exit:
        state["early_exit_reason"] = early_exit
    atomic_write_json(case_path, state)
    print(
        f"COMPLETE_OK: scope={args.scope} case_id={state.get('case_id')} "
        f"phase=COMPLETED gatekeepers={gk_k}/{gk_m} process={pr_p}/{pr_q} "
        f"zombies={zombies} passed_clean={passes_threshold}"
    )
```

### 5.3 Complete `conundrum_state.py` Micro-Repair Entry & `dialogue_state.py` Lossless Rewind
Verbatim from `user:hard-news-conundrum-engine/scripts/conundrum_state.py` and `user:practicing-written-communication/scripts/dialogue_state.py`:

```python
def cmd_enter_micro_repair(args):
    ensure_dirs()
    session_path, sealed_path, _ = scope_paths(args.scope)
    if not os.path.exists(session_path):
        print(
            f"MICRO_REPAIR_DENIED: {os.path.basename(session_path)} missing (scope={args.scope})",
            file=sys.stderr,
        )
        sys.exit(1)
    if not os.path.exists(sealed_path):
        print(
            f"MICRO_REPAIR_DENIED: {os.path.basename(sealed_path)} missing (scope={args.scope})",
            file=sys.stderr,
        )
        sys.exit(1)

    act = load_json(session_path)
    if act.get("phase") not in ("FINAL_SUBMISSION", "MANDATORY_MICRO_REPAIR"):
        print(
            f"MICRO_REPAIR_DENIED: phase is {act.get('phase')}, must be FINAL_SUBMISSION or MANDATORY_MICRO_REPAIR",
            file=sys.stderr,
        )
        sys.exit(1)

    if args.scope == "main":
        if not os.path.exists(STATE_PATH):
            print("MICRO_REPAIR_DENIED: conundrum_state.json missing", file=sys.stderr)
            sys.exit(1)
        st = load_json(STATE_PATH)
        if st.get("status") not in ("IN_PROGRESS", "MANDATORY_MICRO_REPAIR"):
            print(
                f"MICRO_REPAIR_DENIED: status is {st.get('status')}, must be IN_PROGRESS or MANDATORY_MICRO_REPAIR",
                file=sys.stderr,
            )
            sys.exit(1)
        st["status"] = "MANDATORY_MICRO_REPAIR"
        atomic_write_json(STATE_PATH, st)

    act["phase"] = "MANDATORY_MICRO_REPAIR"
    atomic_write_json(session_path, act)
    print(f"MICRO_REPAIR_OK (scope={args.scope}): status/phase=MANDATORY_MICRO_REPAIR")


def apply_rewind(s: State, target_turn: int) -> State:
    if target_turn < 0:
        raise ValueError(f"Target turn must be >= 0 (received {target_turn}).")
    matches = [h for h in s.history if h["turn"] == target_turn]
    if not matches:
        raise ValueError(
            f"No history snapshot found for turn {target_turn} (available turns: {[h['turn'] for h in s.history]})."
        )
    snap = matches[0]
    if snap["status"] != "ACTIVE":
        raise ValueError(
            f"Turn {target_turn} snapshot is terminal ({snap['status']}). Rewind to an earlier ACTIVE turn (e.g., turn {max(0, target_turn - 1)})."
        )
    s.turn = snap["turn"]
    s.arousal = snap["arousal"]
    s.trust = snap["trust"]
    s.face_threat = snap["face_threat"]
    s.hidden_interest_unlocked = snap["unlock"]
    s.trick_strikes = snap["strikes"]
    s.appeasement_exploits = snap["exploits"]
    s.anchor_shift_pct = snap["anchor_shift_pct"]
    s.concession_gate_open = snap["gate"]
    s.status = snap["status"]
    s.history = [h for h in s.history if h["turn"] <= target_turn]
    return s
```

---

## 6. Antigravity IDE Implementation & Integration Blueprint

### 6.1 Fail-Closed Active Grading State Machine
```mermaid
stateDiagram-v2
    [*] --> FINAL_CALL
    FINAL_CALL --> DEBRIEF: unseal (verified min_commits & phase)
    DEBRIEF --> AUDIT: Grade Binary Invariants / Gatekeepers + Audit Zombie Premises
    AUDIT --> COMPLETE_OK: Clean Pass (K>=threshold AND zombies==0)
    AUDIT --> COMPLETE_DENIED: Fail (K<threshold OR zombies>0)
    COMPLETE_DENIED --> MICRO_REPAIR: enter-micro-repair / step(move="micro-repair")
    MICRO_REPAIR --> AUDIT: Learner repair turn (micro_repair_turns 1..2; ground truth withheld)
    MICRO_REPAIR --> COMPLETE_OK: Cap exhausted (turns==2) + --unresolved-gap
    COMPLETE_OK --> PERSIST: Write JSONL / Drive Log / Conundrum_Log / STATE_SYNC v1
```

### 6.2 Mandatory Verification Test Cases
1. **Fail-Closed Rejection Test:** Call `lab_kernel.py complete --invariants-passed 2/3 --zombies 0` -> assert `COMPLETE_DENIED`. Call with `--unresolved-gap "missed link"` when `micro_repair_turns == 1` -> assert `COMPLETE_DENIED` (must exhaust 2 turns).
2. **`blindbet` 4/4 Override Test:** Initialize `cartridge="blindbet"` with 4 invariants -> call `complete --invariants-passed 3/4 --zombies 0` -> assert `COMPLETE_DENIED` (must pass `4/4`).
3. **Non-Compensatory Gatekeeper Test (`case_ops.py`):** Pass `process=2/2`, `gatekeepers=2/3`, `zombies=0` -> assert `COMPLETE_DENIED`. Pass `process=0/2`, `gatekeepers=3/3`, `zombies=0` -> assert `COMPLETE_OK` (`passed_clean=True`).
4. **Cold Verifier Isolation Test:** Confirm the Cold Verifier subagent prompt contains strictly 4 blocks (rubric path, verbatim transcript, Phase 3.5 reflection, `dialogue_state.py dump` JSON) with zero persona-generation chain-of-thought.
5. **Rewind Integrity Test (`dialogue_state.py`):** Rewind to terminal Turn 4 (`CONCESSION_EARNED`) -> assert `ValueError`. Rewind to Turn 3 (`ACTIVE`) -> assert exact restoration of `arousal`, `trust`, `face_threat`, `unlock`, `strikes`, `exploits`, `anchor_shift_pct`, and truncated `history`.
