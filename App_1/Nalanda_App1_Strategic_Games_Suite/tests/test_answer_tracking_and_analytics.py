"""Team 5 QA — Answer Tracking, SQLite WAL Concurrency, Optimistic Locking & Analytics Tests.

Covers:
- Baseline-active tests (always run and must pass on baseline and post-merge):
  1. SQLite WAL & PRAGMA foreign_keys enforcement + 10 concurrent async writes via SQLiteWriteQueue.
  2. Optimistic locking version conflict on StateStore.save_session.
  3. Concurrent /api/runs & create_job idempotency race (same idempotency_key -> single job_id).
  4. Populated /api/analytics/overview & /api/curriculum/sequence exact counts and ordering.
  5. resolve_prediction Brier score math (true=0.04, false=0.64, ambiguous=None at 80%).
  6. import_curriculum.import_workbook synthetic .xlsx ingestion & idempotent status preservation.
- Team 3 contract tests (@pytest.mark.team3_contract):
  1. SQLite Answer Tracking table (12 required columns) & clean migration from user_version=2.
  2. StateStore attempt recording across Tracks 1-5, persistence across reconnect, mastery analytics.
  3. /api/analytics/overview surfacing mastery & error-taxonomy fields.
"""

from __future__ import annotations

import asyncio
import contextlib
import inspect
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock

import openpyxl
import pytest
from fastapi.testclient import TestClient

from backend.config import settings
from backend.import_curriculum import import_workbook
from backend.nemotron_control_plane.models import Phase, SessionState
from backend.nemotron_control_plane.router import ModelRouter
from backend.nemotron_control_plane.storage import ADDITIVE_DDL, StateStore, utc_now_iso
from backend.rag_store import BookRAGStore
from backend.server import create_app
from tests.conftest import require_or_skip


def _make_store(tmp_path: Path, name: str = "studio.sqlite") -> StateStore:
    priv = tmp_path / "priv"
    vault = tmp_path / "vault"
    priv.mkdir(parents=True, exist_ok=True)
    vault.mkdir(parents=True, exist_ok=True)
    return StateStore(
        sqlite_path=tmp_path / name,
        private_dir=priv,
        obsidian_vault_path=vault,
    )


def _make_session(session_id: str = "sess_test_1", **overrides: Any) -> SessionState:
    base: dict[str, Any] = {
        "session_id": session_id,
        "mode": "curriculum",
        "track": "conundrum_spar",
        "topic_slug": "capital_structure",
        "title": "Capital Structure & Tax Shields",
        "state": "active",
        "phase": Phase.SPARRING,
        "version": 1,
        "turn_index": 0,
    }
    base.update(overrides)
    return SessionState(**base)


def _make_app_bundle(tmp_path: Path):
    priv = tmp_path / "priv"
    vault = tmp_path / "vault"
    images_dir = tmp_path / "images"
    priv.mkdir(parents=True, exist_ok=True)
    vault.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)

    store = StateStore(
        sqlite_path=tmp_path / "studio.sqlite",
        private_dir=priv,
        obsidian_vault_path=vault,
    )
    rag = BookRAGStore(sqlite_path=store.sqlite_path, lancedb_dir=tmp_path / "lancedb")
    router = ModelRouter(store=store)
    app = create_app(
        store=store,
        rag=rag,
        router=router,
        private_dir=priv,
        puzzle_images_dir=images_dir,
    )
    headers = {"Authorization": f"Bearer {app.state.auth_secret}"}
    return app, store, router, headers


def _studio_base_url() -> str:
    return f"http://127.0.0.1:{settings.studio_port}"


# ---------------------------------------------------------------------------
# Baseline-Active Tests (Must PASS right now)
# ---------------------------------------------------------------------------


