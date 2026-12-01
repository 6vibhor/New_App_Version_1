"""Batch 3 Adversarial QA & Multi-Turn Progressive Difficulty Simulation for App 1: Nalanda Strategic Crucible.

Verifies:
1. `GET /api/strategy/tutorials` and `GET /api/strategy/tutorials/{game_id}` across ALL 4 strategic games
   (`mandala_mandate`, `sovereign_clearinghouse`, `causal_panopticon`, `chronos_reactor`):
   - All 6 progressive-disclosure tutorial chapters (`CH1_STRATEGIC_PREMISE_AND_INVARIANTS` .. `CH6_FAILURE_TRAPS_AND_VIVA_VOCE_PREP`)
   - Concrete mathematical laws (`governing_equations`, LaTeX equations, state vectors)
   - Worked turn-by-turn examples (`turns` in Chapter 4 with 4 full turns)
   - 30-minute progressive ramp timelines (`progressive_30m_ramp` with 4 phases: 0–10m, 10–20m, 20–30m, 30+m)
2. 10-turn campaign simulation in `progressive_30m` mode for each of the 4 strategic games using FastAPI `TestClient`
   (with `base_url="http://127.0.0.1:8781"`):
   - Turns 1–3 operate in Phase 1 (0–10 min, Apprentice / Foundation Mode) with `shock_multiplier == 0.35`,
     `fog_of_war_active == False`, 2 primary levers active, auto-stabilized secondary levers, and non-empty `guided_coach_preview`.
   - Turn 4 transitions into Phase 2 (10–20 min, Secondary Mechanics Unlock) and surfaces the `oncoming_mechanic_briefing` tutorial banner.
   - Turn 7 transitions into Phase 3 (20–30 min, Partial Fog & Adversarial Counter-Moves) and surfaces the Phase 3 oncoming briefing.
   - Turn 10 transitions into Phase 4 (30+ min, Full Grandmaster Crucible).
3. Browser auto-start / auto-close lifecycle endpoints:
   - `POST /api/lifecycle/heartbeat`
   - `POST /api/lifecycle/client-closed`
   - `GET /api/lifecycle/config` and `POST /api/lifecycle/config`
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from backend.nemotron_control_plane.storage import StateStore
from backend.rag_store import BookRAGStore
from backend.server import create_app
from backend.strategy_engine import VALID_GAME_IDS


def _build_app1_client(tmp_path: Path) -> tuple[TestClient, dict[str, str]]:
    pdir = tmp_path / "private_app1"
    vdir = tmp_path / "vault_app1"
    imgs = tmp_path / "images_app1"
    pdir.mkdir(parents=True, exist_ok=True)
    vdir.mkdir(parents=True, exist_ok=True)
    imgs.mkdir(parents=True, exist_ok=True)

    store = StateStore(
        sqlite_path=pdir / "catalog.sqlite",
        private_dir=pdir,
        obsidian_vault_path=vdir,
    )
    rag = BookRAGStore(
        sqlite_path=store.sqlite_path,
        lancedb_dir=tmp_path / "library.lancedb",
        embed_dim=8,
    )
    app = create_app(
        store=store,
        rag=rag,
        private_dir=pdir,
        puzzle_images_dir=imgs,
    )
    headers = {
        "Host": "127.0.0.1:8781",
        "Authorization": f"Bearer {app.state.auth_secret}",
        "Sec-Fetch-Site": "same-origin",
    }
    client = TestClient(app, base_url="http://127.0.0.1:8781")
    return client, headers


def test_tutorials_academy_all_4_games_6_chapters_math_laws_and_30m_timelines(tmp_path: Path) -> None:
    """Verify GET /api/strategy/tutorials and GET /api/strategy/tutorials/{game_id} return all 6 progressive-disclosure
    tutorial chapters, concrete mathematical laws, worked turn-by-turn examples, and 30-minute progressive ramp timelines.
    """
    client, headers = _build_app1_client(tmp_path)

    all_res = client.get("/api/strategy/tutorials", headers=headers)
    assert all_res.status_code == 200
    all_payload = all_res.json()
    assert set(all_payload["valid_game_ids"]) == set(VALID_GAME_IDS)
    assert len(all_payload["progressive_30m_by_game"]) == 4
    assert len(all_payload["tutorial_academy_by_game"]) == 4

    for game_id in VALID_GAME_IDS:
        res = client.get(f"/api/strategy/tutorials/{game_id}", headers=headers)
        assert res.status_code == 200, f"Failed GET /api/strategy/tutorials/{game_id}: {res.text}"
        data = res.json()
        assert data["game_id"] == game_id
        assert data["route_path"] == f"/tutorials/{game_id}"

        # 1. Verify 30-minute progressive ramp timeline
        ramp = data["progressive_30m_ramp"]
        assert ramp["game_id"] == game_id
        assert ramp["preset_id"] == "progressive_30m"
        assert ramp["total_onboarding_duration_minutes"] == 30
        phases = ramp["phases"]
        assert len(phases) == 4
        assert phases["PHASE_1_FOUNDATION_APPRENTICE"]["time_window_minutes"] == [0, 10]
        assert phases["PHASE_1_FOUNDATION_APPRENTICE"]["turn_window"] == [1, 3]
        assert phases["PHASE_2_SECONDARY_MECHANICS_UNLOCK"]["time_window_minutes"] == [10, 20]
        assert phases["PHASE_2_SECONDARY_MECHANICS_UNLOCK"]["turn_window"] == [4, 6]
        assert "oncoming_mechanic_briefing_turn_4" in phases["PHASE_2_SECONDARY_MECHANICS_UNLOCK"]
        assert phases["PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES"]["time_window_minutes"] == [20, 30]
        assert phases["PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES"]["turn_window"] == [7, 9]
        assert "oncoming_mechanic_briefing_turn_7" in phases["PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES"]
        assert phases["PHASE_4_FULL_GRANDMASTER_CRUCIBLE"]["time_window_minutes"] == [30, 60]
        assert phases["PHASE_4_FULL_GRANDMASTER_CRUCIBLE"]["turn_window"] == [10, 12]

        # 2. Verify all 6 progressive-disclosure tutorial chapters
        academy = data["tutorial_academy"]
        chapters = academy["chapters"]
        assert len(chapters) == 6, f"Expected 6 chapters for {game_id}, got {len(chapters)}"
        for idx, ch in enumerate(chapters, start=1):
            assert ch["chapter_number"] == idx
            assert ch["title"].strip() != ""

        # Chapter 1: Strategic Premise & Win/Loss Invariants
        ch1 = chapters[0]
        assert len(ch1["win_invariants"]) >= 2
        assert len(ch1["loss_invariants"]) >= 2

        # Chapter 2: State Vector & Concrete Mathematical Laws
        ch2 = chapters[1]
        assert ch2["state_vector_definition"]["latex_state_tuple"].strip() != ""
        assert len(ch2["state_vector_definition"]["components"]) >= 3
        assert len(ch2["governing_equations"]) >= 3
        for eq in ch2["governing_equations"]:
            assert eq.get("latex", "").strip() != ""
            assert (eq.get("explanation") or eq.get("interpretation") or "").strip() != ""

        # Chapter 3: 30-Minute Progressive Ramp Roadmap Table
        ch3 = chapters[2]
        assert len(ch3["roadmap_table"]) == 4

        # Chapter 4: Worked Turn-by-Turn Examples (Turns 1..4)
        ch4 = chapters[3]
        assert len(ch4["turns"]) == 4
        for t_idx, turn_example in enumerate(ch4["turns"], start=1):
            assert turn_example["turn_number"] == t_idx
            assert turn_example.get("initial_state_snapshot") is not None
            assert turn_example.get("ex_ante_model_lock") is not None
            assert turn_example.get("committed_action") is not None
            assert turn_example.get("numerical_resolution") is not None
            assert turn_example.get("end_of_turn_metrics") is not None

        # Chapter 5: Lever & Card Synergy Matrix
        ch5 = chapters[4]
        assert len(ch5["synergy_matrix"]) >= 4

        # Chapter 6: Grandmaster Failure Traps & Viva Voce Defense Prep
        ch6 = chapters[5]
        assert len(ch6["failure_traps"]) >= 3
        assert len(ch6["viva_voce_defense_prep"]) >= 2


def test_progressive_30m_10_turn_campaign_simulation_all_4_games(tmp_path: Path) -> None:
    """Simulate a 10-turn campaign in `progressive_30m` mode for each of the 4 games and assert Phase 1..4 transitions."""
    client, headers = _build_app1_client(tmp_path)

    for game_idx, game_id in enumerate(VALID_GAME_IDS, start=1):
        create_res = client.post(
            "/api/strategy/campaigns",
            headers=headers,
            json={
                "game_id": game_id,
                "title": f"Batch 3 Progressive 30m Simulation - {game_id}",
                "duration_preset": "progressive_30m",
                "session_index": game_idx,
                "rng_seed": 20261201 + game_idx,
            },
        )
        assert create_res.status_code == 200, f"Failed creating campaign for {game_id}: {create_res.text}"
        camp = create_res.json()
        cid = camp["campaign_id"]
        assert camp["game_id"] == game_id
        assert camp["duration_preset"] == "progressive_30m"
        assert "sealed_state" not in camp

        # Initial pre-turn state maps to Turn 1 (Phase 1 Apprentice)
        init_prog = camp["progressive_onboarding"]
        assert init_prog["enabled"] is True
        assert init_prog["phase_index"] == 1
        assert init_prog["shock_multiplier"] == 0.35
        assert init_prog["shock_multiplier_gamma"] == 0.35
        assert init_prog["fog_of_war_active"] is False
        assert len(init_prog["active_core_levers"]) == 2
        assert init_prog["secondary_levers_auto_stabilized"] is True
        assert init_prog["guided_coach_preview"]["rendered_coach_banner"].strip() != ""

        # Execute 10 full turns and verify phase transitions at Turns 1..3, Turn 4, Turn 7, and Turn 10
        cur_view: dict[str, Any] = camp
        for turn_num in range(1, 11):
            hand = cur_view["public_state"]["player_hand"]
            assert len(hand) >= 1
            chosen_card = hand[0]
            first_node = next(iter(cur_view["public_state"]["nodes"].keys()))

            # Use Mode A during Phase 1 (Turns 1-3), Mode B at Turn 4 unlock, Mode C at Turn 7 unlock
            mode = (
                "MODE_B_TABLEAU_WELD"
                if turn_num == 4
                else ("MODE_C_POLYHEDRON_PIVOT" if turn_num == 7 else "MODE_A_TACTICAL_VECTOR")
            )

            commit_res = client.post(
                f"/api/strategy/{cid}/commit-turn",
                headers=headers,
                json={
                    "card_id": chosen_card["card_id"],
                    "mode": mode,
                    "target_node_id": first_node,
                },
            )
            assert commit_res.status_code == 200, (
                f"[{game_id} Turn {turn_num}] commit-turn failed: {commit_res.text}"
            )
            cur_view = commit_res.json()
            assert cur_view["current_turn"] == turn_num
            assert "sealed_state" not in cur_view

            prog = cur_view["progressive_onboarding"]
            assert prog["enabled"] is True
            assert prog["current_turn"] == turn_num
            assert prog["guided_coach_preview"] is not None
            assert prog["guided_coach_preview"]["rendered_coach_banner"].strip() != ""

            if 1 <= turn_num <= 3:
                # Phase 1 (0–10 min, Apprentice / Foundation Mode)
                assert prog["phase_index"] == 1
                assert prog["phase_key"] == "PHASE_1_FOUNDATION_APPRENTICE"
                assert prog["time_window_minutes"] == [0, 10]
                assert prog["shock_multiplier"] == 0.35
                assert prog["shock_multiplier_gamma"] == 0.35
                assert prog["fog_of_war_active"] is False
                assert len(prog["active_core_levers"]) == 2
                assert prog["only_primary_levers_required"] is True
                assert prog["secondary_levers_auto_stabilized"] is True
                # Verify all edges are probed and rivals hold passive FORTIFY in Phase 1
                for e_obj in cur_view["public_state"]["edges"].values():
                    assert e_obj["probed"] is True
                last_ledger = cur_view["turn_ledger"][-1]
                for f_move in last_ledger["faction_moves"]:
                    assert f_move["posture"] == "FORTIFY"
                    assert f_move["cognitive_depth_level_k"] == 0

            elif 4 <= turn_num <= 6:
                # Phase 2 (10–20 min, Secondary Mechanics Unlock)
                assert prog["phase_index"] == 2
                assert prog["phase_key"] == "PHASE_2_SECONDARY_MECHANICS_UNLOCK"
                assert prog["time_window_minutes"] == [10, 20]
                assert prog["shock_multiplier"] == 0.65
                assert prog["fog_of_war_active"] is False
                assert prog["oncoming_mechanic_briefing"] is not None
                assert prog["oncoming_mechanic_briefing"]["headline"].strip() != ""
                assert len(prog["oncoming_mechanic_briefing"]["tactical_tips"]) >= 2
                if turn_num == 4:
                    assert prog["is_unlock_boundary_turn"] is True
                    assert any("PROGRESSIVE RAMP UNLOCK (Turn 4)" in ev for ev in cur_view["public_state"]["last_turn_events"])

            elif 7 <= turn_num <= 9:
                # Phase 3 (20–30 min, Partial Fog & Adversarial Counter-Moves)
                assert prog["phase_index"] == 3
                assert prog["phase_key"] == "PHASE_3_PARTIAL_FOG_AND_ADVERSARIAL_COUNTER_MOVES"
                assert prog["time_window_minutes"] == [20, 30]
                assert prog["shock_multiplier"] == 0.85
                assert prog["fog_of_war_active"] is True
                assert prog["observation_noise_sigma"] > 0.0
                assert prog["adversary_cognitive_depth_level_k"] >= 2
                assert prog["oncoming_mechanic_briefing"] is not None
                assert prog["oncoming_mechanic_briefing"]["headline"].strip() != ""
                assert "nim_4key_role_bindings" in prog["oncoming_mechanic_briefing"]
                if turn_num == 7:
                    assert prog["is_unlock_boundary_turn"] is True
                    assert any("PROGRESSIVE RAMP UNLOCK (Turn 7)" in ev for ev in cur_view["public_state"]["last_turn_events"])

            elif turn_num == 10:
                # Phase 4 (30+ min, Full Grandmaster Crucible)
                assert prog["phase_index"] == 4
                assert prog["phase_key"] == "PHASE_4_FULL_GRANDMASTER_CRUCIBLE"
                assert prog["time_window_minutes"] == [30, 60]
                assert prog["shock_multiplier"] == 1.0
                assert prog["fog_of_war_active"] is True
                assert prog["adversary_cognitive_depth_level_k"] == 4
                assert prog["is_unlock_boundary_turn"] is True
                assert len(prog["non_linear_boundary_hazards"]) >= 2
                assert len(prog["sabha_viva_voce_audit_triggers"]) >= 2
                assert any("PROGRESSIVE RAMP UNLOCK (Turn 10)" in ev for ev in cur_view["public_state"]["last_turn_events"])


def test_browser_lifecycle_heartbeat_client_closed_and_config(tmp_path: Path) -> None:
    """Verify POST /api/lifecycle/heartbeat, POST /api/lifecycle/client-closed, and GET/POST /api/lifecycle/config."""
    client, headers = _build_app1_client(tmp_path)

    # 1. Initial lifecycle config check
    cfg0 = client.get("/api/lifecycle/config", headers=headers)
    assert cfg0.status_code == 200
    assert cfg0.json()["status"] == "ok"
    assert cfg0.json()["auto_shutdown_on_close"] is True
    assert cfg0.json()["active_clients"] == 0

    # 2. Send heartbeat for two browser tabs
    hb1 = client.post(
        "/api/lifecycle/heartbeat",
        headers=headers,
        json={"client_id": "tab_alpha", "route": "/strategy", "visibility": "visible"},
    )
    assert hb1.status_code == 200
    assert hb1.json()["status"] == "ok"
    assert hb1.json()["client_id"] == "tab_alpha"
    assert hb1.json()["active_clients"] == 1

    hb2 = client.post(
        "/api/lifecycle/heartbeat",
        headers=headers,
        json={"client_id": "tab_beta", "route": "/tutorials/mandala_mandate", "visibility": "visible"},
    )
    assert hb2.status_code == 200
    assert hb2.json()["active_clients"] == 2

    # 3. Verify GET /api/lifecycle/config reflects active_clients == 2 and ever_had_browser_client == True
    cfg1 = client.get("/api/lifecycle/config", headers=headers)
    assert cfg1.status_code == 200
    assert cfg1.json()["active_clients"] == 2
    assert cfg1.json()["ever_had_browser_client"] is True

    # 4. Toggle auto_shutdown_on_close via POST /api/lifecycle/config
    toggle_off = client.post(
        "/api/lifecycle/config",
        headers=headers,
        json={"auto_shutdown_on_close": False},
    )
    assert toggle_off.status_code == 200
    assert toggle_off.json()["auto_shutdown_on_close"] is False

    toggle_on = client.post(
        "/api/lifecycle/config",
        headers=headers,
        json={"auto_shutdown_on_close": True},
    )
    assert toggle_on.status_code == 200
    assert toggle_on.json()["auto_shutdown_on_close"] is True

    # 5. Close tab_alpha and tab_beta via POST /api/lifecycle/client-closed
    close1 = client.post(
        "/api/lifecycle/client-closed",
        headers=headers,
        json={"client_id": "tab_alpha", "reason": "pagehide"},
    )
    assert close1.status_code == 200
    assert close1.json()["status"] == "client_removed"
    assert close1.json()["remaining_clients"] == 1
    assert close1.json()["grace_period_seconds"] == 12

    close2 = client.post(
        "/api/lifecycle/client-closed",
        headers=headers,
        json={"client_id": "tab_beta", "reason": "beforeunload"},
    )
    assert close2.status_code == 200
    assert close2.json()["remaining_clients"] == 0


def test_guided_coach_preview_and_frontend_bundle_integrity(tmp_path: Path) -> None:
    """Verify POST /api/strategy/guided-preview across all 4 games and confirm compiled frontend JS/CSS bundle integrity."""
    client, headers = _build_app1_client(tmp_path)

    for game_id in VALID_GAME_IDS:
        for turn_idx, expected_phase, expected_gamma, expected_fog in (
            (1, 1, 0.35, False),
            (4, 2, 0.65, False),
            (7, 3, 0.85, True),
            (10, 4, 1.0, True),
        ):
            res = client.post(
                "/api/strategy/guided-preview",
                headers=headers,
                json={
                    "game_id": game_id,
                    "turn_index": turn_idx,
                    "q_t": 3,
                    "d_t0": 2,
                    "d_t1": 1,
                    "d_flow": -1,
                },
            )
            assert res.status_code == 200
            body = res.json()
            assert body["game_id"] == game_id
            assert body["phase_index"] == expected_phase
            assert body["shock_multiplier_gamma"] == expected_gamma
            assert body["fog_of_war_active"] is expected_fog
            assert body["only_primary_levers_required"] is (expected_phase == 1)
            assert body["rendered_coach_banner"].strip() != ""
            if turn_idx in (4, 7):
                assert body["oncoming_mechanic_briefing"] is not None

    # Verify compiled frontend assets & launchers exist and contain all required hooks
    app_root = Path(__file__).resolve().parent.parent
    js_bundle = app_root / "backend" / "static" / "assets" / "index-BzSdJeED.js"
    css_bundle = app_root / "backend" / "static" / "assets" / "index-BICqlK3j.css"
    assert js_bundle.is_file() and js_bundle.stat().st_size > 1_000_000
    assert css_bundle.is_file() and css_bundle.stat().st_size > 100_000

    js_text = js_bundle.read_text(encoding="utf-8")
    for token in (
        "/api/strategy/tutorials",
        "/api/strategy/guided-preview",
        "progressive_30m",
        "progressive_onboarding",
        "oncoming_mechanic_briefing",
        "guided_coach_preview",
        "state_vector_definition",
        "governing_equations",
        "roadmap_table",
        "/api/lifecycle/heartbeat",
        "/api/lifecycle/client-closed",
        "/api/lifecycle/config",
    ):
        assert token in js_text, f"Missing {token!r} in compiled frontend JS bundle"

    for launcher_file in (
        "Start_Studio.bat",
        "Start_Studio.command",
        "Start_App1_Strategic_Crucible.bat",
        "Start_App1_Strategic_Crucible.command",
        "README_APP1_STRATEGIC_CRUCIBLE.md",
        "installer/launcher.py",
    ):
        assert (app_root / launcher_file).is_file(), f"Missing {launcher_file}"
