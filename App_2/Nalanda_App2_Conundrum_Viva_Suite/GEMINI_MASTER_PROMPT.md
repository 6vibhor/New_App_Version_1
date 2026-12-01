# Nalanda-Oxford Active Thinking Studio — Master Build, Audit & Content Curation Prompt for Gemini

> **How to use this file:** This repository is a packaged, clean export of **Nalanda-Oxford Active Thinking Studio**. Your mission as Gemini is to perform a **comprehensive, multi-agent, multi-batch engineering & content-curation overhaul** so that when the user downloads the resulting zip from you, they can run a single **Install** step that sets up everything automatically, drops a **Desktop `.exe` application** (using `assets/Krishna.png` as its icon), lets them drop their LanceDB & SQLite databases into `databases/`, and launches a **rock-solid, deeply modular, study-grade application**.

---

## 0. Current Baseline & Known Issues

1. **Test baseline at export time:** `62 passed, 1 failed` in `pytest` (`tests/test_playwright_e2e.py::test_playwright_tracks_3_4_5_real_browser` timed out waiting for `"Power Rule Browser Drill"`).
2. **Primary Critical Defect — Knowledge Packs are too short:**
   - Currently, generated knowledge packs (`backend/math_drill_engine.py`, `backend/live_assembler.py`, `backend/nemotron_control_plane/storage.py` `study_packs` table) behave like **brief pointers or shallow section summaries** rather than self-contained, textbook-grade study manuals.
   - **Required fix:** Overhaul the entire Knowledge Pack pipeline (referencing `Execution/Blueprint/06_knowledge_pack_and_content_generation_implementation.md`) so every generated knowledge pack is genuinely comprehensive, self-contained, deeply grounded in RAG passages, and suitable for serious closed-book study (full derivations, worked examples, counterexamples, intuition, notation ledgers, and mastery checks).
3. **Content Curation Pipeline Gaps:**
   - **Question Generation** (`Execution/Blueprint/02_question_generation_implementation.md`): Needs higher rigor, anti-repetition, difficulty calibration, and strict domain/source grounding across all 5 tracks.
   - **Answer Generation & Verification** (`Execution/Blueprint/03_answer_analysis_implementation.md`, `04_grading_generation_and_active_grading_implementation.md`, `05_rubric_generation_and_active_rubric_use_implementation.md`): Needs SymPy + semantic + rubric-backed answer keys, step-by-step explanations, and zero-leak guarantees.
   - **Answer Tracking & Analytics:** Needs persistent per-question/per-concept attempt history, mastery decay/progress tracking, error taxonomy tagging, and accurate analytics in `/api/analytics/overview` and the frontend.
   - **Problem Set Generation:** Needs structured, escalating multi-problem sets (foundational -> structural -> trap -> synthesis) with export/practice modes rather than ad-hoc single prompts.
4. **Modularity:**
   - `backend/server.py` (~1,450+ lines) currently mixes HTTP routing, lifecycle, auth, analytics, session orchestration, and run management. Refactor into clean, modular FastAPI `APIRouter` modules + service layers.
   - Ensure frontend pages and components (`frontend/src/pages/`, `frontend/src/components/`) are cleanly separated with typed API clients.
5. **Installation, Desktop `.exe`, Icon, & API Key Management:**
   - Must include a turnkey **Installer** (`install.bat` / `build_exe.py` using PyInstaller or a dedicated Windows launcher `.exe`) that:
     - Converts `assets/Krishna.png` (512x512 RGBA) to `assets/Krishna.ico` and embeds it as the application icon (both for the `.exe` and web favicon).
     - Creates a **Desktop `.exe` launcher** (e.g., `Nalanda-Oxford Studio.exe` on `%USERPROFILE%\Desktop`) that starts the backend, waits for `/api/health`, and opens the app cleanly (or launches in a dedicated app window / browser).
     - **Automatically sets up API keys & auth token**: preserves/imports existing `%USERPROFILE%\.nke_private\.env` if present, generates a 256-bit `.auth_token` if missing, and initializes default settings without manual file editing.
   - Must include **In-App API Key Management**:
     - Backend endpoints (`GET /api/settings/keys`, `POST /api/settings/keys`, `POST /api/settings/test-keys`) that read/mask/update `NVIDIA_API_KEY`, `TAVILY_API_KEY`, `TAVILY_API_KEYS`, `OPENROUTER_API_KEY`, `GEMINI_API_KEY`, `LANCEDB_PATH`, `SQLITE_PATH`, and `OBSIDIAN_VAULT_PATH` in `%USERPROFILE%\.nke_private\.env` and hot-reload `StudioSettings` in memory.
     - Frontend **Settings / API Keys** UI accessible from the TopBar so the user can view key status and update any API key right inside the app.
