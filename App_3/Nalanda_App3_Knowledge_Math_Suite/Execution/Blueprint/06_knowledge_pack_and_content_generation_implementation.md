# 06 — Knowledge Pack Generation, Asymmetric Sourcing, Anti-Slop World Generation & Content Generation from Knowledge Packs

**Subsystem Specification & Antigravity-IDE Implementation Reference**  
**Synthesized From:** `oxford-tutorial-engine`, `hard-news-conundrum-engine`, `nalanda-conundrum`, `unconventional-case-engine`, `model-lab` (all 7 cartridges), `practicing-written-communication`, and `krishna-puzzle-armory`.

---

## 1. Executive Architecture & Core Knowledge-Pack / Content-Generation Principles

Across all seven installed skills, the **Knowledge Pack & Content Generation** subsystem enforces a single engineering mandate: **never let an LLM hallucinate vague, cliché-ridden, spoiler-leaking, or paywall-fabricated study material, and never generate downstream questions, dialectical attacks, or debriefs from ungrounded parametric memory.**

Every engine separates **World / Pack Generation (Turn 0 / Stage 1)** from **Downstream Content Generation (Q&A, Disputatio, Fact Unlocks, Shocks, Micro-RAM Checks, and Clues)** through six core architectural principles:

1. **Anti-Slop Engineering:** Counters LLM mode collapse (SaaS pricing, coffee shops, salary raises, synthetic "balanced" essays) via 6-Axis Combinatorial Grammars (`13,223` coherent tuples after 16 pairwise bans `B01–B16` + Uniform Game-Family Stratification + Orthogonal Domain Sampling), explicit `>= 3 of 4` complexity/hardness floors, programmatic MBA-trope bans in `case_ops.py`, strict 2-domain repeat bans across 9 canonical policy slugs, and pre-seal Dynamic Python Trajectory Math Gates (`assert` + full-horizon simulation -> `MATH_CHECK_OK`).
2. **Hard Zero-Spoiler Discipline & Base64 Sealing:** Packs use strictly descriptive headings (Author, Concept, Case only) and terminate abruptly after the final excerpt or case block with zero synthesis, verdicts, or preview questions. Ground truth (rubrics, fact sheets, twists, canonical solutions, author worldview cards) is Base64-sealed into hidden dotfiles before Turn 1.
3. **Primary-Source Tiering & Heuer Diagnosticity:** Enforces Tier-1 open-access sourcing (official court dockets, `.gov`, central banks, IMF/World Bank/BIS/WHO/OECD/WTO, NBER/CEPR/arXiv, peer-reviewed journals, Brookings/PIIE/Chatham House/CFR/Carnegie/PRS India/Ideas for India/Lawfare, SEP/IEP/Liberty Fund/Perseus/Project Gutenberg/CORE Econ). `nalanda-conundrum` bans secondary legal blogs, commercial news explainers, Wikipedia, personal Substacks, and municipal PDFs for national/court records, and enforces the **Heuer Diagnosticity Rule** (include only facts that discriminate between competing schemas + at least one concrete base rate or empirical magnitude).
4. **Paywall Realism & Pre-Seal Auto-Retry Gates:** `oxford-tutorial-engine` implements **3-Tier Paywall Verbatim Floors** (`>= 50%` Tier 1 open-access -> `>= 40%` Tier 2 working papers -> `>= 20%` Tier 3 paywalled monographs at `2,000–2,600w` with neutral `[Source Gap: paywalled]` / `[Source Gap: truncated]` `Premise -> Mechanism -> Implication` reconstructions). Exercise B and `hard-news-conundrum-engine` enforce a **Pre-Seal Auto-Retry Gate** verifying `>= 2` opposing unpaywalled full-text positions via browse before sealing (capped at `3` candidate retries before widening from 14 to 30 days).
5. **Compact `pack_manifest` (`<= 200w`) & `PACKS_MISSING` Continuity:** Because local `.md` reading packs do not persist across stateless web chats, `active_session.json` embeds a `<= 200w` `pack_manifest` (sources, competing positions, key figures/denominators). `export-sync` compresses state + `rubric_b64` via `zlib` + Base64url (warning if `> 6,000` chars), and `import-sync` emits `PACKS_MISSING` when `packs/` is empty so downstream Q&A and *Disputatio* ground directly in `pack_manifest` without regenerating already-read batches.
6. **Grounded Content Generation from Knowledge Packs:** Packs actively drive downstream generation—Oxford `BATCH_N_QA` and `tarka` collisions, Hard News Section 4 denominator attacks, Nalanda metered `150–220w` real-time Knowledge Packets (max `2`/turn + **Zero-Orphan Micro-RAM** check), earned branch-keyed `unlock-fact` / budgeted `unlock-item`, Blind Launch + immutable Private Card execution, and Krishna's universal spoiler-free NCERT Math Briefs.

---

## 2. Cross-Skill Pack & Content Generation Matrix

