# 00 — Master Architecture Index: Cognitive, Assessment & Content Subsystems (Antigravity IDE Reference)

**Purpose:** Drop this folder into your **Google Antigravity IDE** workspace so the IDE agent has a complete, unabridged, zero-shortcut technical specification of how all six core subsystems are currently implemented across your installed skill suite—including architectural invariants, engine-by-engine mechanics, verbatim prompt/protocol text, complete executable Python code, JSON schemas, CLI contracts, and verification test matrices.

---

## 1. Document Map (6 Core Subsystems)

| File | Subsystem | Primary Capabilities Documented | Source Skills Synthesized |
| :--- | :--- | :--- | :--- |
| **`01-argumentation-implementation.md`** | **Argumentation** | 8-Step Cognitive Loop, *Vāda* Discipline, Epistemic Firmness, *Pūrvapakṣa* / Rapoport Steelmanning, *Obligationes* Auto-Trigger & *Positio* Locks, *Tarka* Counterfactuals, 4-Part Hard Falsifiers, Zombie Premise Firewalls, Bounded Repair (`<= 2`), Shock/Twist Collisions, 4-Tier Adversarial Counterpart Physics, Premise Red-Teaming, Proof Cross-Examination | `hard-news-conundrum-engine`, `oxford-tutorial-engine`, `nalanda-conundrum`, `model-lab` (7 cartridges), `practicing-written-communication`, `unconventional-case-engine`, `deliberate-thinking-partner`, `krishna-puzzle-armory` |
| **`02-question-generation-implementation.md`** | **Question Generation** | Pre-Turn Silent Critic (`turn_plan` / `last_turn_plan`), Five Question-Quality Rules, Single-Strike Turn Contract (`60–120w`, `<= 140w`, `<= 1` `?`), Strict Active-Move Rotation (28 cartridge moves + 4 Vāda moves + 3 case inquiry moves), Universal Verbatim Anchors, Neutral Collision First, Raw Facts Zero Pre-Computation, 4-Lens Compass, Assistance Dilemma, 5-Rung Stuck-State Ladder, Micro-RAM Prompts, Batch 1/2/3 Q&A, Null-Branch Protocol, 3-Level Gated Clues, Dynamic `win_mode` Reflection Prompts | `model-lab` (7 cartridges), `nalanda-conundrum`, `oxford-tutorial-engine`, `hard-news-conundrum-engine`, `unconventional-case-engine`, `krishna-puzzle-armory`, `practicing-written-communication` |
| **`03-answer-analysis-implementation.md`** | **Answer Analysis** | 3-Part Framework Lint Gate, Competing-Mechanism Triage Lint Gate, Working Thesis Intake Audit, Misconception Grain-Size Classifier (4 types), Plain-Language Strip (Jargon-Mimicry Cure), Silent 5-Fallacy Scanner, 12-Move Behavioral Tag Classification & Commutative State-Machine Physics (`dialogue_state.py`), Commitment Ledger (`lab_kernel.py`), 4-Key State Ledger & Closure Flag Evidence Objects, Zombie Premise Detection, Python Arithmetic Verification, 9-Trap Cognitive Bias Audit | `hard-news-conundrum-engine`, `oxford-tutorial-engine`, `unconventional-case-engine`, `nalanda-conundrum`, `practicing-written-communication`, `model-lab`, `krishna-puzzle-armory`, `deliberate-thinking-partner` |
| **`04-grading-generation-and-active-grading-implementation.md`** | **Grading Generation & Active Grading** | Fail-Closed Completion Gates (`COMPLETE_DENIED -> MICRO_REPAIR -> COMPLETE_OK`), Mandatory Micro-Repair Loops (cap 2, withheld ground truth, anti-leakage `<= 15w`, `--unresolved-gap` escape hatches), Yin et al. (2026) Two-Pass Bias-Audit Protocol, Isolated Cold Verifier Subagent Handoff, 7-Band SOTOPIA-Grounded Scoring + Hard Caps, Non-Compensatory Output Gatekeepers vs. Process Diagnostics, Fault-First Debrief & Canonical Solution Contrast, 4-Block Fog-of-War Ideal Rewrites, Full-Arc 7-Operation Post-Mortem + Transfer Law, Persistence Sinks (JSONL, Drive Docs/Logs, `Conundrum_Log` Sheets, Surgical `rewind`) | `practicing-written-communication`, `unconventional-case-engine`, `model-lab`, `hard-news-conundrum-engine`, `oxford-tutorial-engine`, `nalanda-conundrum` |
| **`05-rubric-generation-and-active-rubric-use-implementation.md`** | **Rubric Generation & Active Rubric Use** | Upfront Pre-Turn-1 Rubric Generation, Base64 Cryptographic/Tamper-Evident Sealing (`.sealed_rubric.b64`, `.sealed_case.b64`, `.active_sealed.b64`), Scope Isolation (`main`/`adhoc`/`dummy`/`parked`), `[STATE_SYNC v1]` Compressed Rubric Portability, Valid Reframing Clause (`rubric_amendment`, max 1, phase-locked, interpretive lens only), Binary Structural Invariants vs. Process/Gatekeeper Split vs. 7-Band Orthogonal Caps, All 7 Model Lab Cartridge Rubric Specs, Active Unsealing & Enforcement | `hard-news-conundrum-engine`, `oxford-tutorial-engine`, `unconventional-case-engine`, `model-lab` (7 cartridges), `practicing-written-communication` |
| **`06-knowledge-pack-and-content-generation-implementation.md`** | **Knowledge Pack & Content Generation** | Anti-Slop World Generation Gates (all 7 cartridges), 3-Tier Paywall Verbatim Floors (`>= 50%` / `>= 40%` / `>= 20%`), Contiguous Excerpts (`600–1,200w`), Extended Hard Zero-Spoiler Gate, 112-Unit Interleaved Humanities Spine, Asymmetric Unpaywalled Primary Sourcing (14–30d window, Pre-Seal Auto-Retry Gate, Strict 2-Domain Repeat Ban), Heuer Diagnosticity Rule, 4-Point Neutrality Self-Audit, Metered Real-Time Knowledge Packets (`150–220w`, max 2/turn, Zero-Orphan Micro-RAM), Dynamic Python Trajectory Math Gate, 3-Tier Difficulty Ladder & Decoys, 6-Axis Combinatorial Grammar (`13,223` coherent tuples, `B01–B16`, Uniform Game-Family Stratification, Orthogonal Domain Sampling, `KS-1..KS-6`), Universal Spoiler-Free NCERT Math Briefs, Compact `pack_manifest` (`<= 200w`) & `PACKS_MISSING` Continuity | `oxford-tutorial-engine`, `hard-news-conundrum-engine`, `nalanda-conundrum`, `unconventional-case-engine`, `model-lab` (7 cartridges), `practicing-written-communication`, `krishna-puzzle-armory` |

