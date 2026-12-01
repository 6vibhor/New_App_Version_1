"""Unit and integration tests for Track A/B routing, Math Drill Engine, and Track B synthesis."""

from __future__ import annotations

import asyncio
import base64
import io
import json
import contextlib
import sqlite3
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend.config import settings
from backend.import_curriculum import classify_unit_track
from backend.live_assembler import synthesize_turn0_artifacts
from backend.math_drill_engine import sanitize_exercises_for_client
from backend.nemotron_control_plane.quant_verifier import verify_math_equivalence
from backend.nemotron_control_plane.storage import StateStore, utc_now_iso
from backend.rag_store import BookRAGStore
from backend.server import create_app


class _FakeRouter:
    """Deterministic async mock for ModelRouter."""

    def __init__(self) -> None:
        from backend.nemotron_control_plane.router import SingleAccountAIMDScheduler

        self.scheduler = SingleAccountAIMDScheduler(max_rpm=32)
        self.proxy = type("_P", (), {"close": staticmethod(lambda: asyncio.sleep(0))})()
        self.prompts_seen: list[str] = []

    async def dispatch_chat(self, *, task_type: str, messages: list[dict[str, Any]], **kwargs: Any) -> dict[str, Any]:
        content = messages[-1]["content"]
        if isinstance(content, list):
            # Multimodal Super-VL transcription
            return {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {"steps_text": "d/dx(3x^2 + 4x - 5) = 6x + 4", "answer_expr": "6*x + 4"}
                            )
                        }
                    }
                ]
            }

        self.prompts_seen.append(str(content))

        if task_type == "turn0_synthesis" and "Track A Math/Procedural Drill Pack" in str(content):
            payload = {
                "reading_pack_md": "# Calculus Drill\n\nUse the power rule $\\frac{d}{dx}x^n = n x^{n-1}$.",
                "exercises": [
                    {
                        "exercise_id": "ex_1",
                        "kind": "computational",
                        "prompt_md": "Differentiate $3x^2 + 4x - 5$.",
                        "answer_type": "symbolic",
                        "variables": {},
                        "free_symbols": ["x"],
                        "canonical_answer": "6*x + 4",
                        "step_by_step_key": "Power rule yields 6*x + 4.",
                    },
                    {
                        "exercise_id": "ex_2",
                        "kind": "computational",
                        "prompt_md": "Compute $\\int_0^2 3x^2\\,dx$.",
                        "answer_type": "numeric",
                        "variables": {},
                        "free_symbols": [],
                        "canonical_answer": "8",
                        "step_by_step_key": "Evaluate x^3 from 0 to 2 = 8.",
                    },
                    {
                        "exercise_id": "ex_3",
                        "kind": "derivation",
                        "prompt_md": "Derive $\\frac{d}{dx}\\ln(x^2 + 1)$.",
                        "answer_type": "symbolic",
                        "variables": {},
                        "free_symbols": ["x"],
                        "canonical_answer": "2*x/(x**2 + 1)",
                        "step_by_step_key": "Chain rule gives 2*x/(x**2 + 1).",
                    },
                    {
                        "exercise_id": "ex_4",
                        "kind": "edge_case",
                        "prompt_md": "Excluded x value for $1/(x-3)$.",
                        "answer_type": "numeric",
                        "variables": {},
                        "free_symbols": [],
                        "canonical_answer": "3",
                        "step_by_step_key": "Denominator is zero at x = 3.",
                    },
                ],
            }
            return {"choices": [{"message": {"content": json.dumps(payload)}}]}

        if task_type == "turn0_synthesis":
            payload = {
                "learner_brief_md": "# Conundrum Brief\n\nEvaluate the competing causal claims.",
                "tutor_ammo_slices": [
                    {
                        "slice_id": "s1",
                        "kind": "counter_evidence",
                        "title": "Counter-Case",
                        "content": "Check the omitted denominator.",
                        "source_ref": "unit",
                    }
                ],
                "rubric": {"invariants": [{"invariant": "Causal mechanism", "gatekeeper": True}]},
                "blocklist": {"atomic_terms": ["secret"], "numeric_tokens": [], "canonical_expressions": []},
            }
            return {"choices": [{"message": {"content": json.dumps(payload)}}]}

        if task_type == "tutor_turn":
            # Diagnosis intentionally includes canonical answer to test leak guard on Attempt 1
            return {
                "choices": [
                    {
                        "message": {
                            "content": "You forgot to multiply the exponent by the coefficient; the answer is not 6*x + 4? Wait—check your power rule step."
                        }
                    }
                ]
            }

        return {"choices": [{"message": {"content": "{}"}}]}

    async def embed_batch(self, inputs: list[str], **kwargs: Any) -> list[list[float]]:
        return [[0.1] * 16 for _ in inputs]


