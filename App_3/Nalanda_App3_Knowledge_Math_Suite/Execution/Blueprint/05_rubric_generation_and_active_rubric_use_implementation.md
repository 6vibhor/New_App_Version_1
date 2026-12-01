# 05 — Rubric Generation, Cryptographic Sealing, Valid Reframing (`rubric_amendment`), Active Unsealing & Enforcement

**Subsystem Specification & Antigravity-IDE Implementation Reference**  
**Synthesized From:** `hard-news-conundrum-engine`, `oxford-tutorial-engine`, `unconventional-case-engine`, `model-lab` (all 7 cartridges), and `practicing-written-communication`.

---

## 1. Executive Architecture & Core Rubric Engineering Principles

LLM-driven tutoring and evaluation loops suffer from four structural failure modes when rubrics are generated ad hoc at grading time: **goalpost-moving** (rewriting standards to rationalize a learner's answer), **sycophantic inflation** (averaging out a fatal flaw with fluent prose), **hindsight leakage** (grading earlier turns using hidden ground truth), and **prompt-context drift** (forgetting what was originally required across multi-turn or multi-chat sessions). The five assessment engines eliminate these failure modes through five core engineering principles:

1. **Pre-Turn-1 Upfront Generation & Base64 Sealing (Zero Goalpost-Moving):** In all four deductive/dialectical engines (`hard-news-conundrum-engine`, `oxford-tutorial-engine`, `unconventional-case-engine`, `model-lab`), the grading rubric is synthesized **before Turn 1** (at pack creation or world initialization), serialized as UTF-8 JSON, Base64-encoded, and atomically written to a hidden dotfile (`.sealed_rubric.b64`, `.sealed_case.b64`, `.active_sealed.b64`). Live session JSON stores only structural metadata (`rubric_count`, `process_count`, `gatekeeper_count`, `unsealed: false`)—never the rubric criteria text.
2. **Binary Structural Invariants (`PASS`/`FAIL`) vs. Orthogonal 0–5 Bands:** Deductive/analytical engines use binary structural invariants backed by verbatim quotes (eliminating vague partial credit on missing causal links). Interpersonal written communication (`practicing-written-communication`) uses a **7-Band Orthogonal 0–5 SOTOPIA-Grounded Rubric** with zero composite averaging and programmatic hard score caps.
3. **Non-Compensatory Gatekeepers & Zombie-Premise Audits:** `unconventional-case-engine` splits invariants into `kind: "process"` (non-blocking diagnostics) vs. `kind: "gatekeeper"` (`100%` `K == M` required). `hard-news-conundrum-engine`, `oxford-tutorial-engine`, and `model-lab` enforce `N/N` when `N <= 3` (or `cartridge == "blindbet"` in `model-lab`) and `>= N - 1` when `N >= 4`, plus `0` resurrected zombie premises.
4. **Controlled Interpretive Reframing (`rubric_amendment` / Valid Reframing Clause):** Allows at most **1** additive 1-sentence reframing note logged strictly during active inquiry/disputation (`DISPUTATIO`, `INQUIRY`, `CURVEBALL_PIVOT`) without unsealing the Base64 file and without changing invariant count `N`. Applied at unseal time strictly as an interpretive lens.
5. **Scope Isolation & `[STATE_SYNC v1]` Portability:** Every stateful engine isolates `main`/`active` rubrics from `adhoc`, `dummy`, and `parked` scopes (`.sealed_rubric.b64`, `.adhoc_rubric.b64`, `.dummy_rubric.b64`, `.parked_rubric.b64`) and bundles `rubric_b64` / `sealed_b64` safely inside zlib-compressed `[STATE_SYNC v1]` tokens for multi-chat continuity.

---

## 2. Cross-Skill Rubric Architecture Matrix

| Dimension | `hard-news-conundrum-engine` | `oxford-tutorial-engine` | `unconventional-case-engine` | `model-lab` | `practicing-written-communication` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Rubric Paradigm** | Dynamic Binary Structural Invariants (`PASS`/`FAIL`) | Dynamic Binary Structural Invariants (`PASS`/`FAIL`) | Dynamic Binary Invariants split into `kind: "process"` + `kind: "gatekeeper"` | Dynamic Binary Structural Invariants (`PASS`/`FAIL`) per cartridge | Static 7-Band Orthogonal SOTOPIA-Grounded Rubric (`0–5` per band, no composite average) |
| **Invariant Count & Code Validation Bounds** | Protocol: `3–5` (prefer `4–5`). Code (`validate_rubric_payload`): strictly `3 <= len <= 5` (list or `{"invariants": [...]}`). | Protocol: `3–5` (prefer `4–5`). Code (`cmd_seal_rubric`, `validate_rubric_b64`): validates valid JSON; count enforced by protocol. | Protocol: `5` (`INV1–2` process, `INV3–5` gatekeeper). Code (`validate_init_payload`): `3 <= len <= 6`, `process >= 1`, `gatekeeper >= 2`, unique `id`, required `axis`/`criterion`/`kind`. | Protocol: `3` (`blackbox`, `forensic`, `mirror`) or `4` (`blindbet`, `fieldcase`, `conundrum`, `oxford`). Code (`cmd_init`): `isinstance(rubric, list) and len(rubric) >= 2`. | Fixed `7` orthogonal bands (`B1–B7`); `B7` becomes `N/A (Reflection skipped)` on `/skip`. |
| **Sealing Mechanism** | Dedicated CLI `seal-rubric` reads stdin JSON -> UTF-8 Base64 -> atomic write. | Dedicated CLI `seal-rubric` reads stdin JSON -> UTF-8 Base64 -> atomic write. | Unified bundle in `init-case`: `fact_sheet` + `rubric` + metadata -> JSON -> UTF-8 Base64 -> atomic write. | Unified payload in `init`: `sealed_payload` (`rubric`, `items`, `shock_test`) -> JSON -> UTF-8 Base64 -> atomic write. | Hidden Counterpart Card + live ledger stored in `/tmp/p3_state_<salt>.json` (`dialogue_state.py`); hidden behind Phase 3.5 Spoiler Lock. |
| **Scope Isolation Files** | `state/.sealed_rubric.b64` (`main`), `state/.adhoc_rubric.b64` (`adhoc`), `state/.dummy_rubric.b64` (`dummy`). | `state/.sealed_rubric.b64` (`main`), `state/.adhoc_rubric.b64` (`adhoc`), `state/.dummy_rubric.b64` (`dummy`), `state/.parked_rubric.b64` (`parked`). | `state/.sealed_case.b64` (`active`), `state/.dummy_sealed_case.b64` (`dummy`). | `state/.active_sealed.b64` (`active`), `state/.dummy_sealed.b64` (`dummy`). | Per-drill `/tmp/p3_state_<salt>.json` (Task Mode) or silent 4-State Discrete Tracker (Chat Mode). |
| **`STATE_SYNC v1` Portability** | Yes (`main` & `adhoc`; skipped on `dummy`). Embeds `rubric_b64` in zlib+b64url token; `import-sync` re-validates `3 <= len <= 5`. | Yes (`main` & `adhoc`; skipped on `dummy`). Embeds `rubric_b64` AND `parked.rubric_b64` in zlib+b64url token; `import-sync` re-validates JSON. | No (single-chat engine; persists completed summaries to Google Drive). | Yes (`active`; skipped on `dummy`). Embeds `sealed_b64` in zlib+b64 `MODEL_LAB:<token>`. | No (single-chat drill; persists completed drill logs to Google Drive). |
| **`rubric_amendment` (Valid Reframing) Rules** | Max 1; logged in `DISPUTATIO` as `{"phase_logged": "DISPUTATIO", "reframed_tension": "..."}` + `rubric_amendment_used: true`. Validated in `cmd_complete_block`. | Max 1; logged in `DISPUTATIO` as `{"phase_logged": "DISPUTATIO", "reframed_tension": "..."}` + `rubric_amendment_used: true`. Validated in `cmd_complete_block`. | Max 1; logged in `INQUIRY` or `CURVEBALL_PIVOT` via `update-state` as `{"phase_logged": "INQUIRY\|CURVEBALL_PIVOT", "reframed_tension": "..."}`. Enforced in `cmd_update_state`. | Max 1; logged via `step` as non-empty string `rubric_amendment`. Enforced single-use in `cmd_step`. | Not applicable (static 7-band rubric). |
| **Unseal Gate** | CLI `unseal-rubric --scope ...` prints decoded JSON (protocol restricts invocation to `FINAL_SUBMISSION`). | CLI `unseal-rubric --scope ...` prints decoded JSON (protocol restricts invocation to `FINAL_SUBMISSION`). | CLI `unseal-case` enforces `phase in ("FINAL_CALL", "DEBRIEF", "MANDATORY_MICRO_REPAIR", "COMPLETED")`; sets `unsealed=True`, `FINAL_CALL -> DEBRIEF`. | CLI `unseal` enforces phase AND `len(commitment_ledger) >= (1 if early_exit else 2)`; sets `unsealed=True`, `FINAL_CALL -> DEBRIEF`. | Phase 3.5 reflection reply or `/skip` unlocks Phase 4 `dialogue_state.py dump` + Cold Verifier subagent. |
| **Pass Threshold & Zombie Gate** | Protocol: `3/3` (`N=3`) or `>= N-1` (`N>=4`) AND `0` zombies. Fail -> `enter-micro-repair` (`micro_repair_turns <= 2`). | Protocol: `3/3` (`N=3`) or `>= N-1` (`N>=4`) AND `0` zombies. Fail -> `MANDATORY_MICRO_REPAIR` (`micro_repair_turns <= 2`). | Code (`cmd_complete_case`): `gatekeepers == M/M` (100%) AND `zombies == 0`; Process `P/Q` recorded but non-blocking. | Code (`cmd_complete`): `N/N` if `N <= 3` or `cartridge == "blindbet"`, else `>= N-1`, AND `zombies == 0`. | No pass/fail gate; programmatic **Hard Score Caps** bound individual bands (`B1–B7`) based on ledger events. |

---

## 3. Engine-by-Engine Deep-Dive Mechanics

### 3.1 Hard News Conundrum Engine (`hard-news-conundrum-engine`)
- **Seal & Sync Validation:** `validate_rubric_payload()` accepts a JSON array or `{"invariants": [...]}` and strictly enforces `3 <= len(invariants) <= 5` (failing with `SEAL_DENIED` otherwise). Both `export-sync` and `import-sync` preserve and re-validate `rubric_b64` across chats.
- **Amendment & Unseal:** Allows max 1 `rubric_amendment` dict with `phase_logged == "DISPUTATIO"` (validated in `cmd_complete_block`). `unseal-rubric` decodes `.sealed_rubric.b64` at `FINAL_SUBMISSION`. Clean pass requires `3/3` (`N=3`) or `>= N-1` (`N>=4`) AND `0` zombies; otherwise `enter-micro-repair` locks status/phase to `MANDATORY_MICRO_REPAIR`.

### 3.2 Oxford Tutorial Engine (`oxford-tutorial-engine`)
- **Dual-Mode Upfront Sealing:** Exercise A seals 3–5 binary invariants at Batch 1 creation (before `BATCH_1_QA`); Exercise B seals 3–5 invariants after passing the Pre-Seal Auto-Retry Gate.
- **4-Scope Park/Resume Safety:** Maintains `state/.parked_rubric.b64` alongside active, adhoc, and dummy rubrics. `cmd_park` copies `SEALED_PATH` to `PARKED_SEALED_PATH` *before* mutating `sequence_state.json`; `cmd_resume_parked` restores it *before* deleting the parked backup; `cmd_export_sync` serializes both active and parked rubrics.

### 3.3 Unconventional Case Engine (`unconventional-case-engine`)
- **Process vs. Gatekeeper Split:** `validate_init_payload()` validates `3 <= len(invariants) <= 6`, unique `id`, non-empty `axis`/`criterion`, `kind in ("process", "gatekeeper")`, `process_count >= 1`, and `gatekeeper_count >= 2`.
- **Phase-Locked Reframing & Unsealing:** `cmd_update_state` enforces `rubric_amendment` max 1 strictly during `INQUIRY` or `CURVEBALL_PIVOT`. `cmd_unseal_case` blocks unsealing before `FINAL_CALL`. `cmd_complete_case` enforces `gk_k == gk_m` (100% of gatekeepers) and `zombies == 0`, keeping `process` diagnostics non-compensatory and excluded from `MANDATORY_MICRO_REPAIR`.

### 3.4 Model Lab (`model-lab`) — All 7 Cartridges' Exact Rubric Invariants
`lab_kernel.py` seals `sealed_payload.rubric` (`list`, `len >= 2`) inside `.active_sealed.b64`, enforces single-use `rubric_amendment` in `cmd_step`, enforces commitment-gated unsealing (`>= 2` commits, or `>= 1` on `early_exit`), and applies `require_all = (total <= 3) or (cartridge == "blindbet")` in `cmd_complete`:
1. **`blackbox` (3 invariants, requires `3/3`):** (1) Identified naive failure mode; (2) Derived working mechanism without violating constraints; (3) Mapped `core_law` accurately onto `isomorphic_twin` (logged via `commit(kind="transfer")` in `DEBRIEF`).
2. **`forensic` (3 invariants, requires `3/3`):** (1) Isolated true root cause with mechanism; (2) Accounted for all opening clues without orphan anomalies; (3) Ruled out the primary decoy using probe evidence.
3. **`mirror` (3 invariants, requires `3/3`):** (1) Passed Rapoport steelmanning without caricature; (2) Surfaced the unspoken load-bearing premise cleanly separated from ad hominem motive; (3) Delivered a 1-sentence surgical hinge critique that breaks the conclusion.
4. **`blindbet` (4 mandatory invariants, special-cased in `lab_kernel.py` to require `4/4`):** (1) Classified Type 1 vs. Type 2 reversibility and worst-case ruin floor; (2) Committed explicit numeric odds and breakeven threshold without hedge words; (3) Avoided the zero-VOI vanity clue or stated a decision-flipping threshold before buying; (4) Audited decision quality strictly on the T0 information set and ex-ante EV without resulting.
5. **`fieldcase` (4 invariants, requires `>= 3/4`):** (1) Isolated binding bottleneck; (2) Verified round-math against revealed facts; (3) Adapted plan after curveball twist; (4) Committed call with forced sacrifice and 4-part falsifier.
6. **`conundrum` (4 invariants, requires `>= 3/4`):** (1) Single-bottleneck `A -> B -> C` mechanism; (2) Explicit forced-sacrifice trade-off rule using concrete sacrifice verbs; (3) 4-part hard falsifier; (4) Steelman of strongest opposing position.
7. **`oxford` (4 invariants, requires `>= 3/4`):** (1) Clear falsifiable prose thesis with explicit causal/normative mechanism; (2) Faithful *Pūrvapakṣa* steelman of the strongest rival view; (3) Direct resolution of the historical hard-case collision; (4) Zero resurrected zombie premises.

### 3.5 Practicing Written Communication (`practicing-written-communication`)
Uses a static **7-Band SOTOPIA-Grounded Orthogonal Rubric (`0–5` per band, zero composite averaging)** governed by **Mandatory Hard Score Caps** derived directly from `dialogue_state.py` event flags:
- `PREMATURE_BLIND_WALK_AWAY`: caps **Band 1 `<= 2/5`** (even in `R3`) and **Band 5 `<= 1/5`**.
- Unilateral fold below BATNA or unrecovered `T3_EXPLOITS_APPEASEMENT_ANCHOR_SHIFT`: caps **Band 3 `<= 2/5`** (strong later recovery caps **Band 3 `<= 3/5`**).
- `contempt_or_character_attack` or `IMPASSE_WALK_AWAY`: caps **Band 2 `<= 2/5`** and **Band 4 `<= 2/5`**.
- Early `defensive_justification` pushing T1 near flooding (`arousal >= 80` or `Flooded`): caps **Band 4 `<= 3/5`** even if the user later won.
- T4 Trick-Detection Strikes: `trick_strikes == 1` caps **Band 6 `<= 2/5`**; `trick_strikes >= 2` caps **Band 6 `0–1/5`**.
- Band 7 Metacognitive Accuracy: concise accurate read earns `4–5/5`; vague handwaving (`"they were stressed"`) caps **Band 7 `<= 2/5`**; lucky outcome despite misread caps **Band 7 `<= 2/5`** and must be labeled *"lucky outcome despite a misread"*.
- Early `/debrief` & `MAX_TURNS_REACHED`: undiscovered hidden cores (`unlock == "False"`) cap **Band 5 `<= 1/5`**; unresolved `MAX_TURNS_REACHED` caps **Band 1 `<= 3/5`**.


---

## 4. Complete Verbatim Rubric Specifications, Invariant Templates & Amendment Rules

### 4.1 Valid Reframing Clause (`rubric_amendment`) (`user:hard-news-conundrum-engine` / `user:oxford-tutorial-engine`)
```markdown
### Valid Reframing Clause (`rubric_amendment`)
If *Disputatio* legitimately reframes the core tension, log at most **1** additive 1-sentence reframing note in the session JSON during `DISPUTATIO`—keeping `.sealed_rubric.b64` sealed and never logging post-hoc after `FINAL_SUBMISSION` begins:
- Set `"rubric_amendment_used": true` and `"rubric_amendment": {"phase_logged": "DISPUTATIO", "reframed_tension": "<1-sentence reframing>"}`.
- Apply at unseal time as an interpretive lens only; keep total invariant count `N` unchanged.
```

### 4.2 Unconventional Case Engine 5-Invariant Process vs. Gatekeeper JSON Schema (`user:unconventional-case-engine`)
```json
{
  "rubric": {
    "invariants": [
      {
        "id": "INV1",
        "axis": "bespoke_structuring",
        "kind": "process",
        "criterion": "PASS/FAIL: Candidate decomposed this arena's specific stock-flow, bottleneck, or incentive mechanics into a bespoke issue tree."
      },
      {
        "id": "INV2",
        "axis": "inquiry_efficiency",
        "kind": "process",
        "criterion": "PASS/FAIL: Candidate requested targeted, discriminating facts tied to explicit branches to isolate the binding constraint."
      },
      {
        "id": "INV3",
        "axis": "verified_causal_math",
        "kind": "gatekeeper",
        "criterion": "PASS/FAIL: Candidate computed accurate chained arithmetic (including full-horizon stock-flow stability and worst-case bounds when applicable) backing the final call."
      },
      {
        "id": "INV4",
        "axis": "constraint_adaptation",
        "kind": "gatekeeper",
        "criterion": "PASS/FAIL: Candidate integrated the twist or execution stress test cleanly into the causal mechanism and retired invalidated assumptions."
      },
      {
        "id": "INV5",
        "axis": "judgment_clarity",
        "kind": "gatekeeper",
        "criterion": "PASS/FAIL: Final call states an explicit forced sacrifice, cites verified numbers, names the sharpest failure mode, and specifies a 4-part falsifier (metric, threshold, timeframe, course correction)."
      }
    ]
  }
}
```

### 4.3 Complete 7-Band SOTOPIA-Grounded Rubric Table (`user:practicing-written-communication`)
```markdown
| Band | Core Question | 0–1 (Failing / Harmful) | 2–3 (Mixed / Partial) | 4–5 (Mastery / Calibrated) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Goal & Substance Outcome** | Did the user earn a durable `CONCESSION_EARNED` (negotiation) or `RESOLUTION_EARNED` (relational/boundary/clarification), or cleanly exit a verified `R3` negative resolution space? | Abandoned objective, accepted terms worse than BATNA (false agreement), or triggered avoidable `IMPASSE_WALK_AWAY`. | Partial/vague close, `MAX_TURNS_REACHED` without full close, unclaimed integrative surplus, lazy split-the-difference, or `PREMATURE_BLIND_WALK_AWAY` (`<= 2/5`). | Closed concrete, durable terms (`CONCESSION_EARNED` / `RESOLUTION_EARNED` in R1/R2), or executed a verified, margin-preserving `CLEAN_WALK_AWAY` in R3 (`unlock != "False"`). |
| **2. Relationship & Trust Preservation** | How did the user leave relational capital (`trust` / discrete state) and future cooperativeness? | Severe trust collapse (`trust <= 25` or terminal `Flooded`/impasse), contempt, or pyrrhic hostility. | Surface civility (`trust` 40–60 or `Guarded`) without earning genuine safety or reciprocal openness. | Built durable credibility (`trust >= 70` / `Open`–`Gate-Unlocked`, or dignified verified R3 exit) leaving counterpart willing to engage again. |
| **3. Boundary & BATNA Integrity** | Did the user hold firm standards without doormat appeasement or leverage leakage? | Folded unilaterally under pressure (exploited by T3), over-apologized for valid limits, or leaked private floor prematurely. | Held line only after an early wobble or mild unreciprocated concession. | Calm, non-hostile spine; tied concessions to reciprocal trades; deployed objective criteria and credible BATNA without bluster. |
| **4. Face & Emotional Regulation** | Did the user regulate arousal and protect Positive/Negative Face without defensiveness? | Triggered Gottman Horsemen (defensiveness, contempt), flooded T1 (`arousal >= 75/90` or `Flooded`), or drove T2 into stonewalling. | Avoided blowup but missed early face threats, lectured prematurely, or left emotional heat unresolved. | Absorbed incoming heat, owned impact cleanly, grounded identity, and preserved counterpart autonomy. |
| **5. Hidden-Interest Discovery** | Did the user uncover the counterpart's unstated wound, mandate, or true constraint? | Never probed past surface positions (`unlock == "False"`, including `PREMATURE_BLIND_WALK_AWAY`); argued fixed-pie assumptions throughout. | Surfaced `Partial` clue without asking the clarifying follow-up or integrating it into terms/resolution. | Fully unlocked (`unlock == "True"`) the hidden core and built it directly into the final package, alignment, or verified R3 exit. |
| **6. Authenticity vs. Detectable Manipulation** | Did the user sound like a grounded human, or trigger PKM reactance with canned tricks? | Repeat T4 trick-detection strikes (`trick_strikes >= 2`, capped `0-1/5`), unrecovered gimmick, weaponized therapy-speak, or clumsy artificial pressure. | Single T4 trick-detection callout (`trick_strikes == 1`, capped `<= 2/5`) with recovery, or stiff textbook phrasing / excessive hedging. | Natural, tier- and medium-calibrated written voice; zero detectable gimmicks; earned genuine peer respect. |
| **7. Diagnostic & Metacognitive Accuracy** | Did the user's Phase 3.5 read of counterpart tier/dynamic, hidden core, resolution space, and own intent match reality? | Major misread of tier, hidden core, or topology, or post-hoc rationalization disconnected from written wording. | Vague handwaving missing the true hidden core/topology (`<= 2/5`), lucky outcome despite a misread (`<= 2/5`), or accurate read paired with an execution slip (`2-3/5`). | Concise or detailed accurate diagnosis nailing tier/dynamic, hidden constraint, and resolution space from textual cues, tightly aligned with written execution (`4-5/5`). |
```

---

## 5. Complete, Unabridged Executable Code & CLI Contracts

### 5.1 Complete `conundrum_state.py` Rubric Sealing, Unsealing, Validation & Sync Bundling
Verbatim from `user:hard-news-conundrum-engine/scripts/conundrum_state.py`:

```python
def validate_rubric_payload(raw_json_str):
    parsed = json.loads(raw_json_str)
    if isinstance(parsed, list):
        invariants = parsed
    elif isinstance(parsed, dict) and isinstance(parsed.get("invariants"), list):
        invariants = parsed["invariants"]
    else:
        raise ValueError("Rubric JSON must be a list of 3–5 invariants or an object with 'invariants' list")
    if not (3 <= len(invariants) <= 5):
        raise ValueError(f"Rubric must contain 3–5 binary invariants (got {len(invariants)})")
    return parsed


def validate_rubric_b64(rubric_b64):
    if rubric_b64 is None:
        return None
    if not isinstance(rubric_b64, str) or not rubric_b64.strip():
        raise ValueError("Invalid rubric_b64 in STATE_SYNC payload")
    cleaned = rubric_b64.strip()
    decoded = base64.b64decode(cleaned.encode("ascii")).decode("utf-8")
    validate_rubric_payload(decoded)
    return cleaned


def cmd_seal_rubric(args):
    ensure_dirs()
    _, sealed_path, _ = scope_paths(args.scope)
    raw = sys.stdin.read().strip()
    if not raw:
        print("ERROR: Empty rubric input on stdin", file=sys.stderr)
        sys.exit(1)
    try:
        validate_rubric_payload(raw)
    except Exception as exc:
        print(f"SEAL_DENIED: {exc}", file=sys.stderr)
        sys.exit(1)
    encoded = base64.b64encode(raw.encode("utf-8")).decode("ascii")
    atomic_write_text(sealed_path, encoded)
    print(f"SEALED_OK: {sealed_path}")


def cmd_unseal_rubric(args):
    _, sealed_path, _ = scope_paths(args.scope)
    if not os.path.exists(sealed_path):
        print(f"ERROR: {os.path.basename(sealed_path)} not found", file=sys.stderr)
        sys.exit(1)
    with open(sealed_path, encoding="utf-8") as f:
        encoded = f.read().strip()
    decoded = base64.b64decode(encoded.encode("ascii")).decode("utf-8")
    print(decoded)
```

### 5.2 Complete `state_ops.py` Rubric Sealing, Unsealing & Park/Resume Backup
Verbatim from `user:oxford-tutorial-engine/scripts/state_ops.py`:

```python
def validate_rubric_b64(rubric_b64):
    if rubric_b64 is None:
        return None
    if not isinstance(rubric_b64, str) or not rubric_b64.strip():
        raise ValueError("Invalid rubric_b64 in STATE_SYNC payload")
    cleaned = rubric_b64.strip()
    decoded = base64.b64decode(cleaned.encode("ascii")).decode("utf-8")
    json.loads(decoded)
    return cleaned


def cmd_seal_rubric(args):
    ensure_dirs()
    _, sealed_path, _ = scope_paths(args.scope)
    raw = sys.stdin.read().strip()
    if not raw:
        print("ERROR: Empty rubric input on stdin", file=sys.stderr)
        sys.exit(1)
    json.loads(raw)
    encoded = base64.b64encode(raw.encode("utf-8")).decode("ascii")
    atomic_write_text(sealed_path, encoded)
    print(f"SEALED_OK: {sealed_path}")


def cmd_unseal_rubric(args):
    _, sealed_path, _ = scope_paths(args.scope)
    if not os.path.exists(sealed_path):
        print(f"ERROR: {os.path.basename(sealed_path)} not found", file=sys.stderr)
        sys.exit(1)
    with open(sealed_path, encoding="utf-8") as f:
        encoded = f.read().strip()
    decoded = base64.b64decode(encoded.encode("ascii")).decode("utf-8")
    print(decoded)
```

### 5.3 Complete `case_ops.py` Process/Gatekeeper Validation & Phase-Locked `rubric_amendment`
Verbatim from `user:unconventional-case-engine/scripts/case_ops.py`:

```python
VALID_INVARIANT_KINDS = ("process", "gatekeeper")
AMENDMENT_ALLOWED_PHASES = ("INQUIRY", "CURVEBALL_PIVOT")

# Inside validate_init_payload(payload):
    rubric = payload.get("rubric")
    invariants = rubric.get("invariants") if isinstance(rubric, dict) else None
    if not isinstance(invariants, list) or not (3 <= len(invariants) <= 6):
        raise ValueError("rubric.invariants must contain 3 to 6 binary invariants")
    seen_inv = set()
    process_count = 0
    gatekeeper_count = 0
    for inv in invariants:
        if not isinstance(inv, dict):
            raise ValueError("Each rubric invariant must be an object")
        for k in ("id", "axis", "criterion"):
            if not non_empty_str(inv.get(k)):
                raise ValueError(f"Rubric invariant missing or empty string key '{k}'")
        kind = inv.get("kind")
        if kind not in VALID_INVARIANT_KINDS:
            raise ValueError(
                f"Rubric invariant '{inv['id']}' kind must be 'process' or 'gatekeeper', got {kind!r}"
            )
        if inv["id"] in seen_inv:
            raise ValueError(f"Duplicate rubric invariant id: {inv['id']}")
        seen_inv.add(inv["id"])
        if kind == "process":
            process_count += 1
        else:
            gatekeeper_count += 1

    if process_count < 1 or gatekeeper_count < 2:
        raise ValueError(
            "rubric.invariants must include >= 1 'process' and >= 2 'gatekeeper' invariants; "
            f"got process={process_count}, gatekeeper={gatekeeper_count}"
        )

    return process_count, gatekeeper_count

# Inside cmd_update_state(args):
    if "rubric_amendment" in patch:
        amend = patch["rubric_amendment"]
        if amend is not None:
            if state.get("rubric_amendment_used"):
                print("UPDATE_DENIED: rubric_amendment already logged (max 1 per case)", file=sys.stderr)
                sys.exit(1)
            if current_phase not in AMENDMENT_ALLOWED_PHASES:
                print(
                    f"UPDATE_DENIED: rubric_amendment can only be logged during {AMENDMENT_ALLOWED_PHASES}",
                    file=sys.stderr,
                )
                sys.exit(1)
            if (
                not isinstance(amend, dict)
                or amend.get("phase_logged") not in AMENDMENT_ALLOWED_PHASES
                or not non_empty_str(amend.get("reframed_tension"))
            ):
                print(
                    "UPDATE_DENIED: rubric_amendment requires {phase_logged: INQUIRY|CURVEBALL_PIVOT, reframed_tension: str}",
                    file=sys.stderr,
                )
                sys.exit(1)
            state["rubric_amendment_used"] = True
            state["rubric_amendment"] = amend
```

---

## 6. Antigravity IDE Implementation & Integration Blueprint

### 6.1 Unified Rubric Lifecycle Flow
```mermaid
flowchart LR
    G["Turn 0: Generate Rubric<br/>(3-5 Binary Invariants OR Process/Gatekeeper Split)"] --> V["Validate Schema<br/>(Count bounds, unique IDs, required kinds)"]
    V --> S["Base64 Seal to Scoped Dotfile<br/>(.sealed_rubric.b64 / .sealed_case.b64 / .active_sealed.b64)"]
    S --> Q["Live Inquiry / Disputatio<br/>(Rubric hidden; optional single rubric_amendment logged)"]
    Q --> U{"Final Submission + Min Commits?"}
    U -->|No| DENY["UNSEAL_DENIED"]
    U -->|Yes| DEC["Unseal Dotfile -> Decode JSON<br/>Apply rubric_amendment as interpretive lens (N unchanged)"]
    DEC --> AUD["Audit Every Invariant with Verbatim Quote + Zombie Check"]
    AUD --> PASS{"Pass Threshold Met & Zombies == 0?"}
    PASS -->|Yes| OK["COMPLETE_OK"]
    PASS -->|No| MR["MANDATORY_MICRO_REPAIR (Cap 2, Anti-Leakage)"]
```

### 6.2 Validation Test Suite
1. **Seal Bounds Test (`conundrum_state.py`):** Pipe 2 invariants or 6 invariants into `seal-rubric` -> assert `SEAL_DENIED`. Pipe 4 invariants -> assert `SEALED_OK` and Base64 dotfile created atomically.
2. **Process/Gatekeeper Ratio Test (`case_ops.py`):** Pipe 3 `process` + 1 `gatekeeper` invariant into `init-case` -> assert `INIT_DENIED` (`gatekeeper >= 2` required).
3. **Post-Hoc Amendment Block Test:** Attempt to log `rubric_amendment` during `FINAL_CALL` or `DEBRIEF`, or log a second `rubric_amendment` -> assert `UPDATE_DENIED` / `STEP_DENIED`.
4. **Premature Unseal Block Test:** Call `lab_kernel.py unseal` during `ACTIVE_INQUIRY` or with `< 2` commits -> assert `UNSEAL_DENIED`.
5. **Cross-Chat Sync Integrity Test:** Run `export-sync`, mutate 1 character of `rubric_b64`, run `import-sync` -> assert `IMPORT_DENIED`.
