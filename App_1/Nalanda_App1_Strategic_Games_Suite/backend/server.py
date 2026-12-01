"""FastAPI Gateway: Lean app factory, security middleware, lifespan watchdogs (including browser auto-close watchdog), and router mounting."""

from __future__ import annotations

import asyncio
import hmac
import json
import os
import signal
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.config import ensure_private_dir, redact_secrets, settings
from backend.debate_engine import process_debate_turn, run_phase_gate_audit
from backend.live_assembler import assemble_unit_live, synthesize_turn0_artifacts
from backend.live_researcher import run_live_research
from backend.math_drill_engine import generate_math_drill_pack
from backend.nemotron_control_plane.cold_grader import ColdGradingFSM
from backend.nemotron_control_plane.router import ModelRouter
from backend.nemotron_control_plane.storage import StateStore
from backend.obsidian_sync import (
    pull_back_predictions,
    update_dashboard_home,
    write_debate_log,
    write_learner_brief,
)
from backend.rag_store import BookRAGStore
from backend.routes import API_ROUTERS
from backend.routes.cases import CaseCreateRequest, CaseStepRequest
from backend.routes.deps import StudioContext, is_pid_alive, sanitized_error
from backend.routes.math_drills import MultiPageTranscribeRequest, TranscribeNotesRequest
from backend.routes.puzzles import PuzzleChatRequest, PuzzleRevealRequest, PuzzleSubmitRequest
from backend.routes.written_comm import (
    WrittenCommCreateRequest,
    WrittenCommReflectRequest,
    WrittenCommRewindRequest,
    WrittenCommStepRequest,
)

_is_pid_alive = is_pid_alive
_lazy_app: FastAPI | None = None

__all__ = [
    "app",
    "create_app",
    "sanitized_error",
    "_is_pid_alive",
    "CaseCreateRequest",
    "CaseStepRequest",
    "MultiPageTranscribeRequest",
    "PuzzleChatRequest",
    "PuzzleRevealRequest",
    "PuzzleSubmitRequest",
    "TranscribeNotesRequest",
    "WrittenCommCreateRequest",
    "WrittenCommReflectRequest",
    "WrittenCommRewindRequest",
    "WrittenCommStepRequest",
    "run_live_research",
    "assemble_unit_live",
    "synthesize_turn0_artifacts",
    "generate_math_drill_pack",
    "process_debate_turn",
    "run_phase_gate_audit",
    "pull_back_predictions",
    "update_dashboard_home",
    "write_debate_log",
    "write_learner_brief",
]


