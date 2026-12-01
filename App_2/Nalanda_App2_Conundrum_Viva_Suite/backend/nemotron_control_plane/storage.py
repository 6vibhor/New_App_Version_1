"""SQLite WAL single-writer queue, additive schema, atomic JSON mirror, and vault firewall."""

from __future__ import annotations

import asyncio
import hashlib
import json
import math
import os
import re
import sqlite3
import threading
import time
import uuid
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterator

from backend.config import settings
from backend.nemotron_control_plane.models import SessionState


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def assert_outside_vault(target_path: Path, obsidian_vault_path: Path | None = None) -> None:
    """Enforce hard physical separation: private files must NEVER be inside ObsidianVault."""
    vault = (obsidian_vault_path or settings.expanded_obsidian_path()).resolve()
    target = target_path.resolve()
    try:
        target.relative_to(vault)
    except ValueError:
        return
    raise PermissionError(f"Spoiler firewall violation: {target} cannot reside inside ObsidianVault {vault}")


ADDITIVE_DDL = """
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
PRAGMA foreign_keys=ON;
PRAGMA busy_timeout=10000;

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
  sympy_audit_json TEXT,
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
  outcome TEXT CHECK(outcome IN ('true', 'false', 'ambiguous') OR outcome IS NULL),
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

CREATE TABLE IF NOT EXISTS study_packs (
  unit_id TEXT PRIMARY KEY,
  track TEXT NOT NULL,
  title TEXT NOT NULL,
  manual_md TEXT NOT NULL,
  exercises_json TEXT NOT NULL DEFAULT '[]',
  sources_json TEXT NOT NULL DEFAULT '[]',
  word_count INTEGER NOT NULL DEFAULT 0,
  version INTEGER NOT NULL DEFAULT 1,
  prompt_version TEXT NOT NULL DEFAULT 'v1',
  rag_source_count INTEGER NOT NULL DEFAULT 0,
  is_fallback INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS puzzle_armory (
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
  clean_challenge_md TEXT,
  clean_solution_md TEXT,
  status TEXT NOT NULL DEFAULT 'unsolved' CHECK(status IN ('unsolved', 'attempted', 'solved', 'revealed')),
  clues_used INTEGER NOT NULL DEFAULT 0,
  clues_json TEXT NOT NULL DEFAULT '[]',
  chat_json TEXT NOT NULL DEFAULT '[]',
  attempts INTEGER NOT NULL DEFAULT 0,
  solved_at TEXT
);

CREATE VIRTUAL TABLE IF NOT EXISTS puzzle_armory_fts USING fts5(
  title,
  topics,
  challenge_text,
  content='puzzle_armory',
  content_rowid='rowid'
);

CREATE TRIGGER IF NOT EXISTS puzzle_armory_ai AFTER INSERT ON puzzle_armory BEGIN
  INSERT INTO puzzle_armory_fts(rowid, title, topics, challenge_text)
  VALUES (new.rowid, new.title, new.topics, new.challenge_text);
END;

CREATE TRIGGER IF NOT EXISTS puzzle_armory_ad AFTER DELETE ON puzzle_armory BEGIN
  INSERT INTO puzzle_armory_fts(puzzle_armory_fts, rowid, title, topics, challenge_text)
  VALUES('delete', old.rowid, old.title, old.topics, old.challenge_text);
END;

CREATE TABLE IF NOT EXISTS case_sessions (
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

CREATE TABLE IF NOT EXISTS written_comm_sessions (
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

CREATE TRIGGER IF NOT EXISTS puzzle_armory_au AFTER UPDATE ON puzzle_armory BEGIN
  INSERT INTO puzzle_armory_fts(puzzle_armory_fts, rowid, title, topics, challenge_text)
  VALUES('delete', old.rowid, old.title, old.topics, old.challenge_text);
  INSERT INTO puzzle_armory_fts(rowid, title, topics, challenge_text)
  VALUES (new.rowid, new.title, new.topics, new.challenge_text);
END;
CREATE INDEX IF NOT EXISTS idx_sessions_updated ON sessions(updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_session ON jobs(session_id);
CREATE INDEX IF NOT EXISTS idx_turn_logs_session_turn ON turn_logs(session_id, turn_index);
CREATE INDEX IF NOT EXISTS idx_curriculum_resources_unit ON curriculum_resources(unit_id);
CREATE INDEX IF NOT EXISTS idx_puzzle_armory_coll_status ON puzzle_armory(source_collection, status, published_date DESC);
"""

V3_MIGRATION_DDL = """
CREATE TABLE IF NOT EXISTS answer_attempts (
  attempt_id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL,
  unit_id TEXT,
  track TEXT NOT NULL,
  question_id TEXT NOT NULL,
  attempt_no INTEGER NOT NULL DEFAULT 1,
  submitted_answer TEXT NOT NULL DEFAULT '',
  is_correct INTEGER NOT NULL DEFAULT 0,
  score REAL NOT NULL DEFAULT 0.0,
  error_category TEXT NOT NULL DEFAULT 'none',
  hints_used INTEGER NOT NULL DEFAULT 0,
  time_spent_ms INTEGER NOT NULL DEFAULT 0,
  canonical_answer_hash TEXT NOT NULL DEFAULT '',
  rubric_id TEXT NOT NULL DEFAULT '',
  dimension_scores_json TEXT NOT NULL DEFAULT '{}',
  diagnostic_summary TEXT NOT NULL DEFAULT '',
  timestamp TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_answer_attempts_sess_q ON answer_attempts(session_id, question_id, attempt_no);
CREATE INDEX IF NOT EXISTS idx_answer_attempts_unit_ts ON answer_attempts(unit_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_answer_attempts_track_ts ON answer_attempts(track, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_answer_attempts_err ON answer_attempts(error_category);

CREATE TABLE IF NOT EXISTS question_answer_keys (
  key_id TEXT PRIMARY KEY,
  track TEXT NOT NULL,
  unit_id TEXT,
  question_id TEXT NOT NULL,
  canonical_answer TEXT NOT NULL,
  answer_type TEXT NOT NULL DEFAULT 'symbolic',
  free_symbols_json TEXT NOT NULL DEFAULT '[]',
  tolerance REAL NOT NULL DEFAULT 0.0001,
  canonical_hash TEXT NOT NULL,
  verification_method TEXT NOT NULL DEFAULT 'sympy',
  solution_steps_json TEXT NOT NULL DEFAULT '[]',
  hint_ladder_json TEXT NOT NULL DEFAULT '[]',
  blocklist_json TEXT NOT NULL DEFAULT '{}',
  metadata_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_qak_track_q ON question_answer_keys(track, question_id);

CREATE TABLE IF NOT EXISTS rubric_registry (
  rubric_id TEXT PRIMARY KEY,
  track TEXT NOT NULL,
  unit_id TEXT,
  question_id TEXT,
  version INTEGER NOT NULL DEFAULT 1,
  rubric_sha256 TEXT NOT NULL,
  sealed_b64 TEXT NOT NULL DEFAULT '',
  rubric_json TEXT NOT NULL DEFAULT '{}',
  blocklist_json TEXT NOT NULL DEFAULT '{}',
  invariant_count INTEGER NOT NULL DEFAULT 0,
  gatekeeper_count INTEGER NOT NULL DEFAULT 0,
  process_count INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_rubric_reg_lookup ON rubric_registry(track, unit_id, question_id);
"""


V4_MIGRATION_DDL = """
CREATE TABLE IF NOT EXISTS conundrum_codex_taxonomy (
  node_id TEXT PRIMARY KEY,
  domain_code TEXT NOT NULL,
  domain_name TEXT NOT NULL,
  primitive_name TEXT NOT NULL,
  formal_mechanism TEXT NOT NULL,
  diagnostic_question TEXT NOT NULL,
  canonical_example TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS session_open_box_sources (
  source_id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL,
  ingested_at_turn INTEGER NOT NULL DEFAULT 0,
  source_type TEXT NOT NULL DEFAULT 'article',
  epistemic_stance TEXT NOT NULL DEFAULT 'empirical_fact',
  codex_node_id TEXT NOT NULL DEFAULT 'SYS-01',
  title TEXT NOT NULL,
  url TEXT NOT NULL,
  author_or_channel TEXT NOT NULL DEFAULT '',
  excerpt_md TEXT NOT NULL DEFAULT '',
  credibility_score REAL NOT NULL DEFAULT 80.0,
  created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_open_box_session_turn ON session_open_box_sources(session_id, ingested_at_turn);

CREATE TABLE IF NOT EXISTS epistemic_state_ledgers (
  session_id TEXT PRIMARY KEY,
  turn_index INTEGER NOT NULL DEFAULT 0,
  phase TEXT NOT NULL DEFAULT 'INQUIRY',
  conundrum_id TEXT NOT NULL DEFAULT '',
  title TEXT NOT NULL DEFAULT '',
  prompt TEXT NOT NULL DEFAULT '',
  active_archetype TEXT NOT NULL DEFAULT 'ARCHETYPE_01_META_INQUIRY_EVSI',
  locked_pillars_json TEXT NOT NULL DEFAULT '[]',
  thesis_bricks_json TEXT NOT NULL DEFAULT '[]',
  pruned_branches_json TEXT NOT NULL DEFAULT '[]',
  gradient_vector_json TEXT NOT NULL DEFAULT '{}',
  guiding_pointers_json TEXT NOT NULL DEFAULT '[]',
  activated_codex_nodes_json TEXT NOT NULL DEFAULT '[]',
  marginal_info_gain REAL NOT NULL DEFAULT 1.0,
  codex_coverage_pct REAL NOT NULL DEFAULT 0.0,
  episodic_era_digests_json TEXT NOT NULL DEFAULT '[]',
  compacted_summary TEXT NOT NULL DEFAULT '',
  knowledge_pack_md TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS master_theses (
  thesis_id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL,
  stopped_at_turn INTEGER NOT NULL DEFAULT 0,
  filename TEXT NOT NULL DEFAULT '',
  thesis_markdown TEXT NOT NULL,
  falsifier_statement TEXT NOT NULL DEFAULT '',
  locked_pillars_json TEXT NOT NULL DEFAULT '[]',
  thesis_bricks_json TEXT NOT NULL DEFAULT '[]',
  status TEXT NOT NULL DEFAULT 'defending',
  final_score_100 REAL NOT NULL DEFAULT 0.0,
  scorecard_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_master_theses_session ON master_theses(session_id);

CREATE TABLE IF NOT EXISTS adversarial_viva_defenses (
  defense_id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL,
  thesis_id TEXT NOT NULL,
  round_code TEXT NOT NULL,
  round_number INTEGER NOT NULL,
  attack_title TEXT NOT NULL,
  attack_vector_type TEXT NOT NULL,
  examiner_challenge TEXT NOT NULL,
  learner_rebuttal TEXT NOT NULL DEFAULT '',
  round_score_20 REAL NOT NULL DEFAULT 0.0,
  verdict TEXT NOT NULL DEFAULT 'pending',
  diagnostic_feedback TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE(session_id, round_code)
);

CREATE INDEX IF NOT EXISTS idx_viva_defenses_session ON adversarial_viva_defenses(session_id, round_number);
"""

