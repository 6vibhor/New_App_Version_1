# Master Product & Architecture Blueprint — Personal Socratic Thinking & Live-Conundrum Engine

**Target Reader:** Antigravity IDE (Gemini Hydrogen High)  
**Frontend:** Obsidian Vault (Reading Room & 10-Year Knowledge Map — **no custom web app**)  
**Sparring Partner & Control Room:** Antigravity (Gemini Hydrogen High)  
**Backend:** Local AI Server (LanceDB + SQLite Vault, 8 Nemotron Models behind a 36-RPM Proxy, Deterministic State & Rubric Kernel, and `live_news_ingestor.py`)  
**Deep-Dive Specs:** Companion files `01-argumentation-implementation.md` through `06-knowledge-pack-and-content-generation-implementation.md`

---

## 1. What We Are Building (North Star & Core Philosophy)

We are building a **personal, 10-year adversarial thinking and study system** that turns passive reading into rigorous causal modeling, dialectical disputation, and cross-domain transfer.

The system unifies two knowledge worlds inside one shared **LanceDB + SQLite vault**:
1. **The Foundational Library (300+ Books & Canonical Texts):** Political philosophy, constitutional law, federalism, institutional economics, epistemology, game theory, and history (anchored by a structured multi-year curriculum).
2. **Live Breaking-News & Policy Conundrums:** Real-time, high-complexity current affairs (e.g., *SIR [Special Intensive Revision] & Delimitation in India*, central bank policy clashes, AI governance, constitutional rulings) ingested on demand in 20–40 seconds so live empirical facts collide directly with foundational theory from the 300+ books.

### Core Design Ethos
- **Obsidian is the Reading Room; Antigravity is the Sparring Arena.** Do **not** build or maintain a custom web frontend. Markdown + YAML frontmatter + Obsidian backlinks give us a distraction-free reading surface on laptop and phone and a permanent, visually linked 10-year knowledge graph for zero UI maintenance cost.
- **Zero Spoilers, Zero Sycophancy, Fail-Closed Rigor.** The learner never sees counter-arguments, hidden root causes, or grading rubrics before committing to a model. Praise and vague partial credit are banned. Every turn enforces causal mechanisms (`A -> B -> C`), forced sacrifices, and falsifiable predictions, and every session closes through a fail-closed audit before logging permanent takeaways back into Obsidian.
- **High-Level Intent First, Deep Specs on Demand.** This master document defines *what* we are building, *why* each boundary exists, and *which invariants are non-negotiable*. Antigravity Hydrogen High has full engineering autonomy on implementation details (server framework, async workers, caching, Obsidian templates) as long as the locked invariants below are preserved. Whenever you need exact prompt contracts, move taxonomies, JSON schemas, or unabridged Python state-machine code, pull them directly from `01`–`06`.

---

## 2. System Architecture & Freedom-vs.-Lock Boundaries

```mermaid
flowchart TB
    subgraph OBS["Obsidian Vault (Frontend — Reading Room & Knowledge Map)"]
        D0["00_Dashboard/<br/>Current unit, active conundrums, recent logs"]
        D1["01_Briefs/<br/>01_learner_brief.md (neutral, spoiler-free)"]
        D2["02_Live_Conundrums/<br/>YYYY-MM-DD_Topic/ (brief + source links)"]
        D3["03_Reference_Vaults/<br/>02_exhaustive_vault.md (optional deep primary excerpts)"]
        D4["04_Debate_Logs/<br/>Final thesis, falsifier, broken claims, 7-Op Post-Mortem, Transfer Law"]
    end

    subgraph HIDDEN["Sealed Backend Storage (STRICTLY OUTSIDE Obsidian Vault)"]
        H1["03_tutor_ammo.md<br/>Counter-arguments, omitted denominators, reductios"]
        H2[".sealed_rubric.b64 & .sealed_case.b64<br/>Upfront Base64-sealed binary invariants"]
        H3["Session State JSON & SQLite<br/>Ledgers, closure flags, move rotation, caps"]
    end

    subgraph BACKEND["Local AI Backend Server"]
        ING["live_news_ingestor.py<br/>RSS/GDELT/DDG + trafilatura + PyMuPDF triage"]
        LDB[("LanceDB + SQLite Vault<br/>Leg A: live_news (14-30d)<br/>Leg B: 300+ local_book / web_portal")]
        PROXY["36-RPM Proxy -> 8 Nemotron Models<br/>Bolt E4B | Parse | OCR-v2 | Embed-8B | Rerank-8B | Ultra 550B"]
        KERN["Deterministic State & Grading Kernel<br/>Lint gates, rotation, zombie firewall, fail-closed unseal"]
    end

    subgraph IDE["Antigravity IDE (Gemini Hydrogen High — Control Room & Sparring Partner)"]
        SPARR["Live Socratic Sparring<br/>Single-Strike turns, verbatim anchors, 5-Rung Ladder"]
        GATE["Phase-Gate Orchestration<br/>Pack synthesis, rubric sealing, cold grading via Ultra 550B"]
    end

    ING --> PROXY
    PROXY --> LDB
    LDB -->|"Two-Leg Cross-Corpus Collision"| GATE
    GATE -->|"Writes clean Markdown + YAML"| OBS
    GATE -->|"Seals hidden ammo & rubrics"| HIDDEN
    OBS -.->|"User reads offline"| SPARR
    SPARR <-->|"Reads ammo & validates every turn"| KERN
    KERN <--> HIDDEN
    KERN -->|"Writes completed session log"| D4
    KERN -->|"Updates status"| D0
```

