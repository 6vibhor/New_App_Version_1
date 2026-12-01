# Nalanda-Oxford Studio — Parallel Team Workstreams & Multi-Chat Playbook

Use this document when running **multiple parallel Gemini chats**, where each chat acts as an independent engineering team owning one bounded section of the app, followed by a **Final Integration Chat** that merges everything and builds the final installer + Desktop `.exe`.

---

## Global Rules for Every Team Chat (Read First)

1. **Upload `Nalanda_Oxford_Studio_Gemini_Package.zip`** into each Gemini chat along with its assigned prompt below.
2. **Strict File Ownership:** Only modify files listed under your team's **Owned Files**. If you need a change in another team's file (e.g., a new API endpoint or TypeScript type), document the exact contract in a short `HANDOFF_<TEAM>.md` file instead of editing their files.
3. **Preserve Existing Contracts:** Do not break existing endpoints in `backend/server.py`, `Execution/Blueprint/api_and_schema_contract.md`, or existing passing tests.
4. **Deliverable from Each Chat:** Return a zip (or clear patch/files) containing **only your modified/new files** plus `HANDOFF_<TEAM>.md` summarizing:
   - What was changed/fixed
   - Any new API endpoints, SQLite columns, or env vars added
   - Verification commands run and their exact results

---

## Workstream Map (Non-Overlapping Ownership)

| Chat / Team | Focus Area | Owned Files / Directories |
| :--- | :--- | :--- |
| **Team 1** | Backend Modularity, Settings & API Key Management | `backend/server.py`, `backend/routes/*` (new), `backend/config.py` |
| **Team 2** | **Content Curation I:** Deep Knowledge Packs & Problem Sets | `backend/math_drill_engine.py`, `backend/live_assembler.py`, `backend/live_researcher.py` |
| **Team 3** | **Content Curation II:** Question/Answer Gen, Grading & Answer Tracking | `backend/debate_engine.py`, `backend/puzzle_engine.py`, `backend/case_engine.py`, `backend/written_comm_engine.py`, `backend/nemotron_control_plane/*` |
| **Team 4** | Frontend Modularity, Study Pack UX & In-App API Key Settings | `frontend/src/*`, `frontend/index.html`, `frontend/public/*` |
| **Team 5** | QA, Playwright E2E Fix & Comprehensive Test Coverage | `tests/*` |
| **Team 6 (Final)** | **Integration, Installer, Desktop `.exe` (`Krishna.png`) & Release Zip** | Full repo merge + `installer/*` + `databases/README.md` + final QA |

---

## Copy-Paste Prompts for Each Gemini Chat

### Chat 1 Prompt — Team 1: Backend Modularity, Settings & API Key Management
```text
You are Team 1 (Backend Architecture & Configuration) for Nalanda-Oxford Active Thinking Studio.
Read GEMINI_MASTER_PROMPT.md and GEMINI_TEAM_WORKSTREAMS.md first.

YOUR OWNED FILES:
- backend/server.py
- backend/routes/* (create this package)
- backend/config.py

YOUR TASKS:
1. Modularize backend/server.py into clean FastAPI APIRouter modules under backend/routes/ (health, curriculum, sessions, math_drills, puzzles, cases, written_comm, analytics, settings, runs, obsidian), keeping backend/server.py as a lean create_app() entrypoint.
2. Upgrade backend/config.py so StudioSettings supports runtime hot-reload from %USERPROFILE%\.nke_private\.env without restarting the server.
3. Add automatic database discovery in backend/config.py: if ./databases/library.lancedb or ./databases/catalog.sqlite exists and LANCEDB_PATH / SQLITE_PATH are not explicitly overridden, prefer them or fall back cleanly to %USERPROFILE%\.nke_private\.
4. Implement settings endpoints in backend/routes/settings.py:
   - GET /api/settings/keys (returns masked key previews + configured booleans for NVIDIA_API_KEY, TAVILY_API_KEY, TAVILY_API_KEYS, OPENROUTER_API_KEY, GEMINI_API_KEY, plus LANCEDB_PATH, SQLITE_PATH, OBSIDIAN_VAULT_PATH)
   - POST /api/settings/keys (validates, atomically writes %USERPROFILE%\.nke_private\.env with 0600 permissions, hot-reloads settings in memory)
   - GET /api/settings/databases (reports whether LanceDB and SQLite exist, are readable, and row/table counts)
   - POST /api/settings/test-keys (lightweight connectivity check)
5. Do NOT edit frontend/, tests/, or track engine files. Output your updated files + HANDOFF_TEAM1.md.
```