| Skill / Engine | Sourcing Window & Primary Tiers | Word-Count Budget | Verbatim & Excerpt Floor | Diversity / Anti-Repeat Mechanics | Pre-Seal / Pre-Launch Verification Gates | Manifest / State Compression | Downstream Content-Generation Bindings |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`oxford-tutorial-engine` (Exercise A — Humanities)** | Learner uploads first; Tier-1 OA classics/policy (SEP, IEP, Liberty Fund, Perseus, Gutenberg, CORE Econ, VoxEU, IMF, BIS, RBI, NBER OA, arXiv, EDGAR) | Standard: `2 x 3,000–3,500w` (`6,000–7,000w`); Honors: `3 x 3,200–3,500w` (`~9,600–10,500w`); Ad-Hoc: `1 x 2,500–3,500w`; Tier-3 Paywall: `2,000–2,600w`/batch; Dummy: `~250–400w` | Contiguous excerpts `600–1,200w` (1–3/batch); Tier 1 `>= 50%`, Tier 2 `>= 40%`, Tier 3 `>= 20%`; `<= 2`-sentence inter-excerpt glue | 112-unit interleaved spine (`ORG/SYN -> PHIL -> ECON -> POL`, 3-way tail `#86–#106`, capstone `#112`); `spine_index` pointer | Unit-Family Batch Typology match; Verbatim Verification Rule (`[Source Gap: truncated/paywalled]`); Extended Hard Zero-Spoiler Gate; `seal-rubric` | `pack_manifest` (`<= 200w`) in session JSON; `[STATE_SYNC v1]` zlib+b64url (`<= 6,000` char warn); `PACKS_MISSING` fallback | `BATCH_N_QA` after each batch; `THESIS_COMMIT`; `DISPUTATIO` grounded in `pack_manifest` + `ledger`; `FINAL_SUBMISSION` unseals rubric |
| **`oxford-tutorial-engine` (Ex B) & `hard-news-conundrum-engine`** | Rolling 14-day window (widen to 30d if `< 2` OA positions); asymmetric pairing: 1 Tier-1 news/ruling/report + 1–2 dissenting OA primary texts | `1,500–2,200w` (`conundrum.md`); Dummy: `~250–400w` | Primary verbatim blockquotes where available; `<= 2`-sentence neutral transitions | 9 canonical domain slugs; **Strict 2-Domain Repeat Ban** over rolling 12-item `recent_topics` / `recent_ex_b_topics` (`>= 7/9` eligible) | `>= 3 of 4` complexity criteria; **Pre-Seal Auto-Retry Gate** (`>= 2` unpaywalled opposing full texts via browse, max 3 retries); Hard Zero-Spoiler Gate; `seal-rubric` | `pack_manifest` (`<= 200w`) in session JSON; `[STATE_SYNC v1]` zlib+b64url; `PACKS_MISSING` fallback | Section 5 Framework Prompt (`300–500w`); 3-Part Lint Gate; `tarka` collides against Section 4 denominators |
| **`nalanda-conundrum`** | Live web primary sources; strict Tier-1 only (court dockets, `.gov`, central banks, IMF/WB/BIS/WHO/OECD/WTO, NBER/CEPR, journals, SEP); hard ban on blogs/Wiki/news explainers | Phase 1 Brief: `900–1,150w` (`200w` vocab + `350w` thinkers + `350w` facts + `100w` crux); Phase 2A Packets: `150–220w` each (max 2/turn) | Exact verified numbers/clauses with inline `[Source Title](URL)` links; omit URL rather than linking secondary source | Cross-domain collision (`>= 2` domains); Assistance Dilemma Fading; `Conundrum_Log` persistence | 3-Part Conundrum Gate + Clairvoyance Extraction Target; 1-search (3–4 queries) / 2-browse latency budget; Heuer Diagnosticity Rule; **4-Point Neutrality Self-Audit** | Zero-Python pure Markdown; cadenced 5-line `[STATE]` stamp; `NALANDA HANDOFF BLOCK` (`<= 280w`, zero raw Brief/Packet prose) | Phase 1 3-Line Causal Skeleton + 4-Lens Questions; metered Phase 2A Packets + **Zero-Orphan Micro-RAM**; Plain-Language Strip |
| **`unconventional-case-engine`** | Self-contained plain-English physical, civic, ecological, and logistical mechanics; Drive `Case History & Mastery Index` read at Step 1 | `messy_prompt`: `80–120w` (hard programmatic guard `[70, 130]` words in `case_ops.py`) | N/A (synthetic operational world grounded in `world_boundaries` and clean round-math / Tier 3 ranges) | 10 canonical arenas + `custom:<kebab-case-slug>`; banned MBA tropes (`saas`, `coffee`, `airline`, `retail`, `m-and-a`, `pricing`); Drive novelty check + `<= 60%` blind-spot weighting | `>= 3 of 4` `hardness_criteria`; 3-Tier Difficulty Ladder; **Dynamic Python Trajectory Gate** (`assert` + full-horizon simulation -> `MATH_CHECK_OK`); `init-case` validation | Base64 `.sealed_case.b64` + `active_case.json` (`revealed_fact_ids` / `unrevealed_fact_ids`, `world_boundaries`) | Stage 2 Triage; branch-keyed `unlock-fact` (`F1..FN`); `trigger-twist` or `execution_stress_test`; `unseal-case` at `FINAL_CALL` |
| **`model-lab` (7 Cartridges)** | Real anonymized systems (`blackbox`, `forensic`, `blindbet`), verbatim primary prose (`mirror`), non-MBA operational flows (`fieldcase`), 14–30d OA policy (`conundrum`), OA humanities (`oxford`) | `blackbox`: `100–160w`; `forensic`: `130–200w`; `mirror`: `250–500w` verbatim; `blindbet`: `150–220w`; `fieldcase`: `70–130w`; `conundrum`: `250–400w` inline; `oxford`: `300–500w` inline | `mirror`: 100% authentic verbatim primary excerpt; `conundrum`/`oxford`: OA primary grounding; `blackbox`/`forensic`/`blindbet`: strict anonymization | `lab_kernel.py history` deals a cartridge absent from the last 2 sessions when unnamed | 3-check **Anti-Slop World Generation Gate** per cartridge; `lab_kernel.py init` validates `cartridge`, `allowed_moves`, `budget >= 0`, `rubric >= 2`, and `items` costs | Base64 `.active_sealed.b64` + `active_state.json`; `[STATE_SYNC v1]` (`MODEL_LAB:<zlib+b64>`) | Budgeted `unlock-item` (`budget`: 0/2/4/5) gated on `>= 1` commit; `trigger-shock`; `isomorphic-twin-transfer` (`blackbox`) |
| **`practicing-written-communication`** | Synthetic grounded scenarios via 6-Axis Grammar + Orthogonal Domain Sampling + Google Drive `Drill Logs` folder check | Scene-Setter: `2–4` lines; Turn 1–6 replies calibrated to `M1–M5` | Plain-spoken domain-authentic human voice; zero clinical/HR jargon or stage directions | 6-Axis `13,223` coherent tuples (`B01–B16`); uniform game-family stratification; OS `secrets.randbelow()` (Task) or `mod 20` hash (Chat); Drive excludes last 6 games + all prior concrete spheres | `roll_pass0.py` ban/exclusion check; Third-Person Private Card; `dialogue_state.py init` exit `0`; **6 Binary Pre-Launch Gates (`KS-1..KS-6`)** | `/tmp/p3_state_<salt>.json` (`dialogue_state.py`) in Task Mode; silent 4-State Discrete Tracker in Chat Mode | Turn 1 Blind Launch (2 blocks only); Turns 1–6 in-character replies bound to Tier fingerprints (`T1–T4`), Medium specs (`M1–M5`), and gate locks |
| **`krishna-puzzle-armory`** | Pre-curated 100% gold-tier live-verified web & quant-firm archive (`198` puzzles across 5 volumes; all books, exams, Two Sigma wordplay, and HPC sieves purged) | Full self-contained `statement` (with verbatim ASCII/Markdown grids for 65 visual puzzles) + concise `math_brief` | Verbatim problem statements & official `source_url` links from `assets/armory_database.json` | Persistent `topics/krishna_puzzle_ledger` memory + case-insensitive `--exclude-ids` in `armory_manager.py` | `armory_manager.py load_db()` filters non-empty `statement` & `solution`; Source Rigor Audit (12 cross-archive duplicates removed) | Stateless CLI over `assets/armory_database.json`; cross-chat state persisted in `topics/krishna_puzzle_ledger` | Initial deal emits Header + Statement + Universal Spoiler-Free NCERT `math_brief` + 1 opening prompt; `clue --level 1|2|3` hard-gated |