### What Is Locked vs. Where Antigravity Hydrogen High Has Full Autonomy

| Locked Invariants (Non-Negotiable) | Open Engineering Space (Antigravity's Choice) |
| :--- | :--- |
| **Frontend is Obsidian only** (Markdown + YAML + backlinks; no custom web app). | Backend stack (e.g., FastAPI, Typer CLI, or MCP server bridging Antigravity and the local backend). |
| **Hard Spoiler Isolation:** `03_tutor_ammo.md`, sealed rubrics (`.sealed_*.b64`), and hidden ground truth live **outside** the Obsidian vault (or in an Obsidian-ignored hidden directory). | Exact async worker / queue architecture for respecting the 36-RPM proxy rate limit across P1/P2 endpoints. |
| **Dual-Leg Cross-Corpus Retrieval:** Live news (`source_type="live_news"`) must collide with the 300+ foundational books (`source_type IN ("local_book", "web_portal")`) inside the same LanceDB + SQLite vault. | Chunking strategy, LanceDB table partitioning/TTL cleanup for ephemeral live news, and SQLite schema indexing. |
| **Deterministic State Enforcement:** Lint caps (`<= 1`), Socratic repair caps (`<= 2`), micro-repair caps (`<= 2`), active-move rotation, zombie premise tracking, and fail-closed rubric unsealing must be enforced programmatically—never left purely to LLM memory. | Obsidian Dataview queries, Templater hooks, or dashboard auto-refresh scripts for `00_Dashboard/`. |
| **Anti-Sycophancy & Verbatim Anchoring:** Zero ego praise, strict Single-Strike active turns (`60–120w`, `<= 140w`, max 1 `?`), verbatim learner quotes on every non-opening probe, and cold/unbiased grading. | Logging, telemetry, local caching of RSS/HTML fetches, and CLI ergonomics for starting/resuming sessions. |

---

## 3. Obsidian Frontend Design & Spoiler-Isolation Contract

Obsidian serves strictly as the **Reading Room & Permanent Knowledge Map**. Every generated file uses clean Markdown with structured YAML frontmatter so notes link automatically across a 10-year study horizon.

### Vault Directory Structure
```text
ObsidianVault/
├── 00_Dashboard/
│   └── Home.md                          # Master home note: current spine unit, active live conundrums, recent debate logs
├── 01_Briefs/
│   └── <YYYY-MM-DD>_<unit_slug>/
│       └── 01_learner_brief.md          # Distraction-free, neutral, zero-spoiler reading brief (~1,000w or batch pack)
├── 02_Live_Conundrums/
│   └── 2026-11-29_SIR_Delimitation/
│       ├── 01_learner_brief.md          # Neutral live-news + foundational-theory conundrum brief
│       └── sources.md                   # Verified Tier-1 primary source URLs, dates, and key tables
├── 03_Reference_Vaults/
│   └── <YYYY-MM-DD>_<slug>/
│       └── 02_exhaustive_vault.md       # Optional uncapped deep dossier with full contiguous primary excerpts & tables
└── 04_Debate_Logs/
    └── <YYYY-MM-DD>_<slug>_DebateLog.md # Permanent session record with [[Concept]] and [[Thinker]] backlinks

# STRICTLY OUTSIDE ObsidianVault/ (or ignored hidden backend directory):
.thinking_engine_state/
├── ammo/
│   └── <session_id>/03_tutor_ammo.md    # Counter-arguments, omitted denominators, reductios, shock tests
├── sealed/
│   └── <session_id>.sealed_rubric.b64   # Base64-sealed binary invariants (unsealed only at FINAL_SUBMISSION)
└── sessions/
    └── <session_id>.json                # Active ledger, closure flags, last_turn_plan, broken_or_updated
```

### Required YAML Frontmatter for `04_Debate_Logs/` Notes
Every completed session automatically writes one clean Obsidian note to `04_Debate_Logs/` containing:
- **YAML Metadata:** `session_id`, `date`, `mode` (`live_conundrum | book_spine | model_lab | case`), `topic_slug`, `domain`, `thinkers` (list), `concepts` (list), `broken_operation` (from the 7-Op Post-Mortem), `invariants_passed`, `zombies_at_close`, `status`.
- **Body Sections:**
  1. **Conundrum & Extraction Target** (1–2 sentences + backlink to `[[01_learner_brief]]`).
  2. **Final Defended Thesis & 4-Part Hard Falsifier** (`Metric/Event + Direction/Threshold + Time Horizon -> Model Change`).
  3. **Broken Premises (Tombstoned Claims)** — what broke under collision and why.
  4. **Full-Arc 7-Operation Post-Mortem** — 1 Held Strong operation + 1 Primary Breakpoint (with verbatim anchor, exact failure signature, and feed-forward retrieval cue).
  5. **Structure-Mapped Cross-Domain Transfer Law** — 1-sentence invariant causal law mapped onto a remote domain, tagged with `[[Transfer_Law]]` backlinks so patterns connect visually in Obsidian Graph View across years of study.

---

## 4. New Feature Specification: Live Breaking-News Conundrum Engine (`live_news_ingestor.py`)

Static books cannot supply live facts for unfolding institutional crises (such as **SIR [Special Intensive Revision] & Delimitation in India**). `live_news_ingestor.py` solves this by ingesting verified, asymmetric open-access reporting from the last **14–30 days** into the exact same **LanceDB + SQLite vault** as the 300+ foundational books, enabling real-time cross-corpus collision in **~20–40 seconds total**.

### End-to-End 5-Stage Pipeline (Using the 8 Nemotron Models + 36-RPM Proxy)

#### Stage 1 — Asymmetric Query Expansion (`Nemotron 3.5 Bolt E4B`, 1 call on P1)
Given a user topic (e.g., `"SIR & Delimitation in India"`), generate **4 targeted search queries** covering four mandatory, asymmetric angles:
1. **Primary Official / Statutory Record:** Election Commission of India (ECI) notifications, Delimitation Commission orders, Supreme Court filings/judgments, PRS India legislative briefs.
2. **Proponent / Institutional Case:** Constitutional/demographic rationale, one-person-one-vote arithmetic, administrative accuracy arguments.
3. **Dissenting / Adversarial Critique:** Federalism asymmetry, southern states' population-control penalty, voter disenfranchisement or procedural critiques.
4. **Empirical Data & Historical Base Rates:** 1976 (42nd) and 2002 (84th) freeze amendments, census projections, state-wise seat-share tables, historical revision benchmarks.

#### Stage 2 — High-Rigor Open-Source Discovery (0 NIM calls)
- Query **Google News RSS** (`https://news.google.com/rss/search?q=...`, zero API key needed) combined with **GDELT / DuckDuckGo** over a rolling **14-day window** (auto-widening to **30 days** only if fewer than 2 opposing unpaywalled analytical positions are found).
- Filter strictly against a **Tier-1 Open-Access News & Institutional Allowlist**:
  - *Indian Institutional & Legal:* `prsindia.org`, `eci.gov.in`, `sci.gov.in`, `livelaw.in`, `barandbench.com`, `ideasforindia.in`, `thehindu.com`, `indianexpress.com`, `rbi.org.in`
  - *Global Policy, Multilateral & Analytical:* `carnegieendowment.org`, `brookings.edu`, `chathamhouse.org`, `cfr.org`, `piie.com`, `voxeu.org`, `bis.org`, `imf.org`, `worldbank.org`, `lawfaremedia.org`, `theguardian.com`, `bbc.com`, `aljazeera.com`, `reuters.com`, `aeon.co`, `worksinprogress.co`, `arxiv.org`
- **Hard Exclusions:** Auto-skip paywalled domains (or any fetched HTML returning `< 300` words of body text), clickbait aggregators, Wikipedia, and opinion-only blogs lacking primary citations.
- **Pre-Seal Verification Gate:** Require **>= 2 opposing full-text analytical positions** before proceeding to synthesis (abort and retry query expansion up to 3 times if paywalls block both sides).

#### Stage 3 — Fast Extraction & PDF Triage (0–4 NIM calls on P1/P2)
- **HTML Articles:** Extract via `trafilatura` (strips ads/navigation; preserves tables, publication dates, bylines, and exact canonical `source_url`).
- **Official PDFs (ECI orders, PRS briefs, court judgments, statistical tables):** Run local **PyMuPDF (`fitz`) triage** first—extract clean text pages locally at zero NIM cost, and route **only** table-heavy, chart, or scanned pages to `nemotron-3.5-parse` or `nemotron-ocr-v2` across P1/P2.

#### Stage 4 — Fast Ephemeral/Tagged Embedding (`nemotron-3.5-embed-8b`, 1–3 calls on P1)
- Chunk the 8–15 freshly scraped articles/briefs (~15k–40k words total -> ~50–100 child chunks -> 1–2 batched embedding calls).
- Upsert into **LanceDB** (with source provenance in SQLite) carrying mandatory metadata:
  - `source_type = "live_news"`
  - `topic_slug = "<slug>"` (e.g., `"sir_delimitation_2026"`)
  - `published_date = "YYYY-MM-DD"`
  - `source_url`, `publisher`, `angle` (`official | proponent | dissent | empirical`)

#### Stage 5 — Cross-Corpus Collision (`nemotron-3.5-rerank-8b` + `nemotron-3-ultra-550b-a55b`)
Run **two parallel retrieval legs** against LanceDB and rerank/merge them:
- **Leg A (`source_type = "live_news"` AND `topic_slug = current`):** Pulls the freshest facts, legal arguments, seat-share projections, omitted denominators, and opposing institutional critiques from the last 14–30 days.
- **Leg B (`source_type IN ("local_book", "web_portal")`):** Pulls deep foundational theory from the user's 300+ books (e.g., Rawls on political legitimacy, Ambedkar's Constituent Assembly debates, Buchanan & Tullock on constitutional choice, comparative federalism, Tsebelis on veto players, Olson on collective action).

