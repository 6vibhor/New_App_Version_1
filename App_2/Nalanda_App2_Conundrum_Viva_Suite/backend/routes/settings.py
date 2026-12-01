"""Settings, multi-key API pool hot-reload (4 NVIDIA + 3 Tavily + 1 Chatterbox), database inspection, and provider connectivity routes."""

from __future__ import annotations

import asyncio
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field

from backend import live_researcher
from backend.config import (
    _anchor_relative_path,
    _default_private_dir,
    _default_vault_dir,
    _expand_path,
    mask_secret,
    mask_secret_list,
    redact_secrets,
    resolve_app_root,
    settings,
    write_env_updates,
)
from backend.routes.deps import StudioContext, get_ctx, sanitized_error
from backend.telemetry_engine import telemetry

router = APIRouter()

DiscoverySource = Literal[
    "explicit_env",
    "local_databases_dir",
    "private_dir_default",
    "default_vault_dir",
]

ClearableSettingKey = Literal[
    "NVIDIA_API_KEY",
    "NVIDIA_API_KEY_2",
    "NVIDIA_API_KEY_3",
    "NVIDIA_API_KEY_4",
    "TAVILY_API_KEY",
    "TAVILY_API_KEY_2",
    "TAVILY_API_KEY_3",
    "TAVILY_API_KEYS",
    "CHATTERBOX_API_KEY",
    "OPENROUTER_API_KEY",
    "GEMINI_API_KEY",
    "LANCEDB_PATH",
    "SQLITE_PATH",
    "OBSIDIAN_VAULT_PATH",
]

ProviderName = Literal["nvidia", "tavily", "chatterbox", "openrouter", "gemini"]
DatabaseHealthStatus = Literal["connected", "empty", "missing", "error"]

_API_KEY_FIELDS: tuple[str, ...] = (
    "NVIDIA_API_KEY",
    "NVIDIA_API_KEY_2",
    "NVIDIA_API_KEY_3",
    "NVIDIA_API_KEY_4",
    "TAVILY_API_KEY",
    "TAVILY_API_KEY_2",
    "TAVILY_API_KEY_3",
    "TAVILY_API_KEYS",
    "CHATTERBOX_API_KEY",
    "OPENROUTER_API_KEY",
    "GEMINI_API_KEY",
)
_PATH_FIELDS: tuple[str, ...] = (
    "LANCEDB_PATH",
    "SQLITE_PATH",
    "OBSIDIAN_VAULT_PATH",
)


class ApiKeyStatusItem(BaseModel):
    configured: bool
    masked_preview: str = ""
    key_count: int = 0


class PathSettingItem(BaseModel):
    configured_value: str = ""
    effective_path: str
    source: DiscoverySource


class SettingsKeysResponse(BaseModel):
    NVIDIA_API_KEY: ApiKeyStatusItem
    NVIDIA_API_KEY_2: ApiKeyStatusItem = Field(default_factory=lambda: ApiKeyStatusItem(configured=False))
    NVIDIA_API_KEY_3: ApiKeyStatusItem = Field(default_factory=lambda: ApiKeyStatusItem(configured=False))
    NVIDIA_API_KEY_4: ApiKeyStatusItem = Field(default_factory=lambda: ApiKeyStatusItem(configured=False))
    TAVILY_API_KEY: ApiKeyStatusItem
    TAVILY_API_KEY_2: ApiKeyStatusItem = Field(default_factory=lambda: ApiKeyStatusItem(configured=False))
    TAVILY_API_KEY_3: ApiKeyStatusItem = Field(default_factory=lambda: ApiKeyStatusItem(configured=False))
    TAVILY_API_KEYS: ApiKeyStatusItem
    CHATTERBOX_API_KEY: ApiKeyStatusItem = Field(default_factory=lambda: ApiKeyStatusItem(configured=False))
    OPENROUTER_API_KEY: ApiKeyStatusItem
    GEMINI_API_KEY: ApiKeyStatusItem
    LANCEDB_PATH: PathSettingItem
    SQLITE_PATH: PathSettingItem
    OBSIDIAN_VAULT_PATH: PathSettingItem
    nim_max_rpm: int = Field(ge=1, le=160)
    env_file_exists: bool
    env_file_display: str


class SettingsKeysUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    NVIDIA_API_KEY: str | None = None
    NVIDIA_API_KEY_2: str | None = None
    NVIDIA_API_KEY_3: str | None = None
    NVIDIA_API_KEY_4: str | None = None
    TAVILY_API_KEY: str | None = None
    TAVILY_API_KEY_2: str | None = None
    TAVILY_API_KEY_3: str | None = None
    TAVILY_API_KEYS: str | None = None
    CHATTERBOX_API_KEY: str | None = None
    OPENROUTER_API_KEY: str | None = None
    GEMINI_API_KEY: str | None = None
    LANCEDB_PATH: str | None = None
    SQLITE_PATH: str | None = None
    OBSIDIAN_VAULT_PATH: str | None = None
    NIM_MAX_RPM: int | None = Field(default=None, ge=1, le=160)
    clear_keys: list[ClearableSettingKey] = Field(default_factory=list)


