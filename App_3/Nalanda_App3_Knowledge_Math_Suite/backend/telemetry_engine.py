"""Real-time API, Model, Multi-Key Failover, and Database (SQLite + LanceDB) Telemetry Engine."""

from __future__ import annotations

import contextvars
import json
import math
import sqlite3
import threading
import time
import uuid
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from backend.config import mask_secret, redact_secrets, settings

current_job_id_var: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "current_job_id", default=None
)
current_session_id_var: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "current_session_id", default=None
)

TELEMETRY_DDL = """
CREATE TABLE IF NOT EXISTS api_telemetry_events (
  event_id TEXT PRIMARY KEY,
  timestamp TEXT NOT NULL,
  epoch_ms INTEGER NOT NULL,
  provider TEXT NOT NULL,
  model_id TEXT NOT NULL,
  task_type TEXT NOT NULL DEFAULT '',
  endpoint TEXT NOT NULL DEFAULT '',
  key_slot TEXT NOT NULL DEFAULT '',
  status_code INTEGER NOT NULL DEFAULT 200,
  ok INTEGER NOT NULL DEFAULT 1,
  latency_ms REAL NOT NULL DEFAULT 0.0,
  bytes_out INTEGER NOT NULL DEFAULT 0,
  bytes_in INTEGER NOT NULL DEFAULT 0,
  prompt_tokens_est INTEGER NOT NULL DEFAULT 0,
  completion_tokens_est INTEGER NOT NULL DEFAULT 0,
  failover_attempt INTEGER NOT NULL DEFAULT 0,
  job_id TEXT,
  session_id TEXT,
  request_preview TEXT NOT NULL DEFAULT '',
  response_preview TEXT NOT NULL DEFAULT '',
  error_message TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_api_telemetry_epoch ON api_telemetry_events(epoch_ms DESC);
CREATE INDEX IF NOT EXISTS idx_api_telemetry_model ON api_telemetry_events(model_id, epoch_ms DESC);
CREATE INDEX IF NOT EXISTS idx_api_telemetry_job ON api_telemetry_events(job_id);

CREATE TABLE IF NOT EXISTS db_telemetry_events (
  event_id TEXT PRIMARY KEY,
  timestamp TEXT NOT NULL,
  epoch_ms INTEGER NOT NULL,
  db_engine TEXT NOT NULL CHECK(db_engine IN ('sqlite', 'lancedb')),
  operation TEXT NOT NULL,
  table_name TEXT NOT NULL DEFAULT '',
  bytes_in INTEGER NOT NULL DEFAULT 0,
  bytes_out INTEGER NOT NULL DEFAULT 0,
  rows_read INTEGER NOT NULL DEFAULT 0,
  rows_written INTEGER NOT NULL DEFAULT 0,
  pages_used INTEGER NOT NULL DEFAULT 0,
  latency_ms REAL NOT NULL DEFAULT 0.0,
  job_id TEXT,
  session_id TEXT,
  detail TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_db_telemetry_epoch ON db_telemetry_events(epoch_ms DESC);
CREATE INDEX IF NOT EXISTS idx_db_telemetry_engine ON db_telemetry_events(db_engine, epoch_ms DESC);
CREATE INDEX IF NOT EXISTS idx_db_telemetry_job ON db_telemetry_events(job_id);
"""

MODEL_AUDIT_MATRIX: list[dict[str, Any]] = [
    {
        "model_id": "nvidia/nemotron-3-ultra-550b-a55b",
        "short_name": "Nemotron-3 Ultra 550B (A55B MoE)",
        "category": "Deep Reasoning & Synthesis LLM",
        "active_params": "55B active / 550B total (1M context)",
        "assigned_tasks": [
            "turn0_synthesis (Textbook-Grade Knowledge Pack & Study Book Compilation)",
            "tutor_turn (Pure-Text Socratic Sparring, Nudge Generation & Case/Puzzle Coaching)",
            "phase_gate_audit & cold_grade (5-Dimension Rubric Grading & Sealed Audit)",
            "Track 5 Spoken & Written Communication Evaluation (7-Band Forensic Debrief)",
        ],
        "status_verdict": "OPTIMAL — Primary Deep Reasoner",
        "audit_note": (
            "Audited & Upgraded: Pure-text Socratic turns (`tutor_turn`) now route to Ultra 550B "
            "instead of Super-VL 120B, eliminating unnecessary vision-encoder overhead and maximizing "
            "mathematical, philosophical, and Track 5 spoken/written grading depth."
        ),
    },
    {
        "model_id": "nvidia/nemotron-3.5-super-vl-120b-a12b",
        "short_name": "Nemotron-3.5 Super-VL 120B (A12B VLM)",
        "category": "Multimodal Vision-Language Reasoner",
        "active_params": "12B active / 120B total VLM",
        "assigned_tasks": [
            "tutor_turn_multimodal (Handwritten Math Proof & Diagram Canvas Inspection)",
            "visual_page_reasoning (Textbook Diagram & Geometric Figure Analysis)",
        ],
        "status_verdict": "OPTIMAL — Reserved Strictly for Multimodal/Image Turns",
        "audit_note": (
            "Audited & Re-Scoped: Previously over-used for text-only chat turns. Now strictly "
            "dispatched when `messages` contain image/diagram payloads (`image_url`), saving RPM budget."
        ),
    },
    {
        "model_id": "nvidia/nemotron-3.5-lightning-30b-a3b",
        "short_name": "Nemotron-3.5 Lightning 30B (A3B MoE)",
        "category": "High-Speed Structured Intake & Classifier",
        "active_params": "3B active / 30B total MoE",
        "assigned_tasks": [
            "intake_classify (Turn Semantic Intake, Zombie Premise & Move Tag Extraction)",
            "micro_repair (Fast Zero-Leak Socratic Repair & Puzzle Markdown Cleaning)",
            "Track 5 Move, Emotion & Vocal Delivery Cadence Extraction",
        ],
        "status_verdict": "OPTIMAL — Fast Structured JSON Classifier",
        "audit_note": (
            "Ideal low-latency workhorse for strict JSON schema classification, Track 5 emotion/move "
            "tag parsing, and zero-leak micro-repairs."
        ),
    },
    {
        "model_id": "nvidia/nemotron-3.5-bolt-e4b",
        "short_name": "Nemotron-3.5 Bolt E4B",
        "category": "Ultra-Fast Edge Epistemology Recon",
        "active_params": "4B dense/edge",
        "assigned_tasks": [
            "epistemology_recon (Phase-0 Query Angle Generation & Domain Classification)",
            "fast_health_probe (Low-Token Model Connectivity Verification)",
        ],
        "status_verdict": "OPTIMAL — Phase-0 Reconnaissance",
        "audit_note": (
            "Provides sub-second epistemology classification and 3-angle search query synthesis "
            "before LanceDB and Tavily retrieval."
        ),
    },
    {
        "model_id": "nvidia/nemotron-3.5-embed-8b",
        "short_name": "Nemotron-3.5 Embed 8B",
        "category": "Dense Semantic Vector Embedding (1024-dim)",
        "active_params": "8B bi-encoder",
        "assigned_tasks": [
            "embed (1024-dim float16/float32 embeddings for LanceDB retrieval_units & live_research_chunks)",
            "Rolling learner turn similarity & zombie-premise vector detection",
        ],
        "status_verdict": "OPTIMAL — Library & Live RAG Embeddings",
        "audit_note": (
            "Matches the 1024-dimensional vectors in `library.lancedb` (53,759 book chunks)."
        ),
    },
    {
        "model_id": "nvidia/nemotron-3.5-rerank-8b",
        "short_name": "Nemotron-3.5 Rerank 8B",
        "category": "Cross-Encoder Passage Reranker",
        "active_params": "8B cross-encoder",
        "assigned_tasks": [
            "rerank (Precision cross-encoder reranking of hybrid LanceDB vector + FTS5 candidates)",
        ],
        "status_verdict": "OPTIMAL — Textbook Passage Precision Filter",
        "audit_note": (
            "Reranks top hybrid BM25 + vector candidates before expanding multi-page SQLite textbook spans."
        ),
    },
    {
        "model_id": "nvidia/nemotron-3.5-parse",
        "short_name": "Nemotron-3.5 Parse",
        "category": "Document Layout, Table & Equation Parser",
        "active_params": "Specialized document parser",
        "assigned_tasks": [
            "parse (PDF/Document structural layout, table, and LaTeX extraction)",
        ],
        "status_verdict": "OPTIMAL — PDF & Textbook Ingestion",
        "audit_note": "Used for structured PDF ingestion into SQLite `pages` and `parent_sections`.",
    },
    {
        "model_id": "nvidia/nemotron-ocr-v2",
        "short_name": "Nemotron OCR v2",
        "category": "Handwriting & Scanned Math OCR",
        "active_params": "Vision OCR v2",
        "assigned_tasks": [
            "ocr (Handwritten derivation photo transcription across Tracks 1, 3, 4 & 5)",
        ],
        "status_verdict": "OPTIMAL — Handwritten Proof & Note Transcription",
        "audit_note": "Paired with Super-VL 120B fallback for multi-page handwritten math notes.",
    },
]