UNIVERSAL_CODEX_35_NODES: tuple[tuple[str, str, str, str, str, str], ...] = (
    ("SYS-01", "SYS", "Systems Dynamics", "Stocks, Flows & Accumulation", "Separating instantaneous flow rates from accumulated stock reservoirs and buffer delays.", "What is the slow-moving stock that insulates the system from immediate flow changes until a threshold breaks?"),
    ("SYS-02", "SYS", "Systems Dynamics", "Reinforcing Feedback Loops (R)", "Self-amplifying causal cycles where an increase in A compounds B and further accelerates A.", "Where is the exponential flywheel, and what happens when its polarity reverses into a death spiral?"),
    ("SYS-03", "SYS", "Systems Dynamics", "Balancing Loops & Delays (B)", "Goal-seeking corrective cycles where delayed feedback causes oscillation or overshoot.", "How long is the gestation lag between a capital or policy commitment and observable feedback?"),
    ("SYS-04", "SYS", "Systems Dynamics", "Path Dependence & Hysteresis", "Asymmetry where a temporary shock alters system parameters permanently even after removal.", "Which historical bifurcation point locked the actors into an irreversible trajectory?"),
    ("SYS-05", "SYS", "Systems Dynamics", "Sub-Optimization & Shifting the Burden", "Optimizing a local subsystem KPI at the expense of total-system structural resilience.", "Which local metric improvement is silently eroding the foundational architecture of the whole system?"),
    ("ECON-01", "ECON", "Micro & Industrial Economics", "Two-Sided Network Effects", "Indirect externalities where utility to Side A scales non-linearly with density of Side B.", "Is the platform losing one side of the market because cross-side critical mass fell below the tipping threshold?"),
    ("ECON-02", "ECON", "Micro & Industrial Economics", "Switching Costs & Ecosystem Lock-In", "Sunk relational, procedural, or asset-specific investments penalizing migration to a rival.", "What exact dollar or utility penalty must a user pay to abandon the incumbent ecosystem tomorrow?"),
    ("ECON-03", "ECON", "Micro & Industrial Economics", "Price Discrimination & Bundling", "Extracting consumer surplus by sorting buyers across tiers or fixed-fee bundles.", "Does bundling extract surplus from low-valuation buyers, or destroy margin from inframarginal buyers?"),
    ("ECON-04", "ECON", "Micro & Industrial Economics", "Marginal vs. Average Cost Scaling", "Divergence between high fixed creation costs (FC) and near-zero marginal reproduction costs.", "How many paying units or subscribers are required to amortize escalating fixed production costs?"),
    ("ECON-05", "ECON", "Micro & Industrial Economics", "Cannibalization & Cross-Elasticity", "Revenue displacement when a firm's lower-priced offering substitutes for its higher-margin product.", "What is the net revenue delta between new incremental customers gained and full-price customers converted downward?"),
    ("FIN-01", "FIN", "Corporate Finance & Capital", "WACC, Hurdle Rates & Opportunity Cost", "Minimum risk-adjusted return capital must earn compared to its best alternative deployment.", "What happens when a division's capital base expands tenfold while corporate alternative yields surge?"),
    ("FIN-02", "FIN", "Corporate Finance & Capital", "Unit Economics (LTV / CAC / Churn)", "Ratio of discounted net cash flows over customer tenure (LTV) to acquisition and retention cost.", "Does customer lifetime value exceed content amortization and acquisition cost once promotional pricing ends?"),
    ("FIN-03", "FIN", "Corporate Finance & Capital", "Operating Leverage & Fixed Cost Traps", "Sensitivity of operating income to revenue fluctuations under a heavily fixed cost structure.", "How much does operating margin compress when top-line unit volume misses forecast by 20% under fixed payroll?"),
    ("FIN-04", "FIN", "Corporate Finance & Capital", "M&A Goodwill, Amortization & ROIC", "Post-acquisition return on invested capital (NOPAT / Invested Capital) and impairment risk.", "Can the acquired cash flows service the expanded denominator of invested capital without liquidating exclusivity?"),
    ("FIN-05", "FIN", "Corporate Finance & Capital", "Cross-Subsidization & Loss Leaders", "Selling a primary good below marginal cost to capture downstream high-margin rent streams.", "What breaks the razor-and-blade model when the blade becomes available on the competitor's razor?"),
    ("GAME-01", "GAME", "Game Theory & Strategy", "Prisoners' Dilemma & Commitment", "Strategic interactions where dominant individual incentives produce a collectively inferior equilibrium.", "Why can't the actor credibly commit to holding the line once short-term margin targets bite?"),
    ("GAME-02", "GAME", "Game Theory & Strategy", "First vs. Second-Mover Asymmetry", "Strategic asymmetry between pioneering a policy change vs. observing backlash and counter-positioning.", "How did the second mover weaponize the first mover's premature commitment?"),
    ("GAME-03", "GAME", "Game Theory & Strategy", "Principal-Agent & Moral Hazard", "Misalignment between principal (board/public) and agents (divisional executives/studios).", "How do compensation metrics or guaranteed buyout payouts alter agent effort and risk-taking?"),
    ("GAME-04", "GAME", "Game Theory & Strategy", "Signaling & Credible Threats", "Actions that convey private information about future intentions only when costly or irreversible.", "What irreversible signal did the actor send to stakeholders about the long-term survival of its platform?"),
    ("GAME-05", "GAME", "Game Theory & Strategy", "Asymmetric Competition & Judo Strategy", "Shifting rules of engagement so an incumbent cannot match your move without self-cannibalization.", "When an underdog uses an asymmetric weapon, why did the weapon backfire on the underdog instead of the leader?"),
    ("PHIL-01", "PHIL", "Epistemology & Normative Philosophy", "Underdetermination of Theory", "Duhem-Quine thesis: any finite dataset can be explained by multiple incompatible causal theories.", "Which two competing hypotheses explain the exact same trajectory using opposite causal mechanisms?"),
    ("PHIL-02", "PHIL", "Epistemology & Normative Philosophy", "Falsifiability & Crucial Experiments", "Formulating a strict empirical observation that, if observed, definitively refutes Hypothesis H.", "What observable data point would force you to abandon your favorite explanation of this conundrum?"),
    ("PHIL-03", "PHIL", "Epistemology & Normative Philosophy", "Necessary vs. Sufficient Conditions", "Distinguishing factors required for an outcome from factors that guarantee the outcome.", "Was the trigger event sufficient on its own, or merely necessary alongside a second structural catalyst?"),
    ("PHIL-04", "PHIL", "Epistemology & Normative Philosophy", "Construct Validity & Metric Goodharting", "When a proxy indicator chosen to measure X ceases to represent X once optimized as a target.", "How did leadership redefine the victory metric to conceal deterioration in the core physical business?"),
    ("PHIL-05", "PHIL", "Epistemology & Normative Philosophy", "Teleological vs. Mechanistic Explanation", "Confusing retrospective narrative purpose with efficient causal compulsion.", "Is the current strategy an intentional proactive vision or a forced post-hoc rationalization of constraint?"),
    ("PSYCH-01", "PSYCH", "Cognitive & Behavioral Psychology", "Sunk Cost & Escalation of Commitment", "Doubling down on a losing strategic bet to justify prior capital or reputational outlays.", "At what juncture did leadership commit 10x more capital to rescue an underperforming thesis rather than revising it?"),
    ("PSYCH-02", "PSYCH", "Cognitive & Behavioral Psychology", "Reference Dependence & Prospect Theory", "Asymmetric risk-seeking in the domain of losses vs. risk-aversion in the domain of gains.", "How did operating in the domain of losses push leadership into high-variance structural gambles?"),
    ("PSYCH-03", "PSYCH", "Cognitive & Behavioral Psychology", "Organizational Silos & Cognitive Capture", "Internal divisional dogma filtering out disconfirming market feedback from core users.", "What internal worldview blinded leadership to how external stakeholders would react?"),
    ("PSYCH-04", "PSYCH", "Cognitive & Behavioral Psychology", "Status Quo Bias & Consumer Default", "Cognitive friction and loss aversion keeping users anchored to their current default across cycles.", "Why do users remain on an incumbent platform even when the challenger offers superior raw specs?"),
    ("PSYCH-05", "PSYCH", "Cognitive & Behavioral Psychology", "Narrative Fallacy & Post-Hoc Spin", "Constructing a smooth deterministic story over noisy multi-variable historical shocks.", "Which messy internal contradictions are erased by the popular one-sentence explanation of this event?"),
    ("CAUS-01", "CAUS", "Causal Inference & Counterfactuals", "Counterfactuals & Potential Outcomes", "Defining causal effect tau = Y(1) - Y(0) by specifying the exact nearest world where T=0.", "What would the outcome metric look like today in the nearest possible world where Decision X was reversed?"),
    ("CAUS-02", "CAUS", "Causal Inference & Counterfactuals", "Confounding & Omitted Variables", "A third variable Z that simultaneously drives both putative cause X and outcome Y.", "What underlying capability deficit caused both the strategic pivot and the weak primary demand?"),
    ("CAUS-03", "CAUS", "Causal Inference & Counterfactuals", "Selection vs. Treatment Effects", "Separating pre-existing differences in who adopts a policy from the causal impact of the policy itself.", "Do actors behave differently because of the policy, or did specific actors self-select into it?"),
    ("CAUS-04", "CAUS", "Causal Inference & Counterfactuals", "Difference-in-Differences & Structural Shocks", "Comparing pre/post trajectory of a treated unit against a control unit across a sharp shock.", "How did the gap between the focal entity and its rival widen immediately after a specific policy announcement?"),
    ("CAUS-05", "CAUS", "Causal Inference & Counterfactuals", "Mediators, Colliders & Interaction Chains", "Identifying multi-stage causal chains (A -> M1 -> M2 -> Y) where each link triggers the next constraint.", "What is the exact multi-stage causal chain where each intermediate link activates the next structural bottleneck?"),
)


V5_STRATEGY_DDL = """
CREATE TABLE IF NOT EXISTS strategy_campaigns (
  campaign_id TEXT PRIMARY KEY,
  scenario_id TEXT NOT NULL DEFAULT 'MANDALA-STANDARD-001',
  title TEXT NOT NULL,
  duration_preset TEXT NOT NULL DEFAULT '1h_tactical',
  session_index INTEGER NOT NULL DEFAULT 1,
  status TEXT NOT NULL DEFAULT 'active',
  active_branch_id TEXT NOT NULL DEFAULT 'main',
  current_turn INTEGER NOT NULL DEFAULT 0,
  max_turns INTEGER NOT NULL DEFAULT 12,
  current_phase TEXT NOT NULL DEFAULT 'MODEL_LOCK_REQUIRED',
  rng_seed INTEGER NOT NULL DEFAULT 42,
  world_axioms_json TEXT NOT NULL DEFAULT '{}',
  public_state_json TEXT NOT NULL DEFAULT '{}',
  sealed_state_json TEXT NOT NULL DEFAULT '{}',
  model_tray_json TEXT NOT NULL DEFAULT '{}',
  brier_calibration_score REAL NOT NULL DEFAULT 0.0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_strategy_campaigns_status ON strategy_campaigns(status, updated_at DESC);

CREATE TABLE IF NOT EXISTS strategy_snapshots (
  snapshot_id TEXT PRIMARY KEY,
  campaign_id TEXT NOT NULL,
  branch_id TEXT NOT NULL DEFAULT 'main',
  parent_snapshot_id TEXT,
  turn_index INTEGER NOT NULL DEFAULT 0,
  phase TEXT NOT NULL DEFAULT 'MODEL_LOCK_REQUIRED',
  state_hash TEXT NOT NULL DEFAULT '',
  public_state_json TEXT NOT NULL DEFAULT '{}',
  sealed_state_json TEXT NOT NULL DEFAULT '{}',
  model_tray_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_strategy_snapshots_campaign ON strategy_snapshots(campaign_id, branch_id, turn_index ASC);

CREATE TABLE IF NOT EXISTS strategy_turn_ledger (
  turn_id TEXT PRIMARY KEY,
  campaign_id TEXT NOT NULL,
  branch_id TEXT NOT NULL DEFAULT 'main',
  turn_index INTEGER NOT NULL,
  wired_model_json TEXT NOT NULL DEFAULT '{}',
  committed_card_json TEXT NOT NULL DEFAULT '{}',
  faction_moves_json TEXT NOT NULL DEFAULT '[]',
  cascade_keyframes_json TEXT NOT NULL DEFAULT '[]',
  fracture_diff_json TEXT NOT NULL DEFAULT '{}',
  emerald_dividend_earned INTEGER NOT NULL DEFAULT 0,
  obsidian_amputation_triggered INTEGER NOT NULL DEFAULT 0,
  dominance_reset_triggered INTEGER NOT NULL DEFAULT 0,
  arbiter_debrief_md TEXT NOT NULL DEFAULT '',
  brier_score REAL NOT NULL DEFAULT 0.0,
  created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_strategy_turns_campaign ON strategy_turn_ledger(campaign_id, branch_id, turn_index ASC);
"""

ADDITIVE_DDL = ADDITIVE_DDL + V3_MIGRATION_DDL + V4_MIGRATION_DDL + V5_STRATEGY_DDL


def atomic_write_text(path: Path, content: str, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex[:8]}.tmp")
    tmp.write_text(content, encoding="utf-8")
    for attempt in range(5):
        try:
            os.replace(tmp, path)
            break
        except PermissionError:
            if attempt == 4:
                try:
                    tmp.unlink(missing_ok=True)
                except OSError:
                    pass
                raise
            time.sleep(0.02 * (attempt + 1))
    try:
        os.chmod(path, mode)
    except OSError:
        pass