async def test_sqlite_wal_pragmas_and_concurrent_async_writes(tmp_path: Path):
    """Verify WAL + foreign_keys=1 PRAGMAs and 10+ concurrent async writes with 0 lost rows."""
    store = _make_store(tmp_path, "wal_concurrent.sqlite")
    await store.start()
    try:
        # 1. Verify PRAGMAs on active writer connection
        writer_conn = store.write_queue._conn
        assert writer_conn is not None
        journal_mode = str(writer_conn.execute("PRAGMA journal_mode").fetchone()[0]).lower()
        fk_enabled = int(writer_conn.execute("PRAGMA foreign_keys").fetchone()[0])
        assert journal_mode == "wal", f"Expected WAL journal_mode, got {journal_mode}"
        assert fk_enabled == 1, f"Expected foreign_keys=1, got {fk_enabled}"

        # Also verify WAL is visible from a read connection
        with store.read_conn() as rconn:
            ro_mode = str(rconn.execute("PRAGMA journal_mode").fetchone()[0]).lower()
            assert ro_mode == "wal"

        # 2. Seed a valid session (required by FK constraints on predictions & turn_logs)
        sess = _make_session("sess_wal_race")
        await store.create_session(sess)

        # 3. Fire 10 concurrent upsert_prediction + 10 concurrent log_turn writes
        pred_tasks = [
            store.upsert_prediction(
                prediction_id=f"pred_{i:02d}",
                session_id=sess.session_id,
                unit_id=None,
                claim=f"Concurrent claim #{i}",
                confidence_pct=50 + i * 4,
                due_date="2027-06-01",
            )
            for i in range(10)
        ]
        turn_tasks = [
            store.log_turn(
                session_id=sess.session_id,
                turn_index=i + 1,
                role="learner",
                raw_text=f"Concurrent learner turn #{i + 1}",
                client_turn_id=f"ct_{i + 1}",
                latency_ms=10 + i,
            )
            for i in range(10)
        ]

        # None of these may raise OperationalError: database is locked
        await asyncio.gather(*pred_tasks, *turn_tasks)

        # 4. Assert zero lost writes in SQLite
        with store.read_conn() as rconn:
            pred_rows = rconn.execute(
                "SELECT prediction_id, claim, confidence_pct FROM predictions WHERE session_id = ? ORDER BY prediction_id",
                (sess.session_id,),
            ).fetchall()
        assert len(pred_rows) == 10
        assert [r["prediction_id"] for r in pred_rows] == [f"pred_{i:02d}" for i in range(10)]

        turns = store.get_session_turns(sess.session_id)
        assert len(turns) == 10
        assert [t["turn_index"] for t in turns] == list(range(1, 11))
    finally:
        await store.stop()


async def test_optimistic_locking_rejects_stale_version(tmp_path: Path):
    """Verify save_session with a stale state.version raises RuntimeError/ValueError without clobbering."""
    store = _make_store(tmp_path, "optlock.sqlite")
    await store.start()
    try:
        sess = _make_session("sess_optlock", title="Original Title")
        await store.create_session(sess)

        # Fetch two independent snapshots at version=1
        copy_a = store.get_session("sess_optlock")
        copy_b = store.get_session("sess_optlock")
        assert copy_a is not None and copy_b is not None
        assert copy_a.version == 1 and copy_b.version == 1

        # First writer succeeds -> bumps version to 2
        copy_a.turn_index = 3
        await store.save_session(copy_a)
        assert copy_a.version == 2

        # Second writer with stale version=1 must be rejected
        copy_b.turn_index = 99
        with pytest.raises((RuntimeError, ValueError), match="(?i)optimistic|lock|conflict|version"):
            await store.save_session(copy_b)

        # Verify persisted state was NOT clobbered by copy_b
        persisted = store.get_session("sess_optlock")
        assert persisted is not None
        assert persisted.version == 2
        assert persisted.turn_index == 3

        # Also test concurrent racing saves from the same version=2
        racer_1 = store.get_session("sess_optlock")
        racer_2 = store.get_session("sess_optlock")
        assert racer_1 is not None and racer_2 is not None
        racer_1.turn_index = 4
        racer_2.turn_index = 5
        results = await asyncio.gather(
            store.save_session(racer_1),
            store.save_session(racer_2),
            return_exceptions=True,
        )
        errors = [r for r in results if isinstance(r, Exception)]
        assert len(errors) == 1
        assert isinstance(errors[0], (RuntimeError, ValueError))
        final = store.get_session("sess_optlock")
        assert final is not None and final.version == 3
    finally:
        await store.stop()


