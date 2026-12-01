"""Baseline security/config/routing tests + Team 1 contract tests (settings API, hot-reload, DB discovery, modular routers)."""

from __future__ import annotations

import contextlib
import importlib
import importlib.util
import inspect
import os
import pkgutil
import sqlite3
import stat
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient

import backend.config as config_mod
from backend.config import (
    DOMAIN_PROFILES,
    StudioSettings,
    ensure_private_dir,
    get_domain_profile,
    redact_secrets,
    settings,
)
from backend.nemotron_control_plane.storage import StateStore
from backend.rag_store import BookRAGStore
from backend.server import create_app
from tests.conftest import require_or_skip


def _make_isolated_app(
    tmp_path: Path,
    *,
    name: str = "inst",
    lancedb_dir: Path | None = None,
    sqlite_path: Path | None = None,
) -> tuple[Any, StateStore, Path, dict[str, str]]:
    root = tmp_path / name
    pdir = root / "private"
    vdir = root / "vault"
    imgs = root / "images"
    pdir.mkdir(parents=True, exist_ok=True)
    vdir.mkdir(parents=True, exist_ok=True)
    imgs.mkdir(parents=True, exist_ok=True)

    db_path = sqlite_path or (pdir / "catalog.sqlite")
    ldb_path = lancedb_dir or (root / "library.lancedb")

    store = StateStore(sqlite_path=db_path, private_dir=pdir, obsidian_vault_path=vdir)
    rag = BookRAGStore(lancedb_dir=ldb_path, sqlite_path=store.sqlite_path, embed_dim=8)
    app = create_app(
        store=store,
        rag=rag,
        private_dir=pdir,
        puzzle_images_dir=imgs,
    )
    headers = {
        "Host": f"127.0.0.1:{settings.studio_port}",
        "Authorization": f"Bearer {app.state.auth_secret}",
        "Sec-Fetch-Site": "same-origin",
    }
    return app, store, pdir, headers


# =============================================================================
# Baseline-Active Tests (run and pass immediately on unmerged baseline)
# =============================================================================


def test_ensure_private_dir_permissions_token_and_subdirs(tmp_path: Path) -> None:
    target = tmp_path / ".nke_private_test"
    pdir, env_path, token_path = ensure_private_dir(target)

    assert pdir == target
    assert env_path == target / ".env"
    assert token_path == target / ".auth_token"
    assert (pdir / "sessions").is_dir()
    assert (pdir / "logs").is_dir()

    # Permissions on POSIX filesystems
    if os.name == "posix":
        assert stat.S_IMODE(pdir.stat().st_mode) == 0o700
        assert stat.S_IMODE(token_path.stat().st_mode) == 0o600

    first_token = token_path.read_text(encoding="utf-8").strip()
    assert len(first_token) == 64  # 256-bit hex (32 bytes)
    int(first_token, 16)  # valid hexadecimal

    # Re-calling preserves existing .auth_token and enforces 0600 on .env if present
    env_path.write_text("NVIDIA_API_KEY=nvapi-test\n", encoding="utf-8")
    os.chmod(env_path, 0o644)
    _, _, token_path_2 = ensure_private_dir(target)
    assert token_path_2.read_text(encoding="utf-8").strip() == first_token
    if os.name == "posix":
        assert stat.S_IMODE(env_path.stat().st_mode) == 0o600