def _make_test_env(tmp_path: Path):
    pdir = tmp_path / "private"
    vault = tmp_path / "ObsidianVault"
    store = StateStore(
        private_dir=pdir,
        sqlite_path=tmp_path / "test_catalog.sqlite",
        obsidian_vault_path=vault,
    )
    rag = BookRAGStore(
        sqlite_path=tmp_path / "test_catalog.sqlite",
        lancedb_dir=tmp_path / "test_library.lancedb",
        embed_dim=16,
    )
    router = _FakeRouter()
    return store, rag, router, pdir, vault


def test_classify_unit_track_rules():
    assert classify_unit_track({"offline_math_flag": 1, "knowledge_type": "Conceptual"}) == "math_drill"
    assert classify_unit_track({"offline_math_flag": 0, "knowledge_type": "Procedural"}) == "math_drill"
    assert (
        classify_unit_track(
            {
                "offline_math_flag": 0,
                "knowledge_type": "Conceptual",
                "competing_povs": "Consensus formal result (no live controversy)",
            }
        )
        == "math_drill"
    )
    assert (
        classify_unit_track(
            {
                "offline_math_flag": 0,
                "knowledge_type": "Analytical",
                "competing_povs": "Keynesian vs. Monetarist transmission",
            }
        )
        == "conundrum_spar"
    )


def test_sympy_math_equivalence_and_hint_firewall():
    ok, _ = verify_math_equivalence("2*(3*x + 2)", "6*x + 4", free_symbols=["x"], answer_type="symbolic")
    assert ok is True

    ok_pow, _ = verify_math_equivalence("2*x/(x^2 + 1)", "2*x/(x**2 + 1)", free_symbols=["x"], answer_type="symbolic")
    assert ok_pow is True

    ok_num, _ = verify_math_equivalence("8.00001", "8", answer_type="numeric", tolerance=1e-4)
    assert ok_num is True

    bad_num, _ = verify_math_equivalence("8.01", "8", answer_type="numeric", tolerance=1e-4)
    assert bad_num is False

    ok_iv, _ = verify_math_equivalence("[1, 2.5]", "[1, 5/2]", answer_type="interval")
    assert ok_iv is True

    ok_set, _ = verify_math_equivalence("{3, 1}", "{1, 3}", answer_type="set")
    assert ok_set is True

    # Hint firewall: canonical_answer & step_by_step_key hidden until solved or attempts >= 2
    exercises = [
        {"exercise_id": "ex_1", "canonical_answer": "6*x + 4", "step_by_step_key": "k1", "attempts": 0, "solved": False},
        {"exercise_id": "ex_2", "canonical_answer": "8", "step_by_step_key": "k2", "attempts": 1, "solved": False},
        {"exercise_id": "ex_3", "canonical_answer": "3", "step_by_step_key": "k3", "attempts": 2, "solved": False},
        {"exercise_id": "ex_4", "canonical_answer": "5", "step_by_step_key": "k4", "attempts": 1, "solved": True},
    ]
    sanitized = sanitize_exercises_for_client(exercises)
    assert "canonical_answer" not in sanitized[0]
    assert "step_by_step_key" not in sanitized[0]
    assert "canonical_answer" not in sanitized[1]
    assert sanitized[2]["canonical_answer"] == "3"
    assert sanitized[3]["canonical_answer"] == "5"


@pytest.mark.asyncio
async def test_track_b_curriculum_conundrum_synthesis(tmp_path: Path):
    store, _rag, router, _pdir, _vault = _make_test_env(tmp_path)
    await store.start()
    try:
        manifest, slices = await synthesize_turn0_artifacts(
            router=router,  # type: ignore[arg-type]
            store=store,
            session_id="sess_track_b_1",
            mode="curriculum",
            unit_id="U_ECON_01",
            topic_slug="taylor_rule_vs_ngdp",
            title="Taylor Rule vs NGDP Targeting",
            epistemology_class="empirical_policy",
            assembled_bundle={"passages": [{"markdown": "Book passage on monetary rules."}]},
            secret_key="test_secret_key",
            unit_context={
                "title": "Taylor Rule vs NGDP Targeting",
                "domain": "Economics",
                "purpose_link": "Policy rule robustness under supply shocks",
                "competency_benchmark": "Distinguish nominal vs real shocks",
                "competing_povs": "Taylor Rule vs NGDP Level Targeting",
            },
        )
        assert manifest.mode == "curriculum"
        assert len(slices) == 1
        assert any("CURRICULUM CONUNDRUM SYNTHESIS (Track B)" in p for p in router.prompts_seen)
        assert any("Policy rule robustness under supply shocks" in p for p in router.prompts_seen)
    finally:
        await store.stop()