async def test_concurrent_runs_idempotency_race(tmp_path: Path):
    """Verify duplicate idempotency_key returns identical job_id and creates strictly 1 job row."""
    # 1. Direct concurrent SQLiteWriteQueue race on store.create_job
    direct_store = _make_store(tmp_path / "direct", "direct_idem.sqlite")
    await direct_store.start()
    try:
        sess = _make_session("sess_idem_direct")
        await direct_store.create_session(sess)
        idem_key_direct = "idem_concurrent_race_key_1"
        jobs = await asyncio.gather(
            *[
                direct_store.create_job(
                    job_id=f"job_race_{i}",
                    session_id=sess.session_id,
                    run_type="phase_gate",
                    idempotency_key=idem_key_direct,
                )
                for i in range(6)
            ]
        )
        returned_ids = {j["job_id"] for j in jobs}
        assert len(returned_ids) == 1, f"Expected single job_id, got {returned_ids}"
        with direct_store.read_conn() as conn:
            cnt = conn.execute(
                "SELECT COUNT(*) FROM jobs WHERE idempotency_key = ?", (idem_key_direct,)
            ).fetchone()[0]
        assert cnt == 1
    finally:
        await direct_store.stop()

    # 2. Genuinely concurrent HTTP /api/runs duplicate idempotency_key race
    app, http_store, router, headers = _make_app_bundle(tmp_path / "http")
    router.dispatch_chat = AsyncMock(
        return_value={"choices": [{"message": {"content": '{"ok": true}'}}]}
    )
    payload = {
        "run_type": "turn0_start",
        "idempotency_key": "idem_http_runs_key_42",
        "mode": "nalanda",
        "conundrum_prompt": "Should central banks target nominal GDP instead of CPI?",
    }
    with TestClient(app, base_url=_studio_base_url()) as client:
        def _post_run(_idx: int):
            return client.post("/api/runs", json=payload, headers=headers)

        # Cold concurrent burst: DB UNIQUE(idempotency_key) guarantees strictly 1 job row
        with ThreadPoolExecutor(max_workers=6) as pool:
            cold_responses = list(pool.map(_post_run, range(6)))
        for resp in cold_responses:
            assert resp.status_code == 202, f"Unexpected status {resp.status_code}: {resp.text}"

        with http_store.read_conn() as conn:
            rows = conn.execute(
                "SELECT job_id, session_id FROM jobs WHERE idempotency_key = ?",
                ("idem_http_runs_key_42",),
            ).fetchall()
        assert len(rows) == 1, f"Expected strictly 1 persisted job row, got {len(rows)}"
        persisted_job_id = rows[0]["job_id"]
        persisted_session_id = rows[0]["session_id"]

        # Concurrent replay burst: all concurrent callers must receive the exact same persisted job_id/session_id
        with ThreadPoolExecutor(max_workers=6) as pool:
            replay_responses = list(pool.map(_post_run, range(6)))
        for resp in replay_responses:
            assert resp.status_code == 202, f"Unexpected status {resp.status_code}: {resp.text}"
        replay_bodies = [r.json() for r in replay_responses]
        assert {b["job_id"] for b in replay_bodies} == {persisted_job_id}
        assert {b["session_id"] for b in replay_bodies} == {persisted_session_id}

        with http_store.read_conn() as conn:
            row_count = conn.execute(
                "SELECT COUNT(*) FROM jobs WHERE idempotency_key = ?",
                ("idem_http_runs_key_42",),
            ).fetchone()[0]
        assert row_count == 1