6. **Database Drop-In Folder (`databases/`):**
   - The user is still parsing the RAG embeddings and databases separately.
   - Keep `databases/` with a clear `databases/README.md` explaining exactly where to place **LanceDB (`library.lancedb`)** and **SQLite (`catalog.sqlite`)**.
   - Wire `backend/config.py` and the installer so that if `databases/library.lancedb` or `databases/catalog.sqlite` exists in the app's `databases/` folder (and `%USERPROFILE%\.nke_private\` does not yet have them, or `LANCEDB_PATH`/`SQLITE_PATH` points there), the app automatically detects and uses them cleanly (and also shows database connection status in the Settings UI).

---

## 1. Recommended Multi-Agent, Multi-Batch Execution Plan (10 Agents × Multiple Batches)

Execute this work systematically using **multiple sequential batches of specialized agents** (e.g., 10 focused agent roles across 3–4 batches), verifying after every batch:

### Batch 1 — Audit & Modular Architecture (Agents 1–3)
- **Agent 1 (Codebase & Test Auditor):**
  - Run `pytest` and `npm run build` (`tsc -b && vite build`).
  - Diagnose and fix `tests/test_playwright_e2e.py::test_playwright_tracks_3_4_5_real_browser` and any other failing or flaky tests.
  - Audit every file in `backend/` and `frontend/src/` for dead code, broken imports, hardcoded paths, and security/path-traversal issues.
- **Agent 2 (Backend Modularizer):**
  - Split `backend/server.py` into clean, cohesive `APIRouter` modules under `backend/routes/` (e.g., `health.py`, `curriculum.py`, `sessions.py`, `math_drills.py`, `puzzles.py`, `cases.py`, `written_comm.py`, `analytics.py`, `settings.py`, `runs.py`, `obsidian.py`).
  - Keep `backend/server.py` as a lean app factory (`create_app()`) that mounts routers, middleware, and static assets.
- **Agent 3 (Settings, API Key Hot-Reload & DB Path Resolver):**
  - Implement `GET /api/settings/keys`, `POST /api/settings/keys`, `POST /api/settings/validate`, and `GET /api/settings/databases`.
  - Ensure `StudioSettings` can hot-reload from `~/.nke_private/.env` at runtime without restarting the server.
  - Auto-discover `databases/library.lancedb` and `databases/catalog.sqlite` if present in the install directory.

### Batch 2 — Content Curation Overhaul (Agents 4–7) *(HIGHEST PRIORITY)*
Read `Execution/Blueprint/00_index_antigravity_ide_architecture.md` through `06_knowledge_pack_and_content_generation_implementation.md` before modifying these modules.
- **Agent 4 (Knowledge Pack Deep-Study Generator):**
  - Overhaul `backend/math_drill_engine.py`, `backend/live_assembler.py`, and `study_packs` generation so knowledge packs are **comprehensive, deep, textbook-grade study guides** (not short pointers/summaries).
  - Enforce multi-stage expansion: full conceptual intuition, notation ledger, complete step-by-step derivations/proofs, hypothesis-dropping counterexamples, multiple escalating worked examples, common misconception traps, and closed-book mastery checklists—all anchored to retrieved RAG citations.
  - Add quality-gate validation (word count, section completeness, derivation depth, LaTeX validity) that automatically retries/expands shallow outputs.
- **Agent 5 (Question & Problem Set Generation Engine):**
  - Build/upgrade modular generators for **Problem Sets** and **Questions** across Track 1 (Math), Track 2 (Conundrum), Track 3 (Puzzles), Track 4 (Cases), and Track 5 (Written Comm).
  - Support structured multi-problem sets (4–8 escalating problems per unit: foundational -> computational -> trap/edge-case -> proof/synthesis) with deterministic SymPy verification for math and rubric sealing for open-ended questions.