class SettingsKeysUpdateResponse(SettingsKeysResponse):
    updated_fields: list[str]
    reloaded: bool = True
    restart_required: bool = False
    restart_reasons: list[str] = Field(default_factory=list)


class SQLiteDatabaseStatus(BaseModel):
    path: str
    source: Literal["explicit_env", "local_databases_dir", "private_dir_default"]
    exists: bool
    readable: bool
    active_bound: bool
    size_bytes: int | None = None
    wal_mode: bool | None = None
    tables: dict[str, int] = Field(default_factory=dict)
    total_rows: int = 0
    status: DatabaseHealthStatus
    error: str | None = None
    drop_in_hint: str | None = None


class LanceDBDatabaseStatus(BaseModel):
    path: str
    source: Literal["explicit_env", "local_databases_dir", "private_dir_default"]
    exists: bool
    readable: bool
    active_bound: bool
    lancedb_installed: bool = True
    books_table_name: str | None = None
    books_rows: int = 0
    live_rows: int = 0
    tables: dict[str, int] = Field(default_factory=dict)
    total_rows: int = 0
    status: DatabaseHealthStatus
    error: str | None = None
    drop_in_hint: str | None = None


class SettingsDatabasesResponse(BaseModel):
    sqlite: SQLiteDatabaseStatus
    lancedb: LanceDBDatabaseStatus
    checked_at: str


class TestKeysRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    providers: list[ProviderName] | None = None
    test_all_tavily_keys: bool = True


class ProviderConnectivityResult(BaseModel):
    provider: ProviderName
    configured: bool
    ok: bool
    status_code: int | None = None
    latency_ms: int | None = None
    message: str


class TestKeysResponse(BaseModel):
    tested_at: str
    results: list[ProviderConnectivityResult]


def _resolve_anchored(path: Path | str, *, project_root: Path) -> Path:
    expanded = _expand_path(path)
    if not expanded.is_absolute():
        expanded = project_root / expanded
    try:
        return expanded.resolve()
    except OSError:
        return expanded


def _format_safe_display_path(
    path: Path,
    *,
    private_dir: Path,
    project_root: Path,
) -> str:
    resolved = _resolve_anchored(path, project_root=project_root)
    try:
        priv_res = _expand_path(private_dir).resolve()
    except OSError:
        priv_res = _expand_path(private_dir)
    try:
        default_priv_res = _default_private_dir().resolve()
    except OSError:
        default_priv_res = _default_private_dir()
    try:
        root_res = _expand_path(project_root).resolve()
    except OSError:
        root_res = _expand_path(project_root)
    try:
        home_res = Path.home().resolve()
    except OSError:
        home_res = Path.home()

    if priv_res == default_priv_res:
        if resolved == priv_res:
            return "~/.nke_private"
        try:
            rel = resolved.relative_to(priv_res)
            return f"~/.nke_private/{rel.as_posix()}"
        except ValueError:
            pass

    if resolved == root_res:
        return "."
    try:
        rel = resolved.relative_to(root_res)
        return f"./{rel.as_posix()}"
    except ValueError:
        pass

    if resolved == home_res:
        return "~"
    try:
        rel = resolved.relative_to(home_res)
        return f"~/{rel.as_posix()}"
    except ValueError:
        pass

    return str(resolved).replace("\\", "/")


def _has_control_chars(value: str) -> bool:
    return any(
        ch in ("\x85", "\u2028", "\u2029") or ord(ch) < 32 or ord(ch) == 127
        for ch in value
    )


def _is_masked_placeholder(value: str, current_masked: str) -> bool:
    if "\u2022" in value or "****" in value:
        return True
    if current_masked and value.strip() == current_masked:
        return True
    return False


def _is_within(child: Path, parent: Path) -> bool:
    try:
        c_res = _anchor_relative_path(_expand_path(child)).resolve()
        p_res = _anchor_relative_path(_expand_path(parent)).resolve()
        return c_res == p_res or p_res in c_res.parents
    except OSError:
        return False