def test_redact_secrets_masks_all_patterns_without_corrupting_normal_text() -> None:
    normal = "Economics lecture: equilibrium price is 42.50 USD on 2026-11-30."
    assert redact_secrets(normal) == normal

    samples = [
        ("key=nvapi-AbCdEf123456_xyz-99", "nvapi-AbCdEf123456_xyz-99"),
        ("tavily tvly-dev-SecretToken12345", "tvly-dev-SecretToken12345"),
        ("google AIzaSyD1234567890_abcdef-XYZ", "AIzaSyD1234567890_abcdef-XYZ"),
        ("openrouter sk-or-v1-99887766554433221100", "sk-or-v1-99887766554433221100"),
        ("header Authorization: Bearer super.secret.jwt_token_123", "super.secret.jwt_token_123"),
        ("https://api.example.com/v1?api_key=MY_SECRET_KEY&foo=bar", "MY_SECRET_KEY"),
        ("https://127.0.0.1:8788/auth/bootstrap?token=deadbeefcafe1234&redirect=0", "deadbeefcafe1234"),
        ("failed reading /home/alice/.nke_private/.env file", "/home/alice/.nke_private/.env"),
        (r"failed reading C:\Users\alice\.nke_private\.auth_token now", r"C:\Users\alice\.nke_private\.auth_token"),
    ]
    for raw, secret in samples:
        redacted = redact_secrets(raw)
        assert secret not in redacted, f"Secret leaked in redacted output: {redacted!r}"
        assert "[REDACTED]" in redacted


def test_studio_settings_single_nvidia_key_and_domain_profiles() -> None:
    s_multi = StudioSettings(NVIDIA_API_KEY="  nvapi-first-key , nvapi-second-key , nvapi-third  ")
    assert s_multi.single_nvidia_key() == "nvapi-first-key"

    s_empty = StudioSettings(NVIDIA_API_KEY="   ")
    assert s_empty.single_nvidia_key() == ""

    # Known domain profile
    econ = get_domain_profile("Economics")
    assert econ == DOMAIN_PROFILES["Economics"]
    assert econ["profile"] == "econ_finance_tables"

    phil = get_domain_profile("Philosophy")
    assert phil["profile"] == "philosophy_prose"
    assert phil["index_visual_pages"] is False

    # Unknown / None domain falls back to general
    fallback_unknown = get_domain_profile("Underwater Basket Weaving")
    assert fallback_unknown["profile"] == "general"
    assert get_domain_profile(None)["profile"] == "general"


def test_auth_and_security_middleware_matrix(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "studio_port", 8788)
    app, _, _, _ = _make_isolated_app(tmp_path, name="sec")
    token = app.state.auth_secret
    base_url = "http://127.0.0.1:8788"

    with TestClient(app, base_url=base_url) as client:
        # 1. Invalid Host header -> 403 INVALID_HOST
        r_host = client.get(
            "/api/health",
            headers={"Host": "evil.attacker.example:8788", "Authorization": f"Bearer {token}"},
        )
        assert r_host.status_code == 403
        assert r_host.json()["error_code"] == "INVALID_HOST"

        # 2. /api/health without auth -> 401 UNAUTHORIZED
        r_noauth = client.get("/api/health")
        assert r_noauth.status_code == 401
        assert r_noauth.json()["error_code"] == "UNAUTHORIZED"

        # 3. /api/health with Bearer -> 200
        r_bearer = client.get("/api/health", headers={"Authorization": f"Bearer {token}"})
        assert r_bearer.status_code == 200
        assert r_bearer.json()["status"] == "ok"

        # 4. /auth/bootstrap with invalid token -> 401 INVALID_TOKEN
        r_bad_boot = client.get("/auth/bootstrap", params={"token": "wrong_token", "redirect": 0})
        assert r_bad_boot.status_code == 401
        assert r_bad_boot.json()["error_code"] == "INVALID_TOKEN"

        # 5. /auth/bootstrap with valid token -> sets HttpOnly + SameSite=Strict cookie
        r_boot = client.get("/auth/bootstrap", params={"token": token, "redirect": 0})
        assert r_boot.status_code == 200
        set_cookie = r_boot.headers.get("set-cookie", "")
        assert "nke_session=" in set_cookie
        assert "httponly" in set_cookie.lower()
        assert "samesite=strict" in set_cookie.lower()

        # 6. /api/health with cookie -> 200
        r_cookie_health = client.get("/api/health")
        assert r_cookie_health.status_code == 200

        # 7. POST /api/* with cookie ONLY (no Bearer, no Sec-Fetch-Site) -> 403 CSRF_REJECTED
        r_csrf_missing = client.post("/api/obsidian/sync")
        assert r_csrf_missing.status_code == 403
        assert r_csrf_missing.json()["error_code"] == "CSRF_REJECTED"

        # 8. POST /api/* with Sec-Fetch-Site: cross-site (even with Bearer) -> 403 CSRF_REJECTED
        r_csrf_cross = client.post(
            "/api/obsidian/sync",
            headers={"Sec-Fetch-Site": "cross-site", "Authorization": f"Bearer {token}"},
        )
        assert r_csrf_cross.status_code == 403
        assert r_csrf_cross.json()["error_code"] == "CSRF_REJECTED"

        # 9. POST /api/* with cookie + Sec-Fetch-Site: same-origin -> 200
        r_csrf_ok = client.post("/api/obsidian/sync", headers={"Sec-Fetch-Site": "same-origin"})
        assert r_csrf_ok.status_code == 200


