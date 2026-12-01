"""ModelRegistry, SingleAccountAIMDScheduler, 8-Model Optimal Routing Matrix, fast-429 circuit breaker, singleflight, and artifact cache."""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import inspect
import sqlite3
import time
from collections import deque
from typing import Any, Awaitable, Callable, Literal

import httpx

from backend.config import settings
from backend.nemotron_control_plane.nim_proxy import NIMProxyClient
from backend.nemotron_control_plane.storage import StateStore, utc_now_iso
from backend.telemetry_engine import telemetry

_logger = logging.getLogger(__name__)


class ModelRegistry:
    """Exact verified NVIDIA NIM model identifiers (audited against Models.xlsx)."""

    EMBED = "nvidia/nemotron-3.5-embed-8b"
    RERANK = "nvidia/nemotron-3.5-rerank-8b"
    PARSE = "nvidia/nemotron-3.5-parse"
    OCR = "nvidia/nemotron-ocr-v2"
    ULTRA = "nvidia/nemotron-3-ultra-550b-a55b"
    SUPER_VL = "nvidia/nemotron-3.5-super-vl-120b-a12b"
    LIGHTNING = "nvidia/nemotron-3.5-lightning-30b-a3b"
    BOLT_E4B = "nvidia/nemotron-3.5-bolt-e4b"


def _messages_have_images(messages: list[dict[str, Any]]) -> bool:
    for m in messages or []:
        raw_c = m.get("content")
        if isinstance(raw_c, list):
            for part in raw_c:
                if isinstance(part, dict) and part.get("type") in ("image_url", "image"):
                    return True
    return False