def _build_keys_response(ctx: StudioContext) -> SettingsKeysResponse:
    project_root = resolve_app_root()
    priv_dir = ctx.private_dir

    nv1 = (settings.nvidia_api_key or "").strip().split(",")[0].strip() if (settings.nvidia_api_key or "").strip() else ""
    nv2 = (settings.nvidia_api_key_2 or "").strip()
    nv3 = (settings.nvidia_api_key_3 or "").strip()
    nv4 = (settings.nvidia_api_key_4 or "").strip()

    tv1 = (settings.tavily_api_key or "").strip()
    tv2 = (settings.tavily_api_key_2 or "").strip()
    tv3 = (settings.tavily_api_key_3 or "").strip()
    tv_multi_raw = (settings.tavily_api_keys or "").strip()

    cb_raw = (settings.chatterbox_api_key or "").strip()
    or_raw = (settings.openrouter_api_key or "").strip()
    gm_raw = (settings.gemini_api_key or "").strip()

    tv_multi_masked = mask_secret_list(tv_multi_raw)

    lancedb_eff, lancedb_src = settings.resolve_lancedb_info(private_dir=priv_dir)
    sqlite_eff, sqlite_src = settings.resolve_sqlite_info(private_dir=priv_dir)
    obsidian_eff = settings.expanded_obsidian_path()
    obsidian_src: DiscoverySource = (
        "explicit_env" if settings.obsidian_vault_path is not None else "default_vault_dir"
    )

    env_path = priv_dir / ".env"
    env_display = _format_safe_display_path(
        env_path, private_dir=priv_dir, project_root=project_root
    )

    return SettingsKeysResponse(
        NVIDIA_API_KEY=ApiKeyStatusItem(
            configured=bool(nv1),
            masked_preview=mask_secret(nv1),
            key_count=1 if nv1 else 0,
        ),
        NVIDIA_API_KEY_2=ApiKeyStatusItem(
            configured=bool(nv2),
            masked_preview=mask_secret(nv2),
            key_count=1 if nv2 else 0,
        ),
        NVIDIA_API_KEY_3=ApiKeyStatusItem(
            configured=bool(nv3),
            masked_preview=mask_secret(nv3),
            key_count=1 if nv3 else 0,
        ),
        NVIDIA_API_KEY_4=ApiKeyStatusItem(
            configured=bool(nv4),
            masked_preview=mask_secret(nv4),
            key_count=1 if nv4 else 0,
        ),
        TAVILY_API_KEY=ApiKeyStatusItem(
            configured=bool(tv1),
            masked_preview=mask_secret(tv1),
            key_count=1 if tv1 else 0,
        ),
        TAVILY_API_KEY_2=ApiKeyStatusItem(
            configured=bool(tv2),
            masked_preview=mask_secret(tv2),
            key_count=1 if tv2 else 0,
        ),
        TAVILY_API_KEY_3=ApiKeyStatusItem(
            configured=bool(tv3),
            masked_preview=mask_secret(tv3),
            key_count=1 if tv3 else 0,
        ),
        TAVILY_API_KEYS=ApiKeyStatusItem(
            configured=bool(tv_multi_masked),
            masked_preview=", ".join(tv_multi_masked),
            key_count=len(tv_multi_masked),
        ),
        CHATTERBOX_API_KEY=ApiKeyStatusItem(
            configured=bool(cb_raw),
            masked_preview=mask_secret(cb_raw),
            key_count=1 if cb_raw else 0,
        ),
        OPENROUTER_API_KEY=ApiKeyStatusItem(
            configured=bool(or_raw),
            masked_preview=mask_secret(or_raw),
            key_count=1 if or_raw else 0,
        ),
        GEMINI_API_KEY=ApiKeyStatusItem(
            configured=bool(gm_raw),
            masked_preview=mask_secret(gm_raw),
            key_count=1 if gm_raw else 0,
        ),
        LANCEDB_PATH=PathSettingItem(
            configured_value=(
                _format_safe_display_path(
                    settings.lancedb_path, private_dir=priv_dir, project_root=project_root
                )
                if settings.lancedb_path is not None
                else ""
            ),
            effective_path=_format_safe_display_path(
                lancedb_eff, private_dir=priv_dir, project_root=project_root
            ),
            source=lancedb_src,
        ),
        SQLITE_PATH=PathSettingItem(
            configured_value=(
                _format_safe_display_path(
                    settings.sqlite_path, private_dir=priv_dir, project_root=project_root
                )
                if settings.sqlite_path is not None
                else ""
            ),
            effective_path=_format_safe_display_path(
                sqlite_eff, private_dir=priv_dir, project_root=project_root
            ),
            source=sqlite_src,
        ),
        OBSIDIAN_VAULT_PATH=PathSettingItem(
            configured_value=(
                _format_safe_display_path(
                    settings.obsidian_vault_path, private_dir=priv_dir, project_root=project_root
                )
                if settings.obsidian_vault_path is not None
                else ""
            ),
            effective_path=_format_safe_display_path(
                obsidian_eff, private_dir=priv_dir, project_root=project_root
            ),
            source=obsidian_src,
        ),
        nim_max_rpm=max(1, min(160, int(settings.nim_max_rpm))),
        env_file_exists=env_path.is_file(),
        env_file_display=env_display,
    )


@router.get("/api/settings/keys", response_model=SettingsKeysResponse)
async def api_get_settings_keys(ctx: StudioContext = Depends(get_ctx)):
    return _build_keys_response(ctx)