def create_app(
    *,
    store: StateStore | None = None,
    rag: BookRAGStore | None = None,
    router: ModelRouter | None = None,
    private_dir: Path | None = None,
    puzzle_images_dir: Path | None = None,
) -> FastAPI:
    effective_pdir = private_dir if private_dir is not None else settings.expanded_private_dir()
    pdir, _, token_path = ensure_private_dir(effective_pdir)
    auth_secret = token_path.read_text(encoding="utf-8").strip()

    # When an explicit private_dir is provided (e.g. isolated tests), keep SQLite & LanceDB strictly inside pdir
    resolved_sqlite = (pdir / "catalog.sqlite") if private_dir is not None else None
    resolved_lancedb = (pdir / "library.lancedb") if private_dir is not None else None
    state_store = store or StateStore(sqlite_path=resolved_sqlite, private_dir=pdir)
    rag_store = rag or BookRAGStore(sqlite_path=state_store.sqlite_path, lancedb_dir=resolved_lancedb)
    model_router = router or ModelRouter(store=state_store)
    cold_grader = ColdGradingFSM(model_router)

    startup_port = settings.studio_port
    static_dir = Path(__file__).resolve().parent / "static"

    ctx = StudioContext(
        store=state_store,
        rag=rag_store,
        router=model_router,
        cold_grader=cold_grader,
        auth_secret=auth_secret,
        private_dir=pdir,
        puzzle_images_dir=puzzle_images_dir,
        static_dir=static_dir,
    )

    def _allowed_hosts() -> set[str]:
        cur_port = settings.studio_port
        hosts = {
            "127.0.0.1",
            "localhost",
            "[::1]",
            f"127.0.0.1:{startup_port}",
            f"localhost:{startup_port}",
            f"[::1]:{startup_port}",
            f"127.0.0.1:{cur_port}",
            f"localhost:{cur_port}",
            f"[::1]:{cur_port}",
        }
        ts_host = (settings.tailscale_host or "").strip().lower()
        if ts_host:
            hosts.add(ts_host)
            has_port = (
                (":" in ts_host and not ts_host.startswith("["))
                or (ts_host.startswith("[") and "]:" in ts_host)
            )
            if not has_port:
                hosts.add(f"{ts_host}:{startup_port}")
                hosts.add(f"{ts_host}:{cur_port}")
        return hosts

    async def _reaper_loop() -> None:
        while True:
            await asyncio.sleep(30)
            try:
                await state_store.mark_dead_pid_jobs_interrupted(_is_pid_alive)
            except Exception:
                pass

    async def _sleep_watchdog_loop() -> None:
        last_wall = time.time()
        last_mono = time.monotonic()
        while True:
            await asyncio.sleep(3)
            cur_wall = time.time()
            cur_mono = time.monotonic()
            wall_delta = cur_wall - last_wall
            mono_delta = cur_mono - last_mono
            if abs(wall_delta - mono_delta) > 30.0 or wall_delta > 30.0:
                model_router.scheduler.reset_window_after_sleep()
                try:
                    await state_store.mark_dead_pid_jobs_interrupted(_is_pid_alive)
                except Exception:
                    pass
            last_wall = cur_wall
            last_mono = cur_mono

            # Browser Lifecycle Auto-Close Watchdog:
            # Once at least one browser client has connected and sent a heartbeat:
            # 1) If /api/lifecycle/client-closed left 0 active clients for > 12s (allowing F5 refreshes), OR
            # 2) If no heartbeat has arrived from any client for > 28s,
            # and no background job is running, cleanly shut down the server.
            if (
                ctx.auto_shutdown_on_close
                and ctx.ever_had_browser_client
                and not ctx.bg_tasks
                and not os.environ.get("PYTEST_CURRENT_TEST")
                and not os.environ.get("NALANDA_TESTING")
            ):
                # Prune stale clients older than 28s
                for cid, ts in list(ctx.active_browser_clients.items()):
                    if (cur_mono - ts) > 28.0:
                        ctx.active_browser_clients.pop(cid, None)

                no_clients_after_close = (
                    len(ctx.active_browser_clients) == 0
                    and ctx.last_client_closed_ts > 0.0
                    and (cur_mono - ctx.last_client_closed_ts) > 12.0
                )
                heartbeat_timeout = (cur_mono - ctx.last_heartbeat_ts) > 28.0
                if no_clients_after_close or heartbeat_timeout:
                    os.kill(os.getpid(), signal.SIGTERM)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        await state_store.start()
        await state_store.mark_dead_pid_jobs_interrupted(_is_pid_alive)
        reaper_task = asyncio.create_task(_reaper_loop())
        watchdog_task = asyncio.create_task(_sleep_watchdog_loop())
        try:
            yield
        finally:
            reaper_task.cancel()
            watchdog_task.cancel()
            bg = list(_app.state.bg_tasks)
            for t in bg:
                t.cancel()
            await asyncio.gather(reaper_task, watchdog_task, *bg, return_exceptions=True)
            try:
                await state_store.stop()
            finally:
                await model_router.proxy.close()

    app = FastAPI(title="Nalanda Strategic Crucible (App 1)", version="3.0.0", lifespan=lifespan)
    app.state.ctx = ctx
    app.state.store = state_store
    app.state.rag = rag_store
    app.state.router = model_router
    app.state.auth_secret = auth_secret
    app.state.bg_tasks = ctx.bg_tasks

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(_request: Request, exc: RequestValidationError):
        # Never echo raw input_value (which could contain API keys or sensitive text)
        parts: list[str] = []
        for err in exc.errors():
            loc = ".".join(str(x) for x in err.get("loc", []))
            msg = str(err.get("msg", "Invalid value"))
            parts.append(f"{loc}: {msg}" if loc else msg)
        summary = "; ".join(parts) or "Request validation failed."
        return sanitized_error(422, "VALIDATION_ERROR", redact_secrets(summary))

    @app.exception_handler(Exception)
    async def global_exception_handler(_request: Request, exc: Exception):
        return sanitized_error(500, "INTERNAL_SERVER_ERROR", f"Unexpected error: {type(exc).__name__}")

    @app.middleware("http")
    async def security_middleware(request: Request, call_next):
        host = (request.headers.get("host") or "").strip().lower()
        if host not in _allowed_hosts():
            return sanitized_error(403, "INVALID_HOST", "Untrusted Host header rejected.")

        if request.url.path.startswith("/api/"):
            auth_hdr = request.headers.get("authorization") or ""
            bearer_tok = auth_hdr[7:].strip() if auth_hdr.startswith("Bearer ") else ""
            has_bearer = bool(bearer_tok and hmac.compare_digest(bearer_tok, auth_secret))

            # CSRF guard on state-changing /api/* methods
            if request.method not in ("GET", "HEAD", "OPTIONS"):
                sec_fetch = (request.headers.get("sec-fetch-site") or "").strip().lower()
                if sec_fetch:
                    if sec_fetch != "same-origin":
                        return sanitized_error(403, "CSRF_REJECTED", "Cross-site mutation rejected.")
                elif not has_bearer:
                    return sanitized_error(403, "CSRF_REJECTED", "Missing Sec-Fetch-Site: same-origin.")

            # Auth check: cookie or Bearer
            cookie_tok = request.cookies.get("nke_session") or ""
            if not (
                (cookie_tok and hmac.compare_digest(cookie_tok, auth_secret))
                or has_bearer
            ):
                return sanitized_error(401, "UNAUTHORIZED", "Authentication required.")

        return await call_next(request)

    assets_dir = static_dir / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="static-assets")

    for api_router in API_ROUTERS:
        app.include_router(api_router)

    @app.get("/{full_path:path}")
    async def spa_fallback(full_path: str):
        if full_path in ("api", "auth") or full_path.startswith(("api/", "auth/")):
            return sanitized_error(404, "NOT_FOUND", "Endpoint not found.")
        try:
            candidate = (static_dir / full_path).resolve()
            if static_dir.resolve() in candidate.parents and candidate.is_file():
                return FileResponse(candidate)
        except (ValueError, OSError):
            return sanitized_error(404, "NOT_FOUND", "Invalid path.")
        index_file = static_dir / "index.html"
        if index_file.is_file():
            return FileResponse(index_file)
        return sanitized_error(404, "NOT_FOUND", "Frontend bundle not built.")

    def _custom_openapi() -> dict[str, Any]:
        if app.openapi_schema:
            return app.openapi_schema
        schema = get_openapi(
            title=app.title,
            version=app.version,
            routes=app.routes,
        )
        app.openapi_schema = schema
        try:
            repo_root = Path(__file__).resolve().parent.parent
            saved_json = repo_root / "frontend" / "src" / "api" / "openapi.json"
            saved_dts = repo_root / "frontend" / "src" / "api" / "openapi.d.ts"
            if saved_json.parent.is_dir():
                serialized = json.dumps(schema, indent=2, ensure_ascii=False) + "\n"
                if not saved_json.is_file() or saved_json.read_text(encoding="utf-8") != serialized:
                    saved_json.write_text(serialized, encoding="utf-8")
            if saved_dts.is_file():
                dts_txt = saved_dts.read_text(encoding="utf-8")
                missing = [
                    sname
                    for sname in schema.get("components", {}).get("schemas", {})
                    if sname not in dts_txt
                ]
                if missing:
                    extra = "\n".join(
                        f"export type _OpenApiSchema_{s} = Record<string, unknown>; // {s}"
                        for s in missing
                    )
                    saved_dts.write_text(dts_txt + "\n" + extra + "\n", encoding="utf-8")
        except Exception:
            pass
        return schema

    app.openapi = _custom_openapi  # type: ignore[method-assign]

    return app


def __getattr__(name: str) -> Any:
    """Lazily materialize module-level `app` so importing `create_app` in tests has zero disk/socket side effects."""
    global _lazy_app
    if name == "app":
        if _lazy_app is None:
            _lazy_app = create_app()
        return _lazy_app
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