- **Agent 6 (Answer Generation & Grading Engine):**
  - Upgrade canonical answer generation, step-by-step solution keys, Socratic hint ladders, and cold grading (`cold_grader.py`, `quant_verifier.py`) so every generated question has a verified canonical answer, worked solution, and diagnostic rubric.
- **Agent 7 (Answer Tracking & Mastery Analytics):**
  - Upgrade SQLite schema & `StateStore` (`backend/nemotron_control_plane/storage.py`) to track every student attempt (question ID, unit ID, attempt number, user answer, correctness, error category, time spent, hint usage, mastery delta).
  - Surface rich mastery & attempt analytics in `/api/analytics/overview` and the frontend.

### Batch 3 — Frontend UI, Settings & Polish (Agents 8–9)
- **Agent 8 (Frontend Modularity & Settings UI):**
  - Add a clean **Settings & API Keys** drawer/page in `frontend/src/` (accessible from `TopBar.tsx`) where the user can view/update all API keys (`NVIDIA_API_KEY`, `TAVILY_API_KEY`, `TAVILY_API_KEYS`, `OPENROUTER_API_KEY`, `GEMINI_API_KEY`), inspect LanceDB/SQLite database status, and test connectivity.
  - Ensure `assets/Krishna.png` is used as the app favicon and brand avatar/logo where appropriate.
- **Agent 9 (Study Pack & Problem Set UX):**
  - Upgrade the frontend study pack viewer (`ReadingRoomPane.tsx`, `MathDrillWorkspace.tsx`, `SessionPage.tsx`) to cleanly render long-form study manuals (collapsible TOC, KaTeX math, citation badges, printable/exportable view) and interactive multi-problem sets with live answer tracking feedback.

### Batch 4 — Packaging, Windows `.exe` Builder & Final Verification (Agent 10)
- **Agent 10 (Installer, Desktop `.exe` & Full E2E QA):**
  - Build `installer/install.bat` (and `installer/build_exe.py` using PyInstaller) that:
    1. Converts `assets/Krishna.png` -> `assets/Krishna.ico`.
    2. Sets up the Python environment (`uv sync` or `.venv`), builds the frontend (`npm run build` -> `backend/static/`), and compiles/installs a standalone **Windows Desktop `.exe`** (`Nalanda-Oxford Studio.exe`) on `%USERPROFILE%\Desktop` with `Krishna.ico` as its icon.
    3. Automatically configures `%USERPROFILE%\.nke_private\.env` (preserving any existing keys) and `.auth_token`.
    4. Creates/verifies the `databases/` folder with `databases/README.md`.
  - Run full verification:
    - `npm run build` (0 TypeScript/Vite errors)
    - `pytest` (100% pass, including Playwright E2E)
    - Fresh install dry-run & `/api/health` + `/auth/bootstrap` smoke test.

---

## 2. Repository Map

- `backend/` — FastAPI server, 5 learning track engines, `nemotron_control_plane/` (router, NIM proxy, cold grader, quant verifier, SQLite `StateStore`), `rag_store.py` (LanceDB).
- `frontend/` — React 18 + TypeScript + Vite + Tailwind v4 + KaTeX UI.
- `tests/` — Unit, contract, hypothesis, security, and Playwright E2E tests.
- `assets/Krishna.png` — Official 512x512 RGBA application icon.
- `databases/` — Drop-in folder for `library.lancedb` and `catalog.sqlite` (see `databases/README.md`).
- `db_snapshot/` — Sanitized SQLite schema (`sqlite_schema.sql`), sample rows (`sqlite_sample_data.json`), and LanceDB schema (`lancedb_schema_and_sample.json`).
- `Execution/Blueprint/` — Detailed architectural & content-curation implementation specs (`00_index_...` through `06_knowledge_pack_...`).
- `Execution/Master_10Year_Interdisciplinary_Curriculum_v2_CFA_Resources.xlsx` & `Books_and_Resources.md` — Curriculum and book catalog metadata.
- `.env.example` — Template for all supported API keys and path overrides.