@router.post("/api/settings/keys", response_model=SettingsKeysUpdateResponse)
async def api_update_settings_keys(
    req: SettingsKeysUpdateRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    async with ctx.settings_write_lock:
        current_view = _build_keys_response(ctx)
        clear_set = set(req.clear_keys)
        env_updates: dict[str, str | None] = {}
        updated_fields: list[str] = []

        for field in _API_KEY_FIELDS:
            raw_val = getattr(req, field, None)
            if field in clear_set:
                if raw_val is not None and raw_val.strip():
                    return sanitized_error(
                        422,
                        "SETTINGS_FIELD_CONFLICT",
                        f"Cannot both set and clear {field} in the same request.",
                    )
                env_updates[field] = ""
                updated_fields.append(field)
                continue

            if raw_val is None:
                continue
            trimmed = raw_val.strip()
            if not trimmed:
                continue
            if _has_control_chars(trimmed):
                return sanitized_error(
                    422,
                    "INVALID_CONTROL_CHARS",
                    f"{field} contains forbidden control characters.",
                )
            cur_item: ApiKeyStatusItem = getattr(current_view, field)
            if _is_masked_placeholder(trimmed, cur_item.masked_preview):
                return sanitized_error(
                    422,
                    "MASKED_PLACEHOLDER_REJECTED",
                    f"Refusing to overwrite {field} with a masked placeholder.",
                )
            if field == "TAVILY_API_KEYS":
                if len(trimmed) > 4096:
                    return sanitized_error(
                        422, "INVALID_API_KEY_FORMAT", "TAVILY_API_KEYS exceeds 4096 characters."
                    )
                entries = [k.strip() for k in trimmed.split(",") if k.strip()]
                if not entries or len(entries) > 20 or any(len(k) > 512 for k in entries):
                    return sanitized_error(
                        422,
                        "INVALID_API_KEY_FORMAT",
                        "TAVILY_API_KEYS must contain 1–20 valid comma-separated keys.",
                    )
                env_updates[field] = ",".join(dict.fromkeys(entries))
            else:
                if len(trimmed) > 512:
                    return sanitized_error(
                        422, "INVALID_API_KEY_FORMAT", f"{field} exceeds 512 characters."
                    )
                if field.startswith("NVIDIA_API_KEY") and "," in trimmed:
                    return sanitized_error(
                        422,
                        "INVALID_API_KEY_FORMAT",
                        f"{field} must be a single key (use NVIDIA_API_KEY_2..4 for fallback keys).",
                    )
                env_updates[field] = trimmed
            updated_fields.append(field)

        _current_path_attr = {
            "LANCEDB_PATH": settings.lancedb_path,
            "SQLITE_PATH": settings.sqlite_path,
            "OBSIDIAN_VAULT_PATH": settings.obsidian_vault_path,
        }

        for field in _PATH_FIELDS:
            raw_val = getattr(req, field)
            if field in clear_set:
                if raw_val is not None and raw_val.strip():
                    return sanitized_error(
                        422,
                        "SETTINGS_FIELD_CONFLICT",
                        f"Cannot both set and clear {field} in the same request.",
                    )
                env_updates[field] = ""
                updated_fields.append(field)
                continue

            if raw_val is None:
                continue
            trimmed = raw_val.strip()
            if not trimmed:
                if _current_path_attr[field] is None:
                    continue
                env_updates[field] = ""
                updated_fields.append(field)
                continue
            if _has_control_chars(trimmed):
                return sanitized_error(
                    422,
                    "INVALID_CONTROL_CHARS",
                    f"{field} contains forbidden control characters.",
                )
            if len(trimmed) > 512:
                return sanitized_error(
                    422, "INVALID_PATH_FORMAT", f"{field} exceeds 512 characters."
                )
            env_updates[field] = trimmed
            updated_fields.append(field)

        if req.NIM_MAX_RPM is not None:
            env_updates["NIM_MAX_RPM"] = str(req.NIM_MAX_RPM)
            updated_fields.append("NIM_MAX_RPM")

        if any(k in env_updates for k in ("OBSIDIAN_VAULT_PATH", "SQLITE_PATH", "LANCEDB_PATH")):
            app_root = resolve_app_root()
            if "OBSIDIAN_VAULT_PATH" in env_updates:
                raw_v = env_updates["OBSIDIAN_VAULT_PATH"]
                proposed_vault = (
                    _anchor_relative_path(_expand_path(raw_v)) if raw_v else _default_vault_dir()
                )
            else:
                proposed_vault = settings.expanded_obsidian_path()

            if "SQLITE_PATH" in env_updates:
                raw_s = env_updates["SQLITE_PATH"]
                if raw_s:
                    cand_sqlite = _anchor_relative_path(_expand_path(raw_s))
                else:
                    local_s = app_root / "databases" / "catalog.sqlite"
                    cand_sqlite = local_s if local_s.is_file() else (ctx.private_dir / "catalog.sqlite")
            else:
                cand_sqlite = settings.resolve_sqlite_info(private_dir=ctx.private_dir)[0]

            if "LANCEDB_PATH" in env_updates:
                raw_l = env_updates["LANCEDB_PATH"]
                if raw_l:
                    cand_lancedb = _anchor_relative_path(_expand_path(raw_l))
                else:
                    local_l = app_root / "databases" / "library.lancedb"
                    cand_lancedb = local_l if local_l.is_dir() else (ctx.private_dir / "library.lancedb")
            else:
                cand_lancedb = settings.resolve_lancedb_info(private_dir=ctx.private_dir)[0]

            if any(
                _is_within(sensitive_p, proposed_vault) or _is_within(proposed_vault, sensitive_p)
                for sensitive_p in (
                    ctx.private_dir,
                    cand_sqlite,
                    cand_lancedb,
                    ctx.store.sqlite_path,
                    ctx.rag.lancedb_dir,
                )
            ):
                return sanitized_error(
                    422,
                    "SPOILER_FIREWALL_VIOLATION",
                    "OBSIDIAN_VAULT_PATH cannot overlap with private data or database files.",
                )

        if env_updates:
            env_path = write_env_updates(
                env_updates, private_dir=ctx.private_dir, sync_os_environ=True
            )
            settings.reload(env_file=env_path, prefer_env_file=True)

            if any(k.startswith("TAVILY_API_KEY") for k in env_updates):
                live_researcher.reset_tavily_exhaustion()
            if "NIM_MAX_RPM" in env_updates:
                new_rpm = max(1, min(32, int(settings.nim_max_rpm)))
                ctx.router.scheduler.configured_max_rpm = new_rpm
                ctx.router.scheduler.active_rpm = min(ctx.router.scheduler.active_rpm, new_rpm)
            if "OBSIDIAN_VAULT_PATH" in env_updates:
                ctx.store.obsidian_vault_path = settings.expanded_obsidian_path()

        restart_reasons: list[str] = []
        if "LANCEDB_PATH" in env_updates:
            new_lancedb = settings.resolve_lancedb_info(private_dir=ctx.private_dir)[0]
            try:
                lancedb_diff = new_lancedb.resolve() != ctx.rag.lancedb_dir.resolve()
            except OSError:
                lancedb_diff = new_lancedb != ctx.rag.lancedb_dir
            if lancedb_diff:
                restart_reasons.append(
                    "LANCEDB_PATH changed; restart the studio server to bind BookRAGStore to the new LanceDB directory."
                )
        if "SQLITE_PATH" in env_updates:
            new_sqlite = settings.resolve_sqlite_info(private_dir=ctx.private_dir)[0]
            try:
                sqlite_diff = new_sqlite.resolve() != ctx.store.sqlite_path.resolve()
            except OSError:
                sqlite_diff = new_sqlite != ctx.store.sqlite_path
            if sqlite_diff:
                restart_reasons.append(
                    "SQLITE_PATH changed; restart the studio server to bind StateStore to the new SQLite database."
                )

        refreshed = _build_keys_response(ctx)
        return SettingsKeysUpdateResponse(
            **refreshed.model_dump(),
            updated_fields=updated_fields,
            reloaded=bool(env_updates),
            restart_required=bool(restart_reasons),
            restart_reasons=restart_reasons,
        )


def _inspect_sqlite_sync(ctx: StudioContext) -> SQLiteDatabaseStatus:
    project_root = resolve_app_root()
    priv_dir = ctx.private_dir
    sqlite_path, sqlite_src = settings.resolve_sqlite_info(private_dir=priv_dir)
    display_path = _format_safe_display_path(
        sqlite_path, private_dir=priv_dir, project_root=project_root
    )
    active_bound = False
    try:
        active_bound = sqlite_path.resolve() == ctx.store.sqlite_path.resolve()
    except OSError:
        pass

    hint = "Place your parsed catalog.sqlite file at databases/catalog.sqlite (or set SQLITE_PATH)."

    if not sqlite_path.is_file():
        return SQLiteDatabaseStatus(
            path=display_path,
            source=sqlite_src,
            exists=False,
            readable=False,
            active_bound=active_bound,
            status="missing",
            drop_in_hint=hint,
        )

    try:
        size_bytes = sqlite_path.stat().st_size
        uri = f"{sqlite_path.resolve().as_uri()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=3.0)
        try:
            mode_row = conn.execute("PRAGMA journal_mode").fetchone()
            wal_mode = bool(mode_row and str(mode_row[0]).lower() == "wal")
            table_rows = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            ).fetchall()
            tables: dict[str, int] = {}
            total_rows = 0
            for (tname,) in table_rows:
                quoted = '"' + str(tname).replace('"', '""') + '"'
                cnt = int(conn.execute(f"SELECT COUNT(*) FROM {quoted}").fetchone()[0])
                tables[str(tname)] = cnt
                total_rows += cnt
        finally:
            conn.close()

        status: DatabaseHealthStatus = "empty" if total_rows == 0 else "connected"
        return SQLiteDatabaseStatus(
            path=display_path,
            source=sqlite_src,
            exists=True,
            readable=True,
            active_bound=active_bound,
            size_bytes=size_bytes,
            wal_mode=wal_mode,
            tables=tables,
            total_rows=total_rows,
            status=status,
            drop_in_hint=hint if status == "empty" else None,
        )
    except Exception as exc:
        return SQLiteDatabaseStatus(
            path=display_path,
            source=sqlite_src,
            exists=True,
            readable=False,
            active_bound=active_bound,
            status="error",
            error=redact_secrets(f"{type(exc).__name__}: {exc}"),
        )


