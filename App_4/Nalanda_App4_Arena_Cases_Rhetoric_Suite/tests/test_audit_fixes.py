"""Regression tests for critical/high bug fixes and newly wired features."""

from __future__ import annotations

import contextlib
import json
import sqlite3
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from backend.config import settings
from backend.nemotron_control_plane.cold_grader import ColdGradingFSM, seal_rubric
from backend.nemotron_control_plane.models import (
    ClosureGates,
    IntakeSignal,
    MoveType,
    Phase,
    QuantEvalResult,
    SessionState,
    ZombiePremise,
)
from backend.nemotron_control_plane.nim_proxy import parse_llm_json
from backend.nemotron_control_plane.storage import StateStore
from backend.nemotron_control_plane.transition import select_next_move
from backend.puzzle_engine import sanitize_puzzle_detail
from backend.rag_store import BookRAGStore, _build_where_clause, _sanitize_token


def test_rag_sanitize_token_allows_domains_and_blocks_sqli():
    assert _sanitize_token("Mathematics & Quantitative Prerequisites") == "Mathematics & Quantitative Prerequisites"
    clause = _build_where_clause(domains=["Financial Accounting & Statement Analysis", "Political Philosophy"])
    assert clause is not None
    assert "Financial Accounting & Statement Analysis" in clause
    with pytest.raises(ValueError):
        _sanitize_token("' OR 1=1 --")
    with pytest.raises(ValueError):
        _sanitize_token("Finance; DROP TABLE books")


def test_parse_llm_json_latex_and_trailing_prose():
    raw = (
        'Here is the JSON:\n'
        '{"formula": "\\frac{1}{2} \\theta + \\underline{x}", "ok": true}\n'
        'Note: ignore any {extra} braces in trailing prose.'
    )
    parsed = parse_llm_json(raw)
    assert parsed["ok"] is True
    assert "theta" in parsed["formula"]
    assert "underline" in parsed["formula"]


@pytest.mark.asyncio
async def test_storage_sessions_sympy_and_puzzle_clues(tmp_path: Path):
    db_path = tmp_path / "catalog.sqlite"
    priv_dir = tmp_path / "priv"
    vault_dir = tmp_path / "vault"
    vault_dir.mkdir()

    store = StateStore(sqlite_path=db_path, private_dir=priv_dir, obsidian_vault_path=vault_dir)
    await store.start()
    try:
        sess = SessionState(
            session_id="sess_test_1",
            mode="curriculum",
            track="conundrum_spar",
            unit_id=None,
            topic_slug="test_topic",
            title="Test Topic",
            state="active",
            phase=Phase.SPARRING,
        )
        await store.create_session(sess)
        await store.save_session(sess)
        assert sess.version == 2

        sessions = store.list_sessions(limit=10)
        assert len(sessions) == 1
        assert sessions[0]["session_id"] == "sess_test_1"

        await store.log_turn(
            session_id="sess_test_1",
            turn_index=1,
            role="tutor",
            raw_text="Test reply",
            move_selected="SOCRATIC_PROBE",
            sympy_audit={"ran": True, "status": "VERIFIED", "computed_summary": "x = 2"},
        )
        turns = store.get_session_turns("sess_test_1")
        assert len(turns) == 1
        assert turns[0]["sympy_audit"]["status"] == "VERIFIED"

        # Puzzle clue persistence
        def _insert_puzzle(conn: sqlite3.Connection) -> None:
            conn.execute(
                """
                INSERT INTO puzzle_armory (puzzle_id, source_collection, title, challenge_text)
                VALUES ('puz_1', 'test', 'Test Puzzle', 'Find x')
                """
            )

        await store.write_queue.write(_insert_puzzle)
        nxt = await store.increment_puzzle_clue("puz_1", clue_text="Check parity first.")
        assert nxt == 1
        row = store.get_puzzle("puz_1")
        assert row is not None
        detail = sanitize_puzzle_detail(row)
        assert detail["clues"] == ["Check parity first."]
    finally:
        await store.stop()


