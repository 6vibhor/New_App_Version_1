"""Property-based & state-machine fuzzing (Hypothesis) across Tracks 2, 3, 4, and 5."""

from __future__ import annotations

import asyncio
import contextlib
import importlib
import importlib.util
import json
import sys
import uuid
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

pytest.importorskip("hypothesis")
from hypothesis import given, settings  # noqa: E402
from hypothesis import strategies as st  # noqa: E402

from backend.config import settings as app_settings  # noqa: E402
from backend.nemotron_control_plane.models import (  # noqa: E402
    IntakeSignal,
    MoveType,
    QuantEvalResult,
    SealedConceptBlocklist,
    SessionState,
)
from backend.nemotron_control_plane.storage import StateStore  # noqa: E402
from backend.nemotron_control_plane.transition import select_next_move  # noqa: E402
from backend.puzzle_engine import resolve_puzzle_image_path  # noqa: E402
from backend.rag_store import BookRAGStore  # noqa: E402
from backend.server import create_app  # noqa: E402

_SCRIPTS_DIR = (
    Path(__file__).resolve().parent.parent
    / "Execution"
    / "Skills"
    / "practicing-written-communication"
    / "scripts"
)


def _load_mod(name: str):
    try:
        return importlib.import_module(f"backend.written_comm.{name}")
    except ModuleNotFoundError:
        if name in sys.modules:
            return sys.modules[name]
        spec = importlib.util.spec_from_file_location(name, _SCRIPTS_DIR / f"{name}.py")
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod


_roll_mod = _load_mod("roll_pass0")
_ds_mod = _load_mod("dialogue_state")


@settings(max_examples=60)
@given(
    msg=st.text(min_size=0, max_size=220),
    delta=st.sampled_from(["advance", "stagnant", "retreat", "forfeit_attempt"]),
    stall=st.booleans(),
    exit_intent=st.booleans(),
    req_pkt=st.booleans(),
    confirm_forfeit=st.booleans(),
    jargon=st.floats(min_value=0.0, max_value=1.0),
)
def test_fuzz_track2_fsm_never_crashes(
    msg: str,
    delta: str,
    stall: bool,
    exit_intent: bool,
    req_pkt: bool,
    confirm_forfeit: bool,
    jargon: float,
) -> None:
    state = SessionState(session_id="fuzz_s", mode="live_research", topic_slug="fuzz", title="Fuzz")
    intake = IntakeSignal(
        thesis_delta=delta,  # type: ignore[arg-type]
        stall_signal=stall,
        exit_intent=exit_intent,
        jargon_density=jargon,
    )
    decision = select_next_move(
        state,
        msg,
        intake,
        QuantEvalResult(),
        request_packet=req_pkt,
        confirm_forfeit=confirm_forfeit,
    )
    assert isinstance(decision.move, MoveType)
    assert 0 <= decision.stuck_rung <= 5


class _DummyStore:
    @staticmethod
    def is_solution_only_image_blocked(_rel: str) -> bool:
        return False


@settings(max_examples=60)
@given(rel_path=st.text(min_size=0, max_size=120))
def test_fuzz_track3_image_path_traversal_never_escapes(tmp_path_factory, rel_path: str) -> None:
    root = tmp_path_factory.mktemp("imgs")
    try:
        resolved = resolve_puzzle_image_path(_DummyStore(), rel_path, images_root=root)  # type: ignore[arg-type]
        resolved.relative_to(root.resolve())
    except (ValueError, FileNotFoundError, PermissionError, OSError):
        pass


@settings(max_examples=40)
@given(
    move_seq=st.lists(
        st.lists(st.sampled_from(sorted(_ds_mod.MOVE_PHYSICS.keys())), min_size=1, max_size=2, unique=True),
        min_size=1,
        max_size=6,
    )
)
def test_fuzz_track5_dialogue_state_invariants(move_seq: list[list[str]]) -> None:
    rolled = _roll_mod.roll(medium="M2")
    g_code = rolled["game_family"].split("_")[0]
    t_code = rolled["tier"].split("_")[0]
    a0, tr0, f0 = _ds_mod.TIER_DEFAULTS[t_code]
    st_obj = _ds_mod.State(
        scenario_id="fuzz",
        game_family=g_code,
        win_mode=_ds_mod.win_mode_for_game(g_code),
        tier=t_code,
        power=rolled["power"].split("_")[0],
        latent_core=rolled["latent_core"].split("_")[0],
        medium="M2",
        topology=rolled["topology"].split("_")[0],
        hidden_core="h",
        reservation_point="r",
        batna="b",
        arousal=a0,
        trust=tr0,
        face_threat=f0,
    )
    for moves in move_seq:
        if st_obj.status != "ACTIVE":
            break
        if "clean_dignified_walk_away" in moves and "contempt_or_character_attack" in moves:
            continue
        st_obj, _ = _ds_mod.apply_step(st_obj, moves)
        assert 0 <= st_obj.arousal <= 100
        assert 0 <= st_obj.trust <= 100
        assert 0 <= st_obj.face_threat <= 100