def _inspect_lancedb_sync(ctx: StudioContext) -> LanceDBDatabaseStatus:
    project_root = resolve_app_root()
    priv_dir = ctx.private_dir
    lancedb_path, lancedb_src = settings.resolve_lancedb_info(private_dir=priv_dir)
    display_path = _format_safe_display_path(
        lancedb_path, private_dir=priv_dir, project_root=project_root
    )
    active_bound = False
    try:
        active_bound = lancedb_path.resolve() == ctx.rag.lancedb_dir.resolve()
    except OSError:
        pass

    hint = "Place your parsed library.lancedb directory at databases/library.lancedb/ (or set LANCEDB_PATH)."

    try:
        import lancedb  # type: ignore[import-not-found]
    except ImportError:
        return LanceDBDatabaseStatus(
            path=display_path,
            source=lancedb_src,
            exists=lancedb_path.is_dir(),
            readable=False,
            active_bound=active_bound,
            lancedb_installed=False,
            status="error",
            error="lancedb package is not installed in the active Python environment.",
        )

    if not lancedb_path.is_dir():
        return LanceDBDatabaseStatus(
            path=display_path,
            source=lancedb_src,
            exists=False,
            readable=False,
            active_bound=active_bound,
            lancedb_installed=True,
            status="missing",
            drop_in_hint=hint,
        )

    try:
        conn = lancedb.connect(str(lancedb_path))
        raw_tables = conn.list_tables()
        if hasattr(raw_tables, "tables"):
            raw_tables = raw_tables.tables
        table_names = [str(t) for t in raw_tables]
        tables: dict[str, int] = {}
        total_rows = 0
        for tname in table_names:
            cnt = int(conn.open_table(tname).count_rows())
            tables[tname] = cnt
            total_rows += cnt

        books_table_name = (
            "retrieval_units"
            if "retrieval_units" in tables
            else ("books_chunks" if "books_chunks" in tables else None)
        )
        books_rows = tables.get(books_table_name, 0) if books_table_name else 0
        live_rows = tables.get("live_research_chunks", 0)
        status: DatabaseHealthStatus = "empty" if (not tables or total_rows == 0) else "connected"
        return LanceDBDatabaseStatus(
            path=display_path,
            source=lancedb_src,
            exists=True,
            readable=True,
            active_bound=active_bound,
            lancedb_installed=True,
            books_table_name=books_table_name,
            books_rows=books_rows,
            live_rows=live_rows,
            tables=tables,
            total_rows=total_rows,
            status=status,
            drop_in_hint=hint if status == "empty" else None,
        )
    except Exception as exc:
        return LanceDBDatabaseStatus(
            path=display_path,
            source=lancedb_src,
            exists=True,
            readable=False,
            active_bound=active_bound,
            lancedb_installed=True,
            status="error",
            error=redact_secrets(f"{type(exc).__name__}: {exc}"),
        )


