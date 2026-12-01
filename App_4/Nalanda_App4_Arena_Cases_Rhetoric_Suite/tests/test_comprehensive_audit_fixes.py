"""Regression tests verifying all P0/P1 audit fixes across RAG, NIM JSON, SymPy, Grader, Obsidian, and Tracks 1-5."""

from __future__ import annotations

import json
import contextlib
import sqlite3
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from backend.nemotron_control_plane.cold_grader import ColdGradingFSM, seal_rubric, unseal_rubric
from backend.nemotron_control_plane.models import ClosureGates
from backend.nemotron_control_plane.nim_proxy import parse_llm_json
from backend.nemotron_control_plane.quant_verifier import verify_math_equivalence
from backend.nemotron_control_plane.storage import StateStore
from backend.obsidian_sync import sanitize_obsidian_markdown
from backend.rag_store import BookRAGStore
from backend.written_comm_engine import (
    rewind_written_comm_session,
    sanitize_written_comm_view,
    submit_written_comm_reflection,
)


def test_parse_llm_json_preserves_latex_macros():
    raw = '{"ans": "\\frac{1}{2}", "theta": "\\theta + \\beta \\to 0"}'
    parsed = parse_llm_json(raw)
    assert parsed["ans"] == "\\frac{1}{2}"
    assert parsed["theta"] == "\\theta + \\beta \\to 0"


def test_quant_verifier_expanded_math_and_intervals():
    assert verify_math_equivalence("sin(x)**2 + cos(x)**2", "1", free_symbols=["x"])[0] is True
    assert verify_math_equivalence("(x**2 + 1)**(1/2)", "sqrt(x**2 + 1)", free_symbols=["x"])[0] is True
    assert verify_math_equivalence("(-oo, 3)", "(-oo, 3)", answer_type="interval")[0] is True
    assert verify_math_equivalence("(-oo, -2) U (3, oo)", "(3, oo) U (-oo, -2)", answer_type="interval")[0] is True
    assert verify_math_equivalence(r"\frac{6x+4}{2}", "3*x + 2", free_symbols=["x"])[0] is True
    assert verify_math_equivalence("{1, 2}", "{2, 1}", answer_type="set")[0] is True


def test_obsidian_sanitizer_preserves_math_inequalities():
    out = sanitize_obsidian_markdown("If x < 5 and y > 2 then <b>ok</b>.")
    assert "x < 5 and y > 2" in out
    assert "<b>" not in out


def test_rag_book_range_queries_authors_json(tmp_path: Path):
    db_path = tmp_path / "catalog.sqlite"
    with contextlib.closing(sqlite3.connect(str(db_path))) as conn:
        conn.execute("CREATE TABLE books (book_id TEXT PRIMARY KEY, title TEXT, authors_json TEXT, source_url TEXT, total_pages INTEGER)")
        conn.execute("CREATE TABLE toc_nodes (book_id TEXT, title TEXT, breadcrumb TEXT, page_start INTEGER, page_end INTEGER)")
        conn.execute("CREATE TABLE pages (book_id TEXT, page_num INTEGER, source_url TEXT, markdown_text TEXT, visual_blob_path TEXT)")
        conn.execute("INSERT INTO books VALUES ('b1', 'Calculus Volume 1', '[\"OpenStax\"]', 'https://openstax.org/calc1', 500)")
        conn.execute("INSERT INTO toc_nodes VALUES ('b1', '1.1 Review of Functions', 'Ch 1 > 1.1', 10, 12)")
        conn.execute("INSERT INTO pages VALUES ('b1', 10, 'https://openstax.org/calc1', 'Domain and range of functions.', '')")
        conn.commit()

    rag = BookRAGStore(sqlite_path=db_path, lancedb_dir=tmp_path / "lancedb")
    hits = rag.retrieve_book_range_passages(
        primary_resource_title="Calculus Volume 1",
        reading_range="1.1",
        topic="Functions",
    )
    assert len(hits) == 1
    assert "Domain and range" in hits[0]["expanded_markdown"]