Using the merged cross-corpus bundle, `nemotron-3-ultra-550b-a55b` generates **three distinct artifacts** in one phase-gate pass:
1. **`01_learner_brief.md`** (written to `ObsidianVault/02_Live_Conundrums/<YYYY-MM-DD>_<Topic>/`): Neutral, zero-spoiler ~1,000–1,800w brief presenting operational vocabulary, competing live positions + foundational lenses, colliding empirical data/base rates, and open tensions (passes the 4-Point Neutrality Self-Audit).
2. **`02_exhaustive_vault.md`** (written to `ObsidianVault/03_Reference_Vaults/`): Optional uncapped primary dossier containing full contiguous excerpts, statutory clauses, and statistical tables with exact clickable URLs.
3. **`03_tutor_ammo.md` + `.sealed_rubric.b64`** (written strictly to `.thinking_engine_state/`, **hidden from Obsidian**): Sharpest dissenting counter-anchors, omitted denominators, historical reductios, shock tests, and 3–5 binary structural rubric invariants sealed before Turn 1.

---

## 5. Model Routing & 36-RPM Proxy Allocation

To stay comfortably inside the **36-RPM proxy** while keeping total topic-to-debate latency at **20–40 seconds**, assign each model strictly to its highest-leverage cognitive role:

| Pipeline Role | Assigned Model | Proxy / Budget | Why This Split Works |
| :--- | :--- | :--- | :--- |
| Asymmetric Query Expansion | `Nemotron 3.5 Bolt E4B` | 1 call (P1) | Sub-second structured JSON query fan-out. |
| Scanned / Table PDF Extraction | `nemotron-3.5-parse` / `nemotron-ocr-v2` | 0–4 calls (P1/P2) | Only invoked after local PyMuPDF triage flags non-text/table pages. |
| Chunk Embedding | `nemotron-3.5-embed-8b` | 1–3 batched calls (P1) | Embeds 50–100 live-news chunks in 1–2 seconds. |
| Dual-Leg Reranking | `nemotron-3.5-rerank-8b` | 1–2 calls (P1/P2) | Sharpens Leg A (live news) and Leg B (300+ books) before synthesis. |
| **Live Sparring & Socratic Turns** | **Gemini Hydrogen High (Antigravity)** | Live chat loop | Fast, razor-sharp Single-Strike turns, verbatim quote anchoring, persona discipline, and interactive control. |
| **Heavy Phase Gates & Cold Grading** | **`nemotron-3-ultra-550b-a55b`** | Phase boundaries only | Synthesizes Brief + Ammo + Sealed Rubric at Turn 0; executes Cold Anti-Sycophantic Grading, Fail-Closed Audits, 7-Op Post-Mortem, and Transfer Law at Close. |