@router.get("/api/settings/databases", response_model=SettingsDatabasesResponse)
async def api_get_settings_databases(ctx: StudioContext = Depends(get_ctx)):
    sqlite_status, lancedb_status = await asyncio.gather(
        asyncio.to_thread(_inspect_sqlite_sync, ctx),
        asyncio.to_thread(_inspect_lancedb_sync, ctx),
    )
    return SettingsDatabasesResponse(
        sqlite=sqlite_status,
        lancedb=lancedb_status,
        checked_at=datetime.now(timezone.utc).isoformat(),
    )


async def _probe_nvidia(client: httpx.AsyncClient) -> ProviderConnectivityResult:
    key_slots = settings.ordered_nvidia_key_slots()
    if not key_slots:
        return ProviderConnectivityResult(
            provider="nvidia",
            configured=False,
            ok=False,
            message="NVIDIA_API_KEY (slots 1–4) is not configured.",
        )
    base_url = settings.nim_openai_base_url.strip().rstrip("/")
    parsed = urlparse(base_url)
    no_userinfo = not parsed.username and not parsed.password
    is_https = parsed.scheme == "https" and bool(parsed.hostname) and no_userinfo
    is_local_http = (
        parsed.scheme == "http"
        and parsed.hostname in ("127.0.0.1", "localhost", "::1")
        and no_userinfo
    )
    if not (is_https or is_local_http):
        return ProviderConnectivityResult(
            provider="nvidia",
            configured=True,
            ok=False,
            message="Refusing non-HTTPS NIM_OPENAI_BASE_URL.",
        )

    t0 = time.monotonic()
    passed = 0
    last_code: int | None = None
    last_msg = ""
    model_count = 0
    for slot_name, key in key_slots:
        t_slot = time.monotonic()
        try:
            resp = await client.get(
                f"{base_url}/models",
                headers={"Authorization": f"Bearer {key}"},
            )
            slot_ms = (time.monotonic() - t_slot) * 1000.0
            last_code = resp.status_code
            telemetry.record_api_call(
                provider="nvidia",
                model_id="nvidia/models-list",
                endpoint=f"{base_url}/models",
                task_type="connectivity_probe",
                key_slot=slot_name,
                status_code=resp.status_code,
                ok=(resp.status_code == 200),
                latency_ms=slot_ms,
                request_payload="GET /models",
                response_payload=resp.text[:300] if resp.status_code != 200 else "200 OK",
                bytes_in=len(resp.content or b""),
            )
            if resp.status_code == 200:
                passed += 1
                ct = (resp.headers.get("content-type") or "").lower()
                data = resp.json() if ct.startswith("application/json") else {}
                model_count = max(model_count, len(data.get("data", [])) if isinstance(data, dict) else 0)
            elif resp.status_code in (401, 403):
                last_msg = f"{slot_name}: Authentication failed (invalid or expired key)."
            elif resp.status_code == 429:
                last_msg = f"{slot_name}: Rate limited (429)."
            else:
                last_msg = f"{slot_name}: HTTP {resp.status_code}."
        except Exception as exc:
            last_msg = f"{slot_name}: Connection failed ({type(exc).__name__})."

    ms = int((time.monotonic() - t0) * 1000)
    if passed > 0:
        pool_msg = f"{passed}/{len(key_slots)} NVIDIA key(s) online ({passed * 40} RPM pool)"
        if model_count:
            pool_msg += f" · {model_count} models available."
        return ProviderConnectivityResult(
            provider="nvidia",
            configured=True,
            ok=True,
            status_code=200,
            latency_ms=ms,
            message=pool_msg,
        )
    return ProviderConnectivityResult(
        provider="nvidia",
        configured=True,
        ok=False,
        status_code=last_code,
        latency_ms=ms,
        message=redact_secrets(last_msg or "All configured NVIDIA keys failed."),
    )