def test_transition_zombie_resolved_and_confront_cap():
    state = SessionState(
        session_id="s1",
        mode="curriculum",
        topic_slug="t",
        title="T",
        zombies=[
            ZombiePremise(
                zombie_id="Z1",
                claim_verbatim="tariffs never raise prices",
                tombstoned_turn=1,
                refutation_ref="counter",
                resolved=True,
            )
        ],
        zombie_confront_count=2,
    )
    # Resolved zombie should allow FINAL_CALL_ACCEPT without confirm_forfeit
    dec_exit = select_next_move(
        state=state,
        intake=IntakeSignal(exit_intent=True),
        quant_result=QuantEvalResult(),
        learner_msg="I am ready to submit my final thesis and falsifier now.",
    )
    assert dec_exit.move == MoveType.FINAL_CALL_ACCEPT

    # Confront cap reached (>=2) should NOT fall through to STUCK_LADDER
    dec_cap = select_next_move(
        state=state,
        intake=IntakeSignal(zombie_match_id="Z1", thesis_delta="stagnant", stall_signal=True),
        quant_result=QuantEvalResult(),
        learner_msg="I still think tariffs never raise consumer prices in any market.",
    )
    assert dec_cap.move != MoveType.STUCK_LADDER
    assert dec_cap.move == MoveType.SOCRATIC_PROBE


@pytest.mark.asyncio
async def test_cold_grader_enforces_sealed_invariants_and_gatekeeper():
    fake_router = AsyncMock()
    # Pass 1 returns claims; Pass 2 omits INV_2 and tries to flip gatekeeper=false on INV_1
    fake_router.dispatch_chat.side_effect = [
        {"choices": [{"message": {"content": json.dumps({"claims": ["Tariffs raise prices"], "zombies_detected": [], "falsifier_parts": 4})}}]},
        {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "overall_pass": True,
                                "invariants": [
                                    {
                                        "invariant_id": "INV_1",
                                        "invariant": "Causal mechanism",
                                        "verdict": "PASS",
                                        "gatekeeper": False,
                                        "evidence_quote": "tariffs raise import costs",
                                    }
                                ],
                            }
                        )
                    }
                }
            ]
        },
    ]
    grader = ColdGradingFSM(fake_router)
    rubric = {
        "invariants": [
            {"invariant_id": "INV_1", "invariant": "Causal mechanism", "gatekeeper": True},
            {"invariant_id": "INV_2", "invariant": "4-part falsifier", "gatekeeper": True},
        ]
    }
    res = await grader.run_cold_grade(
        final_thesis="Tariffs raise import costs for domestic firms.",
        falsifier="CPI > 4% in 6m",
        sealed_rubric=rubric,
        tombstoned_claims=[],
        closure_gates=ClosureGates(),
    )
    assert res.fail_closed is True
    assert res.overall_pass is False


def test_server_sessions_endpoint_and_legacy_curriculum(tmp_path: Path):
    from backend import server as srv_mod

    db_path = tmp_path / "catalog.sqlite"
    priv_dir = tmp_path / "priv"
    vault_dir = tmp_path / "vault"
    vault_dir.mkdir()

    # Seed legacy curriculum_units schema
    with contextlib.closing(sqlite3.connect(str(db_path))) as conn:
        conn.execute(
            """
            CREATE TABLE curriculum_units (
                unit_id TEXT PRIMARY KEY,
                seq_num INTEGER,
                phase TEXT,
                study_arc TEXT,
                pillar TEXT,
                domain_l1 TEXT,
                unit_title_l5 TEXT,
                study_status TEXT DEFAULT 'NOT_STARTED'
            )
            """
        )
        conn.execute(
            "INSERT INTO curriculum_units (unit_id, seq_num, domain_l1, unit_title_l5) VALUES ('LEG_1', 1, 'Economics', 'Legacy Unit Title')"
        )
        conn.commit()

    store = StateStore(sqlite_path=db_path, private_dir=priv_dir, obsidian_vault_path=vault_dir)
    rag = BookRAGStore(lancedb_dir=tmp_path / "empty_ldb", sqlite_path=store.sqlite_path)
    app = srv_mod.create_app(store=store, rag=rag, private_dir=priv_dir)
    port = settings.studio_port
    with TestClient(app, base_url=f"http://127.0.0.1:{port}") as client:
        token = (priv_dir / ".auth_token").read_text(encoding="utf-8").strip()
        client.get(f"/auth/bootstrap?token={token}")

        r_cur = client.get("/api/curriculum/next")
        assert r_cur.status_code == 200
        units = r_cur.json()["units"]
        assert len(units) == 1
        assert units[0]["title"] == "Legacy Unit Title"
        assert units[0]["domain"] == "Economics"

        r_sess = client.get("/api/sessions")
        assert r_sess.status_code == 200
        assert r_sess.json()["sessions"] == []
