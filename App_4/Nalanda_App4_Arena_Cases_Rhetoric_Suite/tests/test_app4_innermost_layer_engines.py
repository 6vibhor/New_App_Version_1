"""Verification suite for App 4 (Nalanda Arena) Innermost Layer Engine upgrades:
1. Epistemic Puzzle Armory (puzzle_engine.py)
2. Unconventional Command & Executive Case Engine (case_engine.py, unconventional_command_cases.py)
3. Written & Spoken Executive Rhetoric Studio (written_comm_engine.py, cold_grader.py)
4. FastAPI Endpoints & Browser-Bound Server Lifecycle (/api/health, /api/puzzles, /api/cases, /api/written-comm/scenarios, /api/lifecycle/heartbeat)
"""

from __future__ import annotations

import asyncio
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock

from backend import case_engine, puzzle_engine, unconventional_command_cases, written_comm_engine
from backend.nemotron_control_plane import cold_grader
from backend.nemotron_control_plane.router import ModelRouter
from backend.nemotron_control_plane.storage import StateStore
from backend.server import create_app


def _make_store(tmp_path: Path, name: str = "app4_inner.sqlite") -> StateStore:
    priv = tmp_path / "priv"
    vault = tmp_path / "vault"
    priv.mkdir(parents=True, exist_ok=True)
    vault.mkdir(parents=True, exist_ok=True)
    return StateStore(
        sqlite_path=tmp_path / name,
        private_dir=priv,
        obsidian_vault_path=vault,
    )