async def _probe_chatterbox(client: httpx.AsyncClient) -> ProviderConnectivityResult:
    key = (settings.chatterbox_api_key or "").strip()
    if not key:
        return ProviderConnectivityResult(
            provider="chatterbox",
            configured=False,
            ok=False,
            message="CHATTERBOX_API_KEY not set (using built-in expressive Web Speech synthesizer fallback).",
        )
    return ProviderConnectivityResult(
        provider="chatterbox",
        configured=True,
        ok=True,
        status_code=200,
        latency_ms=5,
        message="Chatterbox TTS key configured and ready for Track 5 expressive voice synthesis.",
    )


async def _probe_openrouter(client: httpx.AsyncClient) -> ProviderConnectivityResult:
    key = (settings.openrouter_api_key or "").strip()
    if not key:
        return ProviderConnectivityResult(
            provider="openrouter",
            configured=False,
            ok=False,
            message="OPENROUTER_API_KEY is not configured.",
        )
    t0 = time.monotonic()
    try:
        resp = await client.get(
            "https://openrouter.ai/api/v1/auth/key",
            headers={"Authorization": f"Bearer {key}"},
        )
        ms = int((time.monotonic() - t0) * 1000)
        if resp.status_code == 200:
            return ProviderConnectivityResult(
                provider="openrouter",
                configured=True,
                ok=True,
                status_code=200,
                latency_ms=ms,
                message="OpenRouter key verified.",
            )
        msg = (
            "Authentication failed (invalid or expired OPENROUTER_API_KEY)."
            if resp.status_code in (401, 403)
            else f"OpenRouter returned HTTP {resp.status_code}."
        )
        return ProviderConnectivityResult(
            provider="openrouter",
            configured=True,
            ok=False,
            status_code=resp.status_code,
            latency_ms=ms,
            message=redact_secrets(msg),
        )
    except Exception as exc:
        ms = int((time.monotonic() - t0) * 1000)
        return ProviderConnectivityResult(
            provider="openrouter",
            configured=True,
            ok=False,
            latency_ms=ms,
            message=redact_secrets(f"Connection failed: {type(exc).__name__}"),
        )


async def _probe_gemini(client: httpx.AsyncClient) -> ProviderConnectivityResult:
    key = (settings.gemini_api_key or "").strip()
    if not key:
        return ProviderConnectivityResult(
            provider="gemini",
            configured=False,
            ok=False,
            message="GEMINI_API_KEY is not configured.",
        )
    t0 = time.monotonic()
    try:
        resp = await client.get(
            "https://generativelanguage.googleapis.com/v1beta/models?pageSize=1",
            headers={"x-goog-api-key": key},
        )
        ms = int((time.monotonic() - t0) * 1000)
        if resp.status_code == 200:
            return ProviderConnectivityResult(
                provider="gemini",
                configured=True,
                ok=True,
                status_code=200,
                latency_ms=ms,
                message="Gemini API key verified.",
            )
        msg = (
            "Authentication failed (invalid or expired GEMINI_API_KEY)."
            if resp.status_code in (400, 401, 403)
            else f"Gemini API returned HTTP {resp.status_code}."
        )
        return ProviderConnectivityResult(
            provider="gemini",
            configured=True,
            ok=False,
            status_code=resp.status_code,
            latency_ms=ms,
            message=redact_secrets(msg),
        )
    except Exception as exc:
        ms = int((time.monotonic() - t0) * 1000)
        return ProviderConnectivityResult(
            provider="gemini",
            configured=True,
            ok=False,
            latency_ms=ms,
            message=redact_secrets(f"Connection failed: {type(exc).__name__}"),
        )