def test_populated_analytics_overview_and_curriculum_sequence(tmp_path: Path):
    """Seed units, sessions, puzzles, predictions and assert exact analytics counts & sequence order."""
    app, store, _router, headers = _make_app_bundle(tmp_path)
    now = utc_now_iso()

    def _seed(conn: sqlite3.Connection) -> None:
        # 4 curriculum units intentionally inserted out of seq_order to test ORDER BY seq_order ASC
        units = [
            ("u_math_20", "curriculum", "master.xlsx", 20, 1, "Mathematics", "Linear Algebra Eigenvalues", "procedural", 1, "completed"),
            ("u_math_10", "curriculum", "master.xlsx", 10, 1, "Mathematics", "Calculus Chain Rule", "procedural", 1, "unread"),
            ("u_con_30", "nalanda_conundrum", "nalanda.xlsx", 30, 2, "Economics", "Minimum Wage Monopsony", "conceptual", 0, "completed"),
            ("u_con_40", "nalanda_conundrum", "nalanda.xlsx", 40, 2, "Strategy", "Deterrence & Credible Threats", "conceptual", 0, "active"),
        ]
        for uid, kind, wb, seq, phase, dom, title, ktype, math_flag, status in units:
            conn.execute(
                """
                INSERT INTO curriculum_units (
                  unit_id, unit_kind, source_workbook, seq_order, phase, domain, title,
                  knowledge_type, offline_math_flag, status, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (uid, kind, wb, seq, phase, dom, title, ktype, math_flag, status, now),
            )

        # 2 sessions: 1 completed (5 turns), 1 active (3 turns) -> total=2, total_turns=8
        s_done = _make_session("sess_done", state="completed", phase=Phase.COMPLETED, turn_index=5)
        s_act = _make_session("sess_act", state="active", phase=Phase.SPARRING, turn_index=3)
        for s in (s_done, s_act):
            conn.execute(
                """
                INSERT INTO sessions (
                  session_id, mode, unit_id, topic_slug, title, state, phase,
                  version, turn_index, state_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    s.session_id, s.mode, s.unit_id, s.topic_slug, s.title, s.state,
                    s.phase.value, s.version, s.turn_index, s.model_dump_json(), now, now,
                ),
            )

        # 4 puzzles across 2 collections: Project Euler (1 solved, 1 unsolved), Jane Street (1 revealed, 1 unsolved)
        puzzles = [
            ("pe_1", "Project Euler", "Sum of Multiples", "Challenge 1", "solved", 1),
            ("pe_2", "Project Euler", "Even Fibonacci", "Challenge 2", "unsolved", 0),
            ("js_1", "Jane Street", "Hooks 10", "Challenge 3", "revealed", 2),
            ("js_2", "Jane Street", "Robot Tug of War", "Challenge 4", "unsolved", 1),
        ]
        for pid, coll, title, ctext, st, clues in puzzles:
            conn.execute(
                """
                INSERT INTO puzzle_armory (
                  puzzle_id, source_collection, title, challenge_text, status, clues_used
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (pid, coll, title, ctext, st, clues),
            )

        # 2 predictions: 1 resolved, 1 open
        conn.execute(
            """
            INSERT INTO predictions (
              prediction_id, session_id, unit_id, claim, confidence_pct,
              due_date, resolved, outcome, brier_score, updated_at
            ) VALUES
              ('p_resolved', 'sess_done', 'u_con_30', 'Claim A', 80, '2026-12-31', 1, 'true', 0.04, ?),
              ('p_open', 'sess_act', 'u_con_40', 'Claim B', 60, '2027-06-30', 0, NULL, NULL, ?)
            """,
            (now, now),
        )

    store.write_queue.write_sync(_seed)

    with TestClient(app, base_url=_studio_base_url()) as client:
        ana_res = client.get("/api/analytics/overview", headers=headers)
        assert ana_res.status_code == 200
        body = ana_res.json()

        assert body["curriculum"] == {
            "total": 4,
            "completed": 2,
            "active": 1,
            "unread": 1,
            "track_a_total": 2,
            "track_a_completed": 1,
            "track_b_total": 2,
            "track_b_completed": 1,
        }
        assert body["sessions"] == {
            "total": 2,
            "completed": 1,
            "active": 1,
            "total_turns": 8,
        }
        assert body["puzzles"]["total"] == 4
        assert body["puzzles"]["solved"] == 1
        assert body["puzzles"]["revealed"] == 1
        assert body["puzzles"]["clues_used_total"] == 4
        by_coll = {c["source_collection"]: c for c in body["puzzles"]["by_collection"]}
        assert by_coll["Project Euler"]["total"] == 2
        assert by_coll["Project Euler"]["solved"] == 1
        assert by_coll["Jane Street"]["total"] == 2
        assert by_coll["Jane Street"]["solved"] == 0

        assert body["predictions"] == {
            "total": 2,
            "open": 1,
            "resolved": 1,
        }

        seq_res = client.get("/api/curriculum/sequence", headers=headers)
        assert seq_res.status_code == 200
        seq_body = seq_res.json()
        assert seq_body["count"] == 4
        unit_ids = [u["unit_id"] for u in seq_body["units"]]
        assert unit_ids == ["u_math_10", "u_math_20", "u_con_30", "u_con_40"]
        tracks = [u["track"] for u in seq_body["units"]]
        assert tracks == ["math_drill", "math_drill", "conundrum_spar", "conundrum_spar"]


async def test_resolve_prediction_brier_score_math(tmp_path: Path):
    """Verify resolve_prediction Brier score: true@80% -> 0.04, false@80% -> 0.64, ambiguous -> None."""
    store = _make_store(tmp_path, "brier.sqlite")
    await store.start()
    try:
        sess = _make_session("sess_brier")
        await store.create_session(sess)

        for pid in ("pred_true", "pred_false", "pred_ambig"):
            await store.upsert_prediction(
                prediction_id=pid,
                session_id=sess.session_id,
                unit_id=None,
                claim=f"Forecast {pid}",
                confidence_pct=80,
                due_date="2027-01-01",
            )

        await store.resolve_prediction("pred_true", "true")
        await store.resolve_prediction("pred_false", "false")
        await store.resolve_prediction("pred_ambig", "ambiguous")

        with store.read_conn() as conn:
            rows = {
                r["prediction_id"]: dict(r)
                for r in conn.execute(
                    "SELECT prediction_id, resolved, outcome, brier_score FROM predictions"
                ).fetchall()
            }

        assert rows["pred_true"]["resolved"] == 1
        assert rows["pred_true"]["outcome"] == "true"
        assert rows["pred_true"]["brier_score"] == pytest.approx(0.04, abs=1e-9)

        assert rows["pred_false"]["resolved"] == 1
        assert rows["pred_false"]["outcome"] == "false"
        assert rows["pred_false"]["brier_score"] == pytest.approx(0.64, abs=1e-9)

        assert rows["pred_ambig"]["resolved"] == 1
        assert rows["pred_ambig"]["outcome"] == "ambiguous"
        assert rows["pred_ambig"]["brier_score"] is None
    finally:
        await store.stop()


async def test_import_workbook_synthetic_xlsx_idempotent_status_preservation(tmp_path: Path):
    """Verify import_workbook ingests synthetic .xlsx and preserves status='completed' on re-import."""
    db_path = tmp_path / "curriculum_import.sqlite"
    xlsx_path = tmp_path / "Master_Curriculum_Test.xlsx"

    def _write_xlsx(title_1: str) -> None:
        wb = openpyxl.Workbook()
        ws = wb.active
        assert ws is not None
        ws.title = "Master Sequence"
        ws.append([
            "unit_id", "unit_title_l5", "domain_l1", "phase",
            "study_arc", "pillar", "knowledge_type", "offline_math_flag", "competing_povs",
        ])
        ws.append([
            "UNIT_001", title_1, "Quantitative Finance", "Phase 1",
            "Arc A", "Core", "procedural", "1", "Consensus formal result",
        ])
        ws.append([
            "UNIT_002", "Central Bank Independence", "Macroeconomics", "Phase 2",
            "Arc B", "Policy", "conceptual", "0", "Rules vs discretion",
        ])
        wb.save(xlsx_path)
        wb.close()

    _write_xlsx("Stochastic Calculus Foundations")
    count_1 = import_workbook(db_path, xlsx_path)
    assert count_1 == 2

    store = _make_store(tmp_path, "curriculum_import.sqlite")
    await store.start()
    try:
        await store.mark_unit_status("UNIT_001", "completed")
    finally:
        await store.stop()

    # Update title in workbook and re-import; status='completed' must survive ON CONFLICT DO UPDATE
    _write_xlsx("Stochastic Calculus Foundations (Revised)")
    count_2 = import_workbook(db_path, xlsx_path)
    assert count_2 == 2

    with contextlib.closing(sqlite3.connect(str(db_path))) as conn:
        conn.row_factory = sqlite3.Row
        rows = {
            r["unit_id"]: dict(r)
            for r in conn.execute("SELECT unit_id, title, status, offline_math_flag FROM curriculum_units").fetchall()
        }

    assert len(rows) == 2
    assert rows["UNIT_001"]["title"] == "Stochastic Calculus Foundations (Revised)"
    assert rows["UNIT_001"]["status"] == "completed"
    assert rows["UNIT_001"]["offline_math_flag"] == 1
    assert rows["UNIT_002"]["status"] == "unread"


# ---------------------------------------------------------------------------
# Team 3 Contract Tests (Skip cleanly on baseline; hard-fail under STRICT_INTEGRATION)
# ---------------------------------------------------------------------------

_REQUIRED_ATTEMPT_COLUMNS = {
    "session_id",
    "unit_id",
    "track",
    "question_id",
    "attempt_no",
    "submitted_answer",
    "is_correct",
    "score",
    "error_category",
    "hints_used",
    "time_spent_ms",
    "timestamp",
}

_ATTEMPT_TABLE_CANDIDATES = (
    "answer_attempts",
    "attempt_history",
    "student_attempts",
    "attempts",
    "answer_history",
    "answer_tracking",
)


def _find_attempt_table(conn: sqlite3.Connection) -> str | None:
    tables = [
        r[0]
        for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
    ]
    table_set = set(tables)
    for cand in _ATTEMPT_TABLE_CANDIDATES:
        if cand in table_set:
            return cand
    # Schema-based fallback: match any table containing >= 8 of the 12 required columns
    for tbl in tables:
        if tbl.startswith("sqlite_"):
            continue
        cols = {r[1] for r in conn.execute(f'PRAGMA table_info("{tbl}")').fetchall()}
        if len(cols & _REQUIRED_ATTEMPT_COLUMNS) >= 8:
            return tbl
    return None


@pytest.mark.team3_contract
async def test_team3_answer_tracking_table_and_v2_migration(tmp_path: Path):
    """Verify Answer Tracking table with 12 required columns and clean migration from user_version=2."""
    store = _make_store(tmp_path, "t3_schema.sqlite")
    try:
        with store.read_conn() as conn:
            table_name = _find_attempt_table(conn)
            require_or_skip(
                table_name is not None,
                "Team 3: SQLite answer-tracking table (answer_attempts/attempt_history/student_attempts/attempts) not yet present in storage.py",
            )
            assert table_name is not None
            cols = {r[1] for r in conn.execute(f'PRAGMA table_info("{table_name}")').fetchall()}
    finally:
        await store.stop()

    missing = _REQUIRED_ATTEMPT_COLUMNS - cols
    assert not missing, f"Answer tracking table '{table_name}' missing required columns: {sorted(missing)}"

    # Verify clean migration from an older user_version=2 database without losing existing rows
    legacy_db = tmp_path / "legacy_v2.sqlite"
    now = utc_now_iso()
    with contextlib.closing(sqlite3.connect(str(legacy_db))) as conn:
        conn.executescript(ADDITIVE_DDL)
        conn.execute(f'DROP TABLE IF EXISTS "{table_name}"')
        conn.execute(
            """
            INSERT INTO curriculum_units (
              unit_id, unit_kind, source_workbook, seq_order, phase, domain, title, status, updated_at
            ) VALUES ('legacy_u1', 'curriculum', 'legacy.xlsx', 1, 1, 'Math', 'Legacy Unit', 'completed', ?)
            """,
            (now,),
        )
        legacy_sess = _make_session("legacy_sess_1")
        conn.execute(
            """
            INSERT INTO sessions (
              session_id, mode, unit_id, topic_slug, title, state, phase,
              version, turn_index, state_json, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                legacy_sess.session_id, legacy_sess.mode, "legacy_u1", legacy_sess.topic_slug,
                legacy_sess.title, legacy_sess.state, legacy_sess.phase.value,
                1, 2, legacy_sess.model_dump_json(), now, now,
            ),
        )
        conn.execute("PRAGMA user_version = 2")
        conn.commit()
        assert _find_attempt_table(conn) is None, (
            f"Pre-migration v2 database should not contain '{table_name}'"
        )

    migrated_store = _make_store(tmp_path, "legacy_v2.sqlite")
    try:
        with migrated_store.read_conn() as conn:
            mig_table = _find_attempt_table(conn)
            assert mig_table is not None, "Migration from user_version=2 did not create answer-tracking table"
            mig_cols = {r[1] for r in conn.execute(f'PRAGMA table_info("{mig_table}")').fetchall()}
            assert _REQUIRED_ATTEMPT_COLUMNS.issubset(mig_cols)
            user_ver = int(conn.execute("PRAGMA user_version").fetchone()[0])
            assert user_ver >= 3, f"Expected PRAGMA user_version >= 3 after migration, got {user_ver}"

            # Existing rows must be preserved intact
            unit_row = conn.execute("SELECT title, status FROM curriculum_units WHERE unit_id = 'legacy_u1'").fetchone()
            sess_row = conn.execute("SELECT session_id, turn_index FROM sessions WHERE session_id = 'legacy_sess_1'").fetchone()
            assert unit_row is not None and unit_row["status"] == "completed"
            assert sess_row is not None and sess_row["turn_index"] == 2
    finally:
        await migrated_store.stop()