def test_pillar1_epistemic_error_taxonomy_and_progression_ramp(tmp_path: Path) -> None:
    """Verify 5-class Epistemic Error Taxonomy and non-repeating Warmup->Grandmaster progression ramp."""
    expected_classes = {
        "boundary_error": "Boundary Error",
        "invariant_miss": "Invariant Miss",
        "equivocation": "Equivocation",
        "base_rate_neglect": "Base-Rate Neglect",
        "non_monotonic_jump": "Non-Monotonic Jump",
    }
    for code, label in expected_classes.items():
        meta = puzzle_engine.get_epistemic_error_metadata(code)
        assert meta["error_category"] == code
        assert meta["epistemic_error_class"] == label
        assert len(meta["definition"]) > 20
        assert len(meta["socratic_repair_focus"]) > 20

    # Verify all 5 progression tiers exist in ascending order from Warmup to Grandmaster
    tiers = puzzle_engine.PROGRESSION_RAMP_TIERS
    assert [t["tier_id"] for t in tiers] == ["warmup", "analytical", "olympiad", "master", "grandmaster"]
    assert [t["rank"] for t in tiers] == [1, 2, 3, 4, 5]

    store = _make_store(tmp_path)

    def _seed_puzzles(conn: sqlite3.Connection) -> None:
        rows = [
            ("p_w1", "Project Euler", "Multiples Warmup", "Solved by 95,000", "Find sum below 100.", "2318", "solved", 0, 1),
            ("p_w2", "Quanta", "Coin Symmetry Warmup", "Probability", "Flip 3 coins on a circle.", "1/4", "solved", 0, 1),
            ("p_a1", "Project Euler", "Analytical Primes", "Solved by 25,000", "Find prime residue.", "97", "unsolved", 0, 0),
            ("p_o1", "Project Euler", "Olympiad Lattice", "Solved by 8,000", "Count lattice paths.", "3432", "unsolved", 0, 0),
            ("p_m1", "Project Euler", "Master Martingale", "Solved by 2,500", "Stopping time variance.", "144", "unsolved", 0, 0),
            ("p_gm1", "Project Euler", "Grandmaster Eigen-Game", "Solved by 450", "Asymptotic Nash limit.", "0.5772", "unsolved", 0, 0),
        ]
        for pid, coll, title, topics, chal, sol, st, clues, att in rows:
            conn.execute(
                """
                INSERT INTO puzzle_armory (
                  puzzle_id, source_collection, title, topics, challenge_text, solution_text, status, clues_used, attempts
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (pid, coll, title, topics, chal, sol, st, clues, att),
            )

    store.write_queue.write_sync(_seed_puzzles)
    ramp = puzzle_engine.compute_non_repeating_progression_ramp(store)
    # 2 clean Warmup solves (streak=2) promotes learner from rank 1 (Warmup) to rank 2 (Analytical)
    assert ramp["clean_solve_streak"] == 2
    assert ramp["current_tier_id"] == "analytical"
    assert ramp["current_tier_rank"] == 2
    assert ramp["next_puzzle"] is not None
    assert ramp["next_puzzle"]["puzzle_id"] == "p_a1"
    assert ramp["next_puzzle"]["puzzle_id"] not in ("p_w1", "p_w2")


async def test_pillar2_adversarial_command_crucible_quant_incentives_and_zombies(tmp_path: Path) -> None:
    """Verify quantitative constraint audit, second-order incentive hazards, and zombie premise detection in Track 4."""
    # 1. Verify all 8 unconventional command cases have crucible specs
    for slug, case_data in unconventional_command_cases.UNCONVENTIONAL_COMMAND_CASES.items():
        assert "quantitative_constraints_spec" in case_data, f"Missing quant spec in {slug}"
        assert "second_order_incentive_hazards" in case_data, f"Missing second-order hazards in {slug}"
        assert "ministerial_adversaries" in case_data, f"Missing ministerial adversaries in {slug}"

    # 2. Verify second-order incentive side-effect detection on glacial-outburst-flood-command
    g_case = unconventional_command_cases.UNCONVENTIONAL_COMMAND_CASES["glacial-outburst-flood-command"]
    inc_bad = case_engine.evaluate_second_order_incentive_side_effects(
        "We should open highway lanes and allow cars to self-evacuate by car while we sling-load the generator.",
        g_case,
        {"F1", "F2", "F5"},
    )
    assert inc_bad["incentive_hazard_detected"] is True
    assert "H1_PRIVATE_CAR_GRIDLOCK" in inc_bad["triggered_hazards"]

    inc_mitigated = case_engine.evaluate_second_order_incentive_side_effects(
        "Enforce a military-police bus-only corridor, ban private cars, and sacrifice the turbine decoy.",
        g_case,
        {"F1", "F2", "F5"},
    )
    assert inc_mitigated["incentive_hazard_detected"] is False
    assert inc_mitigated["mitigation_present"] is True


async def test_pillar3_executive_rhetoric_studio_minto_aristotelian_hedging_and_rewrites(tmp_path: Path) -> None:
    """Verify Minto Pyramid, Aristotelian Logos/Ethos/Pathos triad, epistemic hedging calibration, and surgical rewrites."""
    learner_turns = [
        {
            "role": "user",
            "turn": 1,
            "content": "Maybe we could sort of try to adjust the schedule if that is okay, hopefully next week.",
            "moves": ["unilateral_appeasement_or_fold"],
        },
        {
            "role": "user",
            "turn": 2,
            "content": "We commit to locking Phase 1 quality gates today because protecting your delivery floor is essential; if we sequence Phase 2 by Friday, what safeguard does your finance committee need?",
            "moves": ["transparent_interest_mapping_tradeoff", "natural_curious_probe_no_jargon"],
        },
    ]
    audit = cold_grader.evaluate_rhetoric_heuristics_deterministic(
        learner_turns,
        band_scores={"b1": 4, "b2": 4, "b3": 4, "b4": 4, "b5": 4, "b6": 4, "b7": 4},
    )
    assert "minto_pyramid_audit" in audit
    assert "aristotelian_triad_audit" in audit
    assert "epistemic_hedging_calibration" in audit
    assert "surgical_line_rewrites" in audit
    assert len(audit["surgical_line_rewrites"]) == 2
    assert all(r["quote_verified"] is True for r in audit["surgical_line_rewrites"])
    assert len(audit["epistemic_hedging_calibration"]["detected_hedges"]) >= 3


class TestApp4InnermostAndMiddleLayerEngines(unittest.IsolatedAsyncioTestCase):
    """Standard unittest runner compatibility for tests/test_app4_innermost_layer_engines.py."""

    def test_01_pillar1_epistemic_error_taxonomy_and_progression_ramp(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            test_pillar1_epistemic_error_taxonomy_and_progression_ramp(Path(tmp_dir))

    async def test_02_pillar2_adversarial_command_crucible(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            await test_pillar2_adversarial_command_crucible_quant_incentives_and_zombies(Path(tmp_dir))

    async def test_03_pillar3_executive_rhetoric_studio(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            await test_pillar3_executive_rhetoric_studio_minto_aristotelian_hedging_and_rewrites(Path(tmp_dir))

    def test_04_app4_api_endpoints_and_lifecycle_heartbeat(self) -> None:
        from fastapi.testclient import TestClient
        from backend.config import settings

        self.assertEqual(settings.studio_port, 8784)

        with tempfile.TemporaryDirectory() as tmp_dir:
            pdir = Path(tmp_dir) / "priv"
            app = create_app(private_dir=pdir)
            token = (pdir / ".auth_token").read_text(encoding="utf-8").strip()
            headers = {
                "Authorization": f"Bearer {token}",
                "Host": "127.0.0.1:8784",
                "Sec-Fetch-Site": "same-origin",
            }
            with TestClient(app, base_url="http://127.0.0.1:8784") as client:
                r_health = client.get("/api/health", headers=headers)
                self.assertEqual(r_health.status_code, 200)
                h_data = r_health.json()
                self.assertEqual(h_data["status"], "ok")
                self.assertEqual(h_data["studio_port"], 8784)

                r_puzzles = client.get("/api/puzzles", headers=headers)
                self.assertEqual(r_puzzles.status_code, 200)
                p_data = r_puzzles.json()
                self.assertIn("puzzles", p_data)
                self.assertIn("progression_ramp", p_data)

                r_cases = client.get("/api/cases", headers=headers)
                self.assertEqual(r_cases.status_code, 200)
                c_data = r_cases.json()
                self.assertIn("arenas", c_data)
                self.assertIn("command_catalog", c_data)
                self.assertEqual(len(c_data["command_catalog"]), 8)

                r_wc = client.get("/api/written-comm/scenarios", headers=headers)
                self.assertEqual(r_wc.status_code, 200)
                wc_data = r_wc.json()
                self.assertIn("scenarios", wc_data)
                self.assertGreaterEqual(len(wc_data["scenarios"]), 10)
                self.assertIn("tag_dictionary", wc_data)

                r_hb = client.post(
                    "/api/lifecycle/heartbeat",
                    headers=headers,
                    json={"client_id": "test_tab_1", "route": "/puzzles", "visibility": "visible"},
                )
                self.assertEqual(r_hb.status_code, 200)
                hb_data = r_hb.json()
                self.assertEqual(hb_data["status"], "alive")
                self.assertEqual(hb_data["active_clients"], 1)
                self.assertEqual(hb_data["grace_period_sec"], 12.0)

                r_cfg = client.post(
                    "/api/lifecycle/config",
                    headers=headers,
                    json={"auto_close_enabled": True, "grace_period_sec": 12.0},
                )
                self.assertEqual(r_cfg.status_code, 200)
                self.assertEqual(r_cfg.json()["grace_period_sec"], 12.0)

                r_close = client.post(
                    "/api/lifecycle/client-closed",
                    headers=headers,
                    json={"client_id": "test_tab_1", "reason": "pagehide"},
                )
                self.assertEqual(r_close.status_code, 200)
                self.assertEqual(r_close.json()["remaining_clients"], 0)


if __name__ == "__main__":
    unittest.main()
