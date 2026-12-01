CREATE TABLE acquisition_manifest (
    book_id         TEXT PRIMARY KEY,
    title           TEXT NOT NULL,
    author          TEXT DEFAULT '',
    domain          TEXT DEFAULT 'general',
    github_repo     TEXT DEFAULT '',
    status          TEXT NOT NULL DEFAULT 'PENDING', -- PENDING | LOCAL_READY | DOWNLOADED_OA | MANUAL_UPLOAD_REQUIRED
    source_url      TEXT DEFAULT '',
    license_note    TEXT DEFAULT '',
    local_path      TEXT DEFAULT '',
    file_sha256     TEXT DEFAULT '',
    updated_at      TEXT NOT NULL
);

CREATE TABLE artifact_cache (
    cache_key       TEXT PRIMARY KEY,
    model_id        TEXT NOT NULL,
    response_json   TEXT NOT NULL,
    created_at      REAL NOT NULL
);

CREATE TABLE books (
    book_id         TEXT PRIMARY KEY,
    title           TEXT NOT NULL,
    authors_json    TEXT NOT NULL DEFAULT '[]',
    pub_year        INTEGER,
    edition         TEXT DEFAULT '',
    isbn            TEXT DEFAULT '',
    domains_json    TEXT NOT NULL DEFAULT '[]',
    source_type     TEXT NOT NULL DEFAULT 'local_book', -- local_book | web_portal | web_pdf
    source_url      TEXT DEFAULT '',
    total_pages     INTEGER NOT NULL DEFAULT 0,
    parse_profile   TEXT NOT NULL DEFAULT 'hybrid_triage',
    file_sha256     TEXT NOT NULL UNIQUE,
    local_path      TEXT NOT NULL,
    ingested_at     TEXT NOT NULL,
    indexed_at      TEXT DEFAULT ''
);