---

## 6. The Six Core Pedagogical Subsystems (Behavioral Contracts)

Antigravity Hydrogen High should implement the following six behavioral contracts across every session mode (Live Conundrum, Book Spine Tutorial, Model Lab Cartridge, or Operational Case). Full verbatim prompts, schemas, and Python state-machine code live in `01`–`06`:

1. **Argumentation (`01-argumentation-implementation.md`):**
   - Drive every debate through the 8-Step Cognitive Loop (`Analyze -> Evaluate -> Synthesize -> Build Logical Schema -> Question Yourself -> Break Model -> Rebuild -> Multi-Angle View`) under **Vāda Discipline** (shared-evidence collision + constructive repair demands, never wordplay gotchas or fake objections).
   - Enforce three non-negotiable milestones: a **Pūrvapakṣa steelman** (passing 4 checks), **Uttarapakṣa rotated cross-examination** (with automatic `Obligationes` positio-lock if the learner shifts their thesis twice in 3 turns or dodges with *"it depends"*), and a **4-Part Hard Falsifier** (`Observable Metric/Event + Direction/Threshold + Time Horizon -> Specific Model Change`).
   - Maintain a **Zombie Premise Firewall**: tombstoned broken claims cannot be resurrected in later turns or the final submission.
2. **Question Generation (`02-question-generation-implementation.md`):**
   - Require a **Pre-Turn Silent Critic (`turn_plan`)** (`target_failure_mode`, `anti_dodge_lock`, `why_not_hint`) before every active probe, impasse hint, or micro-repair turn.
   - Obey the **Single-Strike Turn Contract** (`60–120w` target, `140w` hard ceiling, 1 cognitive operation, max 1 `?`), **Strict Active-Move Rotation** (never repeat the same active move on consecutive turns), **Universal Verbatim Quote Anchors**, and **Raw Facts / Zero Pre-Computation** on shocks.
   - Use the **5-Rung Stuck-State Ladder** (Smart Rung-1 entry + Rung-4 Fading Reset) and **4-Lens Compass** (*Incentives, Magnitudes, Discriminating Probe, Second-Order Break*) to coach question quality without leaking answers.