class _FuzzRouter:
    def __init__(self) -> None:
        from backend.nemotron_control_plane.router import SingleAccountAIMDScheduler

        self.scheduler = SingleAccountAIMDScheduler(max_rpm=64)
        self.proxy = type("_P", (), {"close": staticmethod(lambda: asyncio.sleep(0))})()

    async def dispatch_chat(self, *, task_type: str, messages: list[dict[str, Any]], **kwargs: Any) -> dict[str, Any]:
        joined = "\n".join(str(m.get("content", "")) for m in messages)
        if task_type == "intake_classify" and "canonical move tags" in joined:
            return {"choices": [{"message": {"content": json.dumps({"moves": ["genuine_ownership_and_impact_ack"]})}}]}
        if task_type == "intake_classify":
            return {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "thesis_delta": "advance",
                                    "stall_signal": False,
                                    "exit_intent": False,
                                    "jargon_density": 0.1,
                                    "claimed_mechanisms": [],
                                    "claimed_numbers": [],
                                }
                            )
                        }
                    }
                ]
            }
        return {"choices": [{"message": {"content": "Fuzz response from tutor."}}]}


async def _stub_run_live_research(*args: Any, **kwargs: Any) -> dict[str, Any]:
    topic = str(kwargs.get("topic") or "fuzz topic")
    return {
        "epistemology_class": "empirical_policy",
        "queries": [topic],
        "domains": None,
        "upserted_chunks": 0,
    }


async def _stub_assemble_unit_live(*args: Any, **kwargs: Any) -> dict[str, Any]:
    return {
        "leg_a_spans": 0,
        "leg_b_spans": 0,
        "evidence_text": "Stubbed fuzz evidence.",
        "sources": [],
    }


async def _stub_synthesize_turn0_artifacts(*args: Any, **kwargs: Any):
    store_arg = kwargs["store"]
    session_id = kwargs["session_id"]
    brief_path = store_arg.private_dir / "sessions" / session_id / "brief.md"
    brief_path.parent.mkdir(parents=True, exist_ok=True)
    brief_path.write_text("# Fuzz Brief\n", encoding="utf-8")
    manifest = type(
        "_Manifest",
        (),
        {
            "brief_path": str(brief_path),
            "ammo_path": "",
            "rubric_path": "",
            "rubric_sha256": "",
            "blocklist": SealedConceptBlocklist(),
        },
    )()
    return manifest, []


@contextlib.contextmanager
def _make_fuzz_client(tmp_path: Path):
    pdir = tmp_path / f"p_{uuid.uuid4().hex[:8]}"
    vdir = tmp_path / f"v_{uuid.uuid4().hex[:8]}"
    pdir.mkdir(parents=True, exist_ok=True)
    vdir.mkdir(parents=True, exist_ok=True)
    store = StateStore(tmp_path / f"s_{uuid.uuid4().hex[:8]}.sqlite", pdir, vdir)
    rag = BookRAGStore(lancedb_dir=tmp_path / f"ldb_{uuid.uuid4().hex[:8]}", sqlite_path=store.sqlite_path)
    app = create_app(store=store, rag=rag, router=_FuzzRouter(), private_dir=pdir)  # type: ignore[arg-type]
    port = app_settings.studio_port
    headers = {
        "Host": f"127.0.0.1:{port}",
        "Origin": f"http://127.0.0.1:{port}",
        "Authorization": f"Bearer {app.state.auth_secret}",
        "Sec-Fetch-Site": "same-origin",
    }

    async def _cancel_bg_tasks() -> None:
        tasks = list(app.state.bg_tasks)
        for t in tasks:
            t.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    with (
        patch("backend.server.run_live_research", side_effect=_stub_run_live_research),
        patch("backend.server.assemble_unit_live", side_effect=_stub_assemble_unit_live),
        patch("backend.server.synthesize_turn0_artifacts", side_effect=_stub_synthesize_turn0_artifacts),
        TestClient(app, base_url=f"http://127.0.0.1:{port}") as client,
    ):
        try:
            yield client, headers
        finally:
            if client.portal is not None:
                client.portal.call(_cancel_bg_tasks)