---

## 3. Engine-by-Engine Deep-Dive Mechanics

### 3.1 `oxford-tutorial-engine` (Humanities Packs + 112-Unit Spine + Exercise B)
- **112-Unit Interleaved Spine (`humanities-spine-sequence.md`):** Interleaves `ORG/SYN -> PHIL -> ECON -> POL` while preserving strict intra-discipline prerequisites. `ORG-01..15` form the credited baseline legend for `SYN-01..07`; active sequence runs `#1` (`ORG-16`) through `#85` (`ORG-30`), transitions to a 3-way cadence (`PHIL -> ECON -> POL`) across `#86–#106`, finishes remaining `PHIL`/`ECON` units (`#107–#111`), and culminates at `#112` (`POL-29`). `state_ops.py` parses this table dynamically via `load_spine_units()`.
- **Unit-Family Batch Typology:** `ECON` includes plain-English Assumptions & Comparative-Statics Tables (or Identification Assumptions & Failure-Modes Tables for `ECON-25..30`); `POL` (Normative) and `PHIL` pair Primary Architecture + Rival School in Batch 1 with Applied Hard Cases & Internal Reductios in Batch 2 (avoiding contrived statistics); `POL` (Institutional) pairs with Empirical Data & Natural Experiments; `SYN` runs Multi-Lens Collisions; Capstones (`ORG-30`, `POL-28/29`, `PHIL-31`) deliver Blind Cross-Pillar Case Dossiers without naming a winning lens.
- **3-Tier Paywall Verbatim Floors:** Tier 1 open-access (`>= 50%` verbatim, contiguous `600–1,200w` excerpts), Tier 2 working-paper equivalents (`>= 40%` verbatim + `[Source Gap: paywalled]` `Premise -> Mechanism -> Implication`), Tier 3 paywalled monographs (`>= 20%` verbatim, lowered `2,000–2,600w` target + neutral reconstructions/tables). Inter-excerpt glue capped at `<= 2` sentences.

### 3.2 `hard-news-conundrum-engine` (Asymmetric Live Conundrum Packs)
- **Complexity Floor (`>= 3 of 4`):** Competing causal mechanisms, multi-step chains/2nd-order effects, hidden premises/omitted denominators, live expert disagreement.
- **Strict 2-Domain Repeat Ban:** 9 canonical slugs (`geopolitics`, `trade-industrial-policy`, `monetary-fiscal-policy`, `constitutional-regulatory-law`, `energy-climate`, `healthcare`, `ai-tech-governance`, `urban-labor-markets`, `institutional-sociology`). `conundrum_state.py eligible-domains` mechanically excludes the last 2 domains in `recent_topics` (rolling 12-item window).
- **5-Section `conundrum.md` (`1,500–2,200w`):** (1) Neutral Hard Conundrum & Stakes, (2) Primary Proposal / Institutional Position + URL, (3) Dissenting Primary Critique / *Pūrvapakṣa* + URL, (4) Empirical Data, Base Rates & Omitted Denominators + URLs, (5) Zero-Spoiler Framework Prompt (`300–500w` 3-part structure).

### 3.3 `nalanda-conundrum` (~1,000w Primary Brief + Real-Time Metered Knowledge Packets)
- **Phase 1 Brief Anatomy (`900–1,150w`):** (1) Core Vocabulary & Precision Distinctions (`~200w`, 5–8 terms as Structure-Function-Behavior operational handles), (2) Prior Thinkers' Logical Schemas (`~350w`, 2–4 rival thinkers summarized charitably), (3) Colliding Raw Facts & Hard Cases (`~350w`, highlighting diagnostic absences + base rates), (4) Unresolved Crux (`~100w`, 2–3 open colliding tensions). Passed through a **4-Point Neutrality Self-Audit** and **1-search (3–4 queries) / 2-browse latency budget**.
- **Phase 2A Metered Knowledge Packets (`150–220w`, max 2/turn):** Triggered by the Assistance Dilemma matrix. Excess valid questions are explicitly listed as `Queued for next turn: [topic]`. Every delivered Packet is immediately tested by a **Zero-Orphan Micro-RAM** prompt (*In-Your-Own-Gears Echo* or *2x2 Tension Matrix Cell*).