---

## 2. End-to-End Subsystem Lifecycle Diagram

```mermaid
flowchart TD
    A["06: Knowledge Pack & World Generation<br/>(Asymmetric Sourcing / 6-Axis Roll / Anti-Slop Gate / Python Math Gate)"] --> B["05: Upfront Rubric Generation & Base64 Sealing<br/>(.sealed_rubric.b64 / .sealed_case.b64 / .active_sealed.b64)"]
    B --> C["Turn 0 / Stage 1: Zero-Spoiler Delivery<br/>(Reading Pack / Messy Prompt / Blind Launch / Puzzle + Math Brief)"]
    C --> D["03: Answer Analysis & Intake Lint Gate<br/>(3-Part Framework / Competing-Mechanism / Working Thesis / KS-1..6)"]
    D -->|Lint Fail, rewrites=0| E["02: Targeted Lint Rewrite Prompt<br/>(lint_rewrites: 0 -> 1, 0 facts unlocked)"]
    E --> D
    D -->|Lint Pass or rewrites=1| F["01 & 02: Multi-Turn Argumentation & Question Generation Loop<br/>(Pre-Turn Silent Critic -> Verbatim Anchor -> Rotated Move -> Single-Strike)"]
    F --> G["03: Real-Time Answer Analysis<br/>(Move Classification / Fallacy & Bias Scan / Ledger & Closure Flags / Python Math Audit)"]
    G -->|Shock / Twist / Probe Earned| H["Controlled Release from Sealed Pack<br/>(unlock-fact / unlock-item / trigger-twist / trigger-shock / Metered Packet)"]
    H --> F
    G -->|Valid Reframing| I["05: Log rubric_amendment (Max 1, Phase-Locked)<br/>(Sealed file untouched; N unchanged)"]
    I --> F
    G -->|Closure Gate Cleared or Early Exit| J["Final Submission / Final Call / Phase 3.5 Blind Reflection"]
    J --> K["05 & 04: Unseal Rubric & Fail-Closed Active Grading<br/>(Binary Invariants / Gatekeepers / 7-Band Cold Verifier / Zombie Premise Audit)"]
    K -->|Fail or Zombies > 0| L["04 & 02: MANDATORY_MICRO_REPAIR (Cap 2 Turns)<br/>(Anti-Leakage <= 15w; Ground Truth Withheld)"]
    L --> K
    K -->|Clean Pass or Cap Exhausted with --unresolved-gap| M["04: Fault-First Debrief, Canonical Contrast, Transfer Law & Persistence<br/>(JSONL / Drive Logs / Conundrum_Log / STATE_SYNC v1 / Rewind Replay)"]
```