CREATE TABLE case_sessions (
  case_id TEXT PRIMARY KEY,
  arena TEXT NOT NULL,
  tier INTEGER NOT NULL DEFAULT 1,
  title TEXT NOT NULL,
  phase TEXT NOT NULL,
  state_json TEXT NOT NULL,
  sealed_json TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE curriculum_resources (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  unit_id TEXT NOT NULL REFERENCES curriculum_units(unit_id) ON DELETE CASCADE,
  resource_type TEXT NOT NULL CHECK(resource_type IN ('open_url', 'github_repo', 'drive_book_anchor')),
  title TEXT NOT NULL,
  url_or_path TEXT NOT NULL,
  reading_range TEXT,
  verified_at TEXT
);

CREATE TABLE curriculum_units (
    unit_id                TEXT PRIMARY KEY,
    seq_num                INTEGER NOT NULL,
    phase                  TEXT NOT NULL,
    study_arc              TEXT NOT NULL,
    pillar                 TEXT NOT NULL,
    domain_l1              TEXT NOT NULL,
    subdomain_l2           TEXT NOT NULL,
    topic_l3               TEXT NOT NULL,
    subtopic_l4            TEXT NOT NULL,
    unit_title_l5          TEXT NOT NULL,
    purpose_link           TEXT DEFAULT '',
    mastery_tier           TEXT DEFAULT '',
    knowledge_type         TEXT DEFAULT '',
    study_mode             TEXT DEFAULT '',
    offline_math_flag      TEXT DEFAULT '',
    prerequisites          TEXT DEFAULT '',
    competency_benchmark   TEXT DEFAULT '',
    primary_resource_title TEXT DEFAULT '',
    verified_url           TEXT DEFAULT '',
    exact_reading_range    TEXT DEFAULT '',
    llm_readability        TEXT DEFAULT '',
    canonical_book_fallback TEXT DEFAULT '',
    competing_povs         TEXT DEFAULT '',
    study_status           TEXT DEFAULT 'NOT_STARTED'
);

CREATE TABLE evidence_ledger (
    record_id       TEXT PRIMARY KEY,
    topic_slug      TEXT NOT NULL,
    axis_id         TEXT NOT NULL,
    role            TEXT NOT NULL,
    book_id         TEXT NOT NULL,
    page_start      INTEGER NOT NULL,
    page_end        INTEGER NOT NULL,
    claim_summary   TEXT NOT NULL,
    verbatim_quote  TEXT NOT NULL,
    metadata_json   TEXT NOT NULL DEFAULT '{}',
    provenance_sha  TEXT NOT NULL,
    created_at      TEXT NOT NULL
);

CREATE TABLE job_events (
  job_id TEXT NOT NULL REFERENCES jobs(job_id) ON DELETE CASCADE,
  seq INTEGER NOT NULL,
  event_type TEXT NOT NULL CHECK(event_type IN ('stage', 'done', 'error')),
  payload_json TEXT NOT NULL,
  created_at TEXT NOT NULL,
  PRIMARY KEY(job_id, seq)
);

CREATE TABLE job_queue (
    job_id           TEXT PRIMARY KEY,
    job_type         TEXT NOT NULL, -- scrape | pilot | ingest | index | curate
    payload_json     TEXT NOT NULL,
    status           TEXT NOT NULL DEFAULT 'PENDING',
    priority         INTEGER NOT NULL DEFAULT 3,
    attempt_count    INTEGER NOT NULL DEFAULT 0,
    max_attempts     INTEGER NOT NULL DEFAULT 5,
    lease_expires_at REAL DEFAULT 0,
    backoff_until    REAL DEFAULT 0,
    progress_json    TEXT NOT NULL DEFAULT '{}',
    error_text       TEXT DEFAULT '',
    created_at       TEXT NOT NULL,
    updated_at       TEXT NOT NULL
);

CREATE TABLE jobs (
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

CREATE TABLE obligationes_locks (
  session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
  lock_id TEXT NOT NULL,
  positio_verbatim TEXT NOT NULL,
  trigger_reason TEXT NOT NULL,
  start_turn INTEGER NOT NULL,
  remaining_turns INTEGER NOT NULL,
  active INTEGER NOT NULL DEFAULT 1,
  PRIMARY KEY (session_id, lock_id)
);

CREATE TABLE pages (
    book_id          TEXT NOT NULL REFERENCES books(book_id) ON DELETE CASCADE,
    page_num         INTEGER NOT NULL,
    printed_label    TEXT DEFAULT '',
    source_url       TEXT DEFAULT '',
    toc_node_id      TEXT REFERENCES toc_nodes(node_id),
    markdown_text    TEXT NOT NULL,
    blocks_json      TEXT NOT NULL DEFAULT '[]',
    ocr_engine       TEXT NOT NULL, -- local_pymupdf | local_ebooklib | web_trafilatura | web_playwright | nemotron-3.5-parse | nemotron-ocr-v2
    has_visuals      INTEGER NOT NULL DEFAULT 0,
    visual_blob_path TEXT DEFAULT '',
    page_sha256      TEXT NOT NULL,
    PRIMARY KEY (book_id, page_num)
);

CREATE TABLE parent_sections (
    parent_id         TEXT PRIMARY KEY,
    book_id           TEXT NOT NULL REFERENCES books(book_id) ON DELETE CASCADE,
    toc_node_id       TEXT REFERENCES toc_nodes(node_id),
    seq_in_book       INTEGER NOT NULL,
    page_start        INTEGER NOT NULL,
    page_end          INTEGER NOT NULL,
    token_count       INTEGER NOT NULL,
    markdown_text     TEXT NOT NULL,
    has_visuals       INTEGER NOT NULL DEFAULT 0,
    visual_pages_json TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE predictions (
  prediction_id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
  unit_id TEXT REFERENCES curriculum_units(unit_id),
  claim TEXT NOT NULL,
  confidence_pct INTEGER NOT NULL CHECK(confidence_pct BETWEEN 0 AND 100),
  due_date TEXT NOT NULL,
  resolved INTEGER NOT NULL DEFAULT 0,
  outcome TEXT CHECK(outcome IN ('true', 'false', 'ambiguous') OR outcome IS NULL),
  brier_score REAL,
  obsidian_note_path TEXT,
  updated_at TEXT NOT NULL
);

CREATE TABLE puzzle_armory (
  puzzle_id TEXT PRIMARY KEY,
  source_collection TEXT NOT NULL,
  title TEXT NOT NULL,
  published_date TEXT,
  url TEXT,
  topics TEXT,
  challenge_text TEXT NOT NULL,
  challenge_images_json TEXT NOT NULL DEFAULT '[]',
  solution_text TEXT,
  solution_images_json TEXT NOT NULL DEFAULT '[]',
  status TEXT NOT NULL DEFAULT 'unsolved' CHECK(status IN ('unsolved', 'attempted', 'solved', 'revealed')),
  clues_used INTEGER NOT NULL DEFAULT 0,
  attempts INTEGER NOT NULL DEFAULT 0,
  solved_at TEXT
, clean_challenge_md TEXT, clean_solution_md TEXT, chat_json TEXT NOT NULL DEFAULT '[]', clues_json TEXT NOT NULL DEFAULT '[]');

CREATE VIRTUAL TABLE puzzle_armory_fts USING fts5(
  title,
  topics,
  challenge_text,
  content='puzzle_armory',
  content_rowid='rowid'
);

CREATE TABLE 'puzzle_armory_fts_config'(k PRIMARY KEY, v) WITHOUT ROWID;

CREATE TABLE 'puzzle_armory_fts_data'(id INTEGER PRIMARY KEY, block BLOB);

CREATE TABLE 'puzzle_armory_fts_docsize'(id INTEGER PRIMARY KEY, sz BLOB);

CREATE TABLE 'puzzle_armory_fts_idx'(segid, term, pgno, PRIMARY KEY(segid, term)) WITHOUT ROWID;

CREATE TABLE rate_ledger (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    ts              REAL NOT NULL,
    priority        INTEGER NOT NULL,
    model_id        TEXT NOT NULL,
    status_code     INTEGER NOT NULL
);

CREATE TABLE rubric_audits (
  audit_id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
  pass_index INTEGER NOT NULL,
  overall_pass INTEGER NOT NULL,
  zombies_detected_json TEXT NOT NULL,
  invariants_json TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE sessions (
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

CREATE TABLE sqlite_sequence(name,seq);

CREATE TABLE study_packs (
  unit_id TEXT PRIMARY KEY,
  track TEXT NOT NULL,
  title TEXT NOT NULL,
  manual_md TEXT NOT NULL,
  exercises_json TEXT NOT NULL DEFAULT '[]',
  sources_json TEXT NOT NULL DEFAULT '[]',
  word_count INTEGER NOT NULL DEFAULT 0,
  version INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE toc_nodes (
    node_id         TEXT PRIMARY KEY,
    book_id         TEXT NOT NULL REFERENCES books(book_id) ON DELETE CASCADE,
    parent_node_id  TEXT REFERENCES toc_nodes(node_id),
    level           INTEGER NOT NULL,
    title           TEXT NOT NULL,
    breadcrumb      TEXT NOT NULL,
    page_start      INTEGER NOT NULL,
    page_end        INTEGER NOT NULL
);

CREATE TABLE turn_logs (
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
  created_at TEXT NOT NULL, sympy_audit_json TEXT,
  UNIQUE(session_id, turn_index, role),
  UNIQUE(session_id, client_turn_id)
);

CREATE TABLE verified_resources (
    resource_id        TEXT PRIMARY KEY,
    title              TEXT NOT NULL,
    author_institution TEXT DEFAULT '',
    verified_url       TEXT NOT NULL UNIQUE,
    host               TEXT NOT NULL,
    format_hint        TEXT DEFAULT '',
    open_source        TEXT DEFAULT 'Yes',
    units_mapped       INTEGER DEFAULT 0,
    domains_notes      TEXT DEFAULT '',
    scrape_status      TEXT NOT NULL DEFAULT 'PENDING', -- PENDING | SCRAPED_HTML | DOWNLOADED_PDF | FAILED
    book_id            TEXT DEFAULT '',
    local_path         TEXT DEFAULT '',
    scraped_pages      INTEGER DEFAULT 0,
    error_text         TEXT DEFAULT '',
    updated_at         TEXT NOT NULL
);

CREATE TABLE written_comm_sessions (
  comm_id TEXT PRIMARY KEY,
  game_family TEXT NOT NULL,
  tier TEXT NOT NULL,
  medium TEXT NOT NULL,
  topology TEXT NOT NULL,
  phase TEXT NOT NULL,
  state_json TEXT NOT NULL,
  scenario_json TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE zombie_premises (
  session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
  zombie_id TEXT NOT NULL,
  claim_verbatim TEXT NOT NULL,
  tombstoned_turn INTEGER NOT NULL,
  refutation_ref TEXT NOT NULL,
  resurrection_count INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (session_id, zombie_id)
);