3. **Answer Analysis (`03-answer-analysis-implementation.md`):**
   - Enforce fail-closed **Intake Lint Gates** (`lint_rewrites <= 1`) requiring a Single-Bottleneck Mechanism (`A -> B -> C`), Forced-Sacrifice Trade-Off Rule (banning hedging verbs like *balance/optimize/harmonize*), and 4-Part Hard Falsifier before entering disputation.
   - Classify errors by **Misconception Grain Size** (*False Belief*, *Flawed Mental Model*, *Ontological Category Mistake*, *Cause vs. Enabler*), cure jargon mimicry with the **Plain-Language Strip**, run the **Silent 5-Fallacy Scanner**, and verify all quantitative claims deterministically in Python.
4. **Grading Generation & Active Grading (`04-grading-generation-and-active-grading-implementation.md`):**
   - Enforce **Fail-Closed Completion** (`COMPLETE_DENIED -> MANDATORY_MICRO_REPAIR [cap 2 turns] -> COMPLETE_OK`, with `--unresolved-gap` permitted only after cap exhaustion).
   - During post-unseal micro-repair, withhold `03_tutor_ammo.md` and canonical solutions, stating only the broken invariant or zombie contradiction in `<= 15` words with zero mechanism echo.
   - Run **Cold Anti-Sycophantic Verification** (context-isolated from sparring prose, executing the Yin et al. 2-Pass Bias-Audit Protocol) and close with the **Full-Arc 7-Operation Post-Mortem** (1 Held Strong + 1 Primary Breakpoint) and a **Structure-Mapped Cross-Domain Transfer Law** (with Structure-Violating Check).