def test_route_inventory_precedence_and_api_404_isolation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "studio_port", 8788)
    app, _, _, headers = _make_isolated_app(tmp_path, name="routes")

    openapi_paths = set(app.openapi()["paths"].keys())
    required_core_paths = {
        "/auth/bootstrap",
        "/api/health",
        "/api/curriculum/next",
        "/api/curriculum/sequence",
        "/api/analytics/overview",
        "/api/conundrum/random",
        "/api/sessions",
        "/api/runs",
        "/api/runs/{job_id}",
        "/api/runs/{job_id}/events",
        "/api/session/{session_id}",
        "/api/session/{session_id}/turn",
        "/api/session/{session_id}/math-submit",
        "/api/puzzles",
        "/api/puzzles/match",
        "/api/puzzles/image",
        "/api/puzzles/{puzzle_id}",
        "/api/puzzles/{puzzle_id}/clue",
        "/api/puzzles/{puzzle_id}/submit",
        "/api/puzzles/{puzzle_id}/reveal",
        "/api/puzzles/{puzzle_id}/chat",
        "/api/cases",
        "/api/cases/{case_id}",
        "/api/cases/{case_id}/step",
        "/api/written-comm",
        "/api/written-comm/{comm_id}",
        "/api/written-comm/{comm_id}/step",
        "/api/written-comm/{comm_id}/rewind",
        "/api/written-comm/{comm_id}/reflect",
        "/api/obsidian/sync",
    }
    missing = required_core_paths - openapi_paths
    assert not missing, f"Core routes missing from OpenAPI schema: {sorted(missing)}"

    with TestClient(app, base_url="http://127.0.0.1:8788") as client:
        # /api/puzzles/match must hit the match handler (200 {"puzzles": []}), NOT /{puzzle_id} (404)
        r_match = client.get("/api/puzzles/match", params={"unit_id": "nonexistent_unit"}, headers=headers)
        assert r_match.status_code == 200
        assert "puzzles" in r_match.json()

        # /api/puzzles/image must hit the image handler (400 INVALID_IMAGE_PATH on traversal), NOT /{puzzle_id}
        r_img = client.get("/api/puzzles/image", params={"file": "../escape.png"}, headers=headers)
        assert r_img.status_code == 400
        assert r_img.json()["error_code"] == "INVALID_IMAGE_PATH"

        # Nonexistent /api/* path must return JSON 404 NOT_FOUND, never SPA index.html
        r_404 = client.get("/api/nonexistent_route_xyz", headers=headers)
        assert r_404.status_code == 404
        body_404 = r_404.json()
        assert body_404["error_code"] == "NOT_FOUND"


