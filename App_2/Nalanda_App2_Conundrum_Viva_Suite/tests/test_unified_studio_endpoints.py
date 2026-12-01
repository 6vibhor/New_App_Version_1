"""Verification tests for unified studio endpoints: analytics, linear sequence, random conundrum, and puzzle difficulty."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from backend.config import settings
from backend.nemotron_control_plane.router import ModelRouter
from backend.nemotron_control_plane.storage import StateStore
from backend.puzzle_engine import classify_puzzle_difficulty, sanitize_puzzle_summary
from backend.rag_store import BookRAGStore
from backend.server import create_app


def _make_test_client(tmp_path: Path):
    priv = tmp_path / "private"
    priv.mkdir(parents=True, exist_ok=True)
    vault = tmp_path / "vault"
    vault.mkdir(parents=True, exist_ok=True)
    store = StateStore(tmp_path / "studio.db", priv, vault)
    rag = BookRAGStore(sqlite_path=store.sqlite_path, lancedb_dir=tmp_path / "lancedb")
    router = ModelRouter(store=store)
    app = create_app(
        store=store,
        rag=rag,
        router=router,
        private_dir=priv,
        puzzle_images_dir=tmp_path / "images",
    )
    return app, store, router


def test_puzzle_difficulty_classification():
    euler_easy = classify_puzzle_difficulty(
        {"source_collection": "Project Euler", "topics": "Project Euler (Solved by 980,000)", "challenge_text": "..."}
    )
    assert euler_easy[0] == "tier_1"

    euler_hard = classify_puzzle_difficulty(
        {"source_collection": "Project Euler", "topics": "Project Euler (Solved by 1,250)", "challenge_text": "..."}
    )
    assert euler_hard[0] == "tier_3"

    fiddler_ec = classify_puzzle_difficulty(
        {"source_collection": "Fiddler", "topics": "", "challenge_text": "Main puzzle\n\n### Extra Credit\nHarder part"}
    )
    assert fiddler_ec[0] == "tier_3"

    summary = sanitize_puzzle_summary(
        {
            "puzzle_id": "pe_1",
            "source_collection": "Project Euler",
            "title": "Multiples of 3 or 5",
            "topics": "Project Euler (Solved by 990000)",
            "challenge_text": "Find the sum of all positive integer multiples of 3 or 5 below 1000.",
            "status": "unsolved",
        }
    )
    assert summary["difficulty_tier"] == "tier_1"
    assert "Number Theory" in summary["topic_tags"]


def test_analytics_sequence_and_random_conundrum(tmp_path: Path):
    app, _store, router = _make_test_client(tmp_path)
    router.dispatch_chat = AsyncMock(
        return_value={
            "choices": [
                {
                    "message": {
                        "content": '{"title": "When should you buy gold?", "prompt": "Build a first-principles framework for buying gold.", "angle": "Finance · Monetary Regimes · Psychology"}'
                    }
                }
            ]
        }
    )

    port = settings.studio_port
    headers = {"Authorization": f"Bearer {app.state.auth_secret}"}
    with TestClient(app, base_url=f"http://127.0.0.1:{port}") as client:
        seq_res = client.get("/api/curriculum/sequence", headers=headers)
        assert seq_res.status_code == 200
        assert "units" in seq_res.json()

        ana_res = client.get("/api/analytics/overview", headers=headers)
        assert ana_res.status_code == 200
        body = ana_res.json()
        assert "curriculum" in body and "puzzles" in body and "sessions" in body and "predictions" in body

        rand_res = client.post("/api/conundrum/random", json={}, headers=headers)
        assert rand_res.status_code == 200
        assert rand_res.json()["title"] == "When should you buy gold?"