5. **Rubric Generation & Active Rubric Use (`05-rubric-generation-and-active-rubric-use-implementation.md`):**
   - Generate 3–5 binary structural invariants (`PASS`/`FAIL`, or split into `process` vs. non-compensatory `gatekeeper` invariants) upfront and Base64-seal them before Turn 1 so goalposts never move.
   - Allow at most **1** phase-locked **`rubric_amendment`** during active disputation as an interpretive lens only (never unsealing the file or changing invariant count `N`).
   - Require `N/N` when `N <= 3` (or `100%` of gatekeepers), `>= N - 1` when `N >= 4`, and `0` zombie premises for a clean pass.
6. **Knowledge Pack & Content Generation (`06-knowledge-pack-and-content-generation-implementation.md`):**
   - Enforce **Heuer Diagnosticity** (only facts that discriminate between competing models + concrete base rates), the **4-Point Neutrality Self-Audit**, **3-Tier Paywall Verbatim Floors** (`[Source Gap: paywalled/truncated]` tags), and **Metered Real-Time Knowledge Packets** (`150–220w`, max 2/turn, each closed by a **Zero-Orphan Micro-RAM** transformation check).
   - Store a compact `<= 200w` `pack_manifest` in session JSON for lightweight state portability and enforce domain-repeat bans so topics stay fresh across the 10-year arc.

---

## 7. End-to-End User Experience (Day-in-the-Life Flow)

### Flow A: Live Breaking-News Conundrum (e.g., *"SIR & Delimitation in India"*)
1. **Trigger (Antigravity Control Room):** User types `"Conundrum: SIR & Delimitation in India"`.
2. **Ingest & Collide (20–40s Backend):** `live_news_ingestor.py` runs Bolt E4B (4 asymmetric queries) -> RSS/GDELT/DDG Tier-1 discovery -> `trafilatura` + PyMuPDF/Parse extraction -> `embed-8b` into LanceDB (`source_type="live_news"`) -> `rerank-8b` merges Leg A (live news) + Leg B (Ambedkar, Rawls, Buchanan & Tullock, comparative federalism from the 300+ books) -> `Ultra 550B` writes `01_learner_brief.md` + `sources.md` to `ObsidianVault/02_Live_Conundrums/2026-11-29_SIR_Delimitation/`, writes optional `02_exhaustive_vault.md` to `03_Reference_Vaults/`, and seals `03_tutor_ammo.md` + `.sealed_rubric.b64` outside the vault.
3. **Read Offline (Obsidian):** User reads `01_learner_brief.md` cleanly in Obsidian on laptop or phone with zero spoilers.
4. **Intake & Sparring (Antigravity — Gemini Hydrogen High):** User submits a 3-part Framework (or 3-Line Causal Skeleton + 2–3 Questions). Backend kernel runs the Lint Gate (`lint_rewrites <= 1`), serves metered Knowledge Packets if genuine gaps exist, and runs rotated *Vāda* disputation anchored to verbatim quotes and `03_tutor_ammo.md` shocks.
5. **Fail-Closed Close & Graph Persistence (`Ultra 550B` + Backend):** User submits Final Framework + 4-Part Hard Falsifier. Kernel unseals `.sealed_rubric.b64`, runs Cold Verification + Zombie Audit, triggers `MICRO_REPAIR` (cap 2) if needed, and on `COMPLETE_OK` writes the permanent `04_Debate_Logs/2026-11-29_SIR_Delimitation_DebateLog.md` with `[[Backlinks]]` and refreshes `00_Dashboard/Home.md`.

### Flow B: Foundational Book Spine / Model Lab Session
Follows the exact same Obsidian + Hidden-Backend + Antigravity loop, pulling Leg B directly from the 300+ book vault (or running one of the 7 Model Lab cartridges: `blackbox`, `forensic`, `mirror`, `blindbet`, `fieldcase`, `conundrum`, `oxford`), sealing ground truth before Turn 1, and writing the linked post-mortem to `04_Debate_Logs/`.

---

## 8. Phased Build Order & Definition of Done for Antigravity