def test_curriculum_next_and_math_drill_submit_e2e(tmp_path: Path):
    store, rag, router, pdir, vault = _make_test_env(tmp_path)
    app = create_app(store=store, rag=rag, router=router, private_dir=pdir)  # type: ignore[arg-type]

    with TestClient(app) as client:
        # Seed 2 curriculum units in tmp sqlite
        now = utc_now_iso()
        with contextlib.closing(sqlite3.connect(str(store.sqlite_path))) as conn:
            conn.execute(
                """
                INSERT INTO curriculum_units (
                  unit_id, unit_kind, source_workbook, seq_order, phase, domain, title,
                  knowledge_type, offline_math_flag, competing_povs, status, updated_at
                ) VALUES
                  ('U_MATH_1', 'curriculum', 'Master_10Year.xlsx', 1, 1, 'Mathematics', 'Power Rule Drill', 'Procedural', 1, 'Consensus formal result', 'unread', ?),
                  ('U_CON_2', 'curriculum', 'Master_10Year.xlsx', 2, 1, 'Economics', 'Fiscal Multiplier Debate', 'Analytical', 0, 'Keynesian vs Ricardian', 'unread', ?)
                """,
                (now, now),
            )
            conn.commit()

        host = f"127.0.0.1:{settings.studio_port}"
        auth_headers = {"Host": host, "Authorization": f"Bearer {app.state.auth_secret}"}
        headers = {**auth_headers, "Sec-Fetch-Site": "same-origin"}

        # 1. GET /api/curriculum/next exposes track
        res_next = client.get("/api/curriculum/next", headers=auth_headers)
        assert res_next.status_code == 200
        units = res_next.json()["units"]
        assert units[0]["unit_id"] == "U_MATH_1"
        assert units[0]["track"] == "math_drill"
        assert units[1]["unit_id"] == "U_CON_2"
        assert units[1]["track"] == "conundrum_spar"

        # 2. Start Track A Turn-0
        res_run = client.post(
            "/api/runs",
            json={
                "run_type": "turn0_start",
                "idempotency_key": "idem_math_1",
                "mode": "curriculum",
                "unit_id": "U_MATH_1",
            },
            headers=headers,
        )
        assert res_run.status_code == 202
        sess_id = res_run.json()["session_id"]
        job_id = res_run.json()["job_id"]

        # Wait for background task with deadline
        import time

        st: dict = {}
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            poll_res = client.get(f"/api/runs/{job_id}", headers=auth_headers)
            assert poll_res.status_code == 200
            st = poll_res.json()
            if st["status"] in ("succeeded", "failed"):
                break
            time.sleep(0.05)
        assert st.get("status") == "succeeded", st

        # 3. GET /api/session/{id} returns math_drill & hides canonical_answer
        sess_res = client.get(f"/api/session/{sess_id}", headers=auth_headers)
        assert sess_res.status_code == 200
        sess_data = sess_res.json()
        assert sess_data["track"] == "math_drill"
        assert len(sess_data["math_exercises"]) == 4
        assert "canonical_answer" not in sess_data["math_exercises"][0]

        # 4. Attempt 1 wrong on ex_1 -> failed, diagnosis has no canonical leak, solution still locked
        sub1 = client.post(
            f"/api/session/{sess_id}/math-submit",
            json={"exercise_id": "ex_1", "answer_expr": "3*x + 4", "steps_text": "d/dx(3x^2)=3x"},
            headers=headers,
        )
        assert sub1.status_code == 200
        d1 = sub1.json()
        assert d1["passed"] is False
        assert d1["attempts"] == 1
        assert "6*x + 4" not in d1["diagnosis"]
        assert d1["unlocked_solution"] is None

        # 5. Attempt 2 wrong on ex_1 -> unlocks solution
        sub2 = client.post(
            f"/api/session/{sess_id}/math-submit",
            json={"exercise_id": "ex_1", "answer_expr": "9*x"},
            headers=headers,
        )
        assert sub2.status_code == 200
        d2 = sub2.json()
        assert d2["passed"] is False
        assert d2["attempts"] == 2
        assert d2["unlocked_solution"]["canonical_answer"] == "6*x + 4"

        # 6. Handwritten PNG upload on ex_1 -> Vision transcribes "6*x + 4" -> SymPy PASS
        img = Image.new("RGB", (32, 32), color="white")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        img_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

        sub_img = client.post(
            f"/api/session/{sess_id}/math-submit",
            json={"exercise_id": "ex_1", "answer_expr": "", "handwritten_image_b64": img_b64},
            headers=headers,
        )
        assert sub_img.status_code == 200
        assert sub_img.json()["passed"] is True
        assert sub_img.json()["transcribed_answer_expr"] == "6*x + 4"

        # 7. Solve remaining ex_2, ex_3, ex_4 -> unit completed + Obsidian log + Home.md
        for ex_id, ans in [("ex_2", "8"), ("ex_3", "2*x/(x^2 + 1)"), ("ex_4", "3")]:
            r = client.post(
                f"/api/session/{sess_id}/math-submit",
                json={"exercise_id": ex_id, "answer_expr": ans},
                headers=headers,
            )
            assert r.status_code == 200
            assert r.json()["passed"] is True

        assert r.json()["all_solved"] is True
        with store.read_conn() as conn:
            u_row = conn.execute("SELECT status FROM curriculum_units WHERE unit_id = 'U_MATH_1'").fetchone()
            assert u_row["status"] == "completed"

        logs = list((vault / "04_Debate_Logs").glob("*MathDrillLog.md"))
        assert len(logs) == 1
        assert (vault / "00_Dashboard" / "Home.md").exists()