def test_multi_instance_create_app_isolation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "studio_port", 8788)
    app1, _, _, headers1 = _make_isolated_app(tmp_path, name="app1")
    app2, _, _, headers2 = _make_isolated_app(tmp_path, name="app2")

    assert app1.state.auth_secret != app2.state.auth_secret
    assert app1.state.store is not app2.state.store
    assert app1.state.rag is not app2.state.rag

    with TestClient(app1, base_url="http://127.0.0.1:8788") as c1, TestClient(
        app2, base_url="http://127.0.0.1:8788"
    ) as c2:
        # Cross-instance token must be rejected
        r_cross = c2.get("/api/health", headers=headers1)
        assert r_cross.status_code == 401

        # Mutating app1 (creating a case) must NOT leak into app2
        r_create = c1.post("/api/cases", json={"tier": 1}, headers=headers1)
        assert r_create.status_code == 200

        cases_1 = c1.get("/api/cases", headers=headers1).json()["cases"]
        cases_2 = c2.get("/api/cases", headers=headers2).json()["cases"]
        assert len(cases_1) == 1
        assert len(cases_2) == 0


# =============================================================================
# Team 1 Contract Tests (skip on unmerged baseline; hard-fail under STRICT)
# =============================================================================


def _find_reload_callable():
    for attr in ("reload", "reload_from_env", "reload_env", "refresh", "refresh_settings"):
        fn = getattr(config_mod.settings, attr, None)
        if callable(fn):
            return fn
    for attr in ("reload_settings", "reload_from_env", "reload_env", "reload", "refresh", "refresh_settings"):
        fn = getattr(config_mod, attr, None)
        if callable(fn):
            return fn
    return None


def _call_reload(reload_fn, env_path: Path) -> Any:
    sig = inspect.signature(reload_fn)
    params = list(sig.parameters.values())
    if not params:
        return reload_fn()
    for p in params:
        if p.name in ("env_file", "env_path", "path", "dotenv_path", "file_path"):
            return reload_fn(**{p.name: env_path})
        if p.name in ("private_dir",):
            return reload_fn(**{p.name: env_path.parent})
    # Try zero-arg if all params have defaults, else pass env_path positionally
    if all(p.default is not inspect.Parameter.empty for p in params):
        return reload_fn()
    return reload_fn(env_path)


def _collect_key_names(obj: Any) -> set[str]:
    found: set[str] = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str):
                found.add(k)
            if k in ("name", "key", "env_var") and isinstance(v, str):
                found.add(v)
            found.update(_collect_key_names(v))
    elif isinstance(obj, list):
        for item in obj:
            found.update(_collect_key_names(item))
    return found


def _db_is_present(entry: Any) -> bool:
    if isinstance(entry, bool):
        return entry
    if isinstance(entry, dict):
        for flag in ("exists", "present", "available"):
            if flag in entry:
                return bool(entry[flag])
    raise AssertionError(f"Expected exists/present/available flag in DB status entry: {entry!r}")


@pytest.mark.team1_contract
def test_team1_settings_runtime_hot_reload(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    reload_fn = _find_reload_callable()
    require_or_skip(
        reload_fn is not None,
        "Team 1: StudioSettings runtime hot-reload (reload / reload_from_env / reload_settings)",
    )
    assert reload_fn is not None

    pdir = tmp_path / ".nke_private"
    pdir.mkdir(parents=True, exist_ok=True)
    env_file = pdir / ".env"

    orig_settings_obj = config_mod.settings
    orig_nvidia = orig_settings_obj.nvidia_api_key
    orig_tavily = orig_settings_obj.tavily_api_key
    orig_private = orig_settings_obj.private_dir
    monkeypatch.setenv("NKE_PRIVATE_DIR", str(pdir))
    monkeypatch.setattr(orig_settings_obj, "private_dir", pdir)
    monkeypatch.delenv("NVIDIA_API_KEY", raising=False)
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)

    try:
        env_file.write_text(
            "NVIDIA_API_KEY=nvapi-hot-reload-alpha-111\nTAVILY_API_KEY=tvly-hot-reload-alpha-222\n",
            encoding="utf-8",
        )
        ret1 = _call_reload(reload_fn, env_file)
        cur1 = ret1 if isinstance(ret1, StudioSettings) else config_mod.settings
        assert cur1.single_nvidia_key() == "nvapi-hot-reload-alpha-111"
        assert cur1.tavily_api_key == "tvly-hot-reload-alpha-222"

        env_file.write_text(
            "NVIDIA_API_KEY=nvapi-hot-reload-beta-333\nTAVILY_API_KEY=tvly-hot-reload-beta-444\n",
            encoding="utf-8",
        )
        ret2 = _call_reload(reload_fn, env_file)
        cur2 = ret2 if isinstance(ret2, StudioSettings) else config_mod.settings
        assert cur2.single_nvidia_key() == "nvapi-hot-reload-beta-333"
        assert cur2.tavily_api_key == "tvly-hot-reload-beta-444"
    finally:
        config_mod.settings = orig_settings_obj
        orig_settings_obj.nvidia_api_key = orig_nvidia
        orig_settings_obj.tavily_api_key = orig_tavily
        orig_settings_obj.private_dir = orig_private


