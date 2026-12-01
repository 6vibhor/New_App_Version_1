# API, LanceDB, SQLite & Obsidian Schema Contract

**Document Status:** Decision-Locked v2 (Preserves Existing `library.lancedb/` + `catalog.sqlite` WAL)  
**Date:** 2026-11-29  
**Base URL:** `http://127.0.0.1:8788` (same-origin SPA + REST/SSE API)

---

## 1. Security, Auth & Sanitized Error Contract

- **Authentication:** First boot generates a 256-bit secret in `~/.nke_private/.auth_token` (`chmod 0600`). The desktop launcher opens `http://127.0.0.1:8788/auth/bootstrap?token=<secret>`, which mints an `HttpOnly; SameSite=Strict; Path=/` session cookie (`nke_session`) and redirects to `/`. Every `/api/*` endpoint requires this cookie or `Authorization: Bearer <secret>`.
- **Host & CSRF Guard:** Reject any request whose `Host` is not in `{"127.0.0.1:8788", "localhost:8788", "<optional_ts_host>"}`. Reject all non-GET `/api/*` requests unless `Sec-Fetch-Site == "same-origin"` (or matching `Origin` with Bearer auth).
- **Sanitized Error Envelope (Zero Spoiler/Secret Leakage):** Every 4xx/5xx HTTP or SSE error returns strictly:

```json
{
  "error_code": "SESSION_LOCKED_BY_JOB",
  "message": "A background research, phase-gate, or grading job is running for this session.",
  "request_id": "req_9f8a2c1d"
}
```

Never serialize Pydantic `input_value`, raw LLM outputs, `<think>` traces, `~/.nke_private/` paths, API keys, or lint-matched rubric terms into any client response or log.

---

## 2. Unified REST & SSE OpenAPI Contract

| Method & Path | Sync / Async | Purpose | Key Request / Response Fields |
| :--- | :--- | :--- | :--- |
| `GET /api/health` | Sync | System, LanceDB & NIM telemetry | `{ "status": "ok", "nim_rpm_ceiling": 32, "nim_circuit": "closed", "fallback_configured": true, "lancedb_books_rows": 248120, "lancedb_live_rows": 142 }` |
| `POST /api/system/shutdown` | Sync | Graceful server stop | Flushes `SQLiteWriteQueue`, checkpoints WAL, exits `uvicorn` (`200 OK`). |
| `GET /api/curriculum/next` | Sync | Fetch next uncompleted units | Query: `?kind=all|curriculum|nalanda&domain=&limit=20`. Ordered by `seq_order` / `wave`. |
| `POST /api/runs` | Async (`202`) | Start Turn-0, Phase-Gate, or Final-Grade | Eagerly inserts `sessions(state='initializing')` on `turn0_start` + `jobs(status='queued')`. Returns `202 { "job_id", "session_id", "status": "queued", "events_url": "/api/runs/{job_id}/events" }`. Duplicate `idempotency_key` returns existing `job_id`/`session_id`. |
| `GET /api/runs/{job_id}` | Sync | Poll durable job state | `{ "job_id", "session_id", "run_type", "status": "queued|running|interrupted|succeeded|failed", "checkpoint_stage", "result_summary", "error_code" }` |
| `GET /api/runs/{job_id}/events` | SSE | Durable job progress stream | Honors `Last-Event-ID` from `job_events`. Emits `id: <seq>\nevent: stage|done|error\ndata: {...}\n\n` plus `: ping\n\n` every 15s. |
| `GET /api/session/{id}` | Sync | Load session HUD + safe brief + turns | Returns `SessionView` (brief Markdown, sanitized turn history, HUD state, lock/zombie counts). **Never** returns `03_tutor_ammo.md` or `.sealed_rubric.b64`. |
| `POST /api/session/{id}/turn` | Sync (`~4–8s`) | Submit learner turn or `MICRO_REPAIR` | Body: `{ "client_turn_id": "uuid", "message": "...", "request_packet": false, "confirm_forfeit": false }`. Rejects `409 Conflict` unless `state == 'active'` and `active_job_id IS NULL`. Returns post-lint `TurnResponse` (Buffer-Then-Emit; zero pre-lint streaming). |
| `POST /api/obsidian/sync` | Sync | Reconcile SQLite <-> Obsidian Vault | Body: `{ "session_id"?: "..." }`. Atomic write of briefs/logs/hubs + pull-back of Obsidian-edited `prediction_resolved` / `outcome` fields matched by `prediction_id`. |

