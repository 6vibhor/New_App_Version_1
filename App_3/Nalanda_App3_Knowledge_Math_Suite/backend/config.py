"""Centralized configuration, runtime hot-reload, atomic .env persistence, multi-key failover pools, and DB auto-discovery."""

from __future__ import annotations

import os
import re
import secrets
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, field_validator
try:
    from pydantic_settings import (
        BaseSettings,
        PydanticBaseSettingsSource,
        SettingsConfigDict,
    )
    _HAS_PYDANTIC_SETTINGS = True
except ImportError:
    _HAS_PYDANTIC_SETTINGS = False
    PydanticBaseSettingsSource = Any  # type: ignore[misc,assignment]

    def SettingsConfigDict(**kwargs: Any) -> dict[str, Any]:  # type: ignore[misc]
        return {k: v for k, v in kwargs.items() if k not in ("env_file", "env_file_encoding")}

    def _parse_dotenv_file(path: Path | str | None) -> dict[str, str]:
        if not path:
            return {}
        p = Path(path)
        if not p.is_file():
            return {}
        out: dict[str, str] = {}
        for raw_line in p.read_text(encoding="utf-8-sig").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            if line.startswith("export "):
                line = line[len("export "):].strip()
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip()
            if len(v) >= 2 and ((v[0] == '"' and v[-1] == '"') or (v[0] == "'" and v[-1] == "'")):
                v = v[1:-1].replace('\\"', '"').replace("\\\\", "\\")
            out[k] = v
        return out

    class BaseSettings(BaseModel):  # type: ignore[no-redef]
        model_config = ConfigDict(extra="ignore", populate_by_name=True)
        _dotenv_first: bool = False

        def __init__(self, **values: Any) -> None:
            env_file = values.get("_env_file")
            dotenv_vals = _parse_dotenv_file(env_file)
            merged: dict[str, Any] = {}
            for fname, finfo in type(self).model_fields.items():
                alias = finfo.alias or fname
                if fname in values:
                    merged[fname] = values[fname]
                elif alias in values:
                    merged[alias] = values[alias]
                elif getattr(type(self), "_dotenv_first", False):
                    if alias in dotenv_vals:
                        merged[alias] = dotenv_vals[alias]
                    elif fname in dotenv_vals:
                        merged[fname] = dotenv_vals[fname]
                    elif alias in os.environ:
                        merged[alias] = os.environ[alias]
                    elif fname.upper() in os.environ:
                        merged[alias] = os.environ[fname.upper()]
                else:
                    if alias in os.environ:
                        merged[alias] = os.environ[alias]
                    elif fname.upper() in os.environ:
                        merged[alias] = os.environ[fname.upper()]
                    elif alias in dotenv_vals:
                        merged[alias] = dotenv_vals[alias]
                    elif fname in dotenv_vals:
                        merged[fname] = dotenv_vals[fname]
            super().__init__(**merged)

PathSource = Literal["explicit_env", "local_databases_dir", "private_dir_default"]

_SETTINGS_LOCK = threading.RLock()

MANAGED_ENV_KEYS: frozenset[str] = frozenset(
    {
        "NVIDIA_API_KEY",
        "NVIDIA_API_KEY_2",
        "NVIDIA_API_KEY_3",
        "NVIDIA_API_KEY_4",
        "NVIDIA_API_KEYS",
        "TAVILY_API_KEY",
        "TAVILY_API_KEY_2",
        "TAVILY_API_KEY_3",
        "TAVILY_API_KEYS",
        "CHATTERBOX_API_KEY",
        "CHATTERBOX_BASE_URL",
        "OPENROUTER_API_KEY",
        "GEMINI_API_KEY",
        "NIM_OPENAI_BASE_URL",
        "NIM_RERANK_URL",
        "NIM_OCR_URL",
        "NIM_PARSE_URL",
        "NKE_PRIVATE_DIR",
        "LANCEDB_PATH",
        "SQLITE_PATH",
        "OBSIDIAN_VAULT_PATH",
        "PAGE_BLOBS_DIR",
        "STUDIO_HOST",
        "STUDIO_PORT",
        "TAILSCALE_HOST",
        "NIM_MAX_RPM",
        "EMBED_DIMENSIONS",
    }
)