@pytest.mark.asyncio
async def test_cold_grader_passes_raw_submission_to_pass2():
    final_thesis = "Higher reserve requirements reduce credit creation when banks are reserve-constrained."
    falsifier = "If excess reserves exceed 20% for 4 quarters without lending growth, abandon the mechanism."
    sealed_b64, sha = seal_rubric(
        {"invariants": [{"invariant_id": "INV_1", "invariant": "Reserve constraint mechanism", "gatekeeper": True}]},
        "secret-key",
    )
    sealed = unseal_rubric(sealed_b64, sha, "secret-key")

    seen_prompts: list[str] = []

    async def fake_dispatch(*, messages, **kwargs):
        prompt = messages[0]["content"]
        seen_prompts.append(prompt)
        if len(seen_prompts) == 1:
            return {"choices": [{"message": {"content": json.dumps({"claims": ["paraphrased claim"], "zombies_detected": [], "falsifier_parts": 4})}}]}
        return {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "overall_pass": True,
                                "invariants": [
                                    {
                                        "invariant_id": "INV_1",
                                        "invariant": "Reserve constraint mechanism",
                                        "verdict": "PASS",
                                        "gatekeeper": True,
                                        "evidence_quote": "Higher reserve requirements reduce credit creation",
                                    }
                                ],
                            }
                        )
                    }
                }
            ]
        }

    router = AsyncMock()
    router.dispatch_chat = fake_dispatch
    fsm = ColdGradingFSM(router)
    res = await fsm.run_cold_grade(
        final_thesis=final_thesis,
        falsifier=falsifier,
        sealed_rubric=sealed,
        tombstoned_claims=[],
        closure_gates=ClosureGates(purvapaksa_steelman=True, obligationes_bounded=True),
    )
    assert len(seen_prompts) == 2
    assert final_thesis in seen_prompts[1]
    assert res.overall_pass is True


@pytest.mark.asyncio
async def test_written_comm_gates_and_sealing(tmp_path: Path):
    store = StateStore(
        sqlite_path=tmp_path / "catalog.sqlite",
        private_dir=tmp_path / "priv",
        obsidian_vault_path=tmp_path / "vault",
    )
    (tmp_path / "vault").mkdir(exist_ok=True)
    await store.start()
    try:
        comm_id = "wc_test_1"
        await store.create_written_comm_session(
            comm_id=comm_id,
            game_family="Negotiation",
            tier="T1",
            medium="email",
            topology="cooperative",
            phase="LIVE_EXCHANGE",
            state_obj={
                "ds": {
                    "tier": "T1",
                    "power": "BALANCED",
                    "latent_core": "TRUST",
                    "medium": "email",
                    "topology": "cooperative",
                    "turn": 0,
                    "arousal": 30,
                    "trust": 60,
                    "face_threat": 20,
                    "hidden_interest_unlocked": "False",
                    "trick_strikes": 0,
                    "appeasement_exploits": 0,
                    "anchor_shift_pct": 0,
                    "concession_gate_open": False,
                    "status": "ACTIVE",
                    "history": [{"turn": 0, "arousal": 30, "trust": 50, "face_threat": 20, "unlock": "False", "strikes": 0, "exploits": 0, "anchor_shift_pct": 0, "gate": False, "status": "ACTIVE", "events": []}],
                },
                "transcript": [],
                "reflection": None,
                "debrief": None,
            },
            scenario_obj={
                "title": "Test",
                "rolled": {"win_mode": "CONCESSION_EARNED"},
                "hidden_card": {"tier": "T1", "latent_core": "TRUST", "topology": "cooperative"},
            },
        )
        row = store.get_written_comm_session(comm_id)
        view = sanitize_written_comm_view(row)
        assert "win_mode" not in view
        assert "hidden_card" not in view

        with pytest.raises(ValueError, match="Turn 0|REFLECTION_GATE"):
            await submit_written_comm_reflection(AsyncMock(), store, comm_id=comm_id, counterpart_read="test", skip=False)

        await store.update_written_comm_session(comm_id, phase="COMPLETED", state_obj=row["state"])
        with pytest.raises(ValueError, match="COMPLETED"):
            await rewind_written_comm_session(store, comm_id=comm_id, to_turn=0)
    finally:
        await store.stop()