### 2.1 `POST /api/runs` Request Payload
```json
{
  "run_type": "turn0_start | phase_gate | final_grade",
  "idempotency_key": "uuid-v4",
  "mode": "curriculum | nalanda | live_research",
  "unit_id": "MATH-001 (required if curriculum/nalanda)",
  "conundrum_prompt": "Buying wedding gold now vs tranches (required if live_research)",
  "session_id": "sess_xxx (required if phase_gate or final_grade)",
  "final_thesis": "... (required if final_grade)",
  "falsifier": "... (required if final_grade)",
  "allow_unresolved_gap": false
}
```

### 2.2 `POST /api/session/{id}/turn` Response Payload (Strict Spoiler-Free)
```json
{
  "session_id": "sess_xxx",
  "turn_index": 4,
  "phase": "SPARRING",
  "move_selected": "OBLIGATIONES_LOCK",
  "tutor_message": "Post-lint 60-140w Socratic turn with verbatim learner quote...",
  "hud": {
    "stuck_rung": 1,
    "active_obligationes_count": 1,
    "active_zombies_count": 0,
    "packets_used": 1,
    "micro_repair_count": 0,
    "requires_forfeit_confirm": false,
    "closure_gates": {
      "lint_passed": true,
      "purvapaksa_steelman": false,
      "empirical_collision": true,
      "obligationes_bounded": false,
      "falsifier_4part_valid": false
    }
  },
  "sympy_audit": {
    "ran": true,
    "status": "REFUTED",
    "computed_summary": "NPV at 10% = -142.30 (claimed > 0)"
  },
  "latency_ms": 5120
}
```

---

## 3. LanceDB Storage Contract (`~/.nke_private/library.lancedb/`)

### 3.1 Existing Table (FROZEN — Zero Destructive Migrations)
- **Table:** Existing book/article/portal table (e.g., `books_chunks` — auto-detected from your existing `rag_store.py`).
- **Rule:** Opened **read-only** during live sessions and Turn-0 research. Never call `add_columns()`, never trigger global `create_fts_index(..., replace=True)`, and never run `optimize()` on this table during live research.
- **Query Patch:** Apply sanitized `.where(where_clause, prefilter=True)` to **both** `query_type="vector"` and `query_type="fts"`, and max-pool RRF by `parent_id`.

### 3.2 Companion Table: `live_research_chunks` (Created Automatically)
Created inside the same `library.lancedb/` directory for ephemeral open-web conundrums (stores `markdown_text` directly so live news never writes to `catalog.sqlite`):

| Column | Arrow Type | Purpose |
| :--- | :--- | :--- |
| `chunk_id` | `utf8` | Deterministic hash of `(topic_slug, source_url, chunk_idx)` |
| `parent_id` | `utf8` | Document-level parent ID for RRF max-pooling |
| `doc_id` | `utf8` | Canonical document identifier |
| `source_type` | `utf8` | `'live_news'` or `'live_research'` |
| `topic_slug` | `utf8` | Session topic slug (strict isolation between live conundrums) |
| `published_date` | `utf8` | ISO-8601 date string |
| `source_url` | `utf8` | Verified canonical URL |
| `publisher` | `utf8` | Host/publisher name |
| `angle` | `utf8` | Epistemology axis / query angle |
| `credibility_score` | `int32` | Domain-agnostic score (`55–100`) |
| `expires_at` | `utf8` | ISO-8601 TTL timestamp (default `+168h`; purged cleanly without touching books) |
| `domains` | `list<utf8>` | Domain tags |
| `text_bm25` | `utf8` | Indexed FTS text |
| `markdown_text` | `utf8` | Full clean extracted Markdown chunk |
| `vector` | `fixed_size_list<float32>[embed_dim]` | Matches your existing `nemotron-3.5-embed-8b` dimension |

---