for _m in MODEL_AUDIT_MATRIX:
    _m.setdefault("key", _m.get("short_name", _m["model_id"]))
    _m.setdefault("role", ", ".join(_m.get("assigned_tasks") or []))
    _m.setdefault("modality", _m.get("category", "LLM"))
    _m.setdefault("optimal_tasks", _m.get("assigned_tasks", []))
    _m.setdefault("audit_verdict", f"{_m.get('status_verdict', 'OPTIMAL')} — {_m.get('audit_note', '')}")



def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _estimate_tokens(byte_count: int) -> int:
    if byte_count <= 0:
        return 0
    return max(1, int(round(byte_count / 4.0)))


class KeySlotState:
    """Per-key sliding-window RPM tracker (40 RPM per NVIDIA key) and failover health state."""

    def __init__(self, provider: str, slot_name: str, max_rpm: int = 40):
        self.provider = provider
        self.slot_name = slot_name
        self.max_rpm = max_rpm
        self.window: deque[float] = deque()
        self.cooldown_until_mono: float = 0.0
        self.cooldown_reason: str = ""
        self.total_calls: int = 0
        self.success_calls: int = 0
        self.error_calls: int = 0
        self.rate_limit_429_count: int = 0
        self.failover_rescues: int = 0
        self.bytes_out: int = 0
        self.bytes_in: int = 0
        self.last_status_code: int | None = None
        self.last_latency_ms: float | None = None
        self.last_used_at: str | None = None
        self.last_error: str = ""

    def prune(self, now_mono: float) -> None:
        while self.window and (now_mono - self.window[0]) >= 60.0:
            self.window.popleft()

    def current_rpm(self, now_mono: float | None = None) -> int:
        now = now_mono if now_mono is not None else time.monotonic()
        self.prune(now)
        return len(self.window)

    def is_cooling_down(self, now_mono: float | None = None) -> bool:
        now = now_mono if now_mono is not None else time.monotonic()
        return now < self.cooldown_until_mono

    def cooldown_remaining_sec(self, now_mono: float | None = None) -> float:
        now = now_mono if now_mono is not None else time.monotonic()
        return max(0.0, round(self.cooldown_until_mono - now, 1))