@pytest.mark.team3_contract
async def test_team3_attempt_recording_persistence_and_mastery_analytics(tmp_path: Path):
    """Record multi-attempt histories across Tracks 1-5, verify reconnect persistence & mastery aggregation."""
    store = _make_store(tmp_path, "t3_attempts.sqlite")
    try:
        record_fn_name = next(
            (
                name
                for name in ("record_attempt", "log_attempt", "save_attempt", "record_answer_attempt")
                if callable(getattr(store, name, None))
            ),
            None,
        )
        history_fn_name = next(
            (
                name
                for name in ("get_attempts", "list_attempts", "get_attempt_history", "list_answer_attempts")
                if callable(getattr(store, name, None))
            ),
            None,
        )
        analytics_fn_name = next(
            (
                name
                for name in (
                    "get_mastery_analytics",
                    "compute_mastery_analytics",
                    "get_answer_analytics",
                    "get_weak_spots",
                )
                if callable(getattr(store, name, None))
            ),
            None,
        )

        require_or_skip(
            bool(record_fn_name and analytics_fn_name),
            "Team 3: StateStore attempt recording and mastery analytics methods not yet present",
        )
        assert record_fn_name and analytics_fn_name

        await store.start()
        sess = _make_session("sess_t3_multi")
        await store.create_session(sess)

        record_fn = getattr(store, record_fn_name)
        sig = inspect.signature(record_fn)
        accepts_kwargs = any(
            p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()
        )
        sig_params = set(sig.parameters.keys())
        now_iso = utc_now_iso()

        sample_attempts = [
            # Track 1: wrong -> hint -> right
            dict(
                session_id=sess.session_id, unit_id="u_t1", track="math_drill", question_id="q1",
                attempt_no=1, submitted_answer="2*x", is_correct=False, score=0.0,
                error_category="sign_error", hints_used=0, time_spent_ms=12500, timestamp=now_iso,
            ),
            dict(
                session_id=sess.session_id, unit_id="u_t1", track="math_drill", question_id="q1",
                attempt_no=2, submitted_answer="3*x**2", is_correct=True, score=1.0,
                error_category="none", hints_used=1, time_spent_ms=9800, timestamp=now_iso,
            ),
            # Track 2: wrong with missing_mechanism
            dict(
                session_id=sess.session_id, unit_id="u_t2", track="conundrum_spar", question_id="inv_1",
                attempt_no=1, submitted_answer="It depends on demand", is_correct=False, score=0.2,
                error_category="missing_mechanism", hints_used=0, time_spent_ms=30000, timestamp=now_iso,
            ),
            # Track 3: puzzle right
            dict(
                session_id=sess.session_id, unit_id="u_t3", track="puzzle_armory", question_id="pe_1",
                attempt_no=1, submitted_answer="233168", is_correct=True, score=1.0,
                error_category="none", hints_used=1, time_spent_ms=45000, timestamp=now_iso,
            ),
            # Track 4: case wrong with sign_error
            dict(
                session_id=sess.session_id, unit_id="u_t4", track="case_engine", question_id="k1",
                attempt_no=1, submitted_answer="Release 120k m3/day", is_correct=False, score=0.0,
                error_category="sign_error", hints_used=0, time_spent_ms=22000, timestamp=now_iso,
            ),
            # Track 5: written comm right
            dict(
                session_id=sess.session_id, unit_id="u_t5", track="written_comm", question_id="turn_3",
                attempt_no=1, submitted_answer="Curious probe + boundary", is_correct=True, score=0.9,
                error_category="none", hints_used=0, time_spent_ms=18000, timestamp=now_iso,
            ),
        ]

        for att in sample_attempts:
            filtered = att if accepts_kwargs else {k: v for k, v in att.items() if k in sig_params}
            res = record_fn(**filtered)
            if inspect.isawaitable(res):
                await res
    finally:
        await store.stop()

    # Reconnect with a fresh StateStore instance and verify persistence + analytics
    fresh_store = _make_store(tmp_path, "t3_attempts.sqlite")
    try:
        if history_fn_name:
            history_fn = getattr(fresh_store, history_fn_name)
            hist_res = history_fn()
            if inspect.isawaitable(hist_res):
                hist_res = await hist_res
            assert isinstance(hist_res, list)
            hist_rows = [dict(r) if not isinstance(r, dict) else r for r in hist_res]
        else:
            with fresh_store.read_conn() as conn:
                tbl = _find_attempt_table(conn)
                assert tbl is not None, "Expected answer-tracking table on reconnect"
                hist_rows = [dict(r) for r in conn.execute(f'SELECT * FROM "{tbl}"').fetchall()]

        # Concrete persisted-row assertions: 6 rows across 5 tracks, 3 correct (50%),
        # sign_error=2, missing_mechanism=1
        assert len(hist_rows) == 6, f"Expected 6 persisted attempts, got {len(hist_rows)}"
        persisted_tracks = {r["track"] for r in hist_rows}
        assert persisted_tracks == {
            "math_drill",
            "conundrum_spar",
            "puzzle_armory",
            "case_engine",
            "written_comm",
        }
        correct_count = sum(1 for r in hist_rows if bool(r["is_correct"]))
        assert correct_count == 3, f"Expected 3 correct attempts (50% accuracy), got {correct_count}"
        assert correct_count / len(hist_rows) == pytest.approx(0.5, abs=1e-9)
        sign_err_count = sum(1 for r in hist_rows if r.get("error_category") == "sign_error")
        missing_mech_count = sum(1 for r in hist_rows if r.get("error_category") == "missing_mechanism")
        assert sign_err_count == 2, f"Expected sign_error count=2, got {sign_err_count}"
        assert missing_mech_count == 1, f"Expected missing_mechanism count=1, got {missing_mech_count}"

        analytics_fn = getattr(fresh_store, analytics_fn_name)
        ana_res = analytics_fn()
        if inspect.isawaitable(ana_res):
            ana_res = await ana_res
        assert isinstance(ana_res, dict)
        serialized = json.dumps(ana_res, default=str).lower()
        assert any(k in serialized for k in ("accuracy", "attempt_count", "total_attempts", "total"))
        assert "sign_error" in serialized
        assert "missing_mechanism" in serialized
    finally:
        await fresh_store.stop()