_ENV_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_ENV_LINE_RE = re.compile(r"^(?P<prefix>\s*(?:export\s+)?)(?P<key>[A-Za-z_][A-Za-z0-9_]*)\s*=.*$")
_SAFE_UNQUOTED_ENV_RE = re.compile(r"^[A-Za-z0-9_./:@,+=-]+$")
_FORBIDDEN_ENV_CHARS = ("\r", "\n", "\x00", "\x85", "\u2028", "\u2029")

_DEFAULT_NIM_OPENAI_BASE_URL = "https://integrate.api.nvidia.com/v1"
_DEFAULT_NIM_RERANK_URL = "https://ai.api.nvidia.com/v1/retrieval/nvidia/nemotron-3.5-rerank-8b/reranking"
_DEFAULT_NIM_OCR_URL = "https://ai.api.nvidia.com/v1/cv/nvidia/nemotron-ocr-v2"
_DEFAULT_NIM_PARSE_URL = "https://ai.api.nvidia.com/v1/retrieval/nvidia/nemotron-3.5-parse/parse"
_DEFAULT_CHATTERBOX_BASE_URL = "https://api.chatterbox.ai/v1/tts"
_DEFAULT_STUDIO_HOST = "127.0.0.1"


def _default_private_dir() -> Path:
    return Path.home() / ".nke_private"


def _default_vault_dir() -> Path:
    return Path.home() / "Documents" / "ObsidianVault"


def _default_page_blobs_dir() -> Path:
    return (
        Path(__file__).resolve().parent.parent
        / "Execution"
        / "nemotron_knowledge_engine_v2"
        / "data"
        / "vault"
        / "page_blobs"
    )


def _expand_path(value: Path | str) -> Path:
    return Path(os.path.expanduser(os.path.expandvars(str(value).strip())))


def _anchor_relative_path(path: Path) -> Path:
    return path if path.is_absolute() else (resolve_app_root() / path)