class SQLiteWriteQueue:
    """Single-writer async queue serializing all writes to catalog.sqlite via BEGIN IMMEDIATE."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._queue: asyncio.Queue[tuple[Callable[[sqlite3.Connection], Any], asyncio.Future]] | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._task: asyncio.Task | None = None
        self._conn: sqlite3.Connection | None = None
        self._sync_lock = threading.Lock()
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="sqlite-writer")

    def _open_writer(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), isolation_level=None, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=10000")
        return conn

    def start(self) -> None:
        if self._conn is None:
            self._conn = self._open_writer()
            self._conn.executescript(ADDITIVE_DDL)
            self._ensure_migrations(self._conn)
        try:
            running_loop = asyncio.get_running_loop()
        except RuntimeError:
            return
        if self._queue is None or self._loop is not running_loop:
            self._queue = asyncio.Queue()
            self._loop = running_loop
            if self._task is not None and not self._task.done():
                self._task.cancel()
            self._task = None
        if self._task is None or self._task.done():
            self._task = running_loop.create_task(self._worker())

    @staticmethod
    def _ensure_migrations(conn: sqlite3.Connection) -> None:
        """Unified sequential PRAGMA user_version schema migrator for existing databases."""
        ver = int(conn.execute("PRAGMA user_version").fetchone()[0])

        if ver < 2:
            puzzle_cols = {r[1] for r in conn.execute("PRAGMA table_info(puzzle_armory)").fetchall()}
            if puzzle_cols:
                for col, ddl in (
                    ("clues_json", "TEXT NOT NULL DEFAULT '[]'"),
                    ("clean_challenge_md", "TEXT"),
                    ("clean_solution_md", "TEXT"),
                    ("chat_json", "TEXT NOT NULL DEFAULT '[]'"),
                ):
                    if col not in puzzle_cols:
                        conn.execute(f"ALTER TABLE puzzle_armory ADD COLUMN {col} {ddl}")

            turn_cols = {r[1] for r in conn.execute("PRAGMA table_info(turn_logs)").fetchall()}
            if turn_cols and "sympy_audit_json" not in turn_cols:
                conn.execute("ALTER TABLE turn_logs ADD COLUMN sympy_audit_json TEXT")

            ac_cols = {r[1] for r in conn.execute("PRAGMA table_info(artifact_cache)").fetchall()}
            if ac_cols:
                for col, ddl in (
                    ("artifact_kind", "TEXT NOT NULL DEFAULT ''"),
                    ("prompt_version", "TEXT NOT NULL DEFAULT 'v1'"),
                    ("schema_version", "TEXT NOT NULL DEFAULT 'v1'"),
                    ("expires_at", "INTEGER NOT NULL DEFAULT 0"),
                ):
                    if col not in ac_cols:
                        conn.execute(f"ALTER TABLE artifact_cache ADD COLUMN {col} {ddl}")

            sp_cols = {r[1] for r in conn.execute("PRAGMA table_info(study_packs)").fetchall()}
            if sp_cols:
                for col, ddl in (
                    ("prompt_version", "TEXT NOT NULL DEFAULT 'v1'"),
                    ("rag_source_count", "INTEGER NOT NULL DEFAULT 0"),
                    ("is_fallback", "INTEGER NOT NULL DEFAULT 0"),
                ):
                    if col not in sp_cols:
                        conn.execute(f"ALTER TABLE study_packs ADD COLUMN {col} {ddl}")

            existing_tables = {
                r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            }
            if "toc_nodes" in existing_tables:
                conn.execute("CREATE INDEX IF NOT EXISTS idx_toc_nodes_book ON toc_nodes(book_id)")
            if "parent_sections" in existing_tables:
                conn.execute("CREATE INDEX IF NOT EXISTS idx_parent_sections_book ON parent_sections(book_id)")
            if "pages" in existing_tables:
                conn.execute("CREATE INDEX IF NOT EXISTS idx_pages_book_page ON pages(book_id, page_num)")

            conn.execute("PRAGMA user_version = 2")
            ver = 2

        if ver < 3:
            conn.executescript(V3_MIGRATION_DDL)
            conn.execute("PRAGMA user_version = 3")
            ver = 3

        if ver < 4:
            conn.executescript(V4_MIGRATION_DDL)
            # BUG-04 Unification: ensure curriculum_units supports both 18-col and 24-col schemas seamlessly
            cu_cols = {r[1] for r in conn.execute("PRAGMA table_info(curriculum_units)").fetchall()}
            if cu_cols:
                for col_name, col_ddl in (
                    ("seq_num", "INTEGER NOT NULL DEFAULT 0"),
                    ("seq_order", "INTEGER NOT NULL DEFAULT 0"),
                    ("domain_l1", "TEXT NOT NULL DEFAULT 'General'"),
                    ("domain", "TEXT NOT NULL DEFAULT 'General'"),
                    ("subdomain_l2", "TEXT NOT NULL DEFAULT ''"),
                    ("module_l3", "TEXT NOT NULL DEFAULT ''"),
                    ("subtopic_l4", "TEXT NOT NULL DEFAULT ''"),
                    ("unit_title_l5", "TEXT NOT NULL DEFAULT ''"),
                    ("title", "TEXT NOT NULL DEFAULT ''"),
                    ("primary_resource_title", "TEXT NOT NULL DEFAULT ''"),
                    ("resource_type", "TEXT NOT NULL DEFAULT 'Textbook'"),
                    ("verified_url", "TEXT NOT NULL DEFAULT ''"),
                    ("exact_reading_range", "TEXT NOT NULL DEFAULT ''"),
                    ("est_hours", "REAL NOT NULL DEFAULT 2.0"),
                    ("prereq_ids", "TEXT NOT NULL DEFAULT '[]'"),
                    ("deliverable_artifact", "TEXT NOT NULL DEFAULT ''"),
                    ("study_status", "TEXT NOT NULL DEFAULT 'NOT_STARTED'"),
                    ("mastery_score", "REAL"),
                    ("curation_payload_json", "TEXT NOT NULL DEFAULT '{}'"),
                    ("competing_povs", "TEXT DEFAULT ''"),
                    ("offline_math_flag", "INTEGER NOT NULL DEFAULT 0"),
                    ("knowledge_type", "TEXT DEFAULT ''"),
                    ("target_mastery_tier", "TEXT DEFAULT ''"),
                ):
                    if col_name not in cu_cols:
                        try:
                            conn.execute(f"ALTER TABLE curriculum_units ADD COLUMN {col_name} {col_ddl}")
                        except sqlite3.Error:
                            pass
                updated_cu_cols = {r[1] for r in conn.execute("PRAGMA table_info(curriculum_units)").fetchall()}
                if "domain_l1" in updated_cu_cols and "domain" in updated_cu_cols:
                    conn.execute("UPDATE curriculum_units SET domain = COALESCE(NULLIF(domain, 'General'), domain_l1, 'General') WHERE domain = 'General' OR domain = ''")
                if "unit_title_l5" in updated_cu_cols and "title" in updated_cu_cols:
                    conn.execute("UPDATE curriculum_units SET title = COALESCE(NULLIF(title, ''), unit_title_l5, unit_id) WHERE title = ''")
                if "seq_num" in updated_cu_cols and "seq_order" in updated_cu_cols:
                    conn.execute("UPDATE curriculum_units SET seq_order = COALESCE(NULLIF(seq_order, 0), seq_num, 0) WHERE seq_order = 0")
            conn.execute("PRAGMA user_version = 4")
            ver = 4

        if ver < 5:
            conn.executescript(V5_STRATEGY_DDL)
            conn.execute("PRAGMA user_version = 5")
            ver = 5

        # Always ensure the 35-Node Universal Codex Taxonomy is seeded
        try:
            cnt_codex = int(conn.execute("SELECT COUNT(*) FROM conundrum_codex_taxonomy").fetchone()[0] or 0)
            if cnt_codex < 35:
                conn.executemany(
                    """
                    INSERT OR REPLACE INTO conundrum_codex_taxonomy (
                      node_id, domain_code, domain_name, primitive_name, formal_mechanism, diagnostic_question
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    UNIVERSAL_CODEX_35_NODES,
                )
        except sqlite3.Error:
            pass

    async def stop(self) -> None:
        if self._task and not self._task.done():
            if self._queue is not None and self._loop is asyncio.get_running_loop():
                await self._queue.join()
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        if self._conn is not None:
            try:
                self._conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            except sqlite3.Error:
                pass
            self._conn.close()
            self._conn = None
        self._executor.shutdown(wait=False)

    def _run_tx_sync(self, fn: Callable[[sqlite3.Connection], Any]) -> Any:
        assert self._conn is not None
        self._conn.execute("BEGIN IMMEDIATE")
        try:
            res = fn(self._conn)
            self._conn.execute("COMMIT")
            return res
        except Exception:
            try:
                self._conn.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise

    async def _worker(self) -> None:
        assert self._queue is not None
        loop = asyncio.get_running_loop()
        q = self._queue
        while True:
            fn, fut = await q.get()
            try:
                res = await loop.run_in_executor(self._executor, self._run_tx_sync, fn)
                if not fut.done():
                    fut.set_result(res)
            except Exception as exc:
                if not fut.done():
                    fut.set_exception(exc)
            finally:
                q.task_done()

    async def write(self, fn: Callable[[sqlite3.Connection], Any]) -> Any:
        loop = asyncio.get_running_loop()
        if self._task is None or self._task.done() or self._loop is not loop:
            self.start()
        assert self._queue is not None
        fut: asyncio.Future = loop.create_future()
        await self._queue.put((fn, fut))
        return await fut

    def write_sync(self, fn: Callable[[sqlite3.Connection], Any]) -> Any:
        """Synchronous fallback for non-async tests/CLI using a dedicated connection."""
        with self._sync_lock:
            conn = self._open_writer()
            try:
                conn.execute("BEGIN IMMEDIATE")
                res = fn(conn)
                conn.execute("COMMIT")
                return res
            except Exception:
                try:
                    conn.execute("ROLLBACK")
                except sqlite3.Error:
                    pass
                raise
            finally:
                conn.close()


