# Nalanda-Oxford Active Thinking Studio

A modular, local-first AI study & active-thinking studio featuring 5 specialized learning tracks:
1. **Track 1 — Math & Procedural Drills** (`backend/math_drill_engine.py`)
2. **Track 2 — Conundrum Sparring & Debate** (`backend/live_researcher.py`, `backend/live_assembler.py`, `backend/debate_engine.py`)
3. **Track 3 — Puzzle Armory** (`backend/puzzle_engine.py`)
4. **Track 4 — Unconventional Case Engine** (`backend/case_engine.py`)
5. **Track 5 — Written Communication** (`backend/written_comm_engine.py`)

## Key Folders
- `backend/` — FastAPI backend, control plane, RAG store, and track engines
- `frontend/` — React + TypeScript + Tailwind v4 + KaTeX frontend
- `tests/` — Pytest + Playwright E2E test suite
- `assets/` — Application icon (`Krishna.png`)
- `databases/` — Drop-in folder for `library.lancedb` (LanceDB) and `catalog.sqlite` (SQLite); see [databases/README.md](databases/README.md)
- `db_snapshot/` — Sanitized database schemas and sample data for reference
- `Execution/Blueprint/` — Detailed architecture and content-curation blueprints

## Instructions for Gemini
Please read **[GEMINI_MASTER_PROMPT.md](GEMINI_MASTER_PROMPT.md)** first and execute the full multi-agent, multi-batch plan.