@pytest.mark.team1_contract
def test_team1_database_auto_discovery_precedence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Probe whether ./databases/ auto-discovery is implemented in StudioSettings or backend.config
    work_with_db = tmp_path / "repo_with_dbs"
    dbs_dir = work_with_db / "databases"
    (dbs_dir / "library.lancedb").mkdir(parents=True, exist_ok=True)
    with contextlib.closing(sqlite3.connect(str(dbs_dir / "catalog.sqlite"))):
        pass

    monkeypatch.delenv("LANCEDB_PATH", raising=False)
    monkeypatch.delenv("SQLITE_PATH", raising=False)
    monkeypatch.setenv("NKE_PRIVATE_DIR", str(tmp_path / "fallback_private"))
    monkeypatch.chdir(work_with_db)

    discovered = StudioSettings(_env_file=None)
    auto_discovered = (
        discovered.expanded_lancedb_path().resolve() == (dbs_dir / "library.lancedb").resolve()
        and discovered.expanded_sqlite_path().resolve() == (dbs_dir / "catalog.sqlite").resolve()
    )
    require_or_skip(
        auto_discovered,
        "Team 1: DB auto-discovery from ./databases/library.lancedb and ./databases/catalog.sqlite",
    )

    # 1. Explicit env override takes precedence over ./databases/
    override_ldb = tmp_path / "custom" / "override.lancedb"
    override_sql = tmp_path / "custom" / "override.sqlite"
    monkeypatch.setenv("LANCEDB_PATH", str(override_ldb))
    monkeypatch.setenv("SQLITE_PATH", str(override_sql))
    overridden = StudioSettings(_env_file=None)
    assert overridden.expanded_lancedb_path().resolve() == override_ldb.resolve()
    assert overridden.expanded_sqlite_path().resolve() == override_sql.resolve()

    # 2. Fallback to private_dir (~/.nke_private) when ./databases/ does not exist
    monkeypatch.delenv("LANCEDB_PATH", raising=False)
    monkeypatch.delenv("SQLITE_PATH", raising=False)
    empty_repo = tmp_path / "repo_without_dbs"
    empty_repo.mkdir(parents=True, exist_ok=True)
    monkeypatch.chdir(empty_repo)
    fallback = StudioSettings(_env_file=None)
    assert fallback.expanded_lancedb_path().name == "library.lancedb"
    assert fallback.expanded_sqlite_path().name == "catalog.sqlite"
    assert "databases" not in fallback.expanded_lancedb_path().parts