### 3.4 `unconventional-case-engine` (10-Arena Generation, 3-Tier Difficulty & Python Math Gate)
- **Step 1 Drive Calibration:** Reads `Case History & Mastery Index` (`1qtYHbvTOIlHynE5dy3qXoLN6FDU2Np61FtNdrM5WOK8`) to lock novelty, `<= 60%` blind-spot weighting, and `Current Difficulty Tier` (`Tier 1 -> Tier 2` after 3 clean Tier-1 passes `-> Tier 3` after 3 clean Tier-2 passes).
- **10 Canonical Arenas + Trope Ban:** `municipal-infrastructure`, `ecological-resource-management`, `public-cultural-institutions`, `emergency-disaster-logistics`, `agricultural-water-commons`, `rural-last-mile-health`, `port-maritime-freight`, `waste-circular-systems`, `wildlife-urban-interface`, `legacy-transit-networks`, or `custom:<kebab-case-slug>` rejecting `saas`, `coffee`, `airline`, `retail`, `m-and-a`, `pricing`.
- **3-Tier Difficulty Ladder:** Tier 1 (`4–5` core facts, `0` decoys, clean round-math, `has_twist=true` 100%), Tier 2 (`4–5` core + `1–2` non-binding decoys, clean round-math, ~70% `twist` / ~30% `execution_stress_test`), Tier 3 (`4–5` core + `1–2` decoys, numeric ranges requiring worst-case bound checks + conflicting stakeholder claims, ~70/30 pivot).
- **Dynamic Python Trajectory Gate:** Runs `execute_bash` with `assert` checks verifying every equation in `canonical_solution.key_math` and simulating `coupled-stocks-flows` period-by-period across the entire horizon before printing `MATH_CHECK_OK` and sealing via `case_ops.py init-case`.

### 3.5 `model-lab` — Anti-Slop World Generation Gates Across All 7 Cartridges
1. **`blackbox` (`budget: 0`):** Non-obvious real physical/biological/mechanical system; `100–160w` anonymized texture stripping famous name; sealed `real_system`, `hidden_mechanism`, `core_law`, `shock_test`, `isomorphic_twin`, `rubric` (3).
2. **`forensic` (`budget: 4`):** Grounded engineering/industrial/aviation/SRE incident; `130–200w` anonymized dossier with 1 quiet detail contradicting the decoy; sealed `real_incident`, `competing_hypotheses` (3), `items` (`P1..P6`, cost 1), `shock_test`, `rubric` (3).
3. **`mirror` (`budget: 0`):** Authentic verbatim `250–500w` primary-source excerpt with defensible internal logic and unspoken load-bearing premise; sealed `source_attribution` (withheld if partisan-triggering), `author_worldview_card`, `shock_test`, `rubric` (3).
4. **`blindbet` (`budget: 2` / `1`):** Anonymized `150–220w` T0 decision fork with ticking clock and asymmetric payoff; sealed `latent_state`, `payoff_matrix`, `items` (`C1..C4`, strictly including **1 high-salience, zero-VOI vanity clue**), noisy raw-fact `shock_test`, `rubric` (4).
5. **`fieldcase` (`budget: 5`):** `70–130w` non-MBA physical/civic/operational arena with `>= 3` tensions; sealed `hidden_root_cause`, `world_boundaries` (2–4), `items` (`F1..F6`), `shock_test`, `canonical_solution`, `rubric` (4).
6. **`conundrum` (`budget: 0`):** 14–30d unpaywalled Tier-1 policy/institutional dilemma (`250–400w` inline or Canvas `.md` if `> 400w`); sealed `pack_manifest`, `shock_test` (sharpest omitted denominator), `rubric` (4).
7. **`oxford` (`budget: 0`):** `300–500w` synthesis of 2 opposing primary traditions + 1 historical/institutional hard case; sealed `pack_manifest`, `shock_test` (historical reductio), `rubric` (4).

### 3.6 `practicing-written-communication` (6-Axis Combinatorial Grammar & Orthogonal Diversity)
- **6 Axes (`21,600` raw -> `13,223` coherent after `B01–B16`):** `G01–G12` (12 game families), `T1–T4` (25% uniform), `P1–P5` (power), `C1–C6` (latent core), `M1–M5` (written medium), `R1–R3` (locked 50/30/20 roll weights).
- **Uniform Game-Family Stratification:** Draws `(Tier, Topology)` first, filters `B01–B16` + Drive `--exclude` (last 6 games), stratifies uniformly across surviving `game_family` values so constrained games (`G01`, `G05`, `G08`) are never starved, then samples `(P, C, M)` uniformly.
- **Orthogonal Domain Sampling, Granular Persona Binding & `KS-1..KS-6`:** Rotates across 6 unplayed real-world sectors (excluding every previously played sphere in Drive `Practicing Written Communication - Drill Logs` and generic corporate tropes), binds exact names/numbers/artifacts/BATNAs in a Third-Person Private Card, and verifies all 6 binary pre-launch gates (`KS-1..KS-6`) before emitting Turn 1.