## 4. Shared SQLite WAL Schema (`~/.nke_private/catalog.sqlite`)

### 4.1 Concurrency & Recovery Contract
- **Existing Tables Preserved:** Keep all existing book/page tables in `catalog.sqlite` untouched (`CREATE TABLE IF NOT EXISTS ...` strictly additive).
- **Mandatory Pragmas:** `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=10000;`
- **Single Async Writer Queue (`SQLiteWriteQueue`):** All writes across `StateStore`, `jobs`, `job_events`, `predictions`, `curriculum_units`, and `artifact_cache` funnel through one `asyncio.Queue` writer using `BEGIN IMMEDIATE`. Readers use short-lived `mode=ro` connections. Never hold a transaction open across HTTP/LLM calls.
- **Dead-PID Reaper & Sleep-Jump Watchdog:** On startup and every `30s`, mark any `jobs WHERE status='running'` whose `worker_pid` is dead as `interrupted`. Every `5s`, compare `wall_delta` vs `mono_delta`; if `> 30s` (laptop woke from sleep), reset AIMD sliding timestamps, cancel wedged sockets, and re-check job leases.

### 4.2 Additive Control-Plane & Curriculum Tables DDL

```sql
CREATE TABLE IF NOT EXISTS curriculum_units (
  unit_id TEXT PRIMARY KEY,
  unit_kind TEXT NOT NULL CHECK(unit_kind IN ('curriculum', 'nalanda_conundrum')),
  source_workbook TEXT NOT NULL,
  seq_order INTEGER NOT NULL,
  phase INTEGER,
  wave INTEGER,
  study_arc TEXT,
  pillar TEXT,
  domain TEXT NOT NULL,
  title TEXT NOT NULL,
  target_mastery_tier TEXT,
  knowledge_type TEXT,
  offline_math_flag INTEGER NOT NULL DEFAULT 0,
  prereq_unit_ids_json TEXT NOT NULL DEFAULT '[]',
  competing_povs TEXT,
  curation_payload_json TEXT NOT NULL DEFAULT '{}',
  status TEXT NOT NULL DEFAULT 'unread' CHECK(status IN ('unread', 'active', 'completed', 'skipped')),
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS curriculum_resources (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  unit_id TEXT NOT NULL REFERENCES curriculum_units(unit_id) ON DELETE CASCADE,
  resource_type TEXT NOT NULL CHECK(resource_type IN ('open_url', 'github_repo', 'drive_book_anchor')),
  title TEXT NOT NULL,
  url_or_path TEXT NOT NULL,
  reading_range TEXT,
  verified_at TEXT
);

CREATE TABLE IF NOT EXISTS sessions (
  session_id TEXT PRIMARY KEY,
  mode TEXT NOT NULL CHECK(mode IN ('curriculum', 'nalanda', 'live_research')),
  unit_id TEXT REFERENCES curriculum_units(unit_id),
  topic_slug TEXT NOT NULL,
  title TEXT NOT NULL,
  epistemology_class TEXT,
  state TEXT NOT NULL CHECK(state IN ('initializing', 'active', 'phase_gating', 'grading', 'completed', 'failed')),
  phase TEXT NOT NULL,
  active_job_id TEXT,
  version INTEGER NOT NULL DEFAULT 1,
  turn_index INTEGER NOT NULL DEFAULT 0,
  state_json TEXT NOT NULL,
  rubric_sha256 TEXT,
  brief_path TEXT,
  ammo_path TEXT,
  rubric_path TEXT,
  obsidian_sync_hash TEXT,
  obsidian_synced_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS turn_logs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
  turn_index INTEGER NOT NULL,
  client_turn_id TEXT,
  role TEXT NOT NULL CHECK(role IN ('learner', 'tutor', 'system')),
  move_selected TEXT,
  ammo_slice_id TEXT,
  lint_attempts INTEGER NOT NULL DEFAULT 0,
  lint_fallback_used INTEGER NOT NULL DEFAULT 0,
  raw_text TEXT NOT NULL,
  latency_ms INTEGER,
  created_at TEXT NOT NULL,
  UNIQUE(session_id, turn_index, role),
  UNIQUE(session_id, client_turn_id)
);

CREATE TABLE IF NOT EXISTS zombie_premises (
  session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
  zombie_id TEXT NOT NULL,
  claim_verbatim TEXT NOT NULL,
  tombstoned_turn INTEGER NOT NULL,
  refutation_ref TEXT NOT NULL,
  resurrection_count INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (session_id, zombie_id)
);

CREATE TABLE IF NOT EXISTS obligationes_locks (
  session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
  lock_id TEXT NOT NULL,
  positio_verbatim TEXT NOT NULL,
  trigger_reason TEXT NOT NULL,
  start_turn INTEGER NOT NULL,
  remaining_turns INTEGER NOT NULL,
  active INTEGER NOT NULL DEFAULT 1,
  PRIMARY KEY (session_id, lock_id)
);

CREATE TABLE IF NOT EXISTS rubric_audits (
  audit_id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
  pass_index INTEGER NOT NULL,
  overall_pass INTEGER NOT NULL,
  zombies_detected_json TEXT NOT NULL,
  invariants_json TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS predictions (
  prediction_id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
  unit_id TEXT REFERENCES curriculum_units(unit_id),
  claim TEXT NOT NULL,
  confidence_pct INTEGER NOT NULL CHECK(confidence_pct BETWEEN 0 AND 100),
  due_date TEXT NOT NULL,
  resolved INTEGER NOT NULL DEFAULT 0,
  outcome TEXT CHECK(outcome IN ('true', 'false', 'ambiguous', NULL)),
  brier_score REAL,
  obsidian_note_path TEXT,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS jobs (
  job_id TEXT PRIMARY KEY,
  session_id TEXT REFERENCES sessions(session_id) ON DELETE CASCADE,
  run_type TEXT NOT NULL CHECK(run_type IN ('turn0_start', 'phase_gate', 'final_grade')),
  idempotency_key TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL CHECK(status IN ('queued', 'running', 'interrupted', 'succeeded', 'failed')),
  checkpoint_stage TEXT,
  worker_pid INTEGER,
  lease_expires_at INTEGER,
  error_code TEXT,
  result_summary_json TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS job_events (
  job_id TEXT NOT NULL REFERENCES jobs(job_id) ON DELETE CASCADE,
  seq INTEGER NOT NULL,
  event_type TEXT NOT NULL CHECK(event_type IN ('stage', 'done', 'error')),
  payload_json TEXT NOT NULL,
  created_at TEXT NOT NULL,
  PRIMARY KEY(job_id, seq)
);

CREATE TABLE IF NOT EXISTS artifact_cache (
  cache_key TEXT PRIMARY KEY,
  artifact_kind TEXT NOT NULL,
  model_id TEXT NOT NULL,
  prompt_version TEXT NOT NULL,
  schema_version TEXT NOT NULL,
  response_json TEXT NOT NULL,
  expires_at INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);
```

---

## 5. Filesystem & Obsidian Vault Contract

- **Private Root (`~/.nke_private/`, `chmod 0700` — NEVER inside Obsidian, NEVER synced):**
  - `.env` (`chmod 0600`), `.auth_token` (`chmod 0600`), `library.lancedb/`, `catalog.sqlite`, `sessions/<id>/{03_tutor_ammo.md, .sealed_rubric.b64}`, `logs/`.
- **Obsidian Vault (`~/Documents/ObsidianVault/` — ONLY synced folder, zero community plugins):**
  - `00_Dashboard/{Home.md, Queue.base, Predictions.base}`, `01_Briefs/`, `02_Live_Conundrums/`, `03_Reference_Vaults/{Domains, Transfer_Laws, Broken_Premises}/`, `04_Debate_Logs/`.
- **Sanitization & Ownership Rules:** Strip raw HTML, `javascript:`/`file:` links, and external Markdown images (`![...](https?://...)`) before atomic `.tmp` + `os.replace()` writes to Obsidian. SQLite is canonical for all session/post-mortem fields; `POST /api/obsidian/sync` pulls back only `prediction_resolved` and `outcome` matched by `prediction_id`. On `COMPLETE_UNRESOLVED_GAP`, never export unsealed rubric answers.