@pytest.mark.team1_contract
def test_team1_get_settings_keys_masked_and_auth_gated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "studio_port", 8788)
    app, _, pdir, headers = _make_isolated_app(tmp_path, name="t1_get_keys")
    openapi_paths = app.openapi()["paths"]
    require_or_skip(
        "/api/settings/keys" in openapi_paths and "get" in openapi_paths["/api/settings/keys"],
        "Team 1: GET /api/settings/keys endpoint",
    )

    sentinel_nv = "nvapi-SUPERSECRET-998877665544332211"
    sentinel_tv = "tvly-SUPERSECRET-112233445566778899"
    sentinel_tv_multi = f"{sentinel_tv},tvly-SECOND-KEY-XYZ"
    sentinel_or = "sk-or-v1-SUPERSECRET-aabbccddeeff0011"
    sentinel_gm = "AIzaSySUPERSECRET_0011223344556677"

    (pdir / ".env").write_text(
        f"NVIDIA_API_KEY={sentinel_nv}\n"
        f"TAVILY_API_KEY={sentinel_tv}\n"
        f"TAVILY_API_KEYS={sentinel_tv_multi}\n"
        f"OPENROUTER_API_KEY={sentinel_or}\n"
        f"GEMINI_API_KEY={sentinel_gm}\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("NKE_PRIVATE_DIR", str(pdir))
    monkeypatch.setattr(settings, "private_dir", pdir)
    monkeypatch.setattr(settings, "nvidia_api_key", sentinel_nv)
    monkeypatch.setattr(settings, "tavily_api_key", sentinel_tv)
    monkeypatch.setattr(settings, "tavily_api_keys", sentinel_tv_multi)
    monkeypatch.setattr(settings, "openrouter_api_key", sentinel_or)
    monkeypatch.setattr(settings, "gemini_api_key", sentinel_gm)

    with TestClient(app, base_url="http://127.0.0.1:8788") as client:
        # Must require auth
        r_unauth = client.get("/api/settings/keys")
        assert r_unauth.status_code == 401

        r = client.get("/api/settings/keys", headers=headers)
        assert r.status_code == 200
        raw_text = r.text
        for secret in (sentinel_nv, sentinel_tv, sentinel_or, sentinel_gm, "SUPERSECRET", "SECOND-KEY-XYZ"):
            assert secret not in raw_text, f"Raw or partial secret leaked by GET /api/settings/keys: {secret}"

        body = r.json()
        normalized = {k.upper() for k in _collect_key_names(body)}
        for expected_field in (
            "NVIDIA_API_KEY",
            "TAVILY_API_KEY",
            "TAVILY_API_KEYS",
            "OPENROUTER_API_KEY",
            "GEMINI_API_KEY",
        ):
            assert expected_field in normalized, f"Missing {expected_field} in GET /api/settings/keys: {body}"


@pytest.mark.team1_contract
def test_team1_post_settings_keys_atomic_0600_preserves_unmanaged_and_hot_reloads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "studio_port", 8788)
    app, _, pdir, headers = _make_isolated_app(tmp_path, name="t1_post_keys")
    openapi_paths = app.openapi()["paths"]
    require_or_skip(
        "/api/settings/keys" in openapi_paths and "post" in openapi_paths["/api/settings/keys"],
        "Team 1: POST /api/settings/keys endpoint",
    )

    env_path = pdir / ".env"
    env_path.write_text("CUSTOM_USER_VAR=keep_me\n", encoding="utf-8")

    orig_settings_obj = config_mod.settings
    orig_nv = orig_settings_obj.nvidia_api_key
    orig_pdir = orig_settings_obj.private_dir
    monkeypatch.setenv("NKE_PRIVATE_DIR", str(pdir))
    monkeypatch.setattr(orig_settings_obj, "private_dir", pdir)

    try:
        with TestClient(app, base_url="http://127.0.0.1:8788") as client:
            # Unauthorized rejected
            r_unauth = client.post("/api/settings/keys", json={"NVIDIA_API_KEY": "nvapi-unauth"})
            assert r_unauth.status_code in (401, 403)

            # Cross-site CSRF rejected
            r_csrf = client.post(
                "/api/settings/keys",
                json={"NVIDIA_API_KEY": "nvapi-csrf"},
                headers={**headers, "Sec-Fetch-Site": "cross-site"},
            )
            assert r_csrf.status_code == 403

            # Valid update (accept flat body or {"keys": {...}} wrapper if flat returns 422)
            new_nv = "nvapi-updated-via-api-777888999"
            r_ok = client.post(
                "/api/settings/keys",
                json={"NVIDIA_API_KEY": new_nv},
                headers=headers,
            )
            if r_ok.status_code == 422:
                r_ok = client.post(
                    "/api/settings/keys",
                    json={"keys": {"NVIDIA_API_KEY": new_nv}},
                    headers=headers,
                )
            assert r_ok.status_code == 200
            assert new_nv not in r_ok.text, "POST /api/settings/keys must not echo raw secret"
            assert "updated-via-api" not in r_ok.text, "POST /api/settings/keys must not leak partial secret"

            assert env_path.is_file()
            if os.name == "posix":
                assert stat.S_IMODE(env_path.stat().st_mode) == 0o600
            env_content = env_path.read_text(encoding="utf-8")
            assert "CUSTOM_USER_VAR=keep_me" in env_content
            assert new_nv in env_content
            assert config_mod.settings.single_nvidia_key() == new_nv
    finally:
        config_mod.settings = orig_settings_obj
        orig_settings_obj.nvidia_api_key = orig_nv
        orig_settings_obj.private_dir = orig_pdir