class StateStore:
    """Facade over SQLiteWriteQueue + short-lived mode=ro readers + atomic JSON mirror."""

    def __init__(
        self,
        sqlite_path: Path | None = None,
        private_dir: Path | None = None,
        obsidian_vault_path: Path | None = None,
    ):
        self.sqlite_path = Path(sqlite_path or settings.expanded_sqlite_path())
        self.private_dir = Path(private_dir or settings.expanded_private_dir())
        self.obsidian_vault_path = Path(obsidian_vault_path or settings.expanded_obsidian_path())
        self.write_queue = SQLiteWriteQueue(self.sqlite_path)
        self._init_schema_sync()

    def _init_schema_sync(self) -> None:
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.sqlite_path), check_same_thread=False)
        try:
            conn.executescript(ADDITIVE_DDL)
            SQLiteWriteQueue._ensure_migrations(conn)
            try:
                from backend.import_curriculum import ensure_class10_and_track_integrity
                ensure_class10_and_track_integrity(conn)
            except Exception:
                pass
            conn.commit()
        finally:
            conn.close()

    @contextmanager
    def read_conn(self) -> Iterator[sqlite3.Connection]:
        uri = f"{self.sqlite_path.resolve().as_uri()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout=10000")
        try:
            yield conn
        finally:
            conn.close()

    def session_dir(self, session_id: str) -> Path:
        p = self.private_dir / "sessions" / session_id
        assert_outside_vault(p, self.obsidian_vault_path)
        p.mkdir(parents=True, exist_ok=True)
        return p

    async def start(self) -> None:
        self.write_queue.start()

    async def stop(self) -> None:
        await self.write_queue.stop()

    async def create_session(self, state: SessionState) -> None:
        now = utc_now_iso()
        sdir = self.session_dir(state.session_id)

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO sessions (
                  session_id, mode, unit_id, topic_slug, title, epistemology_class,
                  state, phase, active_job_id, version, turn_index, state_json,
                  rubric_sha256, brief_path, ammo_path, rubric_path, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    state.session_id,
                    state.mode,
                    state.unit_id,
                    state.topic_slug,
                    state.title,
                    state.epistemology_class,
                    state.state,
                    state.phase.value,
                    state.active_job_id,
                    state.version,
                    state.turn_index,
                    state.model_dump_json(),
                    state.rubric_sha256,
                    state.brief_path,
                    state.ammo_path,
                    state.rubric_path,
                    now,
                    now,
                ),
            )

        await self.write_queue.write(_op)
        atomic_write_text(sdir / "state.json", state.model_dump_json(indent=2))

    async def save_session(self, state: SessionState) -> None:
        now = utc_now_iso()
        expected_version = state.version
        next_version = expected_version + 1
        sdir = self.session_dir(state.session_id)
        candidate = state.model_copy(update={"version": next_version})
        payload_json = candidate.model_dump_json()

        def _op(conn: sqlite3.Connection) -> None:
            cur = conn.execute(
                """
                UPDATE sessions SET
                  epistemology_class = ?, state = ?, phase = ?, active_job_id = ?, version = ?, turn_index = ?,
                  state_json = ?, rubric_sha256 = ?, brief_path = ?, ammo_path = ?,
                  rubric_path = ?, updated_at = ?
                WHERE session_id = ? AND version = ?
                """,
                (
                    candidate.epistemology_class,
                    candidate.state,
                    candidate.phase.value,
                    candidate.active_job_id,
                    next_version,
                    candidate.turn_index,
                    payload_json,
                    candidate.rubric_sha256,
                    candidate.brief_path,
                    candidate.ammo_path,
                    candidate.rubric_path,
                    now,
                    candidate.session_id,
                    expected_version,
                ),
            )
            if cur.rowcount != 1:
                raise RuntimeError(
                    f"Optimistic lock conflict saving session {candidate.session_id} (expected v{expected_version})"
                )

        await self.write_queue.write(_op)
        state.version = next_version
        atomic_write_text(sdir / "state.json", candidate.model_dump_json(indent=2))

    def get_session(self, session_id: str) -> SessionState | None:
        with self.read_conn() as conn:
            row = conn.execute(
                "SELECT state_json FROM sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if not row:
                return None
            return SessionState.model_validate_json(row["state_json"])

    def list_sessions(self, limit: int = 20) -> list[dict[str, Any]]:
        limit = max(1, min(int(limit), 100))
        with self.read_conn() as conn:
            rows = conn.execute(
                """
                SELECT session_id, mode, unit_id, topic_slug, title, state, phase,
                       active_job_id, turn_index, state_json, created_at, updated_at
                FROM sessions
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            out: list[dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                raw_sj = d.pop("state_json", None)
                track = "conundrum_spar"
                if raw_sj:
                    try:
                        track = json.loads(raw_sj).get("track") or track
                    except json.JSONDecodeError:
                        pass
                d["track"] = track
                out.append(d)
            return out

    async def log_turn(
        self,
        *,
        session_id: str,
        turn_index: int,
        role: str,
        raw_text: str,
        client_turn_id: str | None = None,
        move_selected: str | None = None,
        ammo_slice_id: str | None = None,
        lint_attempts: int = 0,
        lint_fallback_used: bool = False,
        sympy_audit: dict[str, Any] | None = None,
        latency_ms: int | None = None,
    ) -> None:
        now = utc_now_iso()
        sympy_json = json.dumps(sympy_audit) if sympy_audit is not None else None

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT OR IGNORE INTO turn_logs (
                  session_id, turn_index, client_turn_id, role, move_selected,
                  ammo_slice_id, lint_attempts, lint_fallback_used, raw_text,
                  sympy_audit_json, latency_ms, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    turn_index,
                    client_turn_id,
                    role,
                    move_selected,
                    ammo_slice_id,
                    lint_attempts,
                    1 if lint_fallback_used else 0,
                    raw_text,
                    sympy_json,
                    latency_ms,
                    now,
                ),
            )

        await self.write_queue.write(_op)

    def get_turn_by_client_id(self, session_id: str, client_turn_id: str) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            row = conn.execute(
                "SELECT * FROM turn_logs WHERE session_id = ? AND client_turn_id = ?",
                (session_id, client_turn_id),
            ).fetchone()
            return dict(row) if row else None

    def get_recent_session_turns(self, session_id: str, limit: int = 10) -> list[dict[str, Any]]:
        """O(1) bounded turn history fetch using idx_turn_logs_session_turn DESC LIMIT (Fixes LEAK-01)."""
        eff_limit = max(1, min(int(limit), 100))
        with self.read_conn() as conn:
            rows = conn.execute(
                "SELECT id, turn_index, role, move_selected, raw_text, sympy_audit_json, latency_ms, created_at "
                "FROM turn_logs WHERE session_id = ? ORDER BY turn_index DESC, id DESC LIMIT ?",
                (session_id, eff_limit),
            ).fetchall()
            out: list[dict[str, Any]] = []
            for r in reversed(rows):
                d = dict(r)
                d.pop("id", None)
                raw_sympy = d.pop("sympy_audit_json", None)
                if raw_sympy:
                    try:
                        d["sympy_audit"] = json.loads(raw_sympy)
                    except json.JSONDecodeError:
                        d["sympy_audit"] = None
                else:
                    d["sympy_audit"] = None
                out.append(d)
            return out

    def get_session_turns(self, session_id: str) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            rows = conn.execute(
                "SELECT turn_index, role, move_selected, raw_text, sympy_audit_json, latency_ms, created_at "
                "FROM turn_logs WHERE session_id = ? ORDER BY turn_index ASC, id ASC",
                (session_id,),
            ).fetchall()
            out: list[dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                raw_sympy = d.pop("sympy_audit_json", None)
                if raw_sympy:
                    try:
                        d["sympy_audit"] = json.loads(raw_sympy)
                    except json.JSONDecodeError:
                        d["sympy_audit"] = None
                else:
                    d["sympy_audit"] = None
                out.append(d)
            return out

    async def create_job(
        self,
        *,
        job_id: str,
        session_id: str | None,
        run_type: str,
        idempotency_key: str,
        worker_pid: int | None = None,
        lease_seconds: int = 300,
    ) -> dict[str, Any]:
        now = utc_now_iso()
        lease_exp = int(time.time()) + lease_seconds

        def _op(conn: sqlite3.Connection) -> dict[str, Any]:
            existing = conn.execute(
                "SELECT * FROM jobs WHERE idempotency_key = ?", (idempotency_key,)
            ).fetchone()
            if existing:
                return dict(existing)
            conn.execute(
                """
                INSERT INTO jobs (
                  job_id, session_id, run_type, idempotency_key, status,
                  checkpoint_stage, worker_pid, lease_expires_at, created_at, updated_at
                ) VALUES (?, ?, ?, ?, 'queued', 'queued', ?, ?, ?, ?)
                """,
                (job_id, session_id, run_type, idempotency_key, worker_pid, lease_exp, now, now),
            )
            row = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
            return dict(row)

        return await self.write_queue.write(_op)

    async def update_job(
        self,
        job_id: str,
        *,
        status: str | None = None,
        checkpoint_stage: str | None = None,
        worker_pid: int | None = None,
        error_code: str | None = None,
        result_summary: dict[str, Any] | None = None,
    ) -> None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            fields: list[str] = ["updated_at = ?"]
            vals: list[Any] = [now]
            if status is not None:
                fields.append("status = ?")
                vals.append(status)
            if checkpoint_stage is not None:
                fields.append("checkpoint_stage = ?")
                vals.append(checkpoint_stage)
            if worker_pid is not None:
                fields.append("worker_pid = ?")
                vals.append(worker_pid)
            if error_code is not None:
                fields.append("error_code = ?")
                vals.append(error_code)
            if result_summary is not None:
                fields.append("result_summary_json = ?")
                vals.append(json.dumps(result_summary))
            vals.append(job_id)
            conn.execute(f"UPDATE jobs SET {', '.join(fields)} WHERE job_id = ?", vals)

        await self.write_queue.write(_op)

    async def append_job_event(
        self, job_id: str, event_type: str, payload: dict[str, Any]
    ) -> int:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> int:
            row = conn.execute(
                "SELECT COALESCE(MAX(seq), 0) AS max_seq FROM job_events WHERE job_id = ?",
                (job_id,),
            ).fetchone()
            seq = int(row["max_seq"]) + 1
            conn.execute(
                "INSERT INTO job_events (job_id, seq, event_type, payload_json, created_at) VALUES (?, ?, ?, ?, ?)",
                (job_id, seq, event_type, json.dumps(payload), now),
            )
            return seq

        return await self.write_queue.write(_op)

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
            return dict(row) if row else None

    def get_job_events(self, job_id: str, after_seq: int = 0) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            rows = conn.execute(
                "SELECT seq, event_type, payload_json, created_at FROM job_events "
                "WHERE job_id = ? AND seq > ? ORDER BY seq ASC",
                (job_id, after_seq),
            ).fetchall()
            return [dict(r) for r in rows]

    async def mark_dead_pid_jobs_interrupted(self, is_pid_alive_fn: Callable[[int], bool]) -> int:
        def _op(conn: sqlite3.Connection) -> int:
            rows = conn.execute(
                "SELECT job_id, session_id, worker_pid FROM jobs WHERE status = 'running'"
            ).fetchall()
            count = 0
            now = utc_now_iso()
            for r in rows:
                pid = r["worker_pid"]
                if pid is None or not is_pid_alive_fn(int(pid)):
                    conn.execute(
                        "UPDATE jobs SET status = 'interrupted', error_code = 'WORKER_DEAD', updated_at = ? WHERE job_id = ?",
                        (now, r["job_id"]),
                    )
                    if r["session_id"]:
                        conn.execute(
                            "UPDATE sessions SET active_job_id = NULL, updated_at = ? WHERE session_id = ? AND active_job_id = ?",
                            (now, r["session_id"], r["job_id"]),
                        )
                    count += 1
            return count

        return await self.write_queue.write(_op)

    async def save_rubric_audit(
        self,
        *,
        audit_id: str,
        session_id: str,
        pass_index: int,
        overall_pass: bool,
        zombies_detected: list[str],
        invariants: list[dict[str, Any]],
    ) -> None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO rubric_audits (
                  audit_id, session_id, pass_index, overall_pass,
                  zombies_detected_json, invariants_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    audit_id,
                    session_id,
                    pass_index,
                    1 if overall_pass else 0,
                    json.dumps(zombies_detected),
                    json.dumps(invariants),
                    now,
                ),
            )

        await self.write_queue.write(_op)

    async def upsert_prediction(
        self,
        *,
        prediction_id: str,
        session_id: str,
        unit_id: str | None,
        claim: str,
        confidence_pct: int,
        due_date: str,
        obsidian_note_path: str = "",
    ) -> None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO predictions (
                  prediction_id, session_id, unit_id, claim, confidence_pct,
                  due_date, resolved, outcome, brier_score, obsidian_note_path, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, 0, NULL, NULL, ?, ?)
                ON CONFLICT(prediction_id) DO UPDATE SET
                  claim = excluded.claim,
                  confidence_pct = excluded.confidence_pct,
                  due_date = excluded.due_date,
                  obsidian_note_path = excluded.obsidian_note_path,
                  updated_at = excluded.updated_at
                """,
                (prediction_id, session_id, unit_id, claim, confidence_pct, due_date, obsidian_note_path, now),
            )

        await self.write_queue.write(_op)

    async def resolve_prediction(self, prediction_id: str, outcome: str) -> None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            row = conn.execute(
                "SELECT confidence_pct FROM predictions WHERE prediction_id = ?", (prediction_id,)
            ).fetchone()
            if not row:
                return
            p = float(row["confidence_pct"]) / 100.0
            brier = None
            if outcome == "true":
                brier = (p - 1.0) ** 2
            elif outcome == "false":
                brier = (p - 0.0) ** 2
            conn.execute(
                "UPDATE predictions SET resolved = 1, outcome = ?, brier_score = ?, updated_at = ? WHERE prediction_id = ?",
                (outcome, brier, now, prediction_id),
            )

        await self.write_queue.write(_op)

    async def mark_unit_status(self, unit_id: str, status: str) -> None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            cols = {r[1] for r in conn.execute("PRAGMA table_info(curriculum_units)").fetchall()}
            if "status" in cols:
                conn.execute(
                    "UPDATE curriculum_units SET status = ?, updated_at = ? WHERE unit_id = ?",
                    (status, now, unit_id),
                )
            elif "study_status" in cols:
                legacy = "COMPLETED" if status == "completed" else status.upper()
                conn.execute(
                    "UPDATE curriculum_units SET study_status = ? WHERE unit_id = ?",
                    (legacy, unit_id),
                )

        await self.write_queue.write(_op)

    # ── Track C: Puzzle Armory ──────────────────────────────────────────────

    @staticmethod
    def _sanitize_fts_query(q: str) -> str:
        tokens = [t for t in re.findall(r"[A-Za-z0-9_]+", q or "") if len(t) >= 2]
        if not tokens:
            return ""
        return " OR ".join(f'"{t}"' for t in tokens[:12])

    def list_puzzles(
        self,
        *,
        source_collection: str | None = None,
        status: str | None = None,
        q: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        limit = max(1, min(int(limit), 200))
        fts_q = self._sanitize_fts_query(q or "")
        where_clauses: list[str] = []
        params: list[Any] = []

        if source_collection and source_collection.lower() != "all":
            where_clauses.append("p.source_collection = ?")
            params.append(source_collection)
        if status and status.lower() == "incomplete":
            where_clauses.append("p.status IN ('unsolved', 'attempted')")
        elif status and status.lower() != "all":
            where_clauses.append("p.status = ?")
            params.append(status)

        with self.read_conn() as conn:
            if fts_q:
                where_clauses.append("puzzle_armory_fts MATCH ?")
                params.append(fts_q)
                where_sql = "WHERE " + " AND ".join(where_clauses)
                sql = f"""
                    SELECT p.puzzle_id, p.source_collection, p.title, p.published_date,
                           p.url, p.topics, p.challenge_text, p.challenge_images_json,
                           p.status, p.clues_used, p.clues_json, p.attempts, p.solved_at
                    FROM puzzle_armory p
                    JOIN puzzle_armory_fts ON p.rowid = puzzle_armory_fts.rowid
                    {where_sql}
                    ORDER BY rank
                    LIMIT ?
                """
            else:
                where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
                sql = f"""
                    SELECT p.puzzle_id, p.source_collection, p.title, p.published_date,
                           p.url, p.topics, p.challenge_text, p.challenge_images_json,
                           p.status, p.clues_used, p.clues_json, p.attempts, p.solved_at
                    FROM puzzle_armory p
                    {where_sql}
                    ORDER BY p.published_date DESC, p.puzzle_id ASC
                    LIMIT ?
                """
            params.append(limit)
            rows = conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]

    def match_puzzles_for_unit(self, unit_id: str, limit: int = 2) -> list[dict[str, Any]]:
        limit = max(1, min(int(limit), 5))
        with self.read_conn() as conn:
            cols = {r[1] for r in conn.execute("PRAGMA table_info(curriculum_units)").fetchall()}
            if not cols:
                return []
            title_col = "title" if "title" in cols else ("unit_title_l5" if "unit_title_l5" in cols else None)
            domain_col = "domain" if "domain" in cols else ("domain_l1" if "domain_l1" in cols else None)
            if not title_col or not domain_col:
                return []
            unit = conn.execute(
                f"SELECT {title_col} AS title, {domain_col} AS domain FROM curriculum_units WHERE unit_id = ?",
                (unit_id,),
            ).fetchone()
            if not unit:
                return []
            query_text = f"{unit['title'] or ''} {unit['domain'] or ''}"
            fts_q = self._sanitize_fts_query(query_text)
            if not fts_q:
                return []
            rows = conn.execute(
                """
                SELECT p.puzzle_id, p.source_collection, p.title, p.published_date,
                       p.url, p.topics, p.challenge_text, p.challenge_images_json,
                       p.status, p.clues_used, p.clues_json, p.attempts, p.solved_at
                FROM puzzle_armory p
                JOIN puzzle_armory_fts ON p.rowid = puzzle_armory_fts.rowid
                WHERE puzzle_armory_fts MATCH ?
                  AND p.status IN ('unsolved', 'attempted')
                ORDER BY rank
                LIMIT ?
                """,
                (fts_q, limit),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_puzzle(self, puzzle_id: str) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            row = conn.execute(
                "SELECT * FROM puzzle_armory WHERE puzzle_id = ?",
                (puzzle_id,),
            ).fetchone()
            return dict(row) if row else None

    def is_solution_only_image_blocked(self, rel_path: str) -> bool:
        """Return True if rel_path appears in solution_images_json of an unsolved/unrevealed puzzle and not in its challenge_images_json."""
        norm = rel_path.replace("\\", "/").lstrip("/")
        with self.read_conn() as conn:
            rows = conn.execute(
                """
                SELECT challenge_images_json, solution_images_json, status
                FROM puzzle_armory
                WHERE solution_images_json LIKE ?
                """,
                (f"%{norm}%",),
            ).fetchall()
            for r in rows:
                try:
                    sol_imgs = json.loads(r["solution_images_json"] or "[]")
                    chal_imgs = json.loads(r["challenge_images_json"] or "[]")
                except json.JSONDecodeError:
                    sol_imgs, chal_imgs = [], []
                if norm in sol_imgs and norm not in chal_imgs:
                    if r["status"] not in ("solved", "revealed"):
                        return True
            return False

    async def increment_puzzle_clue(self, puzzle_id: str, clue_text: str | None = None) -> int:
        def _op(conn: sqlite3.Connection) -> int:
            row = conn.execute(
                "SELECT clues_used, clues_json, status FROM puzzle_armory WHERE puzzle_id = ?",
                (puzzle_id,),
            ).fetchone()
            if not row:
                raise KeyError(f"Puzzle not found: {puzzle_id}")
            cur = int(row["clues_used"] or 0)
            if cur >= 3:
                raise ValueError("Maximum of 3 Socratic clues already used for this puzzle.")
            nxt = cur + 1
            try:
                clues_list = json.loads(row["clues_json"] or "[]")
                if not isinstance(clues_list, list):
                    clues_list = []
            except json.JSONDecodeError:
                clues_list = []
            if clue_text is not None:
                clues_list.append(clue_text)
            new_status = row["status"] if row["status"] in ("solved", "revealed") else "attempted"
            conn.execute(
                "UPDATE puzzle_armory SET clues_used = ?, clues_json = ?, status = ? WHERE puzzle_id = ?",
                (nxt, json.dumps(clues_list, ensure_ascii=False), new_status, puzzle_id),
            )
            return nxt

        return await self.write_queue.write(_op)

    async def record_puzzle_submission(self, puzzle_id: str, solved: bool) -> dict[str, Any]:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> dict[str, Any]:
            row = conn.execute(
                "SELECT status, attempts, solved_at FROM puzzle_armory WHERE puzzle_id = ?",
                (puzzle_id,),
            ).fetchone()
            if not row:
                raise KeyError(f"Puzzle not found: {puzzle_id}")
            attempts = int(row["attempts"] or 0) + 1
            cur_status = row["status"]
            if solved:
                new_status = "solved"
                solved_at = row["solved_at"] or now
            else:
                new_status = cur_status if cur_status in ("solved", "revealed") else "attempted"
                solved_at = row["solved_at"]
            conn.execute(
                "UPDATE puzzle_armory SET attempts = ?, status = ?, solved_at = ? WHERE puzzle_id = ?",
                (attempts, new_status, solved_at, puzzle_id),
            )
            return {"status": new_status, "attempts": attempts, "solved_at": solved_at}

        return await self.write_queue.write(_op)

    async def reveal_puzzle(self, puzzle_id: str) -> dict[str, Any]:
        def _op(conn: sqlite3.Connection) -> dict[str, Any]:
            row = conn.execute(
                "SELECT * FROM puzzle_armory WHERE puzzle_id = ?",
                (puzzle_id,),
            ).fetchone()
            if not row:
                raise KeyError(f"Puzzle not found: {puzzle_id}")
            new_status = "solved" if row["status"] == "solved" else "revealed"
            conn.execute(
                "UPDATE puzzle_armory SET status = ? WHERE puzzle_id = ?",
                (new_status, puzzle_id),
            )
            out = dict(row)
            out["status"] = new_status
            return out

        return await self.write_queue.write(_op)

    async def cache_clean_puzzle_md(
        self,
        puzzle_id: str,
        *,
        clean_challenge_md: str | None = None,
        clean_solution_md: str | None = None,
    ) -> None:
        if clean_challenge_md is None and clean_solution_md is None:
            return

        def _op(conn: sqlite3.Connection) -> None:
            if clean_challenge_md is not None:
                conn.execute(
                    "UPDATE puzzle_armory SET clean_challenge_md = ? WHERE puzzle_id = ?",
                    (clean_challenge_md, puzzle_id),
                )
            if clean_solution_md is not None:
                conn.execute(
                    "UPDATE puzzle_armory SET clean_solution_md = ? WHERE puzzle_id = ?",
                    (clean_solution_md, puzzle_id),
                )

        await self.write_queue.write(_op)

    async def append_puzzle_chat(self, puzzle_id: str, *, user_msg: str, assistant_msg: str) -> list[dict[str, str]]:
        def _op(conn: sqlite3.Connection) -> list[dict[str, str]]:
            row = conn.execute("SELECT chat_json FROM puzzle_armory WHERE puzzle_id = ?", (puzzle_id,)).fetchone()
            if not row:
                raise KeyError(f"Puzzle not found: {puzzle_id}")
            try:
                hist = json.loads(row["chat_json"] or "[]")
                if not isinstance(hist, list):
                    hist = []
            except json.JSONDecodeError:
                hist = []
            if user_msg.strip():
                hist.append({"role": "user", "content": user_msg.strip()})
            if assistant_msg.strip():
                hist.append({"role": "assistant", "content": assistant_msg.strip()})
            hist = hist[-40:]
            conn.execute(
                "UPDATE puzzle_armory SET chat_json = ? WHERE puzzle_id = ?",
                (json.dumps(hist, ensure_ascii=False), puzzle_id),
            )
            return hist

        return await self.write_queue.write(_op)

    # ── Track 4: Unconventional Case Engine ──────────────────────────────────

    async def create_case_session(
        self,
        *,
        case_id: str,
        arena: str,
        tier: int,
        title: str,
        phase: str,
        state_obj: dict[str, Any],
        sealed_obj: dict[str, Any],
    ) -> None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO case_sessions (case_id, arena, tier, title, phase, state_json, sealed_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    case_id,
                    arena,
                    int(tier),
                    title,
                    phase,
                    json.dumps(state_obj, ensure_ascii=False),
                    json.dumps(sealed_obj, ensure_ascii=False),
                    now,
                    now,
                ),
            )

        await self.write_queue.write(_op)

    def get_case_session(self, case_id: str) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            row = conn.execute("SELECT * FROM case_sessions WHERE case_id = ?", (case_id,)).fetchone()
            if not row:
                return None
            out = dict(row)
            out["state"] = json.loads(out.pop("state_json"))
            out["sealed"] = json.loads(out.pop("sealed_json"))
            return out

    def list_case_sessions(self, limit: int = 30) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            rows = conn.execute(
                "SELECT case_id, arena, tier, title, phase, created_at, updated_at FROM case_sessions ORDER BY updated_at DESC LIMIT ?",
                (max(1, min(int(limit), 100)),),
            ).fetchall()
            return [dict(r) for r in rows]

    async def update_case_session(self, case_id: str, *, phase: str, state_obj: dict[str, Any]) -> None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                "UPDATE case_sessions SET phase = ?, state_json = ?, updated_at = ? WHERE case_id = ?",
                (phase, json.dumps(state_obj, ensure_ascii=False), now, case_id),
            )

        await self.write_queue.write(_op)

    # ── Track 5: Practicing Written Communication ────────────────────────────

    async def create_written_comm_session(
        self,
        *,
        comm_id: str,
        game_family: str,
        tier: str,
        medium: str,
        topology: str,
        phase: str,
        state_obj: dict[str, Any],
        scenario_obj: dict[str, Any],
    ) -> None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO written_comm_sessions (comm_id, game_family, tier, medium, topology, phase, state_json, scenario_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    comm_id,
                    game_family,
                    tier,
                    medium,
                    topology,
                    phase,
                    json.dumps(state_obj, ensure_ascii=False),
                    json.dumps(scenario_obj, ensure_ascii=False),
                    now,
                    now,
                ),
            )

        await self.write_queue.write(_op)

    def get_written_comm_session(self, comm_id: str) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            row = conn.execute("SELECT * FROM written_comm_sessions WHERE comm_id = ?", (comm_id,)).fetchone()
            if not row:
                return None
            out = dict(row)
            out["state"] = json.loads(out.pop("state_json"))
            out["scenario"] = json.loads(out.pop("scenario_json"))
            return out

    def list_written_comm_sessions(self, limit: int = 30) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            rows = conn.execute(
                "SELECT comm_id, game_family, "
                "CASE WHEN phase = 'COMPLETED' THEN tier ELSE NULL END AS tier, "
                "medium, "
                "CASE WHEN phase = 'COMPLETED' THEN topology ELSE NULL END AS topology, "
                "phase, created_at, updated_at "
                "FROM written_comm_sessions ORDER BY updated_at DESC LIMIT ?",
                (max(1, min(int(limit), 100)),),
            ).fetchall()
            return [dict(r) for r in rows]

    async def update_written_comm_session(self, comm_id: str, *, phase: str, state_obj: dict[str, Any]) -> None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                "UPDATE written_comm_sessions SET phase = ?, state_json = ?, updated_at = ? WHERE comm_id = ?",
                (phase, json.dumps(state_obj, ensure_ascii=False), now, comm_id),
            )

        await self.write_queue.write(_op)

    def get_study_pack(self, unit_id: str) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            row = conn.execute("SELECT * FROM study_packs WHERE unit_id = ?", (unit_id,)).fetchone()
            if not row:
                return None
            out = dict(row)
            out["exercises"] = json.loads(out.pop("exercises_json") or "[]")
            out["sources"] = json.loads(out.pop("sources_json") or "[]")
            return out

    async def save_study_pack(
        self,
        *,
        unit_id: str,
        track: str,
        title: str,
        manual_md: str,
        exercises: list[dict[str, Any]],
        sources: list[dict[str, Any]] | None = None,
        version: int = 2,
        prompt_version: str = "v2",
        rag_source_count: int = 0,
        is_fallback: bool = False,
    ) -> None:
        now = utc_now_iso()
        word_count = len((manual_md or "").split())

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO study_packs (
                  unit_id, track, title, manual_md, exercises_json, sources_json,
                  word_count, version, prompt_version, rag_source_count, is_fallback,
                  created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(unit_id) DO UPDATE SET
                  track=excluded.track,
                  title=excluded.title,
                  manual_md=excluded.manual_md,
                  exercises_json=excluded.exercises_json,
                  sources_json=excluded.sources_json,
                  word_count=excluded.word_count,
                  version=excluded.version,
                  prompt_version=excluded.prompt_version,
                  rag_source_count=excluded.rag_source_count,
                  is_fallback=excluded.is_fallback,
                  updated_at=excluded.updated_at
                """,
                (
                    unit_id,
                    track,
                    title,
                    manual_md,
                    json.dumps(exercises, ensure_ascii=False),
                    json.dumps(sources or [], ensure_ascii=False),
                    word_count,
                    version,
                    prompt_version,
                    int(rag_source_count),
                    1 if is_fallback else 0,
                    now,
                    now,
                ),
            )

        await self.write_queue.write(_op)

    async def delete_study_pack(self, unit_id: str) -> None:
        def _op(conn: sqlite3.Connection) -> None:
            conn.execute("DELETE FROM study_packs WHERE unit_id = ?", (unit_id,))

        await self.write_queue.write(_op)

    # ── Schema v3: Answer Attempts, Canonical Keys, Sealed Rubrics & Mastery Analytics ──

    @staticmethod
    def _normalize_score(score: float) -> float:
        """Normalize score to [0.0, 1.0]: [0, 1] kept; (1, 1+1e-6] clamped to 1.0; > 1+1e-6 scaled as 0..100%."""
        val = float(score)
        if not math.isfinite(val) or val <= 0.0:
            return 0.0
        if val <= 1.0:
            return val
        if val <= 1.0 + 1e-6:
            return 1.0
        return min(1.0, val / 100.0)

    @staticmethod
    def _parse_iso_timestamp(ts: str | None) -> datetime:
        if not ts:
            return datetime.now(timezone.utc)
        raw = str(ts).strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(raw)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except ValueError:
            return datetime.now(timezone.utc)

    @classmethod
    def _normalize_utc_iso(cls, ts: str | None) -> str:
        if not ts:
            return utc_now_iso()
        return cls._parse_iso_timestamp(ts).isoformat()

    @staticmethod
    def _mastery_tier(mastery_score: float, total_attempts: int) -> str:
        if total_attempts <= 0:
            return "unattempted"
        if mastery_score >= 85.0:
            return "mastered"
        if mastery_score >= 70.0:
            return "proficient"
        if mastery_score >= 45.0:
            return "developing"
        return "novice"

    @classmethod
    def _compute_weighted_mastery_metrics(
        cls,
        attempts: list[dict[str, Any]],
        *,
        half_life_days: float = 21.0,
        now_dt: datetime | None = None,
    ) -> dict[str, Any]:
        """Compute exponential decay-weighted mastery (0..100) with hint discount and trend delta."""
        if not attempts:
            return {
                "total_attempts": 0,
                "correct_attempts": 0,
                "accuracy_rate": 0.0,
                "average_score": 0.0,
                "mastery_score": 0.0,
                "mastery_tier": "unattempted",
                "trend_delta": 0.0,
                "avg_hints_used": 0.0,
                "last_attempted_at": None,
                "top_error_categories": [],
            }

        ref_now = now_dt or datetime.now(timezone.utc)
        try:
            hl_raw = float(half_life_days)
        except (TypeError, ValueError):
            hl_raw = 21.0
        hl = 21.0 if (not math.isfinite(hl_raw) or hl_raw <= 0.0) else max(0.5, hl_raw)

        ordered = sorted(
            attempts,
            key=lambda a: (cls._parse_iso_timestamp(a.get("timestamp")), int(a.get("attempt_no") or 1)),
        )

        total = len(ordered)
        correct = sum(1 for a in ordered if bool(a.get("is_correct")))
        raw_scores: list[float] = []
        eff_scores: list[float] = []
        weighted_sum = 0.0
        weight_total = 0.0
        hints_total = 0
        err_counter: Counter[str] = Counter()

        for a in ordered:
            sc = cls._normalize_score(float(a.get("score") or 0.0))
            hints = max(0, int(a.get("hints_used") or 0))
            hints_total += hints
            hint_discount = max(0.5, 1.0 - 0.1 * hints)
            eff = sc * hint_discount
            raw_scores.append(sc)
            eff_scores.append(eff)

            ts_dt = cls._parse_iso_timestamp(a.get("timestamp"))
            age_days = max(0.0, (ref_now - ts_dt).total_seconds() / 86400.0)
            w = max(1e-12, 0.5 ** min(1000.0, age_days / hl))
            weighted_sum += w * eff
            weight_total += w

            err_cat = str(a.get("error_category") or "none").strip().lower() or "none"
            if err_cat != "none":
                err_counter[err_cat] += 1

        mastery_score = round((weighted_sum / weight_total) * 100.0, 2) if weight_total > 0.0 else 0.0
        if total < 2:
            trend_delta = 0.0
        else:
            mid = total // 2
            earlier_avg = (sum(eff_scores[:mid]) / mid) * 100.0
            recent_avg = (sum(eff_scores[mid:]) / (total - mid)) * 100.0
            trend_delta = round(recent_avg - earlier_avg, 2)

        top_errors = [
            {"error_category": cat, "count": cnt}
            for cat, cnt in err_counter.most_common(5)
        ]

        return {
            "total_attempts": total,
            "correct_attempts": correct,
            "accuracy_rate": round(correct / total, 4),
            "average_score": round(sum(raw_scores) / total, 4),
            "mastery_score": mastery_score,
            "mastery_tier": cls._mastery_tier(mastery_score, total),
            "trend_delta": trend_delta,
            "avg_hints_used": round(hints_total / total, 2),
            "last_attempted_at": ordered[-1].get("timestamp"),
            "top_error_categories": top_errors,
        }

    @staticmethod
    def _load_curriculum_unit_meta(conn: sqlite3.Connection) -> dict[str, dict[str, str]]:
        """Read curriculum_units metadata supporting both (domain, title) and legacy (domain_l1, unit_title_l5) schemas."""
        cols = {r[1] for r in conn.execute("PRAGMA table_info(curriculum_units)").fetchall()}
        if not cols or "unit_id" not in cols:
            return {}
        title_col = "title" if "title" in cols else ("unit_title_l5" if "unit_title_l5" in cols else None)
        domain_col = "domain" if "domain" in cols else ("domain_l1" if "domain_l1" in cols else None)
        if not title_col and not domain_col:
            return {}
        title_expr = f"{title_col} AS title" if title_col else "'' AS title"
        domain_expr = f"{domain_col} AS domain" if domain_col else "'' AS domain"
        rows = conn.execute(f"SELECT unit_id, {title_expr}, {domain_expr} FROM curriculum_units").fetchall()
        return {
            str(r["unit_id"]): {
                "title": str(r["title"] or ""),
                "domain": str(r["domain"] or ""),
            }
            for r in rows
        }

    @staticmethod
    def _hydrate_attempt_row(row: sqlite3.Row) -> dict[str, Any]:
        d = dict(row)
        d["is_correct"] = bool(d.get("is_correct"))
        d["score"] = float(d.get("score") or 0.0)
        d["attempt_no"] = int(d.get("attempt_no") or 1)
        d["hints_used"] = int(d.get("hints_used") or 0)
        d["time_spent_ms"] = int(d.get("time_spent_ms") or 0)
        raw_dims = d.pop("dimension_scores_json", "{}")
        try:
            parsed_dims = json.loads(raw_dims or "{}")
            d["dimension_scores"] = parsed_dims if isinstance(parsed_dims, dict) else {}
        except json.JSONDecodeError:
            d["dimension_scores"] = {}
        return d

    @staticmethod
    def _hydrate_answer_key_row(row: sqlite3.Row, *, redact_sealed: bool = False) -> dict[str, Any]:
        d = dict(row)
        d["tolerance"] = float(d.get("tolerance") or 1e-4)
        for src_col, dst_key, default_val in (
            ("free_symbols_json", "free_symbols", []),
            ("solution_steps_json", "solution_steps", []),
            ("hint_ladder_json", "hint_ladder", []),
            ("blocklist_json", "blocklist", {}),
            ("metadata_json", "metadata", {}),
        ):
            raw = d.pop(src_col, None)
            try:
                parsed = json.loads(raw) if raw else default_val
                d[dst_key] = parsed if isinstance(parsed, type(default_val)) else default_val
            except json.JSONDecodeError:
                d[dst_key] = default_val
        if redact_sealed:
            d.pop("canonical_answer", None)
            d.pop("solution_steps", None)
            d.pop("blocklist", None)
        return d

    @staticmethod
    def _hydrate_rubric_row(row: sqlite3.Row, *, redact_sealed: bool = False) -> dict[str, Any]:
        d = dict(row)
        d["version"] = int(d.get("version") or 1)
        d["invariant_count"] = int(d.get("invariant_count") or 0)
        d["gatekeeper_count"] = int(d.get("gatekeeper_count") or 0)
        d["process_count"] = int(d.get("process_count") or 0)
        raw_bl = d.pop("blocklist_json", "{}")
        try:
            parsed_bl = json.loads(raw_bl or "{}")
            d["blocklist"] = parsed_bl if isinstance(parsed_bl, dict) else {}
        except json.JSONDecodeError:
            d["blocklist"] = {}
        if redact_sealed:
            d.pop("sealed_b64", None)
            d.pop("rubric_json", None)
            d.pop("blocklist", None)
        return d

    async def record_answer_attempt(
        self,
        *,
        session_id: str,
        track: str,
        question_id: str,
        submitted_answer: str,
        is_correct: bool,
        score: float,
        unit_id: str | None = None,
        attempt_no: int | None = None,
        error_category: str = "none",
        hints_used: int = 0,
        time_spent_ms: int = 0,
        canonical_answer_hash: str = "",
        rubric_id: str = "",
        dimension_scores: dict[str, Any] | None = None,
        diagnostic_summary: str = "",
        timestamp: str | None = None,
        attempt_id: str | None = None,
    ) -> dict[str, Any]:
        """Record a learner attempt with score normalized to [0.0, 1.0] (values > 1+1e-6 scaled by /100.0)."""
        aid = attempt_id or f"att_{uuid.uuid4().hex[:16]}"
        ts = self._normalize_utc_iso(timestamp)
        norm_score = self._normalize_score(score)
        err_cat = (error_category or "none").strip().lower() or "none"
        hints = max(0, int(hints_used))
        time_ms = max(0, int(time_spent_ms))
        dims: dict[str, float] = {}
        if isinstance(dimension_scores, dict):
            for k, v in dimension_scores.items():
                if isinstance(v, bool):
                    continue
                try:
                    fv = float(v)
                except (TypeError, ValueError):
                    continue
                if math.isfinite(fv):
                    dims[str(k)] = fv
        dims_json = json.dumps(dims, ensure_ascii=False, allow_nan=False)

        def _op(conn: sqlite3.Connection) -> dict[str, Any]:
            if attempt_no is None:
                row = conn.execute(
                    "SELECT COALESCE(MAX(attempt_no), 0) AS max_no FROM answer_attempts WHERE session_id = ? AND question_id = ?",
                    (session_id, question_id),
                ).fetchone()
                resolved_no = int(row["max_no"]) + 1
            else:
                resolved_no = max(1, int(attempt_no))

            conn.execute(
                """
                INSERT INTO answer_attempts (
                  attempt_id, session_id, unit_id, track, question_id, attempt_no,
                  submitted_answer, is_correct, score, error_category, hints_used,
                  time_spent_ms, canonical_answer_hash, rubric_id, dimension_scores_json,
                  diagnostic_summary, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    aid,
                    session_id,
                    unit_id,
                    track,
                    question_id,
                    resolved_no,
                    submitted_answer,
                    1 if is_correct else 0,
                    norm_score,
                    err_cat,
                    hints,
                    time_ms,
                    canonical_answer_hash,
                    rubric_id,
                    dims_json,
                    diagnostic_summary,
                    ts,
                ),
            )
            saved = conn.execute(
                "SELECT * FROM answer_attempts WHERE attempt_id = ?", (aid,)
            ).fetchone()
            return self._hydrate_attempt_row(saved)

        return await self.write_queue.write(_op)

    def get_answer_attempts(
        self,
        *,
        session_id: str | None = None,
        unit_id: str | None = None,
        track: str | None = None,
        question_id: str | None = None,
        error_category: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        limit = max(1, min(int(limit), 1000))
        where_clauses: list[str] = []
        params: list[Any] = []
        if session_id is not None:
            where_clauses.append("session_id = ?")
            params.append(session_id)
        if unit_id is not None:
            where_clauses.append("unit_id = ?")
            params.append(unit_id)
        if track is not None:
            where_clauses.append("track = ?")
            params.append(track)
        if question_id is not None:
            where_clauses.append("question_id = ?")
            params.append(question_id)
        if error_category is not None:
            where_clauses.append("LOWER(error_category) = ?")
            params.append(error_category.strip().lower())

        where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
        params.append(limit)
        with self.read_conn() as conn:
            rows = conn.execute(
                f"SELECT * FROM answer_attempts {where_sql} ORDER BY timestamp DESC, attempt_no DESC LIMIT ?",
                params,
            ).fetchall()
            return [self._hydrate_attempt_row(r) for r in rows]

    async def upsert_canonical_answer_key(
        self,
        *,
        key_id: str,
        track: str,
        question_id: str,
        canonical_answer: str,
        unit_id: str | None = None,
        answer_type: str = "symbolic",
        free_symbols: list[str] | None = None,
        tolerance: float = 1e-4,
        verification_method: str = "sympy",
        solution_steps: list[str] | None = None,
        hint_ladder: list[str] | None = None,
        blocklist: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        tol = float(tolerance)
        if not math.isfinite(tol) or tol <= 0.0:
            raise ValueError(f"Invalid tolerance (must be finite and > 0): {tolerance}")
        now = utc_now_iso()
        canonical_hash = hashlib.sha256(canonical_answer.strip().encode("utf-8")).hexdigest()

        def _op(conn: sqlite3.Connection) -> dict[str, Any]:
            conn.execute(
                """
                INSERT INTO question_answer_keys (
                  key_id, track, unit_id, question_id, canonical_answer, answer_type,
                  free_symbols_json, tolerance, canonical_hash, verification_method,
                  solution_steps_json, hint_ladder_json, blocklist_json, metadata_json,
                  created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(key_id) DO UPDATE SET
                  track = excluded.track,
                  unit_id = excluded.unit_id,
                  question_id = excluded.question_id,
                  canonical_answer = excluded.canonical_answer,
                  answer_type = excluded.answer_type,
                  free_symbols_json = excluded.free_symbols_json,
                  tolerance = excluded.tolerance,
                  canonical_hash = excluded.canonical_hash,
                  verification_method = excluded.verification_method,
                  solution_steps_json = excluded.solution_steps_json,
                  hint_ladder_json = excluded.hint_ladder_json,
                  blocklist_json = excluded.blocklist_json,
                  metadata_json = excluded.metadata_json,
                  updated_at = excluded.updated_at
                """,
                (
                    key_id,
                    track,
                    unit_id,
                    question_id,
                    canonical_answer,
                    answer_type,
                    json.dumps(free_symbols or [], ensure_ascii=False),
                    tol,
                    canonical_hash,
                    verification_method,
                    json.dumps(solution_steps or [], ensure_ascii=False),
                    json.dumps(hint_ladder or [], ensure_ascii=False),
                    json.dumps(blocklist or {}, ensure_ascii=False),
                    json.dumps(metadata or {}, ensure_ascii=False),
                    now,
                    now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM question_answer_keys WHERE key_id = ?", (key_id,)
            ).fetchone()
            return self._hydrate_answer_key_row(row)

        return await self.write_queue.write(_op)

    def get_canonical_answer_key(
        self,
        *,
        key_id: str | None = None,
        track: str | None = None,
        question_id: str | None = None,
        redact_sealed: bool = False,
    ) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            if key_id is not None:
                row = conn.execute(
                    "SELECT * FROM question_answer_keys WHERE key_id = ?", (key_id,)
                ).fetchone()
            elif track is not None and question_id is not None:
                row = conn.execute(
                    "SELECT * FROM question_answer_keys WHERE track = ? AND question_id = ? ORDER BY updated_at DESC LIMIT 1",
                    (track, question_id),
                ).fetchone()
            elif question_id is not None:
                row = conn.execute(
                    "SELECT * FROM question_answer_keys WHERE question_id = ? ORDER BY updated_at DESC LIMIT 1",
                    (question_id,),
                ).fetchone()
            else:
                return None
            return self._hydrate_answer_key_row(row, redact_sealed=redact_sealed) if row else None

    async def register_sealed_rubric(
        self,
        *,
        rubric_id: str,
        track: str,
        rubric_sha256: str,
        sealed_b64: str = "",
        rubric_json: str = "{}",
        blocklist: dict[str, Any] | None = None,
        unit_id: str | None = None,
        question_id: str | None = None,
        version: int = 1,
        invariant_count: int = 0,
        gatekeeper_count: int = 0,
        process_count: int = 0,
        store_plaintext: bool = False,
    ) -> dict[str, Any]:
        now = utc_now_iso()
        stored_rubric_json = rubric_json if (store_plaintext or not (sealed_b64 or "").strip()) else "{}"

        def _op(conn: sqlite3.Connection) -> dict[str, Any]:
            conn.execute(
                """
                INSERT INTO rubric_registry (
                  rubric_id, track, unit_id, question_id, version, rubric_sha256,
                  sealed_b64, rubric_json, blocklist_json, invariant_count,
                  gatekeeper_count, process_count, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(rubric_id) DO UPDATE SET
                  track = excluded.track,
                  unit_id = excluded.unit_id,
                  question_id = excluded.question_id,
                  version = excluded.version,
                  rubric_sha256 = excluded.rubric_sha256,
                  sealed_b64 = excluded.sealed_b64,
                  rubric_json = excluded.rubric_json,
                  blocklist_json = excluded.blocklist_json,
                  invariant_count = excluded.invariant_count,
                  gatekeeper_count = excluded.gatekeeper_count,
                  process_count = excluded.process_count,
                  updated_at = excluded.updated_at
                """,
                (
                    rubric_id,
                    track,
                    unit_id,
                    question_id,
                    max(1, int(version)),
                    rubric_sha256,
                    sealed_b64,
                    stored_rubric_json,
                    json.dumps(blocklist or {}, ensure_ascii=False),
                    max(0, int(invariant_count)),
                    max(0, int(gatekeeper_count)),
                    max(0, int(process_count)),
                    now,
                    now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM rubric_registry WHERE rubric_id = ?", (rubric_id,)
            ).fetchone()
            return self._hydrate_rubric_row(row)

        return await self.write_queue.write(_op)

    def get_sealed_rubric(
        self,
        *,
        rubric_id: str | None = None,
        track: str | None = None,
        question_id: str | None = None,
        unit_id: str | None = None,
        redact_sealed: bool = False,
    ) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            if rubric_id is not None:
                row = conn.execute(
                    "SELECT * FROM rubric_registry WHERE rubric_id = ?", (rubric_id,)
                ).fetchone()
                return self._hydrate_rubric_row(row, redact_sealed=redact_sealed) if row else None

            where_clauses: list[str] = []
            params: list[Any] = []
            if track is not None:
                where_clauses.append("track = ?")
                params.append(track)
            if unit_id is not None:
                where_clauses.append("unit_id = ?")
                params.append(unit_id)
            if question_id is not None:
                where_clauses.append("question_id = ?")
                params.append(question_id)
            if not where_clauses:
                return None

            row = conn.execute(
                f"SELECT * FROM rubric_registry WHERE {' AND '.join(where_clauses)} ORDER BY version DESC, updated_at DESC LIMIT 1",
                params,
            ).fetchone()
            return self._hydrate_rubric_row(row, redact_sealed=redact_sealed) if row else None

    def compute_unit_mastery(self, unit_id: str, *, half_life_days: float = 21.0) -> dict[str, Any]:
        with self.read_conn() as conn:
            unit_meta = self._load_curriculum_unit_meta(conn).get(unit_id, {})
            rows = conn.execute(
                "SELECT * FROM answer_attempts WHERE unit_id = ? ORDER BY timestamp ASC, attempt_no ASC",
                (unit_id,),
            ).fetchall()
            attempts = [self._hydrate_attempt_row(r) for r in rows]

        metrics = self._compute_weighted_mastery_metrics(attempts, half_life_days=half_life_days)
        return {
            "unit_id": unit_id,
            "title": unit_meta.get("title", ""),
            "domain": unit_meta.get("domain", ""),
            **metrics,
        }

    @classmethod
    def _build_domain_mastery(
        cls,
        attempts: list[dict[str, Any]],
        unit_meta: dict[str, dict[str, str]],
        *,
        half_life_days: float = 21.0,
        now_dt: datetime | None = None,
    ) -> list[dict[str, Any]]:
        domain_units: dict[str, set[str]] = defaultdict(set)
        for uid, meta in unit_meta.items():
            dom = meta.get("domain") or "Uncategorized"
            domain_units[dom].add(uid)

        domain_attempts: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for att in attempts:
            uid = att.get("unit_id")
            if uid and uid in unit_meta and unit_meta[uid].get("domain"):
                dom = unit_meta[uid]["domain"]
            else:
                dom = str(att.get("track") or "Uncategorized")
            domain_attempts[dom].append(att)

        all_domains = set(domain_units.keys()) | set(domain_attempts.keys())
        ref_now = now_dt or datetime.now(timezone.utc)
        out: list[dict[str, Any]] = []
        for dom in all_domains:
            dom_atts = domain_attempts.get(dom, [])
            metrics = cls._compute_weighted_mastery_metrics(
                dom_atts, half_life_days=half_life_days, now_dt=ref_now
            )
            attempted_uids = {a["unit_id"] for a in dom_atts if a.get("unit_id")}
            out.append(
                {
                    "domain": dom,
                    "unit_count": len(domain_units.get(dom, set())),
                    "attempted_unit_count": len(attempted_uids),
                    "total_attempts": metrics["total_attempts"],
                    "correct_attempts": metrics["correct_attempts"],
                    "accuracy_rate": metrics["accuracy_rate"],
                    "mastery_score": metrics["mastery_score"],
                    "mastery_tier": metrics["mastery_tier"],
                    "trend_delta": metrics["trend_delta"],
                    "top_error_categories": metrics["top_error_categories"],
                }
            )

        out.sort(key=lambda item: (item["total_attempts"] == 0, -item["mastery_score"], item["domain"]))
        return out

    def compute_domain_mastery(self, *, half_life_days: float = 21.0) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            unit_meta = self._load_curriculum_unit_meta(conn)
            rows = conn.execute(
                "SELECT * FROM answer_attempts ORDER BY timestamp ASC, attempt_no ASC"
            ).fetchall()
            attempts = [self._hydrate_attempt_row(r) for r in rows]
        return self._build_domain_mastery(attempts, unit_meta, half_life_days=half_life_days)

    @classmethod
    def _build_weak_spots(
        cls,
        attempts: list[dict[str, Any]],
        unit_meta: dict[str, dict[str, str]],
        *,
        limit: int = 10,
        min_attempts: int = 1,
        half_life_days: float = 21.0,
        max_mastery: float = 85.0,
        now_dt: datetime | None = None,
    ) -> list[dict[str, Any]]:
        limit = max(1, min(int(limit), 100))
        min_attempts = max(1, int(min_attempts))
        groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for att in attempts:
            uid = att.get("unit_id")
            if uid:
                groups[("unit", str(uid))].append(att)
            else:
                key = f"{att.get('track') or ''}::{att.get('question_id') or ''}"
                groups[("question", key)].append(att)

        ref_now = now_dt or datetime.now(timezone.utc)
        weak_items: list[dict[str, Any]] = []
        for (target_type, key), grp in groups.items():
            if len(grp) < min_attempts:
                continue
            ordered_grp = sorted(
                grp,
                key=lambda a: (cls._parse_iso_timestamp(a.get("timestamp")), int(a.get("attempt_no") or 1)),
            )
            metrics = cls._compute_weighted_mastery_metrics(
                ordered_grp, half_life_days=half_life_days, now_dt=ref_now
            )
            error_rate = round(1.0 - metrics["accuracy_rate"], 4)
            if metrics["mastery_score"] >= float(max_mastery) and error_rate == 0.0:
                continue
            dominant_err = (
                metrics["top_error_categories"][0]["error_category"]
                if metrics["top_error_categories"]
                else "none"
            )
            latest_att = ordered_grp[-1]
            if target_type == "unit":
                meta = unit_meta.get(key, {})
                weak_items.append(
                    {
                        "target_type": "unit",
                        "unit_id": key,
                        "question_id": None,
                        "track": str(latest_att.get("track") or ""),
                        "title": meta.get("title") or key,
                        "domain": meta.get("domain") or str(latest_att.get("track") or ""),
                        "total_attempts": metrics["total_attempts"],
                        "correct_attempts": metrics["correct_attempts"],
                        "error_rate": error_rate,
                        "mastery_score": metrics["mastery_score"],
                        "dominant_error_category": dominant_err,
                        "last_attempted_at": metrics["last_attempted_at"],
                    }
                )
            else:
                q_id = str(latest_att.get("question_id") or "")
                trk = str(latest_att.get("track") or "")
                weak_items.append(
                    {
                        "target_type": "question",
                        "unit_id": None,
                        "question_id": q_id,
                        "track": trk,
                        "title": q_id,
                        "domain": trk,
                        "total_attempts": metrics["total_attempts"],
                        "correct_attempts": metrics["correct_attempts"],
                        "error_rate": error_rate,
                        "mastery_score": metrics["mastery_score"],
                        "dominant_error_category": dominant_err,
                        "last_attempted_at": metrics["last_attempted_at"],
                    }
                )

        weak_items.sort(
            key=lambda x: (x["mastery_score"], -x["error_rate"], -x["total_attempts"], x["title"])
        )
        return weak_items[:limit]

    def get_weak_spots(
        self,
        *,
        limit: int = 10,
        min_attempts: int = 1,
        half_life_days: float = 21.0,
        max_mastery: float = 85.0,
    ) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            unit_meta = self._load_curriculum_unit_meta(conn)
            rows = conn.execute(
                "SELECT * FROM answer_attempts ORDER BY timestamp ASC, attempt_no ASC"
            ).fetchall()
            attempts = [self._hydrate_attempt_row(r) for r in rows]
        return self._build_weak_spots(
            attempts,
            unit_meta,
            limit=limit,
            min_attempts=min_attempts,
            half_life_days=half_life_days,
            max_mastery=max_mastery,
        )

    @classmethod
    def _build_error_taxonomy(
        cls,
        rows: list[dict[str, Any]],
        *,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        limit = max(1, min(int(limit), 100))
        filtered = []
        for r in rows:
            cat = str(r.get("error_category") or "").strip().lower()
            if cat and cat != "none":
                filtered.append((cat, r))
        if not filtered:
            return []

        total_errors = len(filtered)
        buckets: dict[str, dict[str, Any]] = {}
        for cat, r in filtered:
            b = buckets.setdefault(
                cat,
                {
                    "error_category": cat,
                    "count": 0,
                    "tracks": set(),
                    "unit_ids": [],
                    "unit_ids_seen": set(),
                    "last_seen_at": None,
                    "last_seen_dt": None,
                },
            )
            b["count"] += 1
            if r.get("track"):
                b["tracks"].add(str(r["track"]))
            uid = r.get("unit_id")
            if uid and uid not in b["unit_ids_seen"] and len(b["unit_ids"]) < 5:
                b["unit_ids_seen"].add(uid)
                b["unit_ids"].append(str(uid))
            ts = str(r.get("timestamp") or "").strip()
            if ts:
                ts_dt = cls._parse_iso_timestamp(ts)
                if b["last_seen_dt"] is None or ts_dt > b["last_seen_dt"]:
                    b["last_seen_dt"] = ts_dt
                    b["last_seen_at"] = ts

        out = [
            {
                "error_category": b["error_category"],
                "count": b["count"],
                "share": round(b["count"] / total_errors, 4),
                "tracks": sorted(b["tracks"]),
                "example_unit_ids": b["unit_ids"],
                "last_seen_at": b["last_seen_at"],
            }
            for b in buckets.values()
        ]
        out.sort(key=lambda x: (-x["count"], x["error_category"]))
        return out[:limit]

    def get_error_taxonomy_breakdown(
        self,
        *,
        track: str | None = None,
        unit_id: str | None = None,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        limit = max(1, min(int(limit), 100))
        where_clauses: list[str] = ["LOWER(TRIM(error_category)) != 'none'", "TRIM(error_category) != ''"]
        params: list[Any] = []
        if track is not None:
            where_clauses.append("track = ?")
            params.append(track)
        if unit_id is not None:
            where_clauses.append("unit_id = ?")
            params.append(unit_id)

        with self.read_conn() as conn:
            rows = conn.execute(
                f"SELECT error_category, track, unit_id, timestamp FROM answer_attempts WHERE {' AND '.join(where_clauses)}",
                params,
            ).fetchall()
        return self._build_error_taxonomy([dict(r) for r in rows], limit=limit)

    def get_mastery_analytics_overview(self, *, half_life_days: float = 21.0) -> dict[str, Any]:
        with self.read_conn() as conn:
            unit_meta = self._load_curriculum_unit_meta(conn)
            rows = conn.execute(
                "SELECT * FROM answer_attempts ORDER BY timestamp ASC, attempt_no ASC"
            ).fetchall()
            attempts = [self._hydrate_attempt_row(r) for r in rows]

        now_dt = datetime.now(timezone.utc)
        overall = self._compute_weighted_mastery_metrics(
            attempts, half_life_days=half_life_days, now_dt=now_dt
        )

        by_track: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for att in attempts:
            by_track[str(att.get("track") or "unknown")].append(att)

        per_track_breakdown: dict[str, dict[str, Any]] = {}
        for trk, trk_atts in sorted(by_track.items()):
            tm = self._compute_weighted_mastery_metrics(
                trk_atts, half_life_days=half_life_days, now_dt=now_dt
            )
            per_track_breakdown[trk] = {
                "total_attempts": tm["total_attempts"],
                "correct_attempts": tm["correct_attempts"],
                "accuracy_rate": tm["accuracy_rate"],
                "average_score": tm["average_score"],
                "mastery_score": tm["mastery_score"],
                "mastery_tier": tm["mastery_tier"],
                "trend_delta": tm["trend_delta"],
            }

        return {
            "total_attempts": overall["total_attempts"],
            "correct_attempts": overall["correct_attempts"],
            "accuracy_rate": overall["accuracy_rate"],
            "average_score": overall["average_score"],
            "decay_adjusted_mastery": overall["mastery_score"],
            "recent_trend_delta": overall["trend_delta"],
            "per_track_breakdown": per_track_breakdown,
            "domain_mastery": self._build_domain_mastery(
                attempts, unit_meta, half_life_days=half_life_days, now_dt=now_dt
            ),
            "weak_spots": self._build_weak_spots(
                attempts, unit_meta, limit=10, min_attempts=1, half_life_days=half_life_days, now_dt=now_dt
            ),
            "error_taxonomy": self._build_error_taxonomy(attempts, limit=20),
        }

    # ── Master Track (master_conundrum_viva) Persistence Methods ──────────────

    def get_codex_taxonomy(self) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM conundrum_codex_taxonomy ORDER BY node_id ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    async def upsert_epistemic_ledger(self, payload: dict[str, Any]) -> None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO epistemic_state_ledgers (
                  session_id, turn_index, phase, conundrum_id, title, prompt,
                  active_archetype, locked_pillars_json, thesis_bricks_json,
                  pruned_branches_json, gradient_vector_json, guiding_pointers_json,
                  activated_codex_nodes_json, marginal_info_gain, codex_coverage_pct,
                  episodic_era_digests_json, compacted_summary, knowledge_pack_md, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                  turn_index = excluded.turn_index,
                  phase = excluded.phase,
                  active_archetype = excluded.active_archetype,
                  locked_pillars_json = excluded.locked_pillars_json,
                  thesis_bricks_json = excluded.thesis_bricks_json,
                  pruned_branches_json = excluded.pruned_branches_json,
                  gradient_vector_json = excluded.gradient_vector_json,
                  guiding_pointers_json = excluded.guiding_pointers_json,
                  activated_codex_nodes_json = excluded.activated_codex_nodes_json,
                  marginal_info_gain = excluded.marginal_info_gain,
                  codex_coverage_pct = excluded.codex_coverage_pct,
                  episodic_era_digests_json = excluded.episodic_era_digests_json,
                  compacted_summary = excluded.compacted_summary,
                  knowledge_pack_md = CASE WHEN LENGTH(excluded.knowledge_pack_md) > 0 THEN excluded.knowledge_pack_md ELSE epistemic_state_ledgers.knowledge_pack_md END,
                  updated_at = excluded.updated_at
                """,
                (
                    str(payload["session_id"]),
                    int(payload.get("turn_index") or 0),
                    str(payload.get("phase") or "INQUIRY"),
                    str(payload.get("conundrum_id") or ""),
                    str(payload.get("title") or ""),
                    str(payload.get("prompt") or ""),
                    str(payload.get("active_archetype") or "ARCHETYPE_01_META_INQUIRY_EVSI"),
                    json.dumps(payload.get("locked_pillars") or [], ensure_ascii=False),
                    json.dumps(payload.get("thesis_bricks") or [], ensure_ascii=False),
                    json.dumps(payload.get("pruned_branches") or [], ensure_ascii=False),
                    json.dumps(payload.get("gradient_vector") or {}, ensure_ascii=False),
                    json.dumps(payload.get("guiding_pointers") or [], ensure_ascii=False),
                    json.dumps(payload.get("activated_codex_nodes") or [], ensure_ascii=False),
                    float(payload.get("marginal_info_gain") if payload.get("marginal_info_gain") is not None else 1.0),
                    float(payload.get("codex_coverage_pct") or 0.0),
                    json.dumps(payload.get("episodic_era_digests") or [], ensure_ascii=False),
                    str(payload.get("compacted_summary") or ""),
                    str(payload.get("knowledge_pack_md") or ""),
                    now,
                ),
            )

        await self.write_queue.write(_op)

    def get_epistemic_ledger(self, session_id: str) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            row = conn.execute(
                "SELECT * FROM epistemic_state_ledgers WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            if not row:
                return None
            d = dict(row)
            for k_json, k_out, default_val in (
                ("locked_pillars_json", "locked_pillars", []),
                ("thesis_bricks_json", "thesis_bricks", []),
                ("pruned_branches_json", "pruned_branches", []),
                ("gradient_vector_json", "gradient_vector", {}),
                ("guiding_pointers_json", "guiding_pointers", []),
                ("activated_codex_nodes_json", "activated_codex_nodes", []),
                ("episodic_era_digests_json", "episodic_era_digests", []),
            ):
                raw_j = d.pop(k_json, None)
                try:
                    d[k_out] = json.loads(raw_j) if raw_j else default_val
                except Exception:
                    d[k_out] = default_val
            return d

    async def add_open_box_sources(self, session_id: str, turn_index: int, sources: list[dict[str, Any]]) -> int:
        if not sources:
            return 0
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> int:
            cnt = 0
            for src in sources:
                sid = str(src.get("source_id") or f"ob_{session_id[:8]}_{turn_index}_{uuid.uuid4().hex[:6]}")
                conn.execute(
                    """
                    INSERT OR REPLACE INTO session_open_box_sources (
                      source_id, session_id, ingested_at_turn, source_type,
                      epistemic_stance, codex_node_id, title, url,
                      author_or_channel, excerpt_md, credibility_score, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        sid,
                        session_id,
                        int(turn_index),
                        str(src.get("source_type") or "article"),
                        str(src.get("epistemic_stance") or "empirical_fact"),
                        str(src.get("codex_node_id") or "SYS-01"),
                        str(src.get("title") or "Primary Source"),
                        str(src.get("url") or "https://plato.stanford.edu/"),
                        str(src.get("author_or_channel") or ""),
                        str(src.get("excerpt_md") or ""),
                        float(src.get("credibility_score") or 85.0),
                        now,
                    ),
                )
                cnt += 1
            return cnt

        return await self.write_queue.write(_op)

    def get_open_box_sources(self, session_id: str) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM session_open_box_sources WHERE session_id = ? ORDER BY ingested_at_turn DESC, created_at DESC",
                (session_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    async def save_master_thesis(self, payload: dict[str, Any]) -> dict[str, Any]:
        now = utc_now_iso()
        thesis_id = str(payload.get("thesis_id") or f"th_{uuid.uuid4().hex[:10]}")

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT OR REPLACE INTO master_theses (
                  thesis_id, session_id, stopped_at_turn, filename,
                  thesis_markdown, falsifier_statement, locked_pillars_json,
                  thesis_bricks_json, status, final_score_100, scorecard_json,
                  created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    thesis_id,
                    str(payload["session_id"]),
                    int(payload.get("stopped_at_turn") or 0),
                    str(payload.get("filename") or ""),
                    str(payload.get("thesis_markdown") or ""),
                    str(payload.get("falsifier_statement") or ""),
                    json.dumps(payload.get("locked_pillars") or [], ensure_ascii=False),
                    json.dumps(payload.get("thesis_bricks") or [], ensure_ascii=False),
                    str(payload.get("status") or "defending"),
                    float(payload.get("final_score_100") or 0.0),
                    json.dumps(payload.get("scorecard") or {}, ensure_ascii=False),
                    str(payload.get("created_at") or now),
                    now,
                ),
            )

        await self.write_queue.write(_op)
        return self.get_master_thesis(str(payload["session_id"])) or payload

    def get_master_thesis(self, session_id: str) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            row = conn.execute(
                "SELECT * FROM master_theses WHERE session_id = ? ORDER BY updated_at DESC LIMIT 1",
                (session_id,),
            ).fetchone()
            if not row:
                return None
            d = dict(row)
            for k_json, k_out, default_val in (
                ("locked_pillars_json", "locked_pillars", []),
                ("thesis_bricks_json", "thesis_bricks", []),
                ("scorecard_json", "scorecard", {}),
            ):
                raw_j = d.pop(k_json, None)
                try:
                    d[k_out] = json.loads(raw_j) if raw_j else default_val
                except Exception:
                    d[k_out] = default_val
            return d

    async def upsert_viva_defense_round(self, payload: dict[str, Any]) -> None:
        now = utc_now_iso()
        did = str(payload.get("defense_id") or f"def_{payload['session_id'][:8]}_{payload['round_code']}")

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO adversarial_viva_defenses (
                  defense_id, session_id, thesis_id, round_code, round_number,
                  attack_title, attack_vector_type, examiner_challenge,
                  learner_rebuttal, round_score_20, verdict, diagnostic_feedback,
                  created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(session_id, round_code) DO UPDATE SET
                  learner_rebuttal = excluded.learner_rebuttal,
                  round_score_20 = excluded.round_score_20,
                  verdict = excluded.verdict,
                  diagnostic_feedback = excluded.diagnostic_feedback,
                  updated_at = excluded.updated_at
                """,
                (
                    did,
                    str(payload["session_id"]),
                    str(payload.get("thesis_id") or ""),
                    str(payload["round_code"]),
                    int(payload.get("round_number") or 1),
                    str(payload.get("attack_title") or ""),
                    str(payload.get("attack_vector_type") or "boundary_threshold_razor"),
                    str(payload.get("examiner_challenge") or ""),
                    str(payload.get("learner_rebuttal") or ""),
                    float(payload.get("round_score_20") or 0.0),
                    str(payload.get("verdict") or "pending"),
                    str(payload.get("diagnostic_feedback") or ""),
                    now,
                    now,
                ),
            )

        await self.write_queue.write(_op)

    def get_viva_defense_rounds(self, session_id: str) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM adversarial_viva_defenses WHERE session_id = ? ORDER BY round_number ASC",
                (session_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    # ── Track 6: Mandala of the Shifting Mandate (mandala_strategy / V5) ──

    async def create_strategy_campaign(self, payload: dict[str, Any]) -> dict[str, Any]:
        now = utc_now_iso()
        cid = str(payload["campaign_id"])

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO strategy_campaigns (
                  campaign_id, scenario_id, title, duration_preset, session_index,
                  status, active_branch_id, current_turn, max_turns, current_phase,
                  rng_seed, world_axioms_json, public_state_json, sealed_state_json,
                  model_tray_json, brier_calibration_score, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cid,
                    str(payload.get("scenario_id") or "MANDALA-STANDARD-001"),
                    str(payload.get("title") or "Mandala of the Shifting Mandate"),
                    str(payload.get("duration_preset") or "1h_tactical"),
                    int(payload.get("session_index") or 1),
                    str(payload.get("status") or "active"),
                    str(payload.get("active_branch_id") or "main"),
                    int(payload.get("current_turn") or 0),
                    int(payload.get("max_turns") or 12),
                    str(payload.get("current_phase") or "MODEL_LOCK_REQUIRED"),
                    int(payload.get("rng_seed") or 42),
                    json.dumps(payload.get("world_axioms") or {}, ensure_ascii=False),
                    json.dumps(payload.get("public_state") or {}, ensure_ascii=False),
                    json.dumps(payload.get("sealed_state") or {}, ensure_ascii=False),
                    json.dumps(payload.get("model_tray") or {}, ensure_ascii=False),
                    float(payload.get("brier_calibration_score") or 0.0),
                    str(payload.get("created_at") or now),
                    now,
                ),
            )

        await self.write_queue.write(_op)
        return self.get_strategy_campaign(cid, include_sealed=True) or payload

    def get_strategy_campaign(self, campaign_id: str, *, include_sealed: bool = True) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            row = conn.execute(
                "SELECT * FROM strategy_campaigns WHERE campaign_id = ?",
                (campaign_id,),
            ).fetchone()
            if not row:
                return None
            d = dict(row)
            for k_json, k_out in (
                ("world_axioms_json", "world_axioms"),
                ("public_state_json", "public_state"),
                ("sealed_state_json", "sealed_state"),
                ("model_tray_json", "model_tray"),
            ):
                raw_j = d.pop(k_json, None)
                try:
                    d[k_out] = json.loads(raw_j) if raw_j else {}
                except Exception:
                    d[k_out] = {}
            if not include_sealed and d.get("status") != "completed" and d.get("current_phase") != "COMPLETED":
                d.pop("sealed_state", None)
            return d

    def list_strategy_campaigns(self, limit: int = 30) -> list[dict[str, Any]]:
        eff_limit = max(1, min(int(limit), 100))
        with self.read_conn() as conn:
            rows = conn.execute(
                """
                SELECT campaign_id, scenario_id, title, duration_preset, session_index,
                       status, active_branch_id, current_turn, max_turns, current_phase,
                       brier_calibration_score, created_at, updated_at
                FROM strategy_campaigns
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (eff_limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    async def update_strategy_campaign(self, campaign_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
        now = utc_now_iso()

        def _op(conn: sqlite3.Connection) -> None:
            fields: list[str] = ["updated_at = ?"]
            vals: list[Any] = [now]
            scalar_cols = (
                "scenario_id",
                "title",
                "duration_preset",
                "session_index",
                "status",
                "active_branch_id",
                "current_turn",
                "max_turns",
                "current_phase",
                "rng_seed",
                "brier_calibration_score",
            )
            for col in scalar_cols:
                if col in updates and updates[col] is not None:
                    fields.append(f"{col} = ?")
                    vals.append(updates[col])
            json_cols = (
                ("world_axioms", "world_axioms_json"),
                ("public_state", "public_state_json"),
                ("sealed_state", "sealed_state_json"),
                ("model_tray", "model_tray_json"),
            )
            for key_obj, col_json in json_cols:
                if key_obj in updates and updates[key_obj] is not None:
                    fields.append(f"{col_json} = ?")
                    vals.append(json.dumps(updates[key_obj], ensure_ascii=False))
                elif col_json in updates and updates[col_json] is not None:
                    fields.append(f"{col_json} = ?")
                    vals.append(
                        updates[col_json]
                        if isinstance(updates[col_json], str)
                        else json.dumps(updates[col_json], ensure_ascii=False)
                    )
            vals.append(campaign_id)
            conn.execute(f"UPDATE strategy_campaigns SET {', '.join(fields)} WHERE campaign_id = ?", vals)

        await self.write_queue.write(_op)
        return self.get_strategy_campaign(campaign_id, include_sealed=True)

    async def save_strategy_snapshot(self, payload: dict[str, Any]) -> dict[str, Any]:
        now = utc_now_iso()
        snap_id = str(payload.get("snapshot_id") or f"snap_{uuid.uuid4().hex[:10]}")

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT OR REPLACE INTO strategy_snapshots (
                  snapshot_id, campaign_id, branch_id, parent_snapshot_id,
                  turn_index, phase, state_hash, public_state_json,
                  sealed_state_json, model_tray_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    snap_id,
                    str(payload["campaign_id"]),
                    str(payload.get("branch_id") or "main"),
                    payload.get("parent_snapshot_id"),
                    int(payload.get("turn_index") or 0),
                    str(payload.get("phase") or "MODEL_LOCK_REQUIRED"),
                    str(payload.get("state_hash") or ""),
                    json.dumps(payload.get("public_state") or {}, ensure_ascii=False),
                    json.dumps(payload.get("sealed_state") or {}, ensure_ascii=False),
                    json.dumps(payload.get("model_tray") or {}, ensure_ascii=False),
                    str(payload.get("created_at") or now),
                ),
            )

        await self.write_queue.write(_op)
        return self.get_strategy_snapshot(snap_id, include_sealed=True) or payload

    def get_strategy_snapshot(self, snapshot_id: str, *, include_sealed: bool = True) -> dict[str, Any] | None:
        with self.read_conn() as conn:
            row = conn.execute(
                "SELECT * FROM strategy_snapshots WHERE snapshot_id = ?",
                (snapshot_id,),
            ).fetchone()
            if not row:
                return None
            d = dict(row)
            for k_json, k_out in (
                ("public_state_json", "public_state"),
                ("sealed_state_json", "sealed_state"),
                ("model_tray_json", "model_tray"),
            ):
                raw_j = d.pop(k_json, None)
                try:
                    d[k_out] = json.loads(raw_j) if raw_j else {}
                except Exception:
                    d[k_out] = {}
            if not include_sealed:
                d.pop("sealed_state", None)
            return d

    def list_strategy_snapshots(self, campaign_id: str, *, branch_id: str | None = None) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            if branch_id:
                rows = conn.execute(
                    """
                    SELECT snapshot_id, campaign_id, branch_id, parent_snapshot_id,
                           turn_index, phase, state_hash, created_at
                    FROM strategy_snapshots
                    WHERE campaign_id = ? AND branch_id = ?
                    ORDER BY turn_index ASC, created_at ASC
                    """,
                    (campaign_id, branch_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT snapshot_id, campaign_id, branch_id, parent_snapshot_id,
                           turn_index, phase, state_hash, created_at
                    FROM strategy_snapshots
                    WHERE campaign_id = ?
                    ORDER BY turn_index ASC, created_at ASC
                    """,
                    (campaign_id,),
                ).fetchall()
            return [dict(r) for r in rows]

    async def log_strategy_turn(self, payload: dict[str, Any]) -> dict[str, Any]:
        now = utc_now_iso()
        tid = str(payload.get("turn_id") or f"sturn_{uuid.uuid4().hex[:10]}")

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT OR REPLACE INTO strategy_turn_ledger (
                  turn_id, campaign_id, branch_id, turn_index, wired_model_json,
                  committed_card_json, faction_moves_json, cascade_keyframes_json,
                  fracture_diff_json, emerald_dividend_earned,
                  obsidian_amputation_triggered, dominance_reset_triggered,
                  arbiter_debrief_md, brier_score, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tid,
                    str(payload["campaign_id"]),
                    str(payload.get("branch_id") or "main"),
                    int(payload.get("turn_index") or 1),
                    json.dumps(payload.get("wired_model") or {}, ensure_ascii=False),
                    json.dumps(payload.get("committed_card") or {}, ensure_ascii=False),
                    json.dumps(payload.get("faction_moves") or [], ensure_ascii=False),
                    json.dumps(payload.get("cascade_keyframes") or [], ensure_ascii=False),
                    json.dumps(payload.get("fracture_diff") or {}, ensure_ascii=False),
                    1 if payload.get("emerald_dividend_earned") else 0,
                    1 if payload.get("obsidian_amputation_triggered") else 0,
                    1 if payload.get("dominance_reset_triggered") else 0,
                    str(payload.get("arbiter_debrief_md") or ""),
                    float(payload.get("brier_score") or 0.0),
                    str(payload.get("created_at") or now),
                ),
            )

        await self.write_queue.write(_op)
        return payload

    def get_strategy_turns(self, campaign_id: str, *, branch_id: str | None = None) -> list[dict[str, Any]]:
        with self.read_conn() as conn:
            if branch_id:
                rows = conn.execute(
                    "SELECT * FROM strategy_turn_ledger WHERE campaign_id = ? AND branch_id = ? ORDER BY turn_index ASC, created_at ASC",
                    (campaign_id, branch_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM strategy_turn_ledger WHERE campaign_id = ? ORDER BY turn_index ASC, created_at ASC",
                    (campaign_id,),
                ).fetchall()
            out: list[dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                for k_json, k_out, default_val in (
                    ("wired_model_json", "wired_model", {}),
                    ("committed_card_json", "committed_card", {}),
                    ("faction_moves_json", "faction_moves", []),
                    ("cascade_keyframes_json", "cascade_keyframes", []),
                    ("fracture_diff_json", "fracture_diff", {}),
                ):
                    raw_j = d.pop(k_json, None)
                    try:
                        d[k_out] = json.loads(raw_j) if raw_j else default_val
                    except Exception:
                        d[k_out] = default_val
                d["emerald_dividend_earned"] = bool(d.get("emerald_dividend_earned"))
                d["obsidian_amputation_triggered"] = bool(d.get("obsidian_amputation_triggered"))
                d["dominance_reset_triggered"] = bool(d.get("dominance_reset_triggered"))
                out.append(d)
            return out