Build in four clean, testable vertical slices rather than all at once:

| Phase | Scope to Build | Definition of Done (Verification Tests) |
| :--- | :--- | :--- |
| **Phase 1: Vault, Hidden Boundary & State Kernel** | Scaffold Obsidian vault folders (`00_Dashboard/` to `04_Debate_Logs/`) + out-of-vault `.thinking_engine_state/`; stand up unified state kernel (atomic JSON writes, Base64 rubric sealing, move rotation, caps, zombie firewall). | Automated tests verify `STEP_DENIED` on move repeat, `UNSEAL_DENIED` before `FINAL_CALL`, `COMPLETE_DENIED` on zombies `> 0`, and zero `.sealed_*` or `03_tutor_ammo.md` files inside `ObsidianVault/`. |
| **Phase 2: `live_news_ingestor.py` & Two-Leg LanceDB Collision** | Implement 5-stage ingestion pipeline using the 36-RPM Nemotron proxy (Bolt E4B -> RSS/GDELT/DDG Allowlist -> `trafilatura` + PyMuPDF/Parse -> `embed-8b` -> `rerank-8b` Leg A + Leg B -> `Ultra 550B` 3-artifact pack writer). | Dry-run on `"SIR & Delimitation in India"` completes in `< 45s`, respects 36 RPM, skips `< 300w` paywalled pages, retrieves both live articles and `local_book` chunks, and writes clean `01_learner_brief.md` + hidden `03_tutor_ammo.md`. |
| **Phase 3: Live Sparring Loop (Hydrogen High)** | Wire Antigravity (Hydrogen High) to the backend state kernel for Intake Lint Gates, Pre-Turn Silent Critic (`turn_plan`), Single-Strike probing, metered Knowledge Packets + Zero-Orphan Micro-RAM, and shock triggers. | End-to-end dummy dry-run proves Lint fail -> rebuild -> rotated moves -> `Obligationes` auto-trigger -> `trigger-shock` -> `broken_claim` logged -> `FINAL_CALL`. |
| **Phase 4: Fail-Closed Cold Grading & Obsidian Graph Writeback** | Wire `Ultra 550B` as the context-isolated Cold Verifier; enforce `MANDATORY_MICRO_REPAIR` anti-leakage (`<= 15w`); auto-generate `04_Debate_Logs/` Markdown + YAML backlinks and update `00_Dashboard/Home.md`. | Dry-run with 1 resurrected zombie premise triggers `COMPLETE_DENIED -> MICRO_REPAIR -> COMPLETE_OK`, writes a valid YAML-tagged Obsidian Debate Log with `[[Backlinks]]`, and updates `Home.md`. |

---

## 9. Reference Index to Deep-Dive Subsystem Specs

Load these companion files from this directory only when implementing or auditing the exact mechanics of a subsystem:

- **`01-argumentation-implementation.md`** — Dialectical move sets, *Vāda* / *Obligationes* / *Tarka* / *Pūrvapakṣa* rules, all 7 Model Lab cartridges, 4-tier counterpart physics, and `lab_kernel.py` / `case_ops.py` state code.
- **`02-question-generation-implementation.md`** — Pre-Turn Silent Critic (`turn_plan`), Five Question-Quality Rules, Single-Strike contract, 5-Rung Stuck-State Ladder, 4-Lens Compass, and anti-leakage linter checks.
- **`03-answer-analysis-implementation.md`** — Intake lint gates, misconception grain-size classifier, 5-Fallacy Scanner, 9-Trap Cognitive Bias Audit, commutative move physics (`dialogue_state.py`), and closure-flag validators.
- **`04-grading-generation-and-active-grading-implementation.md`** — Fail-closed `complete` gates, Yin et al. (2026) Two-Pass Cold Verifier, 7-band hard score caps, non-compensatory gatekeepers, 7-Op Post-Mortem, and lossless `rewind`.
- **`05-rubric-generation-and-active-rubric-use-implementation.md`** — Base64 rubric sealing/unsealing, Process vs. Gatekeeper splits, Valid Reframing (`rubric_amendment`), and `[STATE_SYNC v1]` portability.
- **`06-knowledge-pack-and-content-generation-implementation.md`** — Asymmetric sourcing, 3-Tier Paywall Verbatim Floors, Heuer Diagnosticity, 4-Point Neutrality Self-Audit, metered Knowledge Packets, and combinatorial anti-slop rolling.
