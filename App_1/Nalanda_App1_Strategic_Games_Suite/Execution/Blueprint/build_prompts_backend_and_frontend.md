# Workspace Placement Guide & Ready-to-Execute Build Prompts

Follow this exact order: **Section 1 (Place Files & 1-Minute Safety Backup)** -> **Section 2 (Paste Prompt A in Antigravity IDE -> Verify 100% Green Tests)** -> **Section 3 (Paste Prompt B in a New Antigravity Chat -> Launch & Run Rep #1)**.

---

## Section 1 — Exact Laptop Folder Tree, Safety Backup & `.env` Setup

### 1.1 One-Minute Safety Backup (Do This First!)
1. Close any running Python terminal or script so `catalog.sqlite` flushes pending writes.
2. Create a folder on your Desktop called `NKE_BACKUP_2026-11-29`.
3. **Copy** (do not move) your entire `library.lancedb/` folder AND `catalog.sqlite` (plus `catalog.sqlite-wal` and `catalog.sqlite-shm` if present) into `NKE_BACKUP_2026-11-29`, then right-click -> **Compress / Zip** it. Leave that zip untouched until Rep #1 succeeds.
4. Copy `library.lancedb/` and `catalog.sqlite` (plus `-wal`/`-shm`) into `~/.nke_private/`.

### 1.2 Exact Folder Tree on Your Laptop
Keep your **code workspace** (`nala_studio/`) separate from your **private databases/keys** (`~/.nke_private/`) and your **readable Obsidian Vault** (`~/Documents/ObsidianVault/`).

```text
YOUR_LAPTOP/
├── nala_studio/                              <-- OPEN THIS FOLDER IN ANTIGRAVITY IDE
│   ├── existing_rag/                         <-- Put your 3 existing Python files here
│   │   ├── rag_store.py
│   │   ├── live_assembler.py
│   │   └── debate_engine.py
│   ├── incoming/
│   │   ├── nemotron_control_plane.zip        <-- Drop zip here AND unzip beside it
│   │   └── nemotron_control_plane/           <-- Unzipped 7 Python modules + 19 tests
│   ├── docs/
│   │   ├── locked/                           <-- Save the 3 docs from THIS chat here
│   │   │   ├── UNIFIED_MASTER_ARCHITECTURE.md
│   │   │   ├── API_AND_SCHEMA_CONTRACT.md
│   │   │   └── BUILD_PROMPTS_BACKEND_AND_FRONTEND.md
│   │   └── reference_specs/                  <-- Prior blueprint + subsystem specs
│   │       ├── MASTER-ANTIGRAVITY-IDE-BLUEPRINT.md
│   │       └── 00_...md  through  06_...md
│   ├── data_imports/                         <-- 3 Excel workbooks from Google Drive
│   │   ├── Master_10Year_Interdisciplinary_Curriculum_v2_CFA_Resources.xlsx
│   │   ├── Nalanda_Conundrum_Master.xlsx
│   │   └── Master Curriculum GitHub Resources (61 Verified Repos).xlsx
│   ├── Start_Studio.command                  <-- Auto-created by Prompt A (macOS)
│   └── Start_Studio.bat                      <-- Auto-created by Prompt A (Windows)
│
├── ~/.nke_private/                           <-- Mac: /Users/YOU/.nke_private
│   │                                             Win: C:\Users\YOU\.nke_private
│   ├── .env                                  <-- Created below (2 required keys)
│   ├── .auth_token                           <-- Auto-generated on first boot
│   ├── library.lancedb/                      <-- Existing LanceDB (DO NOT REBUILD)
│   ├── catalog.sqlite                        <-- Existing SQLite WAL (DO NOT DELETE)
│   ├── sessions/                             <-- Auto-created per rep (ammo + sealed rubric)
│   └── logs/                                 <-- Auto-created redacted logs
│
└── ~/Documents/ObsidianVault/                <-- Your readable Obsidian Vault
    ├── 00_Dashboard/
    ├── 01_Briefs/
    ├── 02_Live_Conundrums/
    ├── 03_Reference_Vaults/
    └── 04_Debate_Logs/
```

### 1.3 Create `~/.nke_private/.env`
Save this as plain text named `.env` inside `~/.nke_private/` (make sure Windows does not save it as `.env.txt`):

```env
# === REQUIRED (2 free keys) ===
NVIDIA_API_KEY=nvapi-paste-your-single-nvidia-nim-key-here
TAVILY_API_KEY=tvly-paste-your-free-tavily-key-here

# === OPTIONAL CLOUD FALLBACK (leave blank if unused) ===
OPENROUTER_API_KEY=
GEMINI_API_KEY=

# === EXISTING DATA PATHS (protects your finished embeddings) ===
LANCEDB_PATH=~/.nke_private/library.lancedb
SQLITE_PATH=~/.nke_private/catalog.sqlite
OBSIDIAN_VAULT_PATH=~/Documents/ObsidianVault
STUDIO_PORT=8788
```

On macOS, run once in Terminal: `chmod 700 ~/.nke_private && chmod 600 ~/.nke_private/.env`.

---

## Section 2 — Prompt A (Paste Into Fresh Antigravity Chat — Build Backend First)

Open **Antigravity IDE** -> **File -> Open Folder** -> select `nala_studio/` -> set model to **Gemini 4 Hydrogen High** -> open a fresh chat and paste the block below:

```text
You are wiring and hardening the production laptop backend for the **Nalanda-Oxford Active Thinking Studio**.

### Step 0: Read Locked Specs & Existing Code First
Read `docs/locked/UNIFIED_MASTER_ARCHITECTURE.md` and `docs/locked/API_AND_SCHEMA_CONTRACT.md` in full, and inspect:
- `existing_rag/rag_store.py`, `existing_rag/live_assembler.py`, `existing_rag/debate_engine.py`
- `incoming/nemotron_control_plane/` (our existing 7-module control plane + 19 tests)

**SACRED DATA RULE:** My existing LanceDB (`~/.nke_private/library.lancedb/`) and SQLite WAL (`~/.nke_private/catalog.sqlite`) are nearly finished. NEVER delete, wipe, re-embed, call `add_columns()` on, or rebuild FTS on my existing book table in LanceDB. Treat the existing book table as frozen read-only and keep all existing `catalog.sqlite` tables untouched (`CREATE TABLE IF NOT EXISTS` strictly additive).

### Build & Refactor Deliverables (Exact Order)

1. **Project Setup & One-Click Launchers (`uv`-managed Python 3.11+):**
   - Create `pyproject.toml` (`fastapi`, `uvicorn`, `pydantic>=1.10,<2` or cleanly migrated Pydantic v2 consistent across all modules, `httpx`, `lancedb`, `pyarrow`, `sympy`, `pymupdf`, `trafilatura`, `openpyxl`, `pytest`).
   - Enforce `~/.nke_private/` (`0700`), `.env` (`0600`), and auto-generated 256-bit `.auth_token` (`0600`) on startup.
   - Create `Start_Studio.command` (macOS) and `Start_Studio.bat` (Windows) that launch `uvicorn` on `127.0.0.1:8788` and open `http://127.0.0.1:8788/auth/bootstrap?token=<secret>`.

2. **Surgically Patch the 3 Existing RAG/Debate Files (Move/Wire into `backend/`):**
   - **`rag_store.py`:** Keep existing book table strictly frozen. Add companion LanceDB table `live_research_chunks` (exact schema in `API_AND_SCHEMA_CONTRACT.md` §3.2) inside the same `library.lancedb/`. Add `_sanitize_token()` + `_build_where_clause()` eliminating raw SQL interpolation; apply `.where(where_clause, prefilter=True)` to **both** vector and FTS queries; replace additive RRF stacking with max-pooling (`max(prev, score) + 0.10 * min(prev, score)`); fix `index_book()` (semaphore=4, pre-delete `book_id`, `defer_index_rebuild=True` + `finalize_books_index()`); add `upsert_live_research()` and `purge_expired_live()`.
   - **`live_assembler.py`:** Replace sequential query loop with `asyncio.gather` parallel dual-leg retrieval (`live_research_chunks` Leg A + frozen `books_chunks` Leg B, default 45%/55% quota); eliminate double SQLite hydration (use `span["expanded_markdown"]` directly; Leg A never touches SQLite); replace greedy `break` with paragraph/table-safe span trimming.
   - **`debate_engine.py`:** Remove all `"Gemini Hydrogen"` prompts and direct HTTP calls; route everything via `control_plane`; split `run_phase_gate_audit()` into context-isolated 2-pass cold claim extraction + evidence judging; replace bare `json.loads()` with hardened `parse_llm_json()` (strip `<think>...</think>` + fenced JSON + LaTeX `\\` escaping); replace `reference_context[:60000]` with `slice_markdown_safely()`; pass `tombstoned_claims` and recompute `overall_pass` deterministically in Python.

3. **Upgrade `incoming/nemotron_control_plane/` (7 Modules -> Hardened Wave-2 Spec):**
   - **`models.py`:** Add `IntakeSignal`, `confirm_forfeit`, `rung4_transfer_passed`, `rolling_turn_embeddings` (max 3), `SealedConceptBlocklist`, and opaque `gap_pointer`.
   - **`router.py` + new `nim_proxy.py`:** Replace `FourKeyProxyScheduler` with compliant `SingleAccountAIMDScheduler(max_rpm=32)` + fast-429 circuit breaker (3x `<300ms` 429s -> 15m open -> optional `OPENROUTER_API_KEY` / `GEMINI_API_KEY` fallback) + in-memory singleflight + versioned `artifact_cache`. Fix `BOLT_E4B` slug to `"nvidia/nemotron-3.5-bolt-e4b"`. Add exact adapters for `nemotron-3.5-parse` (multipart `/v1/parse`), `nemotron-ocr-v2` (`https://ai.api.nvidia.com/v1/cv/nvidia/nemotron-ocr-v2`), `Super-VL 120B` (`reasoning_effort="low"`, `stream=False`), `Lightning 30B` (`enable_thinking=False`, strict `json_schema`), and `Ultra 550B` (fenced JSON + LaTeX `\\` escape).
   - **`transition.py`:** Lock 7-tier anti-hint-farming precedence (`P0 Intake Lint` > `P1 Explicit FINAL_CALL` [requires `confirm_forfeit` if open contradictions] > `P2 Zombie Confront` [cap 2, NEVER routes to Stuck Ladder] > `P3 Obligationes Lock` > `P4 Verified SymPy Refute` [attaches to P2/P3 when co-occurring] > `P5 Stuck Ladder` [Rung-4 reset gated on `rung4_transfer_passed`] > `P6 Active-Move Rotation + Packet Cap`).
   - **`linter.py`:** Enforce Buffer-Then-Emit (`Super-VL` buffered completely before lint -> emit); add `check_sealed_blocklist()` and `check_rolling_drip()` (3-turn rolling cosine check).
   - **`cold_grader.py`:** Pass only opaque `gap_pointer` + verbatim learner excerpt to `Lightning 30B` during `MICRO_REPAIR` (`<= 15w` + `check_sealed_blocklist()`).
   - **`storage.py`:** Implement shared single-writer `SQLiteWriteQueue` (`BEGIN IMMEDIATE`, `busy_timeout=10000`) on `catalog.sqlite` adding all tables in `API_AND_SCHEMA_CONTRACT.md` §4.2 (`curriculum_units`, `curriculum_resources`, `sessions`, `turn_logs`, `zombie_premises`, `obligationes_locks`, `rubric_audits`, `predictions`, `jobs`, `job_events`, `artifact_cache`) with composite PKs.

4. **Domain-Agnostic Live Researcher (`live_researcher.py`) & Curriculum Importer (`import_curriculum.py`):**
   - `live_researcher.py`: Phase-0 Epistemology Recon (`Bolt E4B`, 5-class taxonomy) -> Tavily API + zero-key feeds (Google News RSS, Crossref, arXiv, Wikipedia) -> SSRF-proof & DoS-proof 1-hop fetcher (`http`/`https` only, `allow_redirects=False` max 3 hops, private/loopback/link-local/`100.64.0.0/10` IP blocklist + pinned IP, `15 MB` HTML / `25 MB` PDF stream caps, `PyMuPDF` 512 MB / 15s / `<= 50` pages subprocess) -> 0–100 anti-SEO-slop scoring (cutoff `>= 55`) -> nonce-delimited wrapping -> upsert to `live_research_chunks`.
   - `import_curriculum.py`: Idempotent `ON CONFLICT DO UPDATE` importer for all 3 Excel workbooks in `data_imports/`.

5. **FastAPI Gateway (`server.py`) & Obsidian Writer (`obsidian_sync.py`):**
   - Implement every endpoint in `API_AND_SCHEMA_CONTRACT.md` §2 (`Host`/`Sec-Fetch-Site` middleware, `nke_session` cookie, sanitized `{error_code, request_id}` errors, regex secret redactor, SSE `Last-Event-ID` replay + 15s `: ping`, dead-PID job reaper, sleep-jump watchdog).
   - `obsidian_sync.py`: Atomic `.tmp` + `os.replace()` writes to `~/Documents/ObsidianVault/` stripping raw HTML and external Markdown images; flat YAML frontmatter for native Obsidian Bases (`Queue.base`, `Predictions.base`) + auto-updated `00_Dashboard/Home.md`.

### Mandatory Verification Gate (Run Before Finishing)
Run `pytest -v` and confirm **0 failures** across all 19 existing control-plane tests PLUS 14 new integration/adversarial tests:
1. Non-destructive check: `books_chunks` row count & schema unchanged; `live_research_chunks` upsert + TTL purge leaves `books_chunks` untouched.
2. LanceDB FTS + vector prefilter blocking out-of-domain rows and SQL-injection domain strings.
3. `live_assembler` parallel dual-leg collision + no double SQLite hydration + no greedy `break` span drop.
4. Localhost CSRF / DNS-rebinding `Host` & `Sec-Fetch-Site` rejection.
5. SSRF blocklist (`127.0.0.1`, `192.168.x.x`, `169.254.169.254`, `100.64.x.x`, `302` redirect to loopback).
6. Prompt injection + external Markdown image stripping before Obsidian write.
7. Stateful `<think>` stripping + Buffer-Then-Emit guarantee (zero pre-lint output emitted).
8. Always-on `Lightning 30B` semantic zombie/obligation detection on plain prose turns.
9. Locked precedence: `Zombie` never routes to Stuck Ladder; `SymPy` attaches to `P2/P3` when co-occurring.
10. `lint_tutor_turn` rejecting paraphrased quotes, pseudo-question imperatives, atomic blocklist hits, and 3-turn drip leakage.
11. `Ultra 550B` malformed fenced JSON + unescaped LaTeX recovery + Python verdict override blocking LLM `"overall_pass": true` when a gatekeeper fails.
12. Sealed `MICRO_REPAIR` blocking mechanism echo (`<= 15w`, opaque `gap_pointer` only).
13. `409 Conflict` when `/turn` fires during an active async job + `idempotency_key` deduplication.
14. Sleep/crash recovery marking dead-PID `running` jobs as `interrupted` + SSE `Last-Event-ID` replay.

Confirm `pytest -v` is 100% green and `GET /api/health` returns `200 OK` with your real `lancedb_books_rows` count.
```

---

## Section 3 — Prompt B (Paste Into a NEW Antigravity Chat — Build Frontend Only After Prompt A Is 100% Green)

Once Prompt A passes all tests, open a **brand-new Antigravity Chat** inside `nala_studio/` and paste:

```text
Now build the local web frontend (**Nalanda-Oxford Active Thinking Studio**) in `frontend/` (React + TypeScript + Tailwind CSS + KaTeX + `react-markdown`) and configure Vite (`vite.config.ts`) to compile directly into `backend/static/` so FastAPI serves it at `http://127.0.0.1:8788/` on the exact same origin.

Read `docs/locked/API_AND_SCHEMA_CONTRACT.md` §1–§2 first. Every request MUST use same-origin relative paths (`/api/...`) with `credentials: "same-origin"` (zero tunnel URLs, zero `localStorage` tokens, zero CORS).

### Required Screens & UX Discipline

1. **Minimal Top Header Bar:**
   - Live status pill polling `GET /api/health` (Green = Ready + shows indexed book count, Amber = Job Running / NIM Throttled, Red = Offline + calm *"Waking up your studio..."* retry).
   - One-click **"Sync Obsidian"** (`POST /api/obsidian/sync`) and **"Shut Down Studio"** (`POST /api/system/shutdown` with confirmation modal).

2. **Home / Rep Launcher (`/`):**
   - **Primary Action:** Fetches `GET /api/curriculum/next` and highlights the single next recommended unit with a **"Start Next Unit"** button (plus collapsible filter for `Curriculum` vs `Nalanda` and Domain).
   - **Secondary Action (Any Live Conundrum):** Single input box (*"Enter any conundrum — markets, policy, science, geography, or personal decision..."*) submitting `POST /api/runs` (`run_type: "turn0_start"`, `mode: "live_research"`, UUID `idempotency_key`).
   - **Live Progress Drawer:** Connects to `GET /api/runs/{job_id}/events` via `EventSource` (auto-falling back to `GET /api/runs/{job_id}` polling on disconnect) showing stages (*Epistemology Recon -> Open-Web Discovery -> 1-Hop Citation Chase -> Book Collision -> Brief & Sealed Rubric Ready*), then auto-navigates to `/session/{session_id}`.

3. **Split-Screen Study & Sparring Cockpit (`/session/{id}`):**
   - **Left Pane (Reading Room):** Renders `01_learner_brief.md` via `react-markdown` + `remark-math` + `rehype-katex`, collapsible source citations with credibility badges, **"Open in Obsidian"** deep link (`obsidian://open?vault=ObsidianVault&file=...`), and an optional ephemeral scratchpad drawer.
   - **Right Pane (Adversarial Sparring Chat):**
     - **Compact HUD:** `Turn #`, `Phase`, `Active Move`, `Stuck Rung (1–5)`, active `Obligationes`/`Zombie` counters, and 5 Closure Gate pills (`Lint`, `Purvapaksa`, `Empirical`, `Obligationes`, `Falsifier`).
     - **Turn Stream (`POST /api/session/{id}/turn`):** Sends UUID `client_turn_id`, disables input with *"Evaluating your argument..."* while awaiting the buffered post-lint response, highlights verbatim learner quotes, and renders a **SymPy Verification** badge when `sympy_audit.ran == true`.
     - **Action Bar:** **"Request Knowledge Packet"**, **"Run Phase-Gate Audit"**, and **"Submit Final Thesis"** (modal for Final Thesis + 4-Part Hard Falsifier). Handles `409 Conflict` and `requires_forfeit_confirm` cleanly.

4. **Cold Grading & Obsidian Sync View:**
   - Displays server-recomputed binary invariant `PASS`/`FAIL` checklist, caught zombie premises, and—if `MANDATORY_MICRO_REPAIR`—a focused repair box showing the `<= 15w` neutral gap pointer (cap 2) plus **"Close as Unresolved Gap"** enabled only when `micro_repair_count == 2`.
   - On `COMPLETE_OK`, displays the 7-Op Post-Mortem, Transfer Law, and logged Predictions with a **"Saved to Obsidian Vault"** badge and deep link to `04_Debate_Logs/`.

### Verification Gate
1. Run `npm run build` in `frontend/` and verify zero TypeScript errors and clean bundle output in `backend/static/`.
2. Double-click `Start_Studio.command` / `Start_Studio.bat` and verify end-to-end: Green health pill showing your real LanceDB book count -> Launch 1 live conundrum -> Submit 2 turns -> Submit Final Thesis -> Verify clean Markdown in `~/Documents/ObsidianVault/` and zero spoilers exposed.
```

---

## Section 4 — Plain-English Troubleshooting Quick-Fix Table

| Snag | Plain-English Cause | 1-Line Fix |
| :--- | :--- | :--- |
| **Mac blocks `Start_Studio.command`** | macOS locks new script files by default | Run `chmod +x ~/nala_studio/Start_Studio.command` in Terminal, then right-click -> **Open**. |
| **"Address already in use" on port 8788** | An earlier Studio server is still running | Close the old terminal window, or set `STUDIO_PORT=8789` in `~/.nke_private/.env`. |
| **401 / "Missing API key" error** | `.env` was saved as `.env.txt` or wrong path | Confirm the exact file is `~/.nke_private/.env` with no `.txt` extension and no quotes around keys. |
| **Library shows 0 books** | Path mismatch in `.env` | Check `LANCEDB_PATH` and `SQLITE_PATH` in `~/.nke_private/.env`; restore from `NKE_BACKUP_2026-11-29.zip` if needed. |
| **Excel import `PermissionError`** | Workbook is currently open in Excel | Close Excel completely and re-run the import. |