class SingleAccountAIMDScheduler:
    """Compliant single-account <=32 RPM sliding-window scheduler with fast-429 circuit breaker (scales with multi-key failover pool)."""

    def __init__(self, max_rpm: int = 32, circuit_open_seconds: float = 900.0):
        self.configured_max_rpm = min(32, max(1, max_rpm))
        self.active_rpm = self.configured_max_rpm
        self.circuit_open_seconds = circuit_open_seconds
        self.window: deque[float] = deque()
        self.fast_429_timestamps: deque[float] = deque()
        self.circuit_open_until: float = 0.0
        self.last_429_ts: float = 0.0
        self.last_recovery_ts: float = time.monotonic()
        self._lock = asyncio.Lock()

    def _prune(self, now: float) -> None:
        while self.window and (now - self.window[0]) >= 60.0:
            self.window.popleft()
        while self.fast_429_timestamps and (now - self.fast_429_timestamps[0]) >= 60.0:
            self.fast_429_timestamps.popleft()

    def is_circuit_open(self) -> bool:
        return time.monotonic() < self.circuit_open_until

    def circuit_state(self) -> str:
        return "open" if self.is_circuit_open() else "closed"

    def reset_window_after_sleep(self) -> None:
        """Called by sleep-jump watchdog when wall_delta - mono_delta > 30s."""
        self.window.clear()
        self.fast_429_timestamps.clear()

    def record_429(self, elapsed_ms: float) -> None:
        now = time.monotonic()
        self.last_429_ts = now
        self.last_recovery_ts = now
        floor_rpm = min(8, self.configured_max_rpm)
        self.active_rpm = max(floor_rpm, self.active_rpm // 2)
        if elapsed_ms < 300.0:
            self.fast_429_timestamps.append(now)
            self._prune(now)
            if len(self.fast_429_timestamps) >= 3:
                self.circuit_open_until = now + self.circuit_open_seconds
                self.fast_429_timestamps.clear()

    def record_success(self) -> None:
        now = time.monotonic()
        if self.active_rpm < self.configured_max_rpm and (now - self.last_429_ts) >= 60.0:
            if (now - self.last_recovery_ts) >= 30.0:
                self.active_rpm = min(self.configured_max_rpm, self.active_rpm + 1)
                self.last_recovery_ts = now

    async def acquire(self, priority: int = 1) -> None:
        key_multiplier = max(1, len(settings.ordered_nvidia_keys()))
        while True:
            async with self._lock:
                now = time.monotonic()
                self._prune(now)
                effective_active = self.active_rpm * key_multiplier
                if priority <= 1:
                    cap = effective_active
                else:
                    cap = min(effective_active, max(1, effective_active - 4))
                if len(self.window) < cap:
                    self.window.append(now)
                    return
                sleep_for = max(0.05, 60.0 - (now - self.window[0]) + 0.02)
            await asyncio.sleep(min(sleep_for, 1.0))


class ModelRouter:
    """Task-based model routing, singleflight deduplication, and versioned SQLite artifact_cache."""

    def __init__(
        self,
        store: StateStore | None = None,
        proxy: NIMProxyClient | None = None,
        scheduler: SingleAccountAIMDScheduler | None = None,
    ):
        self.store = store
        if store is not None and hasattr(store, "sqlite_path"):
            telemetry.bind_sqlite_path(store.sqlite_path)
        self.proxy = proxy or NIMProxyClient()
        self.scheduler = scheduler or SingleAccountAIMDScheduler(max_rpm=settings.nim_max_rpm)
        self._inflight: dict[str, asyncio.Future[Any]] = {}
        self._inflight_lock = asyncio.Lock()

    @staticmethod
    def select_model(
        task_type: Literal[
            "epistemology_recon",
            "intake_classify",
            "micro_repair",
            "tutor_turn",
            "tutor_turn_multimodal",
            "turn0_synthesis",
            "phase_gate_audit",
            "cold_grade",
            "embed",
            "rerank",
            "parse",
            "ocr",
        ],
        *,
        has_images: bool = False,
    ) -> str:
        if task_type == "tutor_turn":
            return ModelRegistry.SUPER_VL if has_images else ModelRegistry.ULTRA
        if task_type == "tutor_turn_multimodal":
            return ModelRegistry.SUPER_VL
        mapping = {
            "epistemology_recon": ModelRegistry.BOLT_E4B,
            "intake_classify": ModelRegistry.LIGHTNING,
            "micro_repair": ModelRegistry.LIGHTNING,
            "turn0_synthesis": ModelRegistry.ULTRA,
            "phase_gate_audit": ModelRegistry.ULTRA,
            "cold_grade": ModelRegistry.ULTRA,
            "embed": ModelRegistry.EMBED,
            "rerank": ModelRegistry.RERANK,
            "parse": ModelRegistry.PARSE,
            "ocr": ModelRegistry.OCR,
        }
        return mapping.get(task_type, ModelRegistry.ULTRA)

    @staticmethod
    def make_cache_key(
        artifact_kind: str, model_id: str, prompt_version: str, schema_version: str, payload: Any
    ) -> str:
        blob = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        digest = hashlib.sha256(
            f"{artifact_kind}|{model_id}|{prompt_version}|{schema_version}|{blob}".encode("utf-8")
        ).hexdigest()
        return digest

    def _get_cached(self, cache_key: str) -> dict[str, Any] | None:
        if not self.store:
            return None
        t0 = time.monotonic()
        try:
            with self.store.read_conn() as conn:
                row = conn.execute(
                    "SELECT response_json, expires_at FROM artifact_cache WHERE cache_key = ?",
                    (cache_key,),
                ).fetchone()
                if not row:
                    return None
                exp = int(row["expires_at"] or 0)
                if exp > 0 and time.time() > exp:
                    return None
                raw_json = str(row["response_json"] or "")
                telemetry.record_db_io(
                    db_engine="sqlite",
                    operation="cache_hit",
                    table_name="artifact_cache",
                    bytes_out=len(raw_json.encode("utf-8", errors="ignore")),
                    rows_read=1,
                    latency_ms=(time.monotonic() - t0) * 1000.0,
                    detail=f"cache_key={cache_key[:12]}",
                )
                return json.loads(raw_json)
        except (sqlite3.Error, json.JSONDecodeError, TypeError) as exc:
            _logger.warning("artifact_cache read failed: %s", exc)
            return None

    async def _put_cached(
        self,
        cache_key: str,
        artifact_kind: str,
        model_id: str,
        prompt_version: str,
        schema_version: str,
        response: dict[str, Any],
        ttl_seconds: int = 0,
    ) -> None:
        if not self.store:
            return
        t0 = time.monotonic()
        now = utc_now_iso()
        exp = int(time.time() + ttl_seconds) if ttl_seconds > 0 else 0
        payload_str = json.dumps(response)

        def _op(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO artifact_cache (
                  cache_key, artifact_kind, model_id, prompt_version, schema_version,
                  response_json, expires_at, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                  response_json = excluded.response_json,
                  expires_at = excluded.expires_at
                """,
                (cache_key, artifact_kind, model_id, prompt_version, schema_version, payload_str, exp, now),
            )

        try:
            await self.store.write_queue.write(_op)
            telemetry.record_db_io(
                db_engine="sqlite",
                operation="cache_store",
                table_name="artifact_cache",
                bytes_in=len(payload_str.encode("utf-8", errors="ignore")),
                rows_written=1,
                latency_ms=(time.monotonic() - t0) * 1000.0,
                detail=f"{artifact_kind} ({model_id})",
            )
        except sqlite3.Error as exc:
            _logger.warning("artifact_cache write failed: %s", exc)

    async def _run_singleflight(self, key: str, fn: Callable[[], Awaitable[Any]]) -> Any:
        async with self._inflight_lock:
            existing = self._inflight.get(key)
            if existing is not None and not existing.done():
                fut = existing
                owner = False
            else:
                fut = asyncio.get_running_loop().create_future()
                fut.add_done_callback(lambda f: f.exception() if not f.cancelled() else None)
                self._inflight[key] = fut
                owner = True

        if not owner:
            return await asyncio.shield(fut)

        try:
            res = await fn()
            if not fut.done():
                fut.set_result(res)
            return res
        except asyncio.CancelledError:
            if not fut.done():
                fut.cancel()
            raise
        except BaseException as exc:
            if not fut.done():
                fut.set_exception(exc)
            raise
        finally:
            if self._inflight.get(key) is fut:
                self._inflight.pop(key, None)

    async def dispatch_chat(
        self,
        *,
        task_type: Literal[
            "epistemology_recon",
            "intake_classify",
            "micro_repair",
            "tutor_turn",
            "tutor_turn_multimodal",
            "turn0_synthesis",
            "phase_gate_audit",
            "cold_grade",
        ],
        messages: list[dict[str, Any]],
        priority: int = 1,
        temperature: float = 0.2,
        max_tokens: int = 2048,
        enable_thinking: bool = False,
        reasoning_effort: str | None = None,
        json_schema: dict[str, Any] | None = None,
        prompt_version: str = "v2",
        schema_version: str = "v2",
        use_cache: bool = False,
        ttl_seconds: int = 0,
    ) -> dict[str, Any]:
        has_imgs = _messages_have_images(messages)
        model_id = self.select_model(task_type, has_images=has_imgs)
        cache_key = self.make_cache_key(
            task_type,
            model_id,
            prompt_version,
            schema_version,
            {
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "enable_thinking": enable_thinking,
                "reasoning_effort": reasoning_effort,
                "json_schema": json_schema,
            },
        )
        if use_cache:
            cached = self._get_cached(cache_key)
            if cached is not None:
                return cached

        async def _call() -> dict[str, Any]:
            if self.scheduler.is_circuit_open() and (
                settings.openrouter_api_key.strip() or settings.gemini_api_key.strip()
            ):
                res = await self.proxy.cloud_fallback_chat(
                    messages=messages, temperature=temperature, max_tokens=max_tokens
                )
            else:
                await self.scheduler.acquire(priority=priority)
                t0 = time.monotonic()
                try:
                    chat_kwargs: dict[str, Any] = {
                        "model": model_id,
                        "messages": messages,
                        "temperature": temperature,
                        "max_tokens": max_tokens,
                        "enable_thinking": enable_thinking,
                        "reasoning_effort": reasoning_effort,
                        "json_schema": json_schema,
                        "stream": False,
                    }
                    # Pass task_type if proxy.chat_completion accepts it (supports test mocks too)
                    try:
                        sig = inspect.signature(self.proxy.chat_completion)
                        if "task_type" in sig.parameters:
                            chat_kwargs["task_type"] = task_type
                    except (ValueError, TypeError):
                        pass
                    res = await self.proxy.chat_completion(**chat_kwargs)
                    self.scheduler.record_success()
                except httpx.HTTPStatusError as exc:
                    elapsed_ms = (time.monotonic() - t0) * 1000.0
                    if exc.response.status_code == 429:
                        self.scheduler.record_429(elapsed_ms)
                        if self.scheduler.is_circuit_open() and (
                            settings.openrouter_api_key.strip() or settings.gemini_api_key.strip()
                        ):
                            res = await self.proxy.cloud_fallback_chat(
                                messages=messages, temperature=temperature, max_tokens=max_tokens
                            )
                        else:
                            raise
                    else:
                        raise
            if use_cache:
                await self._put_cached(
                    cache_key, task_type, model_id, prompt_version, schema_version, res, ttl_seconds
                )
            return res

        return await self._run_singleflight(cache_key, _call)

    async def embed_batch(
        self,
        inputs: list[str],
        *,
        input_type: Literal["passage", "query"] = "passage",
        priority: int = 1,
    ) -> list[list[float]]:
        await self.scheduler.acquire(priority=priority)
        t0 = time.monotonic()
        try:
            res = await self.proxy.embed_batch(inputs, model=ModelRegistry.EMBED, input_type=input_type)
            self.scheduler.record_success()
            return res
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 429:
                self.scheduler.record_429((time.monotonic() - t0) * 1000.0)
            raise

    async def parse_document(
        self,
        file_bytes: bytes,
        filename: str,
        mime_type: str = "application/pdf",
        *,
        priority: int = 1,
    ) -> dict[str, Any]:
        await self.scheduler.acquire(priority=priority)
        t0 = time.monotonic()
        try:
            res = await self.proxy.parse_document(file_bytes, filename, mime_type=mime_type)
            self.scheduler.record_success()
            return res
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 429:
                self.scheduler.record_429((time.monotonic() - t0) * 1000.0)
            raise

    async def ocr_image(self, image_bytes: bytes, *, priority: int = 1) -> dict[str, Any]:
        await self.scheduler.acquire(priority=priority)
        t0 = time.monotonic()
        try:
            res = await self.proxy.ocr_image(image_bytes)
            self.scheduler.record_success()
            return res
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 429:
                self.scheduler.record_429((time.monotonic() - t0) * 1000.0)
            raise

    async def rerank(
        self,
        query: str,
        passages: list[dict[str, Any]],
        *,
        priority: int = 1,
    ) -> list[dict[str, Any]]:
        await self.scheduler.acquire(priority=priority)
        t0 = time.monotonic()
        try:
            res = await self.proxy.rerank(query, passages, model=ModelRegistry.RERANK)
            self.scheduler.record_success()
            return res
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 429:
                self.scheduler.record_429((time.monotonic() - t0) * 1000.0)
            raise