---

### Chat 2 Prompt — Team 2: Deep Knowledge Packs & Problem Set Generation
```text
You are Team 2 (Content Curation I — Knowledge Packs & Problem Sets) for Nalanda-Oxford Active Thinking Studio.
Read GEMINI_MASTER_PROMPT.md, GEMINI_TEAM_WORKSTREAMS.md, and Execution/Blueprint/02_question_generation_implementation.md + 06_knowledge_pack_and_content_generation_implementation.md first.

YOUR OWNED FILES:
- backend/math_drill_engine.py
- backend/live_assembler.py
- backend/live_researcher.py

CRITICAL PROBLEM TO FIX:
Currently, knowledge packs are way too short — basically shallow pointers or summaries of sections, not suitable for serious studying.

YOUR TASKS:
1. Overhaul Knowledge Pack generation in math_drill_engine.py and live_assembler.py so every pack is a comprehensive, self-contained, textbook-grade study manual:
   - Full conceptual intuition & mental models (why the machinery exists)
   - Complete notation ledger & domain/quantifier table
   - Full step-by-step derivations and proofs (zero hand-waving)
   - Hypothesis-dropping counterexamples & edge cases
   - 4+ escalating worked examples with complete solutions
   - Common traps & closed-book mastery self-audit checklist
   - Grounded inline citations to retrieved RAG passages
2. Add a programmatic Quality Gate validator (minimum depth, required sections, derivation completeness, LaTeX $...$/$$...$$ validity) that automatically triggers a targeted expansion pass if any section is shallow.
3. Upgrade Problem Set generation to produce structured, escalating multi-problem sets (4–8 problems per unit: foundational -> computational -> trap/edge-case -> synthesis) with canonical answers, step-by-step keys, and Socratic hint ladders.
4. Do NOT edit server.py, frontend/, or tests/. Output your updated files + HANDOFF_TEAM2.md.
```

---

### Chat 3 Prompt — Team 3: Question/Answer Gen, Grading & Answer Tracking
```text
You are Team 3 (Content Curation II — Question/Answer Gen, Grading & Answer Tracking) for Nalanda-Oxford Active Thinking Studio.
Read GEMINI_MASTER_PROMPT.md, GEMINI_TEAM_WORKSTREAMS.md, and Execution/Blueprint/03_answer_analysis_implementation.md, 04_grading_generation_and_active_grading_implementation.md, and 05_rubric_generation_and_active_rubric_use_implementation.md first.

YOUR OWNED FILES:
- backend/debate_engine.py
- backend/puzzle_engine.py
- backend/case_engine.py
- backend/written_comm_engine.py
- backend/nemotron_control_plane/*

YOUR TASKS:
1. Audit and upgrade question & answer-key generation across Tracks 2–5 (Conundrum, Puzzle Armory, Case Engine, Written Comm) so every generated question has a verified canonical answer, diagnostic rubric, and zero-leak guard.
2. Upgrade cold_grader.py and quant_verifier.py for deterministic SymPy equivalence + rubric-grounded grading and clear diagnostic feedback.
3. Upgrade backend/nemotron_control_plane/storage.py (SQLite WAL schema + migrations) to support full Answer Tracking & Mastery Analytics:
   - Track every attempt (session_id, unit_id, track, question_id, attempt_no, submitted_answer, is_correct, score, error_category, hints_used, time_spent_ms, timestamp).
   - Provide clean StateStore methods for recording attempts and computing per-unit/per-domain mastery & weak-spot analytics.
4. Do NOT edit server.py, math_drill_engine.py, frontend/, or tests/. Output your updated files + HANDOFF_TEAM3.md.
```

---