class TelemetryEngine:
    """Thread-safe in-memory + SQLite persistence engine for API, model, key-pool, and DB telemetry."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._api_events: deque[dict[str, Any]] = deque(maxlen=600)
        self._db_events: deque[dict[str, Any]] = deque(maxlen=600)
        self._key_slots: dict[str, KeySlotState] = {}
        self._job_metrics: dict[str, dict[str, Any]] = {}
        self._sqlite_path: Path | None = None
        self._schema_initialized: set[str] = set()

        for idx in range(1, 5):
            slot = f"NVIDIA_KEY_{idx}"
            self._key_slots[slot] = KeySlotState("nvidia", slot, max_rpm=40)
        for idx in range(1, 4):
            slot = f"TAVILY_KEY_{idx}"
            self._key_slots[slot] = KeySlotState("tavily", slot, max_rpm=60)
        self._key_slots["CHATTERBOX_KEY_1"] = KeySlotState("chatterbox", "CHATTERBOX_KEY_1", max_rpm=60)
        self._key_slots["OPENROUTER_KEY_1"] = KeySlotState("openrouter", "OPENROUTER_KEY_1", max_rpm=60)
        self._key_slots["GEMINI_KEY_1"] = KeySlotState("gemini", "GEMINI_KEY_1", max_rpm=60)

    def bind_sqlite_path(self, sqlite_path: Path) -> None:
        with self._lock:
            self._sqlite_path = Path(sqlite_path)
            self._ensure_tables(self._sqlite_path)

    def _ensure_tables(self, db_path: Path) -> None:
        key = str(db_path)
        if key in self._schema_initialized:
            return
        try:
            db_path.parent.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(str(db_path), timeout=5.0)
            try:
                conn.executescript(TELEMETRY_DDL)
                conn.commit()
                self._schema_initialized.add(key)
            finally:
                conn.close()
        except Exception:
            pass

    def select_nvidia_key_order(self) -> list[tuple[str, str]]:
        """Return ordered (slot_name, api_key) pairs across the 4 NVIDIA key slots, prioritizing non-cooled keys under 38 RPM."""
        configured = settings.ordered_nvidia_key_slots()
        if not configured:
            return []
        now = time.monotonic()
        ready: list[tuple[str, str]] = []
        cooling: list[tuple[float, str, str]] = []
        with self._lock:
            for slot_name, key_val in configured:
                st = self._key_slots.setdefault(slot_name, KeySlotState("nvidia", slot_name, max_rpm=40))
                st.prune(now)
                if not st.is_cooling_down(now) and len(st.window) < 38:
                    ready.append((slot_name, key_val))
                else:
                    cooling.append((st.cooldown_until_mono, slot_name, key_val))
        cooling.sort(key=lambda x: x[0])
        return ready + [(s, k) for _, s, k in cooling]

    def select_tavily_key_order(self) -> list[tuple[str, str]]:
        """Return ordered (slot_name, api_key) pairs across the 3 Tavily key slots."""
        configured = settings.ordered_tavily_key_slots()
        if not configured:
            return []
        now = time.monotonic()
        ready: list[tuple[str, str]] = []
        cooling: list[tuple[float, str, str]] = []
        with self._lock:
            for slot_name, key_val in configured:
                st = self._key_slots.setdefault(slot_name, KeySlotState("tavily", slot_name, max_rpm=60))
                st.prune(now)
                if not st.is_cooling_down(now):
                    ready.append((slot_name, key_val))
                else:
                    cooling.append((st.cooldown_until_mono, slot_name, key_val))
        cooling.sort(key=lambda x: x[0])
        return ready + [(s, k) for _, s, k in cooling]

    def mark_key_cooldown(self, slot_name: str, seconds: float, reason: str) -> None:
        now = time.monotonic()
        with self._lock:
            st = self._key_slots.get(slot_name)
            if st is not None:
                st.cooldown_until_mono = max(st.cooldown_until_mono, now + seconds)
                st.cooldown_reason = redact_secrets(reason)[:160]

    def init_job_tracker(
        self,
        job_id: str,
        *,
        session_id: str | None = None,
        unit_id: str | None = None,
        title: str = "",
        track: str = "",
        run_type: str = "turn0_start",
    ) -> None:
        with self._lock:
            self._job_metrics[job_id] = {
                "job_id": job_id,
                "session_id": session_id,
                "unit_id": unit_id,
                "title": title,
                "track": track,
                "run_type": run_type,
                "status": "running",
                "stage": "queued",
                "stage_label": "Initializing",
                "progress_pct": 5,
                "started_at": _utc_now_iso(),
                "started_mono": time.monotonic(),
                "updated_at": _utc_now_iso(),
                "api_calls": 0,
                "api_bytes_out": 0,
                "api_bytes_in": 0,
                "prompt_tokens_est": 0,
                "completion_tokens_est": 0,
                "sqlite_pages_used": 0,
                "sqlite_rows_read": 0,
                "sqlite_rows_written": 0,
                "sqlite_bytes_in": 0,
                "sqlite_bytes_out": 0,
                "lancedb_chunks_scanned": 0,
                "lancedb_chunks_upserted": 0,
                "lancedb_pages_used": 0,
                "lancedb_bytes_in": 0,
                "lancedb_bytes_out": 0,
                "sections_built": 0,
                "sections_target": 7,
                "words_built": 0,
                "words_target": 3500,
                "exercises_built": 0,
                "models_used": [],
                "cancel_requested": False,
            }

    def update_job_progress(
        self,
        job_id: str,
        *,
        status: str | None = None,
        stage: str | None = None,
        stage_label: str | None = None,
        progress_pct: int | None = None,
        sections_built: int | None = None,
        sections_target: int | None = None,
        words_built: int | None = None,
        words_target: int | None = None,
        exercises_built: int | None = None,
        cancel_requested: bool | None = None,
    ) -> None:
        with self._lock:
            jm = self._job_metrics.get(job_id)
            if jm is None:
                self.init_job_tracker(job_id)
                jm = self._job_metrics[job_id]
            if status is not None:
                jm["status"] = status
            if stage is not None:
                jm["stage"] = stage
            if stage_label is not None:
                jm["stage_label"] = stage_label
            if progress_pct is not None:
                jm["progress_pct"] = max(0, min(100, int(progress_pct)))
            if sections_built is not None:
                jm["sections_built"] = int(sections_built)
            if sections_target is not None:
                jm["sections_target"] = int(sections_target)
            if words_built is not None:
                jm["words_built"] = int(words_built)
            if words_target is not None:
                jm["words_target"] = int(words_target)
            if exercises_built is not None:
                jm["exercises_built"] = int(exercises_built)
            if cancel_requested is not None:
                jm["cancel_requested"] = bool(cancel_requested)
            jm["updated_at"] = _utc_now_iso()

    def record_api_call(
        self,
        *,
        provider: str,
        model_id: str,
        endpoint: str,
        task_type: str = "",
        key_slot: str = "NVIDIA_KEY_1",
        status_code: int = 200,
        ok: bool = True,
        latency_ms: float = 0.0,
        request_payload: Any = None,
        response_payload: Any = None,
        bytes_out: int | None = None,
        bytes_in: int | None = None,
        prompt_tokens_est: int | None = None,
        completion_tokens_est: int | None = None,
        failover_attempt: int = 0,
        error_message: str = "",
        job_id: str | None = None,
        session_id: str | None = None,
    ) -> dict[str, Any]:
        now_iso = _utc_now_iso()
        now_mono = time.monotonic()
        epoch_ms = int(time.time() * 1000)

        req_str = ""
        if request_payload is not None:
            if isinstance(request_payload, (bytes, bytearray)):
                b_out = len(request_payload)
                req_str = f"<binary payload {b_out} bytes>"
            elif isinstance(request_payload, str):
                b_out = len(request_payload.encode("utf-8", errors="ignore"))
                req_str = request_payload
            else:
                try:
                    req_str = json.dumps(request_payload, ensure_ascii=False)
                except Exception:
                    req_str = str(request_payload)
                b_out = len(req_str.encode("utf-8", errors="ignore"))
        else:
            b_out = 0

        resp_str = ""
        if response_payload is not None:
            if isinstance(response_payload, (bytes, bytearray)):
                b_in = len(response_payload)
                resp_str = f"<binary response {b_in} bytes>"
            elif isinstance(response_payload, str):
                b_in = len(response_payload.encode("utf-8", errors="ignore"))
                resp_str = response_payload
            else:
                try:
                    resp_str = json.dumps(response_payload, ensure_ascii=False)
                except Exception:
                    resp_str = str(response_payload)
                b_in = len(resp_str.encode("utf-8", errors="ignore"))
        else:
            b_in = 0

        eff_bytes_out = int(bytes_out if bytes_out is not None else b_out)
        eff_bytes_in = int(bytes_in if bytes_in is not None else b_in)

        p_tok = prompt_tokens_est
        c_tok = completion_tokens_est
        if isinstance(response_payload, dict) and isinstance(response_payload.get("usage"), dict):
            usage = response_payload["usage"]
            if p_tok is None and isinstance(usage.get("prompt_tokens"), int):
                p_tok = int(usage["prompt_tokens"])
            if c_tok is None and isinstance(usage.get("completion_tokens"), int):
                c_tok = int(usage["completion_tokens"])

        eff_p_tok = int(p_tok if p_tok is not None else _estimate_tokens(eff_bytes_out))
        eff_c_tok = int(c_tok if c_tok is not None else _estimate_tokens(eff_bytes_in))

        eff_job_id = job_id or current_job_id_var.get()
        eff_session_id = session_id or current_session_id_var.get()

        req_preview = redact_secrets(req_str)[:420]
        resp_preview = redact_secrets(resp_str)[:420]
        clean_err = redact_secrets(error_message)[:260]

        event = {
            "event_id": f"api_{uuid.uuid4().hex[:12]}",
            "timestamp": now_iso,
            "epoch_ms": epoch_ms,
            "provider": provider,
            "model_id": model_id,
            "task_type": task_type or "inference",
            "endpoint": endpoint,
            "key_slot": key_slot,
            "status_code": int(status_code),
            "ok": bool(ok),
            "latency_ms": round(float(latency_ms), 2),
            "bytes_out": eff_bytes_out,
            "bytes_in": eff_bytes_in,
            "prompt_tokens_est": eff_p_tok,
            "completion_tokens_est": eff_c_tok,
            "failover_attempt": int(failover_attempt),
            "job_id": eff_job_id,
            "session_id": eff_session_id,
            "request_preview": req_preview,
            "response_preview": resp_preview,
            "error_message": clean_err,
        }

        with self._lock:
            self._api_events.appendleft(event)
            st = self._key_slots.setdefault(
                key_slot, KeySlotState(provider, key_slot, max_rpm=40 if provider == "nvidia" else 60)
            )
            st.prune(now_mono)
            st.window.append(now_mono)
            st.total_calls += 1
            st.bytes_out += eff_bytes_out
            st.bytes_in += eff_bytes_in
            st.last_status_code = int(status_code)
            st.last_latency_ms = round(float(latency_ms), 2)
            st.last_used_at = now_iso
            if ok:
                st.success_calls += 1
                if failover_attempt > 0:
                    st.failover_rescues += 1
            else:
                st.error_calls += 1
                st.last_error = clean_err or f"HTTP {status_code}"
                if int(status_code) == 429:
                    st.rate_limit_429_count += 1
                    st.cooldown_until_mono = max(st.cooldown_until_mono, now_mono + 60.0)
                    st.cooldown_reason = "HTTP 429 Rate Limit (60s cooldown)"
                elif int(status_code) in (401, 403):
                    st.cooldown_until_mono = max(st.cooldown_until_mono, now_mono + 300.0)
                    st.cooldown_reason = f"HTTP {status_code} Auth Error (300s cooldown)"
                elif int(status_code) >= 500 or int(status_code) == 0:
                    st.cooldown_until_mono = max(st.cooldown_until_mono, now_mono + 25.0)
                    st.cooldown_reason = f"Transient {status_code or 'timeout'} (25s cooldown)"

            if eff_job_id and eff_job_id in self._job_metrics:
                jm = self._job_metrics[eff_job_id]
                jm["api_calls"] += 1
                jm["api_bytes_out"] += eff_bytes_out
                jm["api_bytes_in"] += eff_bytes_in
                jm["prompt_tokens_est"] += eff_p_tok
                jm["completion_tokens_est"] += eff_c_tok
                if model_id not in jm["models_used"]:
                    jm["models_used"].append(model_id)
                jm["updated_at"] = now_iso

            db_path = self._sqlite_path

        if db_path is not None:
            self._persist_api_event_sync(db_path, event)

        return event

    def record_db_io(
        self,
        *,
        db_engine: Literal["sqlite", "lancedb"],
        operation: str,
        table_name: str,
        bytes_in: int = 0,
        bytes_out: int = 0,
        rows_read: int = 0,
        rows_written: int = 0,
        pages_used: int | None = None,
        latency_ms: float = 0.0,
        detail: str = "",
        job_id: str | None = None,
        session_id: str | None = None,
    ) -> dict[str, Any]:
        now_iso = _utc_now_iso()
        epoch_ms = int(time.time() * 1000)
        eff_bytes_in = max(0, int(bytes_in))
        eff_bytes_out = max(0, int(bytes_out))
        eff_rows_read = max(0, int(rows_read))
        eff_rows_written = max(0, int(rows_written))

        if pages_used is not None:
            eff_pages = max(
                1 if (eff_bytes_in + eff_bytes_out + eff_rows_read + eff_rows_written) > 0 else 0,
                int(pages_used),
            )
        elif db_engine == "sqlite":
            eff_pages = (
                max(1, int(math.ceil((eff_bytes_in + eff_bytes_out) / 4096.0)))
                if (eff_bytes_in + eff_bytes_out) > 0
                else max(1, eff_rows_read + eff_rows_written)
            )
        else:
            eff_pages = max(
                eff_rows_read + eff_rows_written,
                int(math.ceil((eff_bytes_in + eff_bytes_out) / 8192.0)),
            )

        eff_job_id = job_id or current_job_id_var.get()
        eff_session_id = session_id or current_session_id_var.get()

        event = {
            "event_id": f"db_{uuid.uuid4().hex[:12]}",
            "timestamp": now_iso,
            "epoch_ms": epoch_ms,
            "db_engine": db_engine,
            "operation": operation,
            "table_name": table_name,
            "bytes_in": eff_bytes_in,
            "bytes_out": eff_bytes_out,
            "rows_read": eff_rows_read,
            "rows_written": eff_rows_written,
            "pages_used": eff_pages,
            "latency_ms": round(float(latency_ms), 2),
            "job_id": eff_job_id,
            "session_id": eff_session_id,
            "detail": redact_secrets(detail)[:260],
        }

        with self._lock:
            self._db_events.appendleft(event)
            if eff_job_id and eff_job_id in self._job_metrics:
                jm = self._job_metrics[eff_job_id]
                if db_engine == "sqlite":
                    jm["sqlite_pages_used"] += eff_pages
                    jm["sqlite_rows_read"] += eff_rows_read
                    jm["sqlite_rows_written"] += eff_rows_written
                    jm["sqlite_bytes_in"] += eff_bytes_in
                    jm["sqlite_bytes_out"] += eff_bytes_out
                else:
                    jm["lancedb_pages_used"] += eff_pages
                    jm["lancedb_chunks_scanned"] += eff_rows_read
                    jm["lancedb_chunks_upserted"] += eff_rows_written
                    jm["lancedb_bytes_in"] += eff_bytes_in
                    jm["lancedb_bytes_out"] += eff_bytes_out
                jm["updated_at"] = now_iso
            db_path = self._sqlite_path

        if db_path is not None:
            self._persist_db_event_sync(db_path, event)

        return event

    def _persist_api_event_sync(self, db_path: Path, ev: dict[str, Any]) -> None:
        try:
            self._ensure_tables(db_path)
            conn = sqlite3.connect(str(db_path), timeout=3.0)
            try:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO api_telemetry_events (
                      event_id, timestamp, epoch_ms, provider, model_id, task_type, endpoint,
                      key_slot, status_code, ok, latency_ms, bytes_out, bytes_in,
                      prompt_tokens_est, completion_tokens_est, failover_attempt,
                      job_id, session_id, request_preview, response_preview, error_message
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ev["event_id"],
                        ev["timestamp"],
                        ev["epoch_ms"],
                        ev["provider"],
                        ev["model_id"],
                        ev["task_type"],
                        ev["endpoint"],
                        ev["key_slot"],
                        ev["status_code"],
                        1 if ev["ok"] else 0,
                        ev["latency_ms"],
                        ev["bytes_out"],
                        ev["bytes_in"],
                        ev["prompt_tokens_est"],
                        ev["completion_tokens_est"],
                        ev["failover_attempt"],
                        ev["job_id"],
                        ev["session_id"],
                        ev["request_preview"],
                        ev["response_preview"],
                        ev["error_message"],
                    ),
                )
                conn.commit()
            finally:
                conn.close()
        except Exception:
            pass

    def _persist_db_event_sync(self, db_path: Path, ev: dict[str, Any]) -> None:
        try:
            self._ensure_tables(db_path)
            conn = sqlite3.connect(str(db_path), timeout=3.0)
            try:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO db_telemetry_events (
                      event_id, timestamp, epoch_ms, db_engine, operation, table_name,
                      bytes_in, bytes_out, rows_read, rows_written, pages_used,
                      latency_ms, job_id, session_id, detail
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ev["event_id"],
                        ev["timestamp"],
                        ev["epoch_ms"],
                        ev["db_engine"],
                        ev["operation"],
                        ev["table_name"],
                        ev["bytes_in"],
                        ev["bytes_out"],
                        ev["rows_read"],
                        ev["rows_written"],
                        ev["pages_used"],
                        ev["latency_ms"],
                        ev["job_id"],
                        ev["session_id"],
                        ev["detail"],
                    ),
                )
                conn.commit()
            finally:
                conn.close()
        except Exception:
            pass

    def get_key_pool_status(self) -> list[dict[str, Any]]:
        now = time.monotonic()
        nv_map = dict(settings.ordered_nvidia_key_slots())
        tv_map = dict(settings.ordered_tavily_key_slots())
        cb_key = (settings.chatterbox_api_key or "").strip()
        or_key = (settings.openrouter_api_key or "").strip()
        gm_key = (settings.gemini_api_key or "").strip()

        slot_configs = [
            ("NVIDIA_KEY_1", "nvidia", nv_map.get("NVIDIA_KEY_1", ""), 40, "Primary NVIDIA NIM Key (40 RPM)"),
            ("NVIDIA_KEY_2", "nvidia", nv_map.get("NVIDIA_KEY_2", ""), 40, "Fallback NVIDIA Key #2 (40 RPM)"),
            ("NVIDIA_KEY_3", "nvidia", nv_map.get("NVIDIA_KEY_3", ""), 40, "Fallback NVIDIA Key #3 (40 RPM)"),
            ("NVIDIA_KEY_4", "nvidia", nv_map.get("NVIDIA_KEY_4", ""), 40, "Fallback NVIDIA Key #4 (40 RPM)"),
            ("TAVILY_KEY_1", "tavily", tv_map.get("TAVILY_KEY_1", ""), 60, "Primary Tavily Search Key"),
            ("TAVILY_KEY_2", "tavily", tv_map.get("TAVILY_KEY_2", ""), 60, "Fallback Tavily Key #2"),
            ("TAVILY_KEY_3", "tavily", tv_map.get("TAVILY_KEY_3", ""), 60, "Fallback Tavily Key #3"),
            ("CHATTERBOX_KEY_1", "chatterbox", cb_key, 60, "Chatterbox Expressive Voice TTS Key"),
            ("OPENROUTER_KEY_1", "openrouter", or_key, 60, "OpenRouter Cloud Fallback Key"),
            ("GEMINI_KEY_1", "gemini", gm_key, 60, "Gemini Cloud Fallback Key"),
        ]

        out: list[dict[str, Any]] = []
        with self._lock:
            for slot_name, provider, raw_secret, max_rpm, label in slot_configs:
                st = self._key_slots.setdefault(slot_name, KeySlotState(provider, slot_name, max_rpm=max_rpm))
                cur_rpm = st.current_rpm(now)
                cooling = st.is_cooling_down(now)
                out.append(
                    {
                        "slot_name": slot_name,
                        "slot": slot_name,
                        "env_key": slot_name,
                        "provider": provider,
                        "label": label,
                        "configured": bool(raw_secret),
                        "masked_preview": mask_secret(raw_secret) if raw_secret else "",
                        "max_rpm": max_rpm,
                        "rpm_limit": max_rpm,
                        "current_rpm": cur_rpm,
                        "rpm_used_last_60s": cur_rpm,
                        "in_cooldown": cooling,
                        "utilization_pct": round((cur_rpm / max(1, max_rpm)) * 100.0, 1),
                        "status": (
                            "unconfigured"
                            if not raw_secret
                            else ("cooldown" if cooling else ("active" if st.total_calls > 0 else "standby"))
                        ),
                        "cooldown_remaining_sec": st.cooldown_remaining_sec(now) if cooling else 0.0,
                        "cooldown_reason": st.cooldown_reason if cooling else "",
                        "total_calls": st.total_calls,
                        "success_calls": st.success_calls,
                        "error_calls": st.error_calls,
                        "rate_limit_429_count": st.rate_limit_429_count,
                        "failover_rescues": st.failover_rescues,
                        "bytes_out": st.bytes_out,
                        "bytes_in": st.bytes_in,
                        "last_status_code": st.last_status_code,
                        "last_latency_ms": st.last_latency_ms,
                        "last_used_at": st.last_used_at,
                        "last_error": st.last_error,
                    }
                )
        return out

    def get_job_metrics(self, job_id: str) -> dict[str, Any] | None:
        with self._lock:
            jm = self._job_metrics.get(job_id)
            if not jm:
                return None
            out = dict(jm)
            out["elapsed_sec"] = round(
                max(0.0, time.monotonic() - float(jm.get("started_mono") or time.monotonic())), 1
            )
            out.pop("started_mono", None)
            return out

    def list_active_and_recent_jobs(self, store: Any = None) -> list[dict[str, Any]]:
        now_mono = time.monotonic()
        with self._lock:
            tracked = {jid: dict(jm) for jid, jm in self._job_metrics.items()}

        if store is not None:
            try:
                with store.read_conn() as conn:
                    rows = conn.execute(
                        """
                        SELECT j.job_id, j.session_id, j.run_type, j.status, j.checkpoint_stage,
                               j.error_code, j.result_summary_json, j.created_at, j.updated_at,
                               s.title, s.unit_id, s.state_json
                        FROM jobs j
                        LEFT JOIN sessions s ON s.session_id = j.session_id
                        ORDER BY j.updated_at DESC
                        LIMIT 15
                        """
                    ).fetchall()
                    for r in rows:
                        jid = str(r["job_id"])
                        stage = str(r["checkpoint_stage"] or "queued")
                        status = str(r["status"] or "queued")
                        track = "conundrum_spar"
                        if r["state_json"]:
                            try:
                                st_obj = json.loads(r["state_json"])
                                track = str(st_obj.get("track") or "conundrum_spar")
                            except Exception:
                                pass
                        stage_pct_map = {
                            "queued": 8,
                            "research": 28,
                            "assembling": 52,
                            "synthesizing": 78,
                            "quality_gate": 88,
                            "unsealing": 35,
                            "auditing": 70,
                            "done": 100,
                        }
                        pct = 100 if status == "succeeded" else stage_pct_map.get(stage, 40)
                        if jid not in tracked:
                            tracked[jid] = {
                                "job_id": jid,
                                "session_id": r["session_id"],
                                "unit_id": r["unit_id"],
                                "title": r["title"] or r["unit_id"] or r["run_type"],
                                "track": track,
                                "run_type": r["run_type"],
                                "status": status,
                                "stage": stage,
                                "stage_label": stage.replace("_", " ").title(),
                                "progress_pct": pct,
                                "started_at": r["created_at"],
                                "updated_at": r["updated_at"],
                                "elapsed_sec": 0.0,
                                "api_calls": 0,
                                "api_bytes_out": 0,
                                "api_bytes_in": 0,
                                "prompt_tokens_est": 0,
                                "completion_tokens_est": 0,
                                "sqlite_pages_used": 0,
                                "sqlite_rows_read": 0,
                                "sqlite_rows_written": 0,
                                "sqlite_bytes_in": 0,
                                "sqlite_bytes_out": 0,
                                "lancedb_chunks_scanned": 0,
                                "lancedb_chunks_upserted": 0,
                                "lancedb_pages_used": 0,
                                "lancedb_bytes_in": 0,
                                "lancedb_bytes_out": 0,
                                "sections_built": 7 if status == "succeeded" else (4 if stage == "synthesizing" else 1),
                                "sections_target": 7,
                                "words_built": 0,
                                "words_target": 3500,
                                "exercises_built": 0,
                                "models_used": [],
                                "cancel_requested": status == "interrupted",
                            }
                        else:
                            tracked[jid]["status"] = status
                            tracked[jid]["stage"] = stage
                            if status == "succeeded":
                                tracked[jid]["progress_pct"] = 100
                            elif tracked[jid].get("progress_pct", 0) < pct:
                                tracked[jid]["progress_pct"] = pct
                            if r["title"] and not tracked[jid].get("title"):
                                tracked[jid]["title"] = r["title"]
            except Exception:
                pass

        out: list[dict[str, Any]] = []
        for _, jm in tracked.items():
            item = dict(jm)
            item.setdefault("sqlite_pages_read", int(item.get("sqlite_pages_used") or 0))
            item.setdefault("sqlite_pages_written", int(item.get("sqlite_rows_written") or 0))
            item.setdefault("lancedb_rows_written", int(item.get("lancedb_chunks_upserted") or 0))
            item.setdefault("api_calls_count", int(item.get("api_calls") or 0))
            item.setdefault("bytes_out", int(item.get("api_bytes_out") or 0))
            item.setdefault("bytes_in", int(item.get("api_bytes_in") or 0))
            if "started_mono" in item:
                if item.get("status") in ("running", "queued"):
                    item["elapsed_sec"] = round(max(0.0, now_mono - float(item["started_mono"])), 1)
                else:
                    item["elapsed_sec"] = round(
                        max(0.0, float(item.get("elapsed_sec") or (now_mono - float(item["started_mono"])))),
                        1,
                    )
                item.pop("started_mono", None)
            out.append(item)

        running = [x for x in out if x.get("status") in ("running", "queued")]
        finished = sorted(
            [x for x in out if x.get("status") not in ("running", "queued")],
            key=lambda x: str(x.get("updated_at") or ""),
            reverse=True,
        )
        return (running + finished)[:15]

    def get_overview(self, store: Any = None, rag: Any = None) -> dict[str, Any]:
        """Compute full telemetry dashboard snapshot: API bytes in/out, per-model breakdown, DB page/byte I/O, key pool, and active jobs."""
        with self._lock:
            api_events = list(self._api_events)
            db_events = list(self._db_events)
            db_path = self._sqlite_path

        # Hydrate from SQLite if memory ring buffer is empty after restart
        if not api_events and db_path and db_path.is_file():
            try:
                self._ensure_tables(db_path)
                conn = sqlite3.connect(str(db_path), timeout=3.0)
                conn.row_factory = sqlite3.Row
                try:
                    rows = conn.execute(
                        "SELECT * FROM api_telemetry_events ORDER BY epoch_ms DESC LIMIT 250"
                    ).fetchall()
                    api_events = [dict(r) for r in rows]
                    for ev in api_events:
                        ev["ok"] = bool(ev.get("ok"))
                finally:
                    conn.close()
            except Exception:
                pass

        if not db_events and db_path and db_path.is_file():
            try:
                self._ensure_tables(db_path)
                conn = sqlite3.connect(str(db_path), timeout=3.0)
                conn.row_factory = sqlite3.Row
                try:
                    rows = conn.execute(
                        "SELECT * FROM db_telemetry_events ORDER BY epoch_ms DESC LIMIT 250"
                    ).fetchall()
                    db_events = [dict(r) for r in rows]
                finally:
                    conn.close()
            except Exception:
                pass

        total_api_calls = len(api_events)
        total_api_bytes_out = sum(int(e.get("bytes_out") or 0) for e in api_events)
        total_api_bytes_in = sum(int(e.get("bytes_in") or 0) for e in api_events)
        total_prompt_tokens = sum(int(e.get("prompt_tokens_est") or 0) for e in api_events)
        total_completion_tokens = sum(int(e.get("completion_tokens_est") or 0) for e in api_events)
        total_failovers = sum(1 for e in api_events if int(e.get("failover_attempt") or 0) > 0)
        total_api_errors = sum(1 for e in api_events if not e.get("ok"))
        avg_api_latency = (
            round(sum(float(e.get("latency_ms") or 0.0) for e in api_events) / total_api_calls, 1)
            if total_api_calls > 0
            else 0.0
        )

        # Per-model breakdown across all 8 NVIDIA models + Tavily + Chatterbox
        by_model_map: dict[str, dict[str, Any]] = {}
        for item in MODEL_AUDIT_MATRIX:
            mid = item["model_id"]
            by_model_map[mid] = {
                "model_id": mid,
                "short_name": item["short_name"],
                "provider": "nvidia",
                "category": item["category"],
                "active_params": item["active_params"],
                "assigned_tasks": item["assigned_tasks"],
                "status_verdict": item["status_verdict"],
                "audit_note": item["audit_note"],
                "calls": 0,
                "success_calls": 0,
                "error_calls": 0,
                "failover_calls": 0,
                "bytes_out": 0,
                "bytes_in": 0,
                "prompt_tokens_est": 0,
                "completion_tokens_est": 0,
                "avg_latency_ms": 0.0,
                "p95_latency_ms": 0.0,
                "_latencies": [],
            }

        for extra_id, extra_name, extra_prov, extra_cat in (
            ("tavily/search", "Tavily Open-Web & Academic Search", "tavily", "Live Web & Citation Discovery"),
            ("chatterbox/tts-expressive", "Chatterbox Expressive Voice TTS", "chatterbox", "Track 5 Expressive Voice Synthesis"),
        ):
            by_model_map[extra_id] = {
                "model_id": extra_id,
                "short_name": extra_name,
                "provider": extra_prov,
                "category": extra_cat,
                "active_params": "External REST API",
                "assigned_tasks": ["Live Research Discovery" if extra_prov == "tavily" else "Track 5 Counterpart Voice Synthesis"],
                "status_verdict": "OPTIMAL — Multi-Key Failover Enabled" if extra_prov == "tavily" else "OPTIMAL — Expressive TTS + WebSpeech Fallback",
                "audit_note": "3-key automatic rotation on HTTP 429/432/5xx." if extra_prov == "tavily" else "Synthesizes counterpart vocal tone tags in Track 5.",
                "calls": 0,
                "success_calls": 0,
                "error_calls": 0,
                "failover_calls": 0,
                "bytes_out": 0,
                "bytes_in": 0,
                "prompt_tokens_est": 0,
                "completion_tokens_est": 0,
                "avg_latency_ms": 0.0,
                "p95_latency_ms": 0.0,
                "_latencies": [],
            }

        for ev in api_events:
            mid = str(ev.get("model_id") or "unknown")
            if mid not in by_model_map:
                by_model_map[mid] = {
                    "model_id": mid,
                    "short_name": mid.split("/")[-1],
                    "provider": str(ev.get("provider") or "nvidia"),
                    "category": "Dynamic Endpoint",
                    "active_params": "N/A",
                    "assigned_tasks": [str(ev.get("task_type") or "inference")],
                    "status_verdict": "ACTIVE",
                    "audit_note": "Observed runtime endpoint.",
                    "calls": 0,
                    "success_calls": 0,
                    "error_calls": 0,
                    "failover_calls": 0,
                    "bytes_out": 0,
                    "bytes_in": 0,
                    "prompt_tokens_est": 0,
                    "completion_tokens_est": 0,
                    "avg_latency_ms": 0.0,
                    "p95_latency_ms": 0.0,
                    "_latencies": [],
                }
            m_entry = by_model_map[mid]
            m_entry["calls"] += 1
            if ev.get("ok"):
                m_entry["success_calls"] += 1
            else:
                m_entry["error_calls"] += 1
            if int(ev.get("failover_attempt") or 0) > 0:
                m_entry["failover_calls"] += 1
            m_entry["bytes_out"] += int(ev.get("bytes_out") or 0)
            m_entry["bytes_in"] += int(ev.get("bytes_in") or 0)
            m_entry["prompt_tokens_est"] += int(ev.get("prompt_tokens_est") or 0)
            m_entry["completion_tokens_est"] += int(ev.get("completion_tokens_est") or 0)
            m_entry["_latencies"].append(float(ev.get("latency_ms") or 0.0))

        models_breakdown: list[dict[str, Any]] = []
        for mid, m_entry in by_model_map.items():
            lats = sorted(m_entry.pop("_latencies", []))
            if lats:
                m_entry["avg_latency_ms"] = round(sum(lats) / len(lats), 1)
                p95_idx = min(len(lats) - 1, int(math.floor(0.95 * len(lats))))
                m_entry["p95_latency_ms"] = round(lats[p95_idx], 1)
            m_entry.setdefault("key", m_entry.get("short_name", mid))
            m_entry.setdefault("role", ", ".join(m_entry.get("assigned_tasks") or []))
            m_entry.setdefault("modality", m_entry.get("category", "LLM"))
            m_entry.setdefault("optimal_tasks", m_entry.get("assigned_tasks", []))
            m_entry.setdefault("audit_verdict", f"{m_entry.get('status_verdict', 'OPTIMAL')} — {m_entry.get('audit_note', '')}")
            models_breakdown.append(m_entry)

        # Database physical stats + I/O telemetry
        sqlite_events = [e for e in db_events if e.get("db_engine") == "sqlite"]
        lancedb_events = [e for e in db_events if e.get("db_engine") == "lancedb"]

        sqlite_physical = {
            "page_size_bytes": 4096,
            "total_pages": 0,
            "freelist_pages": 0,
            "file_size_bytes": 0,
            "wal_size_bytes": 0,
            "table_counts": {},
        }
        if store is not None and hasattr(store, "sqlite_path") and Path(store.sqlite_path).is_file():
            sp = Path(store.sqlite_path)
            try:
                sqlite_physical["file_size_bytes"] = sp.stat().st_size
                wal_p = Path(f"{sp}-wal")
                if wal_p.is_file():
                    sqlite_physical["wal_size_bytes"] = wal_p.stat().st_size
                with store.read_conn() as conn:
                    ps = conn.execute("PRAGMA page_size").fetchone()
                    pc = conn.execute("PRAGMA page_count").fetchone()
                    fc = conn.execute("PRAGMA freelist_count").fetchone()
                    if ps:
                        sqlite_physical["page_size_bytes"] = int(ps[0] or 4096)
                    if pc:
                        sqlite_physical["total_pages"] = int(pc[0] or 0)
                    if fc:
                        sqlite_physical["freelist_pages"] = int(fc[0] or 0)
                    for tbl in (
                        "curriculum_units",
                        "study_packs",
                        "sessions",
                        "turn_logs",
                        "puzzle_armory",
                        "case_sessions",
                        "written_comm_sessions",
                        "answer_attempts",
                        "artifact_cache",
                    ):
                        try:
                            c_row = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()
                            sqlite_physical["table_counts"][tbl] = int(c_row[0] or 0) if c_row else 0
                        except Exception:
                            pass
                    for opt_tbl in ("books", "pages", "parent_sections", "toc_nodes"):
                        try:
                            c_row = conn.execute(f"SELECT COUNT(*) FROM {opt_tbl}").fetchone()
                            sqlite_physical["table_counts"][opt_tbl] = int(c_row[0] or 0) if c_row else 0
                        except Exception:
                            pass
            except Exception:
                pass

        lancedb_physical = {
            "books_table": getattr(rag, "books_table_name", "retrieval_units") if rag else "retrieval_units",
            "books_chunks": int(rag.count_books_rows()) if rag and hasattr(rag, "count_books_rows") else 0,
            "live_research_chunks": int(rag.count_live_rows()) if rag and hasattr(rag, "count_live_rows") else 0,
            "vector_dimensions": int(getattr(rag, "embed_dim", 1024)) if rag else 1024,
            "total_dir_size_bytes": 0,
        }
        if rag is not None and hasattr(rag, "lancedb_dir") and Path(rag.lancedb_dir).is_dir():
            try:
                lancedb_physical["total_dir_size_bytes"] = sum(
                    f.stat().st_size for f in Path(rag.lancedb_dir).rglob("*") if f.is_file()
                )
            except Exception:
                pass

        database_summary = {
            "sqlite": {
                "operations": len(sqlite_events),
                "bytes_in": sum(int(e.get("bytes_in") or 0) for e in sqlite_events),
                "bytes_out": sum(int(e.get("bytes_out") or 0) for e in sqlite_events),
                "rows_read": sum(int(e.get("rows_read") or 0) for e in sqlite_events),
                "rows_written": sum(int(e.get("rows_written") or 0) for e in sqlite_events),
                "pages_accessed": sum(int(e.get("pages_used") or 0) for e in sqlite_events),
                "avg_latency_ms": (
                    round(sum(float(e.get("latency_ms") or 0.0) for e in sqlite_events) / len(sqlite_events), 2)
                    if sqlite_events
                    else 0.0
                ),
                "physical": sqlite_physical,
            },
            "lancedb": {
                "operations": len(lancedb_events),
                "bytes_in": sum(int(e.get("bytes_in") or 0) for e in lancedb_events),
                "bytes_out": sum(int(e.get("bytes_out") or 0) for e in lancedb_events),
                "chunks_scanned": sum(int(e.get("rows_read") or 0) for e in lancedb_events),
                "chunks_upserted": sum(int(e.get("rows_written") or 0) for e in lancedb_events),
                "vector_pages_used": sum(int(e.get("pages_used") or 0) for e in lancedb_events),
                "avg_latency_ms": (
                    round(sum(float(e.get("latency_ms") or 0.0) for e in lancedb_events) / len(lancedb_events), 2)
                    if lancedb_events
                    else 0.0
                ),
                "physical": lancedb_physical,
            },
        }

        # Build time-series chart series (last 20 events chronological)
        recent_api_chrono = list(reversed(api_events[:24]))
        traffic_series = [
            {
                "index": idx + 1,
                "timestamp": ev["timestamp"][11:19] if len(str(ev.get("timestamp", ""))) >= 19 else str(idx + 1),
                "model_short": str(ev.get("model_id") or "").split("/")[-1],
                "bytes_out": int(ev.get("bytes_out") or 0),
                "bytes_in": int(ev.get("bytes_in") or 0),
                "latency_ms": float(ev.get("latency_ms") or 0.0),
                "key_slot": str(ev.get("key_slot") or ""),
                "ok": bool(ev.get("ok")),
            }
            for idx, ev in enumerate(recent_api_chrono)
        ]

        recent_db_chrono = list(reversed(db_events[:24]))
        db_series = [
            {
                "index": idx + 1,
                "timestamp": ev["timestamp"][11:19] if len(str(ev.get("timestamp", ""))) >= 19 else str(idx + 1),
                "db_engine": ev.get("db_engine"),
                "operation": ev.get("operation"),
                "table_name": ev.get("table_name"),
                "bytes_in": int(ev.get("bytes_in") or 0),
                "bytes_out": int(ev.get("bytes_out") or 0),
                "pages_used": int(ev.get("pages_used") or 0),
                "latency_ms": float(ev.get("latency_ms") or 0.0),
            }
            for idx, ev in enumerate(recent_db_chrono)
        ]

        slots_list = self.get_key_pool_status()
        nv_conf = sum(1 for s in slots_list if s.get("provider") == "nvidia" and s.get("configured"))
        tv_conf = sum(1 for s in slots_list if s.get("provider") == "tavily" and s.get("configured"))
        cb_conf = any(s.get("provider") == "chatterbox" and s.get("configured") for s in slots_list)
        for ev in api_events[:60]:
            ev.setdefault("fallback_attempt", int(ev.get("failover_attempt") or 0))
        for db_ev in db_events[:60]:
            db_ev.setdefault("pages_touched", int(db_ev.get("pages_used") or 0))

        used_sq_pages = max(0, int(sqlite_physical["total_pages"]) - int(sqlite_physical["freelist_pages"]))
        sp_str = str(getattr(store, "sqlite_path", "catalog.sqlite")) if store else "catalog.sqlite"
        ldb_str = str(getattr(rag, "lancedb_dir", "library.lancedb")) if rag else "library.lancedb"
        est_vec_pages = max(1, (int(lancedb_physical["books_chunks"]) + int(lancedb_physical["live_research_chunks"])) // 16) if (int(lancedb_physical["books_chunks"]) + int(lancedb_physical["live_research_chunks"])) > 0 else 0

        return {
            "generated_at": _utc_now_iso(),
            "totals": {
                "api_calls": total_api_calls,
                "api_bytes_out": total_api_bytes_out,
                "api_bytes_in": total_api_bytes_in,
                "prompt_tokens_est": total_prompt_tokens,
                "completion_tokens_est": total_completion_tokens,
                "total_tokens_est": total_prompt_tokens + total_completion_tokens,
                "failover_switches": total_failovers,
                "api_errors": total_api_errors,
                "avg_api_latency_ms": avg_api_latency,
                "db_operations": len(db_events),
                "db_bytes_in": database_summary["sqlite"]["bytes_in"] + database_summary["lancedb"]["bytes_in"],
                "db_bytes_out": database_summary["sqlite"]["bytes_out"] + database_summary["lancedb"]["bytes_out"],
                "sqlite_pages_accessed": database_summary["sqlite"]["pages_accessed"],
                "lancedb_pages_accessed": database_summary["lancedb"]["vector_pages_used"],
            },
            "api_totals": {
                "total_calls": total_api_calls,
                "success_calls": max(0, total_api_calls - total_api_errors),
                "error_calls": total_api_errors,
                "total_bytes_out": total_api_bytes_out,
                "total_bytes_in": total_api_bytes_in,
                "total_prompt_tokens": total_prompt_tokens,
                "total_completion_tokens": total_completion_tokens,
                "avg_latency_ms": avg_api_latency,
            },
            "db_totals": [
                {
                    "db_engine": "sqlite",
                    "total_ops": database_summary["sqlite"]["operations"],
                    "total_rows_read": database_summary["sqlite"]["rows_read"],
                    "total_rows_written": database_summary["sqlite"]["rows_written"],
                    "total_bytes_in": database_summary["sqlite"]["bytes_in"],
                    "total_bytes_out": database_summary["sqlite"]["bytes_out"],
                    "total_pages_touched": database_summary["sqlite"]["pages_accessed"],
                    "avg_latency_ms": database_summary["sqlite"]["avg_latency_ms"],
                },
                {
                    "db_engine": "lancedb",
                    "total_ops": database_summary["lancedb"]["operations"],
                    "total_rows_read": database_summary["lancedb"]["chunks_scanned"],
                    "total_rows_written": database_summary["lancedb"]["chunks_upserted"],
                    "total_bytes_in": database_summary["lancedb"]["bytes_in"],
                    "total_bytes_out": database_summary["lancedb"]["bytes_out"],
                    "total_pages_touched": database_summary["lancedb"]["vector_pages_used"],
                    "avg_latency_ms": database_summary["lancedb"]["avg_latency_ms"],
                },
            ],
            "key_pool": {
                "nvidia_total_rpm_capacity": max(40, nv_conf * 40),
                "nvidia_configured_keys": nv_conf,
                "tavily_configured_keys": tv_conf,
                "chatterbox_configured": cb_conf,
                "slots": slots_list,
            },
            "key_pool_slots": slots_list,
            "models": models_breakdown,
            "model_breakdown": models_breakdown,
            "databases": database_summary,
            "database_page_stats": {
                "sqlite": {
                    "catalog_sqlite": {
                        "path": sp_str,
                        "exists": sqlite_physical["file_size_bytes"] > 0,
                        "size_bytes": sqlite_physical["file_size_bytes"],
                        "page_size": sqlite_physical["page_size_bytes"],
                        "page_count": sqlite_physical["total_pages"],
                        "freelist_count": sqlite_physical["freelist_pages"],
                        "used_pages": used_sq_pages,
                        "tables": sqlite_physical["table_counts"],
                    }
                },
                "lancedb": {
                    "path": ldb_str,
                    "exists": lancedb_physical["total_dir_size_bytes"] > 0 or lancedb_physical["books_chunks"] > 0,
                    "size_bytes": lancedb_physical["total_dir_size_bytes"],
                    "tables": {
                        str(lancedb_physical["books_table"]): lancedb_physical["books_chunks"],
                        "live_research_chunks": lancedb_physical["live_research_chunks"],
                    },
                    "estimated_vector_pages": est_vec_pages,
                },
            },
            "active_jobs": self.list_active_and_recent_jobs(store=store),
            "traffic_series": traffic_series,
            "db_series": db_series,
            "recent_api_events": api_events[:60],
            "recent_db_events": db_events[:60],
        }


telemetry = TelemetryEngine()