### 3.7 `krishna-puzzle-armory` (198-Puzzle Gold-Tier Archive & Universal Math Briefs)
- **Source Rigor Audit:** 198 verified gold-tier puzzles strictly from Jane Street (45, including 25 visual/grid), The Fiddler on the Proof (50), Quanta Magazine Insights (30), IBM Research Ponder This (29 pen-and-paper only), and Quant Firm Interviews (44). All legacy books, exams, Two Sigma wordplay ciphers, HPC coding sieves, and 12 cross-archive duplicates were purged.
- **Universal Spoiler-Free NCERT Math Brief:** Every dealt puzzle (`exceeds_ncert_10: true` or `false`) ships automatically with a conceptual refresher + unrelated toy example via `armory_manager.py deal`, with zero puzzle-specific hints.


---

## 4. Complete Verbatim Pack Blueprints, Sourcing Rules & Verification Gates

### 4.1 3-Tier Paywall Verbatim Floors & Extended Hard Zero-Spoiler Gate (`user:oxford-tutorial-engine`)
```markdown
- **Contiguous Excerpts (`600–1,200w` each):** Include **1–3 long, contiguous primary excerpts** per batch instead of scattered 150w fragments, preserving the author's internal inferential chain.
- **3-Tier Verbatim Floors (Paywall Realism):**
  1. **Tier 1 — Open-Access Primary Texts (`>= 50%` verbatim):** Public-domain works, open-access primary articles/books, and learner-uploaded primary texts.
  2. **Tier 2 — Open-Access Working-Paper / Preprint Equivalents (`>= 40%` verbatim):** When the published version is paywalled but an open-access working paper, preprint, or institutional equivalent exists. Replace missing rival arguments with neutral, zero-adjective `Premise -> Mechanism -> Implication` reconstructions tagged `[Source Gap: paywalled]`.
  3. **Tier 3 — Paywalled Primary Monographs (Web-Only Mode):** When no open-access primary text or working-paper equivalent exists, lower the verbatim floor to **`>= 20%`** (contiguous open-access commentary/SEP/IEP excerpts + verified short primary quotes), lower the batch target to **`2,000–2,600` words**, and fill the remainder with neutral, zero-adjective **`[Source Gap: paywalled]`** `Premise -> Mechanism -> Implication` reconstructions plus structured **assumption/case tables**.
- **Neutral Transitions (`<= 2` Sentences) & Exemptions:** The **`<= 2`-sentence** cap applies **strictly to inter-excerpt glue**. Structured `Premise -> Mechanism -> Implication` reconstructions, assumption/identification tables, and neutral case setups are exempt while remaining zero-adjective and non-evaluative.
- **Extended Hard Zero-Spoiler Gate:** Use strictly descriptive section headings (Author, Concept, or Case only). Terminate every batch **immediately** after the final excerpt or case block with no closing synthesis, verdict, or preview questions.
```

### 4.2 4-Point Neutrality Self-Audit & Heuer Diagnosticity Rule (`user:nalanda-conundrum`)
```markdown
- **Heuer Diagnosticity Rule:** Include *only* facts that discriminate between competing thinkers' schemas; cut background trivia that fits every side equally. Include at least one concrete **base rate or empirical magnitude** with inline clickable `[Source Title](URL)` links.

### 4-Point Neutrality Self-Audit (Silent, Before Emitting)
- Use neutral descriptive verbs and plain nouns (strip editorial adjectives like *"shortsighted," "inevitable," "naively," "visionary"*).
- Give equal word weight and charitable internal logic to every competing thinker.
- Attribute every value judgment explicitly to a named thinker, primary actor, or dataset.
- End Section 4 on open colliding tensions (strip *"therefore / ultimately / in reality"* synthesis sentences).
```

### 4.3 Six Binary Pre-Launch Verification Gates (`KS-1..KS-6`) (`user:practicing-written-communication`)
```markdown
| Gate | Observable Check | Binary PASS Criterion |
| :--- | :--- | :--- |
| `KS-1` | Coherent Counterpart Motive | Counterpart's opening posture makes concrete psychological, personal, or incentive sense from their perspective (never a caricature villain). |
| `KS-2` | Natural Human Voice & Medium Fit | Turn 1 message uses plain domain-authentic prose matching the rolled Tier and Medium (`M1–M5`), with zero clinical/HR jargon, zero narrator stage directions, and zero unprompted coaching. |
| `KS-3` | Discoverable Hidden Core | `hidden_core` and `reservation_point` can be surfaced naturally within 2–5 turns via ownership, curiosity, criteria, or reality-testing. |
| `KS-4` | Active Anti-Capitulation Lock | In Task Mode, `dialogue_state.py init` exited `0` on `/tmp/p3_state_<salt>.json` with `status == "ACTIVE"`, `concession_gate_open == False`, and concrete `reservation_point` + `batna` populated. In Chat Mode, the 4-State Discrete Tracker is initialized at `Guarded`. |
| `KS-5` | Zero Spoilers in Scene-Setter | Scene-Setter contains zero references or hints to Tier (`T1–T4`), Core (`C1–C6`), Topology (`R1–R3`), Counterpart BATNA, or Counterpart Reservation Point. |
| `KS-6` | Cross-Chat Domain Freshness | Concrete sector/sphere does not match any prior drill title in the Google Drive `Practicing Written Communication - Drill Logs` folder (or earlier in this chat) and excludes generic corporate tropes unless requested via `seed=`. |
```

---

## 5. Complete, Unabridged Executable Code & Schemas

### 5.1 Complete `roll_pass0.py` 6-Axis Combinatorial Roller (`B01–B16` + Uniform Game-Family Stratification)
Verbatim from `user:practicing-written-communication/scripts/roll_pass0.py`:

