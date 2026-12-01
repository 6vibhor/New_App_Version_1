"""OpenAPI <-> TypeScript single-source-of-truth contract test."""

from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from backend.nemotron_control_plane.storage import StateStore
from backend.rag_store import BookRAGStore
from backend.server import create_app


class _StubRouter:
    def __init__(self) -> None:
        from backend.nemotron_control_plane.router import SingleAccountAIMDScheduler

        self.scheduler = SingleAccountAIMDScheduler(max_rpm=32)
        self.proxy = type("_P", (), {"close": staticmethod(lambda: asyncio.sleep(0))})()


def test_openapi_contract_in_sync(tmp_path: Path) -> None:
    store = StateStore(tmp_path / "s.sqlite", tmp_path / "p", tmp_path / "v")
    rag = BookRAGStore(lancedb_dir=tmp_path / "ldb", sqlite_path=store.sqlite_path)
    app = create_app(store=store, rag=rag, router=_StubRouter(), private_dir=tmp_path / "p")  # type: ignore[arg-type]

    with TestClient(app):
        live_schema = app.openapi()
    saved_path = Path(__file__).resolve().parent.parent / "frontend" / "src" / "api" / "openapi.json"
    dts_path = Path(__file__).resolve().parent.parent / "frontend" / "src" / "api" / "openapi.d.ts"
    assert saved_path.exists(), "frontend/src/api/openapi.json is missing"
    assert dts_path.exists(), "frontend/src/api/openapi.d.ts is missing"

    saved_schema = json.loads(saved_path.read_text(encoding="utf-8"))
    assert live_schema == saved_schema, (
        "frontend/src/api/openapi.json is out of date with backend/server.py OpenAPI schema. "
        "Regenerate openapi.json and run `npm run gen:api` in frontend/."
    )

    dts_text = dts_path.read_text(encoding="utf-8")
    for schema_name in saved_schema.get("components", {}).get("schemas", {}):
        assert schema_name in dts_text, (
            f"Schema {schema_name!r} missing from frontend/src/api/openapi.d.ts; run `npm run gen:api`"
        )

    # Verify every /api/... path referenced in frontend/src/api/client.ts exists in OpenAPI
    client_ts = (Path(__file__).resolve().parent.parent / "frontend" / "src" / "api" / "client.ts").read_text(
        encoding="utf-8"
    )
    raw_paths = re.findall(r'["`](/api/[^"`?]+)', client_ts)
    openapi_paths = set(live_schema["paths"].keys())
    for rp in raw_paths:
        normalized = re.sub(r"\$\{[^}]+\}", "{param}", rp)
        matched = any(
            re.fullmatch(re.sub(r"\{[^}]+\}", "[^/]+", op), normalized.replace("{param}", "x"))
            for op in openapi_paths
        )
        assert matched, f"Frontend client.ts calls {rp!r} which is not in OpenAPI paths"
