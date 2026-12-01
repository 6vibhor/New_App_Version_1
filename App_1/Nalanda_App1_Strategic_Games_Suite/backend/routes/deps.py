"""Shared FastAPI dependencies, StudioContext, sanitized error envelope, and compatibility helpers."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import secrets
import sys
import time
from collections.abc import Coroutine
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import psutil
except ImportError:
    psutil = None  # type: ignore[assignment]
from fastapi import Request
from fastapi.responses import JSONResponse

from backend.config import redact_secrets
from backend.import_curriculum import classify_unit_track
from backend.nemotron_control_plane.cold_grader import ColdGradingFSM
from backend.nemotron_control_plane.router import ModelRouter
from backend.nemotron_control_plane.storage import StateStore
from backend.rag_store import BookRAGStore

_logger = logging.getLogger(__name__)


def sanitized_error(status_code: int, error_code: str, message: str) -> JSONResponse:
    req_id = f"req_{secrets.token_hex(4)}"
    return JSONResponse(
        status_code=status_code,
        content={
            "error_code": error_code,
            "message": redact_secrets(message),
            "request_id": req_id,
        },
    )


def is_pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if psutil is not None:
        return psutil.pid_exists(pid)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False


def resolve_server_hook(name: str, default: Any) -> Any:
    """Resolve symbol through backend.server if loaded so pytest monkeypatch targets work."""
    srv = sys.modules.get("backend.server")
    return getattr(srv, name, default) if srv is not None else default


def normalize_curriculum_row(row: dict[str, Any]) -> dict[str, Any]:
    """Normalize both new and legacy curriculum_units SQLite row schemas."""
    if "unit_title_l5" in row and not row.get("title"):
        row["title"] = row["unit_title_l5"]
    if "domain_l1" in row and not row.get("domain"):
        row["domain"] = row["domain_l1"]
    if "seq_num" in row and row.get("seq_order") is None:
        row["seq_order"] = row["seq_num"]
    if row.get("seq_num") is None and row.get("seq_order") is not None:
        row["seq_num"] = row["seq_order"]
    if "study_status" in row and not row.get("status"):
        raw_st = str(row["study_status"] or "NOT_STARTED").strip().lower()
        row["status"] = "unread" if raw_st in ("not_started", "unread", "") else raw_st
    row["track"] = classify_unit_track(row)
    return row


def lookup_unit_context(store: StateStore, unit_id: str | None) -> dict[str, Any] | None:
    if not unit_id:
        return None
    with store.read_conn() as conn:
        row = conn.execute("SELECT * FROM curriculum_units WHERE unit_id = ?", (unit_id,)).fetchone()
        if not row:
            return None
        ctx = dict(row)
        if "unit_title_l5" in ctx and not ctx.get("title"):
            ctx["title"] = ctx["unit_title_l5"]
        if "domain_l1" in ctx and not ctx.get("domain"):
            ctx["domain"] = ctx["domain_l1"]
        if "exact_reading_range" in ctx and not ctx.get("reading_range"):
            ctx["reading_range"] = ctx["exact_reading_range"]
        payload_raw = ctx.get("curation_payload_json")
        if isinstance(payload_raw, str) and payload_raw.strip().startswith("{"):
            try:
                payload = json.loads(payload_raw)
                for k in ("purpose_link", "competency_benchmark", "reading_range"):
                    if k in payload and not ctx.get(k):
                        ctx[k] = payload[k]
            except json.JSONDecodeError:
                pass
        try:
            res_rows = conn.execute(
                "SELECT reading_range FROM curriculum_resources WHERE unit_id = ? AND reading_range IS NOT NULL LIMIT 1",
                (unit_id,),
            ).fetchone()
            if res_rows and res_rows["reading_range"] and not ctx.get("reading_range"):
                ctx["reading_range"] = res_rows["reading_range"]
        except Exception:
            pass
        return ctx


@dataclass
class StudioContext:
    store: StateStore
    rag: BookRAGStore
    router: ModelRouter
    cold_grader: ColdGradingFSM
    auth_secret: str
    private_dir: Path
    puzzle_images_dir: Path | None
    static_dir: Path
    bg_tasks: set[asyncio.Task[Any]] = field(default_factory=set)
    _resource_locks: dict[str, asyncio.Lock] = field(default_factory=dict)
    settings_write_lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    # Browser client lifecycle state for Auto-Start & Auto-Close Watchdog
    active_browser_clients: dict[str, float] = field(default_factory=dict)
    ever_had_browser_client: bool = False
    last_heartbeat_ts: float = field(default_factory=time.monotonic)
    last_client_closed_ts: float = 0.0
    auto_shutdown_on_close: bool = True

    def get_resource_lock(self, key: str) -> asyncio.Lock:
        if len(self._resource_locks) > 512:
            for k in list(self._resource_locks.keys()):
                lk = self._resource_locks[k]
                if k != key and not lk.locked() and not getattr(lk, "_waiters", None):
                    self._resource_locks.pop(k, None)
                    if len(self._resource_locks) <= 256:
                        break
        lk = self._resource_locks.get(key)
        if lk is None:
            lk = asyncio.Lock()
            self._resource_locks[key] = lk
        return lk

    def spawn_bg(self, coro: Coroutine[Any, Any, Any]) -> asyncio.Task[Any]:
        task = asyncio.create_task(coro)
        self.bg_tasks.add(task)

        def _on_done(done_task: asyncio.Task[Any]) -> None:
            self.bg_tasks.discard(done_task)
            if not done_task.cancelled():
                exc = done_task.exception()
                if exc is not None:
                    _logger.warning("Background task raised %s", type(exc).__name__)

        task.add_done_callback(_on_done)
        return task


def get_ctx(request: Request) -> StudioContext:
    return request.app.state.ctx