```python
#!/usr/bin/env python3
"""Stateless OS-entropy 6-Axis Pass 0 roller for Practicing Written Communication."""
import argparse
import json
import secrets
import sys
from typing import Any, Dict, List, Optional, Tuple

AXES: Dict[str, List[str]] = {
    "game_family": [
        "G01_Interpersonal_Domestic_Friction",
        "G02_Boundary_Enforcement_Saying_No",
        "G03_Accountability_Difficult_Feedback",
        "G04_Upward_Pushback_Authority_Alignment",
        "G05_Distributive_Bargaining",
        "G06_Integrative_Multi_Issue_Negotiation",
        "G07_Trust_Repair_Post_Failure",
        "G08_Acute_Deescalation_Stabilization",
        "G09_Horizontal_Persuasion_Coalition",
        "G10_Expository_Clarification_Framing",
        "G11_Cross_Cultural_High_Context_Bridging",
        "G12_Scope_Renegotiation_Covenant_Reset",
    ],
    "tier": [
        "T1_Reactive_Emotional_Layman",
        "T2_Indirect_Passive_Aggressive_Avoidant",
        "T3_Hardball_Distributive_Tactician",
        "T4_Trained_Integrative_Principled_Expert",
    ],
    "power": [
        "P1_Peer_Symmetric",
        "P2_Higher_Power_Counterpart",
        "P3_Lower_Power_Counterpart",
        "P4_High_Trust_Ongoing_At_Risk",
        "P5_One_Shot_Low_Trust_Adversarial",
    ],
    "latent_core": [
        "C1_Unstated_Identity_Threat",
        "C2_Hidden_Practical_Constraint",
        "C3_Misaligned_Incentives_Asymmetric_BATNA",
        "C4_Sunk_Cost_Face_Saving_Trap",
        "C5_Accumulated_Unspoken_Grievance",
        "C6_Third_Party_Audience_Forwardability",
    ],
    "medium": [
        "M1_Rapid_Text_Chat_Barrage",
        "M2_Formal_Email_Thread",
        "M3_Semi_Public_Group_Channel",
        "M4_Structured_Written_Proposal_Counteroffer",
        "M5_Formal_Escalation_Complaint_Notice",
    ],
    "topology": [
        "R1_Integrative_WinWin_ZOPA",
        "R2_Tight_Distributive_Boundary",
        "R3_No_Deal_Walk_Away_Optimal",
    ],
}

NEGOTIATION_GAMES = {"G03", "G04", "G05", "G06", "G09", "G12"}


def is_coherent(g: str, t: str, p: str, c: str, m: str, r: str) -> bool:
    """Enforce the 16 principled pairwise incompatibility bans (B01-B16)."""
    if g == "G04_Upward_Pushback_Authority_Alignment" and p in {
        "P1_Peer_Symmetric",
        "P3_Lower_Power_Counterpart",
        "P5_One_Shot_Low_Trust_Adversarial",
    }:
        return False
    if g == "G09_Horizontal_Persuasion_Coalition" and p == "P3_Lower_Power_Counterpart":
        return False
    if g == "G01_Interpersonal_Domestic_Friction" and (
        p == "P5_One_Shot_Low_Trust_Adversarial"
        or m in {
            "M4_Structured_Written_Proposal_Counteroffer",
            "M5_Formal_Escalation_Complaint_Notice",
        }
    ):
        return False
    if g == "G05_Distributive_Bargaining" and r == "R1_Integrative_WinWin_ZOPA":
        return False
    if p == "P5_One_Shot_Low_Trust_Adversarial" and c == "C5_Accumulated_Unspoken_Grievance":
        return False
    if g == "G07_Trust_Repair_Post_Failure" and p == "P5_One_Shot_Low_Trust_Adversarial":
        return False
    if t == "T4_Trained_Integrative_Principled_Expert" and m == "M1_Rapid_Text_Chat_Barrage":
        return False
    if t == "T1_Reactive_Emotional_Layman" and m == "M4_Structured_Written_Proposal_Counteroffer":
        return False
    if t == "T2_Indirect_Passive_Aggressive_Avoidant" and g == "G08_Acute_Deescalation_Stabilization":
        return False
    if g == "G08_Acute_Deescalation_Stabilization" and m == "M4_Structured_Written_Proposal_Counteroffer":
        return False
    if t == "T4_Trained_Integrative_Principled_Expert" and g == "G08_Acute_Deescalation_Stabilization":
        return False
    if g == "G12_Scope_Renegotiation_Covenant_Reset" and p == "P5_One_Shot_Low_Trust_Adversarial":
        return False
    if g == "G07_Trust_Repair_Post_Failure" and r == "R3_No_Deal_Walk_Away_Optimal":
        return False
    if g == "G08_Acute_Deescalation_Stabilization" and r == "R3_No_Deal_Walk_Away_Optimal":
        return False
    if g == "G10_Expository_Clarification_Framing" and r == "R3_No_Deal_Walk_Away_Optimal":
        return False
    if g == "G11_Cross_Cultural_High_Context_Bridging" and t == "T3_Hardball_Distributive_Tactician":
        return False
    return True


def resolve_prefix(axis: str, prefix: Optional[str]) -> Optional[str]:
    if not prefix:
        return None
    norm = prefix.strip().upper()
    if not norm:
        return None
    matches = [v for v in AXES[axis] if v.upper().startswith(norm)]
    if len(matches) != 1:
        raise ValueError(f"Invalid or ambiguous {axis} filter: {prefix}")
    return matches[0]


def topology_from_mod20(n: int) -> str:
    n %= 20
    if n <= 9:
        return "R1_Integrative_WinWin_ZOPA"
    if n <= 15:
        return "R2_Tight_Distributive_Boundary"
    return "R3_No_Deal_Walk_Away_Optimal"


def roll(
    game: Optional[str] = None,
    tier: Optional[str] = None,
    medium: Optional[str] = None,
    topology: Optional[str] = None,
    exclude_games: Optional[List[str]] = None,
    seed: Optional[str] = None,
) -> Dict[str, Any]:
    g_pin = resolve_prefix("game_family", game)
    t_pin = resolve_prefix("tier", tier)
    m_pin = resolve_prefix("medium", medium)
    r_pin = resolve_prefix("topology", topology)
    excl = {resolve_prefix("game_family", x) for x in (exclude_games or [])}
    seed_clean = seed.strip() if seed and seed.strip() else None

    for _ in range(100):
        mod20 = secrets.randbelow(20)
        t_sel = t_pin or AXES["tier"][secrets.randbelow(4)]
        r_sel = r_pin or topology_from_mod20(mod20)

        by_game: Dict[str, List[Tuple[str, str, str, str, str, str]]] = {}
        for g in AXES["game_family"]:
            if (g_pin and g != g_pin) or (not g_pin and g in excl):
                continue
            candidates = [
                (g, t_sel, p, c, m, r_sel)
                for p in AXES["power"]
                for c in AXES["latent_core"]
                for m in AXES["medium"]
                if (not m_pin or m == m_pin)
                if is_coherent(g, t_sel, p, c, m, r_sel)
            ]
            if candidates:
                by_game[g] = candidates

        if by_game:
            surviving_games = sorted(by_game.keys())
            g_chosen = surviving_games[secrets.randbelow(len(surviving_games))]
            game_pool = by_game[g_chosen]
            chosen = game_pool[secrets.randbelow(len(game_pool))]
            salt = secrets.token_hex(4)
            win_mode = "negotiation" if g_chosen[:3] in NEGOTIATION_GAMES else "relational"
            mandate = (
                "Anchor concrete persona and operational details to the user seed while preserving hidden tier, core, and topology."
                if seed_clean
                else "Apply Orthogonal Domain Sampling (unplayed sector dimension + concrete operational artifact) and Granular Persona Binding."
            )
            return {
                "entropy_salt": salt,
                "state_path_suggestion": f"/tmp/p3_state_{salt}.json",
                "mod20_roll": None if r_pin else mod20,
                "topology_pinned": bool(r_pin),
                "surviving_game_count": len(surviving_games),
                "candidate_pool_size": len(game_pool),
                "game_family": chosen[0],
                "win_mode": win_mode,
                "tier": chosen[1],
                "power": chosen[2],
                "latent_core": chosen[3],
                "medium": chosen[4],
                "topology": chosen[5],
                "seed": seed_clean,
                "anti_collapse_mandate": mandate,
            }

    raise ValueError(
        "No coherent 6-axis tuple satisfies the supplied filters (check bans B01-B16 or --exclude list)."
    )
```