---

## 3. Complete Inventory of Executable Python Kernels Across the Skill Suite

Every deterministic CLI kernel referenced across Documents `01` through `06` is reproduced in full (unabridged, zero ellipses) in the relevant subsystem documents:

| Python Script | Source Skill | Primary Role | Where Full Code Lives |
| :--- | :--- | :--- | :--- |
| `scripts/lab_kernel.py` | `user:model-lab` | Universal 7-cartridge state machine (`init`, `status`, `list-items`, `unlock-item`, `commit`, `step`, `trigger-shock`, `unseal`, `complete`, `export-sync`, `import-sync`, `reroll`, `reset`, `history`) | `01`, `02`, `03`, `04`, `05` |
| `scripts/conundrum_state.py` | `user:hard-news-conundrum-engine` | Atomic state manager with 9-domain 2-repeat ban, rubric sealing/validation (3–5 invariants), `enter-micro-repair`, `complete-block`, and `[STATE_SYNC v1]` | `01`, `03`, `04`, `05`, `06` |
| `scripts/state_ops.py` | `user:oxford-tutorial-engine` | 3-slot cycle & 112-unit spine parser, `park` / `resume-parked` with `return_pointer`, rubric sealing, `complete-block`, and `[STATE_SYNC v1]` | `04`, `05`, `06` |
| `scripts/case_ops.py` | `user:unconventional-case-engine` | Single-chat case kernel enforcing arena/trope bans, Process vs. Gatekeeper rubric validation, `validate_turn_plan` rotation, `unlock-fact`, `trigger-twist`, `unseal-case`, and non-compensatory `complete-case` | `01`, `02`, `03`, `04`, `05`, `06` |
| `scripts/dialogue_state.py` | `user:practicing-written-communication` | Commutative 12-move × 4-tier behavioral state machine (`Arousal`, `Trust`, `Face Threat`, `Unlock`, `Strikes`, `Exploits`, `Anchor Shift`), dual win-modes, terminal priority, `dump`, and lossless `rewind` | `01`, `03`, `04` |
| `scripts/roll_pass0.py` | `user:practicing-written-communication` | Stateless OS-entropy (`secrets.randbelow`) 6-axis roller enforcing 16 pairwise bans (`B01–B16`), 50/30/20 topology weights, and uniform game-family stratification | `06` |
| `scripts/armory_manager.py` | `user:krishna-puzzle-armory` | Stateless CLI over 198-puzzle database (`stats`, `deal`, `clue`, `solution`) with case-insensitive `--exclude-ids` and universal spoiler-free Math Brief output | `02`, `06` |

---

## 4. Shared Design Conventions for Antigravity IDE Agents

When extending, porting, or unifying these subsystems inside Antigravity IDE:
1. **Atomic Persistence Pattern:** Every Python kernel writes state via `tempfile.mkstemp(...)` + `os.replace(tmp, path)` so interrupted writes never corrupt active JSON or `.b64` files.
2. **Explicit `*_DENIED` Error Contracts:** State preconditions are enforced mechanically by CLI scripts exiting with status code `1` and deterministic stderr prefixes (`INIT_DENIED`, `STEP_DENIED`, `UNLOCK_DENIED`, `TWIST_DENIED`, `SHOCK_DENIED`, `UNSEAL_DENIED`, `COMPLETE_DENIED`, `REROLL_DENIED`, `IMPORT_DENIED`, `SEAL_DENIED`, `MICRO_REPAIR_DENIED`).
3. **Strict Scope Quarantine:** Every stateful engine isolates `main`/`active` from `adhoc` and `dummy` dry-runs so automated self-audits never pollute production history, domain rotation logs, or Google Drive records.
4. **Zero-Python Fallback Parity:** Where execution environments lack a Python shell, `nalanda-conundrum` (cadenced `[STATE]` stamps + `<= 280w` Marathon Handoff Block) and `practicing-written-communication` (deterministic `mod 20` hash + 4-State Discrete Tracker) demonstrate exact behavioral parity in pure Markdown.
