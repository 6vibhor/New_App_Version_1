"""Integration tests for Track 4 (Unconventional Case Engine) and Track 5 (Practicing Written Communication)."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from backend.config import settings
from backend.nemotron_control_plane.storage import StateStore
from backend.rag_store import BookRAGStore
from backend.server import create_app


class _OfflineMockRouter:
    def __init__(self) -> None:
        from backend.nemotron_control_plane.router import SingleAccountAIMDScheduler

        self.scheduler = SingleAccountAIMDScheduler(max_rpm=32)
        self.proxy = type("_P", (), {"close": staticmethod(lambda: asyncio.sleep(0))})()

    async def dispatch_chat(self, *, task_type: str, messages: list[dict[str, Any]], **kwargs: Any) -> dict[str, Any]:
        raise RuntimeError("Offline test router — exercise deterministic fallbacks")


def _make_client(tmp_path: Path) -> tuple[TestClient, dict[str, str]]:
    pdir = tmp_path / "private"
    vault = tmp_path / "vault"
    pdir.mkdir(parents=True, exist_ok=True)
    vault.mkdir(parents=True, exist_ok=True)
    store = StateStore(tmp_path / "studio.sqlite", pdir, vault)
    rag = BookRAGStore(lancedb_dir=tmp_path / "lancedb", sqlite_path=store.sqlite_path)
    app = create_app(store=store, rag=rag, router=_OfflineMockRouter(), private_dir=pdir)  # type: ignore[arg-type]
    port = settings.studio_port
    client = TestClient(app)
    headers = {
        "Host": f"127.0.0.1:{port}",
        "Authorization": f"Bearer {app.state.auth_secret}",
        "Origin": f"http://127.0.0.1:{port}",
    }
    return client, headers


def test_track4_case_engine_lifecycle(tmp_path: Path) -> None:
    client, headers = _make_client(tmp_path)

    with client:
        # 1. Create case (fallback case in agricultural-water-commons)
        res = client.post(
            "/api/cases",
            json={"arena": "agricultural-water-commons", "tier": 2},
            headers=headers,
        )
        assert res.status_code == 200
        c = res.json()
        cid = c["case_id"]
        assert c["phase"] == "PROMPT_DELIVERED"
        assert "sealed_reveal" not in c
        assert c["total_facts"] >= 4

        # 2. Weak triage hits STRUCTURE_LINT (0 facts unlocked)
        lint = client.post(
            f"/api/cases/{cid}/step",
            json={"message": "We should just inspect the canal."},
            headers=headers,
        )
        assert lint.status_code == 200
        assert lint.json()["phase"] == "STRUCTURE_LINT"
        assert lint.json()["lint_rewrites"] == 1

        # 3. Valid triage advances to INQUIRY and unlocks matching fact(s)
        inq = client.post(
            f"/api/cases/{cid}/step",
            json={
                "message": (
                    "Hypothesis 1: mid-reach pump extraction volume -> tail-end deficit. "
                    "Hypothesis 2: siltation seepage bottleneck -> head-loss. "
                    "Please share pump extraction rate and reservoir stock budget?"
                )
            },
            headers=headers,
        )
        assert inq.status_code == 200
        assert inq.json()["phase"] == "INQUIRY"
        assert len(inq.json()["unlocked_facts"]) >= 1

        # 4. Inquiry step triggers mid-case twist -> CURVEBALL_PIVOT
        twist = client.post(
            f"/api/cases/{cid}/step",
            json={"message": "What is the tail-end scheduled volume target and seepage rate?"},
            headers=headers,
        )
        assert twist.status_code == 200
        assert twist.json()["phase"] == "CURVEBALL_PIVOT"
        assert twist.json()["twist_triggered"] is True

        # 5. Proceed to FINAL_CALL -> fail-closed MICRO_REPAIR -> COMPLETED
        fc = client.post(
            f"/api/cases/{cid}/step",
            json={"message": "Ready for final call", "action": "ready_for_final"},
            headers=headers,
        )
        assert fc.status_code == 200
        assert fc.json()["phase"] == "FINAL_CALL"

        weak_fc = client.post(
            f"/api/cases/{cid}/step",
            json={"message": "Fix the canal."},
            headers=headers,
        )
        assert weak_fc.status_code == 200
        assert weak_fc.json()["phase"] == "MICRO_REPAIR"

        repaired = client.post(
            f"/api/cases/{cid}/step",
            json={
                "message": (
                    "Cap release at 76000 m3/day over 21 days, rotate pumps 4 hours, sacrifice daytime excess "
                    "for tail-end survival. Falsifier: tail-end flow < 33750 m3/day after 7 days triggers tighter valve lockout."
                )
            },
            headers=headers,
        )
        assert repaired.status_code == 200
        done = repaired.json()
        assert done["phase"] == "COMPLETED"
        assert "sealed_reveal" in done
        assert done["sealed_reveal"]["isomorphic_transfer"]


def test_track5_written_comm_physics_rewind_and_debrief(tmp_path: Path) -> None:
    client, headers = _make_client(tmp_path)

    with client:
        # 1. Roll & create scenario (hidden_card must be sealed)
        res = client.post("/api/written-comm", json={"medium": "M2"}, headers=headers)
        assert res.status_code == 200
        w = res.json()
        wid = w["comm_id"]
        assert w["phase"] == "LIVE_EXCHANGE"
        assert w["turn"] == 0
        assert "hidden_card" not in w

        # 2. Send Turn 1 message
        t1 = client.post(
            f"/api/written-comm/{wid}/step",
            json={"message": "I understand the deadline pressure. What constraint on your end is tightest right now?"},
            headers=headers,
        )
        assert t1.status_code == 200
        assert t1.json()["turn"] == 1
        assert len(t1.json()["transcript"]) == 3

        # 3. Lossless rewind back to Turn 0
        rw = client.post(
            f"/api/written-comm/{wid}/rewind",
            json={"to_turn": 0},
            headers=headers,
        )
        assert rw.status_code == 200
        assert rw.json()["turn"] == 0
        assert len(rw.json()["transcript"]) == 1

        # 4. Step again then complete Phase 3.5 Reflection -> Phase 4 7-Band Debrief
        t1b = client.post(
            f"/api/written-comm/{wid}/step",
            json={"message": "Let us clarify the scope boundary and explore an option that protects your team."},
            headers=headers,
        )
        assert t1b.status_code == 200

        debrief = client.post(
            f"/api/written-comm/{wid}/reflect",
            json={
                "counterpart_read": "Guarded stakeholder with a hidden headcount constraint.",
                "resolution_read": "Integrative ZOPA.",
                "own_intent": "De-escalate and surface the hidden constraint.",
            },
            headers=headers,
        )
        assert debrief.status_code == 200
        d = debrief.json()
        assert d["phase"] == "COMPLETED"
        assert "hidden_card" in d
        assert len(d["debrief"]["bands"]) == 7
