# Databases Drop-In Directory

Place your pre-built databases here for automatic discovery by **Nalanda-Oxford Active Thinking Studio**:

- `catalog.sqlite` — SQLite catalog, curriculum units, sessions, puzzles, and mastery/attempt history.
- `library.lancedb/` — LanceDB vector store (`retrieval_units` + `live_research_chunks`).

## Resolution Precedence (`backend/config.py`)
1. Explicit `SQLITE_PATH` / `LANCEDB_PATH` environment variables (or entries in `%USERPROFILE%\.nke_private\.env`).
2. `./databases/catalog.sqlite` and `./databases/library.lancedb` in the application root.
3. `%USERPROFILE%\.nke_private\catalog.sqlite` and `%USERPROFILE%\.nke_private\library.lancedb` (fallback).