@pytest.mark.team1_contract
def test_team1_get_settings_databases_present_and_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "studio_port", 8788)
    present_ldb = tmp_path / "t1_db_present" / "library.lancedb"
    present_sql = tmp_path / "t1_db_present" / "private" / "catalog.sqlite"
    present_ldb.mkdir(parents=True, exist_ok=True)
    present_sql.parent.mkdir(parents=True, exist_ok=True)
    with contextlib.closing(sqlite3.connect(str(present_sql))):
        pass

    monkeypatch.setattr(settings, "lancedb_path", present_ldb)
    monkeypatch.setattr(settings, "sqlite_path", present_sql)
    app_present, _, _, headers_present = _make_isolated_app(
        tmp_path,
        name="t1_db_present",
        lancedb_dir=present_ldb,
        sqlite_path=present_sql,
    )
    openapi_paths = app_present.openapi()["paths"]
    require_or_skip(
        "/api/settings/databases" in openapi_paths and "get" in openapi_paths["/api/settings/databases"],
        "Team 1: GET /api/settings/databases endpoint",
    )

    # 1. Existing databases + auth 401 check
    with TestClient(app_present, base_url="http://127.0.0.1:8788") as client:
        r_unauth = client.get("/api/settings/databases")
        assert r_unauth.status_code == 401

        r_ok = client.get("/api/settings/databases", headers=headers_present)
        assert r_ok.status_code == 200
        body = r_ok.json()
        dbs = body.get("databases", body) if isinstance(body, dict) else body
        assert "lancedb" in dbs and "sqlite" in dbs
        assert _db_is_present(dbs["lancedb"]) is True
        assert _db_is_present(dbs["sqlite"]) is True

    # 2. Missing database paths with a fresh isolated app
    missing_ldb = tmp_path / "does_not_exist" / "library.lancedb"
    missing_sql = tmp_path / "does_not_exist" / "catalog.sqlite"
    monkeypatch.setattr(settings, "lancedb_path", missing_ldb)
    monkeypatch.setattr(settings, "sqlite_path", missing_sql)
    app_missing, _, _, headers_missing = _make_isolated_app(
        tmp_path,
        name="t1_db_missing",
        lancedb_dir=missing_ldb,
    )
    with TestClient(app_missing, base_url="http://127.0.0.1:8788") as client:
        r_miss = client.get("/api/settings/databases", headers=headers_missing)
        assert r_miss.status_code == 200
        body_miss = r_miss.json()
        dbs_miss = body_miss.get("databases", body_miss) if isinstance(body_miss, dict) else body_miss
        assert "lancedb" in dbs_miss and "sqlite" in dbs_miss
        assert _db_is_present(dbs_miss["lancedb"]) is False
        assert _db_is_present(dbs_miss["sqlite"]) is False