### 5.2 Complete Domain-Repeat Ban, Spine Parser & Arena/Trope Validators
Verbatim from `conundrum_state.py`, `state_ops.py`, and `case_ops.py`:

```python
# From conundrum_state.py — Strict 2-Domain Repeat Ban
CANONICAL_DOMAINS = (
    "geopolitics",
    "trade-industrial-policy",
    "monetary-fiscal-policy",
    "constitutional-regulatory-law",
    "energy-climate",
    "healthcare",
    "ai-tech-governance",
    "urban-labor-markets",
    "institutional-sociology",
)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_topic_entry(entry):
    if not isinstance(entry, str):
        return None
    parts = [p.strip() for p in entry.split("|")]
    if len(parts) != 3 or not all(parts):
        return None
    dt, domain, slug = parts
    if not DATE_RE.match(dt):
        return None
    if domain not in CANONICAL_DOMAINS:
        return None
    return dt, domain, slug


def get_banned_and_eligible_domains(recent_topics):
    banned = []
    for entry in reversed(recent_topics or []):
        parsed = parse_topic_entry(entry)
        if not parsed:
            continue
        domain = parsed[1]
        if domain not in banned:
            banned.append(domain)
        if len(banned) == 2:
            break
    eligible = [d for d in CANONICAL_DOMAINS if d not in banned]
    return banned, eligible


# From state_ops.py — Dynamic 112-Unit Humanities Spine Parser
def load_spine_units():
    if not os.path.exists(SPINE_PATH):
        return []
    units = []
    with open(SPINE_PATH, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("|"):
                continue
            parts = [c.strip() for c in line.strip("|").split("|")]
            if len(parts) >= 2 and parts[0].isdigit():
                units.append(parts[1].strip("`"))
    return units


def lookup_spine_unit(spine_index):
    units = load_spine_units()
    if 0 <= spine_index < len(units):
        return units[spine_index]
    return None


# From case_ops.py — Arena & MBA-Trope Enforcement
CANONICAL_ARENAS = frozenset(
    {
        "municipal-infrastructure",
        "ecological-resource-management",
        "public-cultural-institutions",
        "emergency-disaster-logistics",
        "agricultural-water-commons",
        "rural-last-mile-health",
        "port-maritime-freight",
        "waste-circular-systems",
        "wildlife-urban-interface",
        "legacy-transit-networks",
    }
)
KEBAB_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
BANNED_MBA_TROPES = ("saas", "coffee", "airline", "retail", "m-and-a", "pricing")


def validate_arena(arena_raw):
    if not non_empty_str(arena_raw):
        raise ValueError("Missing or empty required string field: arena")
    arena = arena_raw.strip()
    if arena in CANONICAL_ARENAS:
        return arena
    if arena.startswith("custom:"):
        slug = arena[len("custom:") :]
        if not KEBAB_SLUG_RE.match(slug):
            raise ValueError(
                f"Invalid custom arena slug '{arena}': must match custom:<kebab-case-slug>"
            )
        for trope in BANNED_MBA_TROPES:
            if trope in slug:
                raise ValueError(
                    f"Arena '{arena}' contains rejected MBA trope '{trope}'"
                )
        return arena
    raise ValueError(
        f"Invalid arena '{arena}': must be one of the 10 canonical slugs or custom:<kebab-case-slug>"
    )