@pytest.mark.team3_contract
async def test_team3_analytics_overview_surfaces_mastery_and_error_taxonomy(tmp_path: Path):
    """Seed attempt rows and verify /api/analytics/overview exposes non-empty mastery & error-taxonomy fields."""
    app, store, _router, headers = _make_app_bundle(tmp_path)

    # Seed attempt rows when Team 3 answer-tracking schema/methods exist
    now_iso = utc_now_iso()
    record_fn_name = next(
        (
            name
            for name in ("record_attempt", "log_attempt", "save_attempt", "record_answer_attempt")
            if callable(getattr(store, name, None))
        ),
        None,
    )
    seeded = False
    with store.read_conn() as conn:
        attempt_tbl = _find_attempt_table(conn)

    if record_fn_name or attempt_tbl:
        await store.start()
        try:
            sess = _make_session("sess_t3_overview")
            await store.create_session(sess)
            seed_rows = [
                dict(
                    session_id=sess.session_id, unit_id="u_ov_1", track="math_drill", question_id="q1",
                    attempt_no=1, submitted_answer="2*x", is_correct=False, score=0.0,
                    error_category="sign_error", hints_used=0, time_spent_ms=11000, timestamp=now_iso,
                ),
                dict(
                    session_id=sess.session_id, unit_id="u_ov_2", track="conundrum_spar", question_id="q2",
                    attempt_no=1, submitted_answer="Mechanism stated", is_correct=True, score=1.0,
                    error_category="none", hints_used=0, time_spent_ms=14000, timestamp=now_iso,
                ),
            ]
            if record_fn_name:
                rec_fn = getattr(store, record_fn_name)
                sig = inspect.signature(rec_fn)
                accepts_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
                sig_p = set(sig.parameters.keys())
                for row_data in seed_rows:
                    kwargs = row_data if accepts_kw else {k: v for k, v in row_data.items() if k in sig_p}
                    res = rec_fn(**kwargs)
                    if inspect.isawaitable(res):
                        await res
                seeded = True
            elif attempt_tbl:
                def _insert_attempts(conn: sqlite3.Connection) -> None:
                    cols_info = {r[1] for r in conn.execute(f'PRAGMA table_info("{attempt_tbl}")').fetchall()}
                    for row_data in seed_rows:
                        use_cols = [k for k in row_data if k in cols_info]
                        placeholders = ", ".join("?" for _ in use_cols)
                        col_sql = ", ".join(f'"{c}"' for c in use_cols)
                        conn.execute(
                            f'INSERT INTO "{attempt_tbl}" ({col_sql}) VALUES ({placeholders})',
                            tuple(row_data[c] for c in use_cols),
                        )

                await store.write_queue.write(_insert_attempts)
                seeded = True
        finally:
            await store.stop()

    with TestClient(app, base_url=_studio_base_url()) as client:
        res = client.get("/api/analytics/overview", headers=headers)
        assert res.status_code == 200
        body = res.json()

    mastery_keys = {"mastery", "answer_tracking", "attempts", "weak_spots", "error_taxonomy", "error_categories"}
    present = mastery_keys.intersection(body.keys())
    require_or_skip(
        bool(present),
        "Team 3: /api/analytics/overview does not yet surface mastery/error-taxonomy fields",
    )
    assert present
    surfaced = {k: body[k] for k in present}
    assert any(bool(v) for v in surfaced.values()), f"Surfaced mastery/error-taxonomy object is empty: {surfaced}"
    if seeded:
        surfaced_json = json.dumps(surfaced, default=str).lower()
        assert "sign_error" in surfaced_json, f"Expected seeded error category 'sign_error' in {surfaced}"
        assert any(tok in surfaced_json for tok in ("2", "0.5", "50")), (
            f"Expected seeded attempt count/accuracy reflected in {surfaced}"
        )