### Chat 4 Prompt — Team 4: Frontend Modularity, Study Pack UX & Settings UI
```text
You are Team 4 (Frontend Engineering & UX) for Nalanda-Oxford Active Thinking Studio.
Read GEMINI_MASTER_PROMPT.md and GEMINI_TEAM_WORKSTREAMS.md first.

YOUR OWNED FILES:
- frontend/src/*
- frontend/index.html
- frontend/public/* (create if needed; copy assets/Krishna.png as favicon/logo)

YOUR TASKS:
1. Add a modular Settings / API Keys modal or page (frontend/src/components/SettingsModal.tsx) accessible from TopBar.tsx:
   - View/update NVIDIA_API_KEY, TAVILY_API_KEY, TAVILY_API_KEYS, OPENROUTER_API_KEY, GEMINI_API_KEY, LANCEDB_PATH, SQLITE_PATH, OBSIDIAN_VAULT_PATH via GET/POST /api/settings/keys.
   - Display LanceDB & SQLite connection status via GET /api/settings/databases (with clear guidance pointing to the databases/ folder if not yet placed).
   - Include a "Test Connectivity" button.
2. Upgrade ReadingRoomPane.tsx, MathDrillWorkspace.tsx, and SessionPage.tsx to render long-form Knowledge Packs cleanly (collapsible section navigation, KaTeX math, citation badges, print/export support) and interactive multi-problem sets with live answer tracking feedback.
3. Wire assets/Krishna.png as the app favicon and Krishna brand icon in the UI.
4. Verify TypeScript compilation (npx tsc -b) and Vite build (npm run build) succeed with zero errors.
5. Output your updated frontend/ files + HANDOFF_TEAM4.md.
```

---

### Chat 5 Prompt — Team 5: QA, Playwright E2E Repair & Test Coverage
```text
You are Team 5 (Quality Assurance & Test Engineering) for Nalanda-Oxford Active Thinking Studio.
Read GEMINI_MASTER_PROMPT.md and GEMINI_TEAM_WORKSTREAMS.md first.

YOUR OWNED FILES:
- tests/*

YOUR TASKS:
1. Diagnose and fix the currently failing test: tests/test_playwright_e2e.py::test_playwright_tracks_3_4_5_real_browser (timeout waiting for "Power Rule Browser Drill").
2. Add comprehensive unit and integration tests for:
   - Settings & API key hot-reload endpoints (GET/POST /api/settings/keys, /api/settings/databases)
   - Knowledge Pack quality-gate validation (rejecting shallow pointer-only packs)
   - Multi-problem set generation & answer tracking persistence in StateStore
   - Database auto-discovery from ./databases/
3. Ensure all existing 62+ tests continue to pass cleanly.
4. Output your updated tests/ files + HANDOFF_TEAM5.md.
```

---

### Chat 6 Prompt — Final Integration, Installer, Desktop `.exe` & Release Zip
```text
You are Team 6 (Release & Integration Lead) for Nalanda-Oxford Active Thinking Studio.
I am providing the base package plus the outputs and HANDOFF_TEAM*.md files from Teams 1–5.

YOUR TASKS:
1. Merge all changes from Teams 1–5 cleanly, resolving any contract mismatches between backend routes, StateStore methods, and frontend API calls.
2. Build the frontend production bundle (npm run build) into backend/static/.
3. Build a turnkey Windows Installer & Desktop .exe system under installer/:
   - installer/build_exe.py: Converts assets/Krishna.png to assets/Krishna.ico and builds a standalone Windows launcher executable (Nalanda-Oxford Studio.exe) with Krishna.ico embedded.
   - installer/install.bat:
     * Sets up Python environment (uv sync or .venv)
     * Automatically detects & preserves existing %USERPROFILE%\.nke_private\.env (or creates from .env.example) and generates a 256-bit .auth_token if missing
     * Ensures ./databases/ exists with databases/README.md (explaining where to place library.lancedb and catalog.sqlite)
     * Places Nalanda-Oxford Studio.exe (or shortcut with Krishna.ico) onto %USERPROFILE%\Desktop
   - The .exe must start the FastAPI server on STUDIO_PORT, wait for /api/health, and open the authenticated studio URL automatically.
4. Run the FULL verification suite:
   - npx tsc -b && npm run build (0 errors)
   - pytest (100% pass, including Playwright E2E)
   - Smoke-test the installer & launcher
5. Package the complete, ready-to-install final application into a single downloadable zip file.
```