```

### 5.3 Complete `armory_manager.py` Stateless Puzzle Deal with Universal Spoiler-Free Math Brief
Verbatim from `user:krishna-puzzle-armory/scripts/armory_manager.py`:

```python
def cmd_deal(args):
    db = load_db()
    used = parse_exclude_ids(args.exclude_ids)
    candidates = [p for p in db if p["id"].upper() not in used]

    if args.gold_only:
        candidates = [p for p in candidates if p.get("clue_tier") == "gold"]
    if args.visual_only:
        candidates = [p for p in candidates if p.get("has_visual_diagram")]
    if args.archive:
        candidates = [p for p in candidates if _matches_archive(p, args.archive)]
    if args.domain:
        q = args.domain.lower()
        candidates = [
            p for p in candidates
            if q in p["domain"].lower()
            or q in p["id"].lower()
            or q in p["source"].lower()
            or q in (p.get("archive") or "").lower()
        ]
    if args.difficulty:
        q = args.difficulty.strip().lower()
        candidates = [p for p in candidates if p["difficulty"].strip().lower() == q]

    if not candidates:
        print("ERROR: No unseen puzzles match the specified filter criteria. Try broadening archive/domain/difficulty.")
        sys.exit(1)

    if args.seed is not None:
        random.seed(args.seed)
    chosen = random.choice(candidates)

    ncert_label = "Yes (Beyond NCERT Class 10)" if chosen.get("exceeds_ncert_10") else "No (Within NCERT Class 10)"
    topics = ", ".join(chosen.get("prerequisite_topics") or [])

    print("=== DEALT PUZZLE (STATEMENT + MATH BRIEF — CLUES & SOLUTION HIDDEN) ===")
    print(f"ID:            {chosen['id']}")
    print(f"Title:         {chosen['title']}")
    print(f"Archive:       {chosen.get('archive', 'Web Archive')}")
    print(f"Source:        {chosen['source']}")
    print(f"Source URL:    {chosen.get('source_url', '')}")
    print(f"Domain:        {chosen['domain']}")
    print(f"Difficulty:    {chosen['difficulty']}")
    print(f"Clue Tier:     {chosen.get('clue_tier', 'gold')}")
    print(f"Beyond 10th:   {ncert_label}")
    print(f"Topics:        {topics}")
    if chosen.get("has_visual_diagram"):
        print(f"Visual Grid:   Yes — {chosen.get('visual_note', 'ASCII/Markdown diagram embedded below.')}")
    print("\n--- PROBLEM STATEMENT ---")
    print(chosen["statement"])
    print("\n--- MATH BRIEF (SPOILER-FREE CONCEPT REFRESHER) ---")
    print(chosen.get("math_brief", ""))
    print("\n[REMINDER FOR KRISHNA: Record this ID in memory 'topics/krishna_puzzle_ledger' via memory_save so it is never repeated across future sessions. Present the Problem Statement, Source URL, and Math Brief together. Do NOT reveal any clues or the solution until Vibhor attempts the puzzle.]")
```

---

## 6. Antigravity IDE Implementation & Integration Blueprint

### 6.1 End-to-End Pack Generation & Downstream Content Pipeline
```mermaid
flowchart TD
    A["Select Eligible Domain / Arena / Spine Unit / 6-Axis Roll<br/>(2-Domain Ban / MBA-Trope Ban / B01-B16 / Drive Exclusions)"] --> B["Primary Sourcing & World Drafting<br/>(Tier-1 OA Search+Browse / Pre-Seal Auto-Retry / Anonymization)"]
    B --> C["Pre-Seal Verification Gates<br/>(Python Trajectory Math Gate / 4-Point Neutrality / KS-1..6 / Verbatim Floor)"]
    C --> D["Materialize Pack + Seal Ground Truth<br/>(conundrum.md / batch_N.md / .sealed_*.b64)"]
    D --> E["Compress <=200w pack_manifest into Session JSON<br/>(Enable PACKS_MISSING multi-chat continuity via STATE_SYNC v1)"]
    E --> F["Downstream Content Generation from Pack<br/>(BATCH_N_QA / Tarka Collisions / Metered 150-220w Packets + Zero-Orphan Micro-RAM / Gated Unlocks / Blind Launch)"]
```

### 6.2 Anti-Slop & Continuity Validation Test Suite
1. **Combinatorial Ban Proof (`roll_pass0.py`):** Enumerate all `21,600` 6-axis tuples -> assert `sum(is_coherent(...)) == 13223` (`R1: 4455`, `R2: 4977`, `R3: 3791`). Pass `--game G05 --topology R1` -> assert non-zero exit (ban `B04`).
2. **2-Domain Repeat Ban Test (`conundrum_state.py`):** Populate `recent_topics` with last 2 domains `geopolitics` and `healthcare` -> assert `eligible-domains` excludes both and `complete-block --topic "2026-11-29 | healthcare | test"` exits `COMPLETE_DENIED`.
3. **MBA-Trope & Word-Count Guard (`case_ops.py`):** Pass `arena="custom:saas-retention"` or a 60-word `messy_prompt` to `init-case` -> assert `INIT_DENIED`.
4. **`PACKS_MISSING` Continuity Test:** Export `[STATE_SYNC v1]`, delete `packs/active/`, run `import-sync` -> assert `IMPORT_OK` and `PACKS_MISSING` emitted while `pack_manifest` remains intact in `active_session.json`.
5. **Zero-Spoiler Deal Test (`armory_manager.py`):** Run `deal --exclude-ids "JS-MATH-001"` -> assert `JS-MATH-001` never returned, `math_brief` is printed, and zero text from `socratic_clues` or `solution` appears in stdout.