@pytest.mark.team1_contract
def test_team1_post_settings_test_keys_structured_and_no_secret_leak(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "studio_port", 8788)
    app, _, _, headers = _make_isolated_app(tmp_path, name="t1_test_keys")
    openapi_paths = app.openapi()["paths"]
    require_or_skip(
        "/api/settings/test-keys" in openapi_paths and "post" in openapi_paths["/api/settings/test-keys"],
        "Team 1: POST /api/settings/test-keys endpoint",
    )

    class _MockAsyncClient:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            pass

        async def __aenter__(self) -> "_MockAsyncClient":
            return self

        async def __aexit__(self, *exc: Any) -> None:
            return None

        async def get(self, url: str, **kwargs: Any) -> httpx.Response:
            return httpx.Response(200, json={"data": [], "ok": True}, request=httpx.Request("GET", url))

        async def post(self, url: str, **kwargs: Any) -> httpx.Response:
            return httpx.Response(200, json={"results": [], "ok": True}, request=httpx.Request("POST", url))

        async def head(self, url: str, **kwargs: Any) -> httpx.Response:
            return httpx.Response(200, request=httpx.Request("HEAD", url))

        async def request(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
            return httpx.Response(200, json={"ok": True}, request=httpx.Request(method, url))

        async def aclose(self) -> None:
            return None

    monkeypatch.setattr(httpx, "AsyncClient", _MockAsyncClient)

    sentinel_nv = "nvapi-TESTKEYS-DO-NOT-LEAK-12345"
    monkeypatch.setattr(settings, "nvidia_api_key", sentinel_nv)

    with TestClient(app, base_url="http://127.0.0.1:8788") as client:
        # Auth 401 check (same-origin header present so CSRF passes and auth gate fires 401)
        r_unauth = client.post(
            "/api/settings/test-keys",
            json={},
            headers={"Host": "127.0.0.1:8788", "Sec-Fetch-Site": "same-origin"},
        )
        assert r_unauth.status_code == 401

        # Cross-site CSRF 403 check
        r_csrf = client.post(
            "/api/settings/test-keys",
            json={},
            headers={**headers, "Sec-Fetch-Site": "cross-site"},
        )
        assert r_csrf.status_code == 403

        r = client.post("/api/settings/test-keys", json={}, headers=headers)
        assert r.status_code == 200
        assert sentinel_nv not in r.text
        assert "TESTKEYS-DO-NOT-LEAK" not in r.text
        body = r.json()
        assert isinstance(body, dict) and len(body) > 0
        # Verify structured provider status in response
        container = body.get("results") or body.get("providers") or body.get("keys") or body
        if isinstance(container, dict):
            provider_keys = {str(k).lower() for k in container.keys()}
            assert any(p in k for k in provider_keys for p in ("nvidia", "tavily", "openrouter", "gemini")), (
                f"Expected structured provider statuses in POST /api/settings/test-keys: {body}"
            )
            assert any(isinstance(v, dict) for v in container.values()), (
                f"Expected structured status dict per provider: {body}"
            )
        elif isinstance(container, list):
            assert len(container) > 0 and all(isinstance(item, dict) for item in container)
        else:
            raise AssertionError(f"Unexpected structured response from POST /api/settings/test-keys: {body!r}")


@pytest.mark.team1_contract
def test_team1_modular_routes_package() -> None:
    spec = importlib.util.find_spec("backend.routes")
    require_or_skip(
        spec is not None,
        "Team 1: backend/routes/ modular APIRouter package",
    )
    pkg = importlib.import_module("backend.routes")
    pkg_paths = getattr(pkg, "__path__", None)
    assert pkg_paths is not None, "backend.routes must be a package"

    routers_found: list[str] = []
    for mod_info in pkgutil.iter_modules(pkg_paths):
        submod = importlib.import_module(f"backend.routes.{mod_info.name}")
        for attr_name, val in vars(submod).items():
            if isinstance(val, APIRouter):
                routers_found.append(f"{mod_info.name}.{attr_name}")

    assert len(routers_found) >= 2, f"Expected multiple modular APIRouters in backend.routes, found: {routers_found}"