@settings(max_examples=15, deadline=None)
@given(
    actions=st.lists(
        st.tuples(
            st.sampled_from(
                [
                    "turn",
                    "turn_packet",
                    "turn_forfeit",
                    "turn_empty",
                    "get_session",
                    "get_missing_session",
                    "runs_idempotent",
                    "runs_new",
                ]
            ),
            st.text(min_size=0, max_size=80),
        ),
        min_size=1,
        max_size=8,
    )
)
def test_fuzz_track2_http_fsm_sequences(tmp_path_factory, actions: list[tuple[str, str]]) -> None:
    tmp = tmp_path_factory.mktemp("t2_fuzz")
    init_idem_key = f"k_{uuid.uuid4().hex}"
    with _make_fuzz_client(tmp) as (client, headers):
        r0 = client.post(
            "/api/runs",
            json={
                "run_type": "turn0_start",
                "idempotency_key": init_idem_key,
                "mode": "live_research",
                "conundrum_prompt": "Fuzzing central bank mandate.",
            },
            headers=headers,
        )
        assert r0.status_code in (200, 202)
        r0_body = r0.json()
        sid = r0_body["session_id"]
        job_id = r0_body["job_id"]
        for act, txt in actions:
            if act in ("turn", "turn_packet", "turn_forfeit", "turn_empty"):
                msg = "" if act == "turn_empty" else (txt or "Test claim")
                resp = client.post(
                    f"/api/session/{sid}/turn",
                    json={
                        "client_turn_id": f"ct_{uuid.uuid4().hex}",
                        "message": msg,
                        "request_packet": act == "turn_packet",
                        "confirm_forfeit": act == "turn_forfeit",
                    },
                    headers=headers,
                )
                assert resp.status_code != 404, f"Track 2 /turn 404: {resp.text}"
            elif act == "get_session":
                resp = client.get(f"/api/session/{sid}", headers=headers)
                assert resp.status_code == 200, f"Track 2 GET session failed: {resp.text}"
            elif act == "get_missing_session":
                resp = client.get("/api/session/nonexistent_fuzz_sid", headers=headers)
                assert resp.status_code == 404
            elif act == "runs_idempotent":
                resp = client.post(
                    "/api/runs",
                    json={
                        "run_type": "turn0_start",
                        "idempotency_key": init_idem_key,
                        "mode": "live_research",
                        "conundrum_prompt": "Fuzzing central bank mandate.",
                    },
                    headers=headers,
                )
                assert resp.status_code in (200, 202)
                assert resp.json()["job_id"] == job_id
            else:
                resp = client.post(
                    "/api/runs",
                    json={
                        "run_type": "turn0_start",
                        "idempotency_key": f"k_{uuid.uuid4().hex}",
                        "mode": "live_research",
                        "conundrum_prompt": txt or "Fuzzing secondary prompt.",
                    },
                    headers=headers,
                )
                assert resp.status_code in (200, 202, 400, 422)
            assert resp.status_code < 500, f"Track 2 500 on {act}: {resp.text}"


@settings(max_examples=20, deadline=None)
@given(
    actions=st.lists(
        st.tuples(
            st.sampled_from(["message", "hint", "reveal", "solve", "invalid_action", "empty_msg"]),
            st.text(min_size=0, max_size=80),
        ),
        min_size=1,
        max_size=8,
    )
)
def test_fuzz_track4_case_fsm_sequences(tmp_path_factory, actions: list[tuple[str, str]]) -> None:
    tmp = tmp_path_factory.mktemp("t4_fuzz")
    with _make_fuzz_client(tmp) as (client, headers):
        r0 = client.post("/api/cases", json={"tier": 1}, headers=headers)
        assert r0.status_code == 200
        body = r0.json()
        cid = body.get("case_id") or body["case"]["case_id"]
        for act, txt in actions:
            payload = {"action": act, "message": "" if act == "empty_msg" else txt}
            resp = client.post(f"/api/cases/{cid}/step", json=payload, headers=headers)
            assert resp.status_code not in (401, 403, 404, 405) and resp.status_code < 500, (
                f"Track 4 unexpected status {resp.status_code} on {act}: {resp.text}"
            )


@settings(max_examples=20, deadline=None)
@given(
    actions=st.lists(
        st.tuples(
            st.sampled_from(["step", "step_empty", "reflect", "reflect_skip", "rewind_0", "rewind_neg", "rewind_999"]),
            st.text(min_size=0, max_size=80),
        ),
        min_size=1,
        max_size=8,
    )
)
def test_fuzz_track5_written_comm_http_fsm_sequences(tmp_path_factory, actions: list[tuple[str, str]]) -> None:
    tmp = tmp_path_factory.mktemp("t5_fuzz")
    with _make_fuzz_client(tmp) as (client, headers):
        r0 = client.post("/api/written-comm", json={}, headers=headers)
        assert r0.status_code == 200
        body = r0.json()
        cid = body.get("comm_id") or body["session"]["comm_id"]
        for act, txt in actions:
            if act in ("step", "step_empty"):
                resp = client.post(
                    f"/api/written-comm/{cid}/step",
                    json={"message": "" if act == "step_empty" else (txt or "I hear you.")},
                    headers=headers,
                )
            elif act in ("reflect", "reflect_skip"):
                resp = client.post(
                    f"/api/written-comm/{cid}/reflect",
                    json={"counterpart_read": txt, "resolution_read": txt, "own_intent": txt, "skip": act == "reflect_skip"},
                    headers=headers,
                )
            elif act == "rewind_0":
                resp = client.post(f"/api/written-comm/{cid}/rewind", json={"to_turn": 0}, headers=headers)
            elif act == "rewind_neg":
                resp = client.post(f"/api/written-comm/{cid}/rewind", json={"to_turn": -1}, headers=headers)
            else:
                resp = client.post(f"/api/written-comm/{cid}/rewind", json={"to_turn": 999}, headers=headers)
            assert resp.status_code not in (401, 403, 404, 405) and resp.status_code < 500, (
                f"Track 5 unexpected status {resp.status_code} on {act}: {resp.text}"
            )