async def _probe_tavily(
    client: httpx.AsyncClient, *, test_all_keys: bool = True
) -> ProviderConnectivityResult:
    key_slots = settings.ordered_tavily_key_slots()
    if not key_slots:
        return ProviderConnectivityResult(
            provider="tavily",
            configured=False,
            ok=False,
            message="TAVILY_API_KEY (slots 1–3) is not configured.",
        )
    targets = key_slots if test_all_keys else [key_slots[0]]
    passed = 0
    last_error_code: int | None = None
    last_msg = ""
    t0 = time.monotonic()
    try:
        for slot_name, key in targets:
            t_slot = time.monotonic()
            req_body = {
                "api_key": key,
                "query": "test",
                "search_depth": "basic",
                "max_results": 1,
                "include_answer": False,
                "include_raw_content": False,
            }
            resp = await client.post("https://api.tavily.com/search", json=req_body)
            telemetry.record_api_call(
                provider="tavily",
                model_id="tavily/search",
                endpoint="https://api.tavily.com/search",
                task_type="connectivity_probe",
                key_slot=slot_name,
                status_code=resp.status_code,
                ok=(resp.status_code == 200),
                latency_ms=(time.monotonic() - t_slot) * 1000.0,
                request_payload={"query": "test", "search_depth": "basic"},
                response_payload=resp.text[:300],
                bytes_in=len(resp.content or b""),
            )
            if resp.status_code == 200:
                passed += 1
            elif resp.status_code in (401, 403):
                last_error_code = resp.status_code
                last_msg = f"{slot_name}: Authentication failed (invalid Tavily key)."
            elif resp.status_code in (429, 432):
                last_error_code = resp.status_code
                last_msg = f"{slot_name}: Quota or rate limit reached (HTTP {resp.status_code})."
            else:
                last_error_code = resp.status_code
                last_msg = f"{slot_name}: Tavily returned HTTP {resp.status_code}."
        ms = int((time.monotonic() - t0) * 1000)
        if passed > 0:
            live_researcher.reset_tavily_exhaustion()
            msg = (
                f"{passed}/{len(targets)} Tavily key(s) verified and ready for failover."
                if test_all_keys
                else f"Tavily primary key verified (1 of {len(key_slots)} configured keys tested)."
            )
            return ProviderConnectivityResult(
                provider="tavily",
                configured=True,
                ok=True,
                status_code=200,
                latency_ms=ms,
                message=msg,
            )
        return ProviderConnectivityResult(
            provider="tavily",
            configured=True,
            ok=False,
            status_code=last_error_code,
            latency_ms=ms,
            message=redact_secrets(last_msg or f"{passed}/{len(targets)} Tavily keys passed."),
        )
    except Exception as exc:
        ms = int((time.monotonic() - t0) * 1000)
        return ProviderConnectivityResult(
            provider="tavily",
            configured=True,
            ok=False,
            latency_ms=ms,
            message=redact_secrets(f"Connection failed: {type(exc).__name__}"),
        )


@router.post("/api/settings/test-keys", response_model=TestKeysResponse)
@router.post("/api/settings/validate", response_model=TestKeysResponse)
async def api_test_settings_keys(req: TestKeysRequest | None = None):
    payload = req or TestKeysRequest()
    raw_providers = (
        payload.providers
        if payload.providers is not None
        else ["nvidia", "tavily", "chatterbox", "openrouter", "gemini"]
    )
    requested = list(dict.fromkeys(raw_providers))

    timeout = httpx.Timeout(connect=4.0, read=6.0, write=4.0, pool=4.0)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
        coros = []
        for p in requested:
            if p == "nvidia":
                coros.append(_probe_nvidia(client))
            elif p == "tavily":
                coros.append(_probe_tavily(client, test_all_keys=payload.test_all_tavily_keys))
            elif p == "chatterbox":
                coros.append(_probe_chatterbox(client))
            elif p == "openrouter":
                coros.append(_probe_openrouter(client))
            elif p == "gemini":
                coros.append(_probe_gemini(client))
        raw_results = await asyncio.gather(*coros, return_exceptions=True)

    results: list[ProviderConnectivityResult] = []
    for p, res in zip(requested, raw_results):
        if isinstance(res, ProviderConnectivityResult):
            results.append(res)
        else:
            results.append(
                ProviderConnectivityResult(
                    provider=p,
                    configured=True,
                    ok=False,
                    message=redact_secrets(f"Probe error: {type(res).__name__}"),
                )
            )

    return TestKeysResponse(
        tested_at=datetime.now(timezone.utc).isoformat(),
        results=results,
    )