def resolve_app_root() -> Path:
    """Resolve the application root directory (works in source checkout and frozen PyInstaller builds)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    candidate = Path(__file__).resolve().parent.parent
    if (candidate / "databases").is_dir() or (candidate / "backend").is_dir():
        return candidate
    return Path.cwd().resolve()


def ensure_private_dir(private_dir: Path | None = None) -> tuple[Path, Path, Path]:
    """Enforce private_dir (0700), .env (0600 if present), and 256-bit .auth_token (0600)."""
    if private_dir is not None:
        pdir = _expand_path(private_dir)
    else:
        env_dir = os.environ.get("NKE_PRIVATE_DIR", "").strip()
        pdir = _expand_path(env_dir) if env_dir else _default_private_dir()

    pdir.mkdir(parents=True, exist_ok=True)
    (pdir / "sessions").mkdir(parents=True, exist_ok=True)
    (pdir / "logs").mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(pdir, 0o700)
    except OSError:
        pass

    env_path = pdir / ".env"
    if env_path.is_file():
        try:
            os.chmod(env_path, 0o600)
        except OSError:
            pass

    token_path = pdir / ".auth_token"
    if not token_path.is_file() or not token_path.read_text(encoding="utf-8").strip():
        token_path.write_text(secrets.token_hex(32), encoding="utf-8")
    try:
        os.chmod(token_path, 0o600)
    except OSError:
        pass

    return pdir, env_path, token_path


def resolve_env_file(private_dir: Path | None = None) -> Path | None:
    """Locate the active .env file dynamically without caching stale import-time state."""
    if private_dir is not None:
        candidate = _expand_path(private_dir) / ".env"
        return candidate if candidate.is_file() else None

    env_dir = os.environ.get("NKE_PRIVATE_DIR", "").strip()
    if env_dir:
        custom_env = _expand_path(env_dir) / ".env"
        return custom_env if custom_env.is_file() else None

    default_env = _default_private_dir() / ".env"
    if default_env.is_file():
        return default_env

    for fallback in (resolve_app_root() / ".env", Path.cwd() / ".env"):
        if fallback.is_file():
            return fallback
    return None


def _resolve_env_file() -> str:
    """Backward-compatible wrapper returning str path (or '')."""
    found = resolve_env_file()
    return str(found) if found else ""


def _validate_env_kv(key: str, value: str | None) -> None:
    if not isinstance(key, str) or not _ENV_KEY_RE.fullmatch(key):
        raise ValueError(f"Invalid environment variable name: {key!r}")
    if value is None:
        return
    if not isinstance(value, str):
        raise TypeError(f"Environment value for {key} must be str or None")
    for ch in _FORBIDDEN_ENV_CHARS:
        if ch in value:
            raise ValueError(f"Environment value for {key} contains forbidden control character")


def _format_env_value(value: str) -> str:
    if value == "":
        return ""
    if _SAFE_UNQUOTED_ENV_RE.fullmatch(value) and not value.startswith(("#", '"', "'")):
        return value
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def write_env_updates(
    updates: dict[str, str | None],
    private_dir: Path | None = None,
    *,
    sync_os_environ: bool = True,
) -> Path:
    """Atomically update or remove keys in ~/.nke_private/.env while preserving comments and 0600 permissions."""
    for key, val in updates.items():
        _validate_env_kv(key, val)

    with _SETTINGS_LOCK:
        pdir, env_path, _ = ensure_private_dir(private_dir)
        existing_lines: list[str] = []
        if env_path.is_file():
            raw_text = env_path.read_text(encoding="utf-8-sig")
            normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n")
            existing_lines = normalized.split("\n")
            if existing_lines and existing_lines[-1] == "":
                existing_lines.pop()

        new_lines: list[str] = []
        handled: set[str] = set()
        for line in existing_lines:
            m = _ENV_LINE_RE.match(line)
            if not m:
                new_lines.append(line)
                continue
            key = m.group("key")
            if key not in updates:
                new_lines.append(line)
                continue
            if key in handled:
                continue
            handled.add(key)
            val = updates[key]
            if val is None:
                continue
            new_lines.append(f"{m.group('prefix')}{key}={_format_env_value(val)}")

        for key, val in updates.items():
            if key in handled or val is None:
                continue
            new_lines.append(f"{key}={_format_env_value(val)}")

        payload = ("\n".join(new_lines) + "\n") if new_lines else ""

        tmp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                dir=pdir,
                prefix=".env.",
                suffix=".tmp",
                delete=False,
            ) as tmp:
                tmp_path = Path(tmp.name)
                tmp.write(payload)
                tmp.flush()
                try:
                    os.fsync(tmp.fileno())
                except OSError:
                    pass

            if os.name != "nt":
                try:
                    os.chmod(tmp_path, 0o600)
                except OSError:
                    pass

            attempts = 5 if os.name == "nt" else 1
            for idx in range(attempts):
                try:
                    os.replace(tmp_path, env_path)
                    tmp_path = None
                    break
                except PermissionError:
                    if idx >= attempts - 1:
                        raise
                    time.sleep(0.025)

            try:
                os.chmod(env_path, 0o600)
            except OSError:
                pass
        finally:
            if tmp_path is not None:
                try:
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    pass

        if sync_os_environ:
            for key, val in updates.items():
                if val is None or val == "":
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = val

        return env_path


class StudioSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=None,
        env_file_encoding="utf-8-sig",
        extra="ignore",
        populate_by_name=True,
    )

    # API Keys (4 NVIDIA NIM failover keys @ 40 RPM each + 3 Tavily failover keys + 1 Chatterbox TTS key + cloud fallbacks)
    nvidia_api_key: str = Field(default="", alias="NVIDIA_API_KEY")
    nvidia_api_key_2: str = Field(default="", alias="NVIDIA_API_KEY_2")
    nvidia_api_key_3: str = Field(default="", alias="NVIDIA_API_KEY_3")
    nvidia_api_key_4: str = Field(default="", alias="NVIDIA_API_KEY_4")
    nvidia_api_keys: str = Field(default="", alias="NVIDIA_API_KEYS")

    tavily_api_key: str = Field(default="", alias="TAVILY_API_KEY")
    tavily_api_key_2: str = Field(default="", alias="TAVILY_API_KEY_2")
    tavily_api_key_3: str = Field(default="", alias="TAVILY_API_KEY_3")
    tavily_api_keys: str = Field(default="", alias="TAVILY_API_KEYS")

    chatterbox_api_key: str = Field(default="", alias="CHATTERBOX_API_KEY")
    chatterbox_base_url: str = Field(default=_DEFAULT_CHATTERBOX_BASE_URL, alias="CHATTERBOX_BASE_URL")

    openrouter_api_key: str = Field(default="", alias="OPENROUTER_API_KEY")
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")

    # NIM Endpoints
    nim_openai_base_url: str = Field(
        default=_DEFAULT_NIM_OPENAI_BASE_URL, alias="NIM_OPENAI_BASE_URL"
    )
    nim_rerank_url: str = Field(default=_DEFAULT_NIM_RERANK_URL, alias="NIM_RERANK_URL")
    nim_ocr_url: str = Field(default=_DEFAULT_NIM_OCR_URL, alias="NIM_OCR_URL")
    nim_parse_url: str = Field(default=_DEFAULT_NIM_PARSE_URL, alias="NIM_PARSE_URL")

    # Paths (optional overrides default to None so empty env values trigger auto-discovery/default)
    private_dir: Path = Field(default_factory=_default_private_dir, alias="NKE_PRIVATE_DIR")
    lancedb_path: Path | None = Field(default=None, alias="LANCEDB_PATH")
    sqlite_path: Path | None = Field(default=None, alias="SQLITE_PATH")
    obsidian_vault_path: Path | None = Field(default=None, alias="OBSIDIAN_VAULT_PATH")
    page_blobs_dir: Path = Field(default_factory=_default_page_blobs_dir, alias="PAGE_BLOBS_DIR")

    # Server & Rate-Limit Controls
    studio_host: str = Field(default=_DEFAULT_STUDIO_HOST, alias="STUDIO_HOST")
    studio_port: int = Field(default=8783, alias="STUDIO_PORT")
    tailscale_host: str = Field(default="", alias="TAILSCALE_HOST")
    nim_max_rpm: int = Field(default=32, alias="NIM_MAX_RPM")
    embed_dimensions: int = Field(default=1024, alias="EMBED_DIMENSIONS")
    embed_max_batch_items: int = 64
    embed_max_batch_tokens: int = 24000
    embed_visual_batch_items: int = 4

    _loaded_env_file: Path | None = PrivateAttr(default=None)
    _reload_count: int = PrivateAttr(default=0)

    def __init__(self, **values: Any) -> None:
        if "_env_file" not in values:
            found = resolve_env_file()
            values["_env_file"] = str(found) if found else None
        super().__init__(**values)
        env_arg = values.get("_env_file")
        if isinstance(env_arg, (str, Path)):
            cand = Path(env_arg)
            if cand.is_file():
                self._loaded_env_file = cand

    @field_validator("lancedb_path", "sqlite_path", "obsidian_vault_path", mode="before")
    @classmethod
    def _empty_optional_path_to_none(cls, v: Any) -> Path | None:
        if v is None:
            return None
        if isinstance(v, Path):
            return v
        if isinstance(v, str):
            stripped = v.strip()
            return None if not stripped else Path(stripped)
        return v

    @field_validator("private_dir", mode="before")
    @classmethod
    def _coerce_private_dir(cls, v: Any) -> Path:
        if v is None or (isinstance(v, str) and not v.strip()):
            return _default_private_dir()
        return Path(str(v).strip())

    @field_validator("page_blobs_dir", mode="before")
    @classmethod
    def _coerce_page_blobs_dir(cls, v: Any) -> Path:
        if v is None or (isinstance(v, str) and not v.strip()):
            return _default_page_blobs_dir()
        return _expand_path(v)

    @field_validator("nim_openai_base_url", mode="before")
    @classmethod
    def _coerce_nim_openai_base_url(cls, v: Any) -> str:
        if v is None or (isinstance(v, str) and not v.strip()):
            return _DEFAULT_NIM_OPENAI_BASE_URL
        return str(v).strip()

    @field_validator("nim_rerank_url", mode="before")
    @classmethod
    def _coerce_nim_rerank_url(cls, v: Any) -> str:
        if v is None or (isinstance(v, str) and not v.strip()):
            return _DEFAULT_NIM_RERANK_URL
        return str(v).strip()

    @field_validator("nim_ocr_url", mode="before")
    @classmethod
    def _coerce_nim_ocr_url(cls, v: Any) -> str:
        if v is None or (isinstance(v, str) and not v.strip()):
            return _DEFAULT_NIM_OCR_URL
        return str(v).strip()

    @field_validator("nim_parse_url", mode="before")
    @classmethod
    def _coerce_nim_parse_url(cls, v: Any) -> str:
        if v is None or (isinstance(v, str) and not v.strip()):
            return _DEFAULT_NIM_PARSE_URL
        return str(v).strip()

    @field_validator("chatterbox_base_url", mode="before")
    @classmethod
    def _coerce_chatterbox_base_url(cls, v: Any) -> str:
        if v is None or (isinstance(v, str) and not v.strip()):
            return _DEFAULT_CHATTERBOX_BASE_URL
        return str(v).strip()

    @field_validator("studio_host", mode="before")
    @classmethod
    def _coerce_studio_host(cls, v: Any) -> str:
        if v is None or (isinstance(v, str) and not v.strip()):
            return _DEFAULT_STUDIO_HOST
        return str(v).strip()

    @field_validator("studio_port", mode="before")
    @classmethod
    def _coerce_studio_port(cls, v: Any) -> Any:
        if v is None or (isinstance(v, str) and not v.strip()):
            return 8783
        return v

    @field_validator("nim_max_rpm", mode="before")
    @classmethod
    def _coerce_nim_max_rpm(cls, v: Any) -> Any:
        if v is None or (isinstance(v, str) and not v.strip()):
            return 32
        return v

    @field_validator("embed_dimensions", mode="before")
    @classmethod
    def _coerce_embed_dimensions(cls, v: Any) -> Any:
        if v is None or (isinstance(v, str) and not v.strip()):
            return 1024
        return v

    def reload(
        self,
        env_file: Path | str | None = None,
        *,
        prefer_env_file: bool = True,
    ) -> StudioSettings:
        """Transactionally reload settings from .env into this singleton in-place."""
        with _SETTINGS_LOCK:
            if env_file is not None:
                target_env: Path | None = _expand_path(env_file)
            else:
                target_env = resolve_env_file()
                if target_env is None:
                    fallback = self.expanded_private_dir() / ".env"
                    if fallback.is_file():
                        target_env = fallback

            loader_cls = _DotEnvFirstStudioSettings if prefer_env_file else StudioSettings
            env_arg = str(target_env) if (target_env is not None and target_env.is_file()) else None
            fresh = loader_cls(_env_file=env_arg)

            for field_name in type(self).model_fields:
                object.__setattr__(self, field_name, getattr(fresh, field_name))

            self._loaded_env_file = target_env if env_arg else None
            self._reload_count += 1
            return self

    def single_nvidia_key(self) -> str:
        """Return primary NVIDIA API key (or first fallback key if primary is unset)."""
        with _SETTINGS_LOCK:
            raw = (self.nvidia_api_key or "").strip()
            if raw:
                return raw.split(",")[0].strip()
            for fb in (self.nvidia_api_key_2, self.nvidia_api_key_3, self.nvidia_api_key_4, self.nvidia_api_keys):
                s = (fb or "").strip()
                if s:
                    return s.split(",")[0].strip()
        return ""

    def ordered_nvidia_key_slots(self) -> list[tuple[str, str]]:
        """Return ordered (slot_name, api_key) pairs across up to 4 NVIDIA keys (Key 1 -> Key 2 -> Key 3 -> Key 4)."""
        with _SETTINGS_LOCK:
            raw_slots = [
                ("NVIDIA_KEY_1", (self.nvidia_api_key or "").strip()),
                ("NVIDIA_KEY_2", (self.nvidia_api_key_2 or "").strip()),
                ("NVIDIA_KEY_3", (self.nvidia_api_key_3 or "").strip()),
                ("NVIDIA_KEY_4", (self.nvidia_api_key_4 or "").strip()),
            ]
            csv_extra = [k.strip() for k in (self.nvidia_api_keys or "").split(",") if k.strip()]

        slots: list[tuple[str, str]] = []
        seen: set[str] = set()
        for slot_name, val in raw_slots:
            if not val:
                continue
            parts = [p.strip() for p in val.split(",") if p.strip()]
            first = parts[0] if parts else ""
            if first and first not in seen:
                slots.append((slot_name, first))
                seen.add(first)
            for extra in parts[1:]:
                if extra not in seen and len(slots) < 4:
                    slots.append((f"NVIDIA_KEY_{len(slots) + 1}", extra))
                    seen.add(extra)
        for extra in csv_extra:
            if extra not in seen and len(slots) < 4:
                slots.append((f"NVIDIA_KEY_{len(slots) + 1}", extra))
                seen.add(extra)
        return slots

    def ordered_nvidia_keys(self) -> list[str]:
        """Return ordered list of up to 4 configured NVIDIA API keys for sequential failover."""
        return [k for _, k in self.ordered_nvidia_key_slots()]

    def ordered_tavily_key_slots(self) -> list[tuple[str, str]]:
        """Return ordered (slot_name, api_key) pairs across up to 3 Tavily keys (Key 1 -> Key 2 -> Key 3)."""
        with _SETTINGS_LOCK:
            explicit_slots = [
                ("TAVILY_KEY_1", (self.tavily_api_key or "").strip()),
                ("TAVILY_KEY_2", (self.tavily_api_key_2 or "").strip()),
                ("TAVILY_KEY_3", (self.tavily_api_key_3 or "").strip()),
            ]
            csv_keys = [k.strip() for k in (self.tavily_api_keys or "").split(",") if k.strip()]

        slots: list[tuple[str, str]] = []
        seen: set[str] = set()
        # If TAVILY_API_KEYS csv is populated and explicit slots 2/3 are empty, merge cleanly
        for slot_name, val in explicit_slots:
            if val and val not in seen:
                slots.append((slot_name, val))
                seen.add(val)
        for extra in csv_keys:
            if extra not in seen and len(slots) < 20:
                slots.append((f"TAVILY_KEY_{len(slots) + 1}", extra))
                seen.add(extra)
        return slots

    def ordered_tavily_keys(self) -> list[str]:
        """Return ordered Tavily API keys from TAVILY_API_KEYS and TAVILY_API_KEY_1..3."""
        with _SETTINGS_LOCK:
            csv_keys = [k.strip() for k in (self.tavily_api_keys or "").split(",") if k.strip()]
            indiv = [
                (self.tavily_api_key or "").strip(),
                (self.tavily_api_key_2 or "").strip(),
                (self.tavily_api_key_3 or "").strip(),
            ]
        combined: list[str] = []
        for k in csv_keys + [x for x in indiv if x]:
            if k and k not in combined:
                combined.append(k)
        return combined

    def resolve_lancedb_info(self, private_dir: Path | None = None) -> tuple[Path, PathSource]:
        """Resolve LanceDB path and discovery source (explicit > ./databases/library.lancedb > <private_dir>)."""
        with _SETTINGS_LOCK:
            explicit = self.lancedb_path
            priv = _expand_path(private_dir) if private_dir is not None else self.expanded_private_dir()
        if explicit is not None and str(explicit).strip():
            return _anchor_relative_path(_expand_path(explicit)), "explicit_env"
        local_candidate = resolve_app_root() / "databases" / "library.lancedb"
        if local_candidate.is_dir():
            return local_candidate, "local_databases_dir"
        return priv / "library.lancedb", "private_dir_default"

    def resolve_sqlite_info(self, private_dir: Path | None = None) -> tuple[Path, PathSource]:
        """Resolve SQLite path and discovery source (explicit > ./databases/catalog.sqlite > <private_dir>)."""
        with _SETTINGS_LOCK:
            explicit = self.sqlite_path
            priv = _expand_path(private_dir) if private_dir is not None else self.expanded_private_dir()
        if explicit is not None and str(explicit).strip():
            return _anchor_relative_path(_expand_path(explicit)), "explicit_env"
        local_candidate = resolve_app_root() / "databases" / "catalog.sqlite"
        if local_candidate.is_file():
            return local_candidate, "local_databases_dir"
        return priv / "catalog.sqlite", "private_dir_default"

    def expanded_lancedb_path(self) -> Path:
        return self.resolve_lancedb_info()[0]

    def expanded_sqlite_path(self) -> Path:
        return self.resolve_sqlite_info()[0]

    def expanded_obsidian_path(self) -> Path:
        with _SETTINGS_LOCK:
            explicit = self.obsidian_vault_path
        if explicit is not None and str(explicit).strip():
            return _anchor_relative_path(_expand_path(explicit))
        return _default_vault_dir()

    def expanded_private_dir(self) -> Path:
        with _SETTINGS_LOCK:
            return _expand_path(self.private_dir)

    def active_env_file(self) -> Path:
        return self.expanded_private_dir() / ".env"


class _DotEnvFirstStudioSettings(StudioSettings):
    """Internal loader prioritizing .env over startup os.environ during explicit hot-reloads."""

    _dotenv_first = True

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (init_settings, dotenv_settings, env_settings, file_secret_settings)


def reload_settings(
    env_file: Path | str | None = None,
    *,
    prefer_env_file: bool = True,
) -> StudioSettings:
    """Hot-reload the module-level settings singleton in place."""
    return settings.reload(env_file=env_file, prefer_env_file=prefer_env_file)


def mask_secret(value: str) -> str:
    """Return a non-reversible masked preview of a secret for UI display."""
    s = (value or "").strip()
    if not s:
        return ""
    if len(s) < 16:
        return "••••••••"
    return f"{s[:6]}••••{s[-4:]}"


def mask_secret_list(csv_value: str) -> list[str]:
    """Mask each unique key in a comma-separated secret string."""
    items = [k.strip() for k in (csv_value or "").split(",") if k.strip()]
    return [mask_secret(k) for k in dict.fromkeys(items)]


DOMAIN_PROFILES: dict[str, dict[str, Any]] = {
    "Mathematics & Quantitative Prerequisites": {
        "profile": "math_proof",
        "parent_tokens": 2600,
        "child_tokens": 450,
        "bm25_weight": 0.45,
        "dense_weight": 0.55,
        "index_visual_pages": True,
    },
    "Economics": {
        "profile": "econ_finance_tables",
        "parent_tokens": 3000,
        "child_tokens": 500,
        "bm25_weight": 0.45,
        "dense_weight": 0.55,
        "index_visual_pages": True,
    },
    "Financial Accounting & Statement Analysis": {
        "profile": "econ_finance_tables",
        "parent_tokens": 3000,
        "child_tokens": 500,
        "bm25_weight": 0.45,
        "dense_weight": 0.55,
        "index_visual_pages": True,
    },
    "Finance": {
        "profile": "econ_finance_tables",
        "parent_tokens": 3000,
        "child_tokens": 500,
        "bm25_weight": 0.45,
        "dense_weight": 0.55,
        "index_visual_pages": True,
    },
    "Game Theory & Decision Science": {
        "profile": "math_proof",
        "parent_tokens": 2600,
        "child_tokens": 450,
        "bm25_weight": 0.45,
        "dense_weight": 0.55,
        "index_visual_pages": True,
    },
    "Philosophy": {
        "profile": "philosophy_prose",
        "parent_tokens": 3200,
        "child_tokens": 550,
        "bm25_weight": 0.40,
        "dense_weight": 0.60,
        "index_visual_pages": False,
    },
    "Political Philosophy": {
        "profile": "philosophy_prose",
        "parent_tokens": 3200,
        "child_tokens": 550,
        "bm25_weight": 0.40,
        "dense_weight": 0.60,
        "index_visual_pages": False,
    },
    "Political Economy & Institutions": {
        "profile": "econ_finance_tables",
        "parent_tokens": 3000,
        "child_tokens": 500,
        "bm25_weight": 0.45,
        "dense_weight": 0.55,
        "index_visual_pages": True,
    },
    "Comparative Politics & Geo": {
        "profile": "philosophy_prose",
        "parent_tokens": 3000,
        "child_tokens": 500,
        "bm25_weight": 0.40,
        "dense_weight": 0.60,
        "index_visual_pages": False,
    },
    "Econometrics & Causal Inference": {
        "profile": "math_proof",
        "parent_tokens": 2800,
        "child_tokens": 450,
        "bm25_weight": 0.45,
        "dense_weight": 0.55,
        "index_visual_pages": True,
    },
    "Macroeconomics & Monetary Policy": {
        "profile": "econ_finance_tables",
        "parent_tokens": 3000,
        "child_tokens": 500,
        "bm25_weight": 0.45,
        "dense_weight": 0.55,
        "index_visual_pages": True,
    },
    "Microeconomics & Mechanism Design": {
        "profile": "math_proof",
        "parent_tokens": 2800,
        "child_tokens": 450,
        "bm25_weight": 0.45,
        "dense_weight": 0.55,
        "index_visual_pages": True,
    },
}


def get_domain_profile(domain: str | None) -> dict[str, Any]:
    if domain and domain in DOMAIN_PROFILES:
        return DOMAIN_PROFILES[domain]
    return {
        "profile": "general",
        "parent_tokens": 3000,
        "child_tokens": 500,
        "bm25_weight": 0.40,
        "dense_weight": 0.60,
        "index_visual_pages": True,
    }


_HEADER_SECRET_RE = re.compile(
    r"""(["']?\b(?:x-studio-token|x-api-key|x-goog-api-key|authorization)\b["']?\s*[:=]\s*["']?)(?:Bearer\s+)?[^\s"'<>)}\],;]+""",
    re.IGNORECASE,
)
_SECRET_REDACT_RE = re.compile(
    r"(nvapi-[A-Za-z0-9_\-]+|tvly-[A-Za-z0-9_-]+|cb-[A-Za-z0-9_\-]+|AIza[0-9A-Za-z_\-]+|sk-or-(?:v1-)?[0-9A-Za-z_\-]+|sk-(?:proj-|ant-)[0-9A-Za-z_\-]{12,}|Bearer\s+[^\s\"'<>)}\],;]+|(?:^|(?<=[\s\"'(=]))(?:[A-Za-z]:[\\/]|~[\\/]|%USERPROFILE%[\\/]|/)[^\r\n\"'<>|]*?\.nke_private[^\s\"'<>|]*)",
    re.IGNORECASE,
)
_URL_PARAM_SECRET_RE = re.compile(
    r"([?&](?:key|api_key|apikey|token|access_token|auth_token|x-api-key|secret)=)[^&\s\"'<>)}\]]+",
    re.IGNORECASE,
)


def redact_secrets(text: str) -> str:
    """Mask API keys, bearer/header tokens, and private directory paths in logs and errors."""
    if not text:
        return ""
    masked = text
    live_secrets: list[str] = []
    try:
        with _SETTINGS_LOCK:
            for candidate in (
                *settings.ordered_nvidia_keys(),
                *settings.ordered_tavily_keys(),
                (settings.chatterbox_api_key or "").strip(),
                (settings.openrouter_api_key or "").strip(),
                (settings.gemini_api_key or "").strip(),
            ):
                if candidate and len(candidate) >= 12:
                    live_secrets.append(candidate)
    except NameError:
        pass
    for sec in sorted(set(live_secrets), key=len, reverse=True):
        if sec in masked:
            masked = masked.replace(sec, "[REDACTED]")

    masked = _HEADER_SECRET_RE.sub(r"\1[REDACTED]", masked)
    masked = _SECRET_REDACT_RE.sub("[REDACTED]", masked)
    return _URL_PARAM_SECRET_RE.sub(r"\1[REDACTED]", masked)


settings = StudioSettings()
