"""Comprehensive Pytest Verification Suite for Model 3.0: 4-Game Strategy Suite & 4-Key Parallel NVIDIA NIM Orchestrator (`mandala_strategy` / Track 6).

Verifies:
1. SQLite V5 Schema Migration (`PRAGMA user_version = 5`, `strategy_campaigns`, `strategy_snapshots`, `strategy_turn_ledger`) & CRUD methods on `StateStore`.
2. 5,760-World Orthogonal Axiom Generation (12 D1 x 10 D2 x 8 D3 x 6 D4 = 5,760 worlds) + anti-heuristic counter-seeding across sessions.
3. Ex-Ante Model Lock gate + Live Ghost Trajectory Simulation (`T+1` and `T+2` projected under player's wired hypotheses without leaking `sealed_state`).
4. Emerald Precision Dividend (`+1 Cyan Cube`) when White Prediction Cube accurately predicts target node cube count.
5. Crimson Model-Fracture Diff + Automatic 0-Action Obsidian Falsifier Zombie Tableau Amputation on Constitutional Axiom Torque rotation (`t == 6`).
6. Bimodal Hegemony Dominance Reset anti-snowball mechanics (`t == 0 mod 6`, converting board hegemony >= 30% into `+1.0` permanent Mandate Victory Pillars while shedding 32% frontier mass and rotating the Constitutional Mandate Polygon 60 degrees).
7. Non-destructive Counterfactual DAG Branching (`POST /api/strategy/{campaign_id}/branch` and `/api/strategy/campaigns/{campaign_id}/branch`).
8. All 4 Orthogonal Strategy Games (`mandala_mandate`, `sovereign_clearinghouse`, `causal_panopticon`, `chronos_reactor`), their domain-authentic topologies, 36-card 3-mode schematic decks, `game_specific_state`, 6-card interactive `tutorial_deck`, and 15-skill deliberate thinking `skill_radar_15`.
9. 4-Key Parallel NVIDIA NIM Multi-Agent Orchestrator (`NIM_4KEY_AGENT_SPEC`, `get_nim_4key_status`, `orchestrate_4key_nim_parallel_turn`) executing in `<50 ms` via `ThreadPoolExecutor(max_workers=4)`.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

from backend.config import settings
from backend.nemotron_control_plane.storage import StateStore
from backend.rag_store import BookRAGStore
from backend.server import create_app
from backend.strategy_engine import (
    DECK_D1_SPATIAL_LAWS,
    DECK_D2_THERMO_LAWS,
    DECK_D3_CONFLICT_LAWS,
    DECK_D4_VICTORY_TORQUE_LAWS,
    FIFTEEN_THINKING_SKILLS_SPEC,
    GAME_DECKS_BY_ID,
    NIM_4KEY_AGENT_SPEC,
    SCHEMATIC_COMMAND_CARDS_36,
    TOTAL_CAUSAL_WORLDS,
    TUTORIAL_DECKS_BY_GAME,
    VALID_GAME_IDS,
    generate_orthogonal_world_axioms,
    get_nim_4key_status,
    orchestrate_4key_nim_parallel_turn,
)


def _build_test_client(tmp_path: Path) -> tuple[TestClient, StateStore, dict[str, str]]:
    pdir = tmp_path / "private"
    vdir = tmp_path / "vault"
    imgs = tmp_path / "images"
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
        "Host": f"127.0.0.1:{settings.studio_port}",
        "Authorization": f"Bearer {app.state.auth_secret}",
        "Sec-Fetch-Site": "same-origin",
    }
    client = TestClient(app, base_url=f"http://127.0.0.1:{settings.studio_port}")
    return client, store, headers


def test_v5_schema_migration_and_5760_world_generator(tmp_path: Path) -> None:
    db_path = tmp_path / "v5_test.sqlite"
    private_dir = tmp_path / "private"
    vault_dir = tmp_path / "vault"
    store = StateStore(sqlite_path=db_path, private_dir=private_dir, obsidian_vault_path=vault_dir)

    with sqlite3.connect(str(db_path)) as conn:
        ver = int(conn.execute("PRAGMA user_version").fetchone()[0])
        assert ver >= 5, f"Expected PRAGMA user_version >= 5, got {ver}"
        tables = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        assert "strategy_campaigns" in tables
        assert "strategy_snapshots" in tables
        assert "strategy_turn_ledger" in tables

    # Verify 12 x 10 x 8 x 6 = 5,760 orthogonal worlds & 36 schematic cards
    assert len(DECK_D1_SPATIAL_LAWS) == 12
    assert len(DECK_D2_THERMO_LAWS) == 10
    assert len(DECK_D3_CONFLICT_LAWS) == 8
    assert len(DECK_D4_VICTORY_TORQUE_LAWS) == 6
    assert TOTAL_CAUSAL_WORLDS == 5760
    assert len(SCHEMATIC_COMMAND_CARDS_36) == 36

    w1 = generate_orthogonal_world_axioms(rng_seed=1001, session_index=1)
    w2_counter_amber = generate_orthogonal_world_axioms(
        rng_seed=1001,
        session_index=2,
        prior_dominant_strategy="amber_hoarding",
        anti_heuristic_counter_seed=True,
    )
    assert 1 <= w1["world_number"] <= 5760
    assert 1 <= w2_counter_amber["world_number"] <= 5760
    assert w2_counter_amber["counter_seed_reason"] == "counter_amber_hoarding_heuristic"
    assert w2_counter_amber["D2_thermo"]["axiom_id"] in (
        "D2_02_SUMPTUARY_PEASANT_REVOLT",
        "D2_04_RADIOACTIVE_AMBER_HALFLIFE",
    )


def test_mandala_strategy_full_lifecycle_ghost_emerald_torque_and_branching(tmp_path: Path) -> None:
    client, store, headers = _build_test_client(tmp_path)

    # 1. GET /api/strategy/catalog
    cat_res = client.get("/api/strategy/catalog", headers=headers)
    assert cat_res.status_code == 200
    cat = cat_res.json()
    assert cat["total_orthogonal_worlds"] == 5760
    assert cat["schematic_cards_count"] == 36
    assert len(cat["duration_presets"]) >= 4

    # 2. POST /api/strategy/campaigns
    create_res = client.post(
        "/api/strategy/campaigns",
        headers=headers,
        json={
            "scenario_id": "MANDALA-STANDARD-001",
            "title": "Pytest Mandala Crucible",
            "duration_preset": "1h_tactical",
            "session_index": 1,
            "rng_seed": 20261130,
        },
    )
    assert create_res.status_code == 200
    camp = create_res.json()
    cid = camp["campaign_id"]
    assert camp["current_turn"] == 0
    assert camp["max_turns"] == 12
    assert camp["current_phase"] == "MODEL_LOCK_REQUIRED"
    # Ensure sealed_state is NEVER leaked to the client while active
    assert "sealed_state" not in camp
    assert "sealed_state_json" not in camp
    assert len(camp["public_state"]["nodes"]) == 7
    assert len(camp["public_state"]["edges"]) == 12
    assert len(camp["public_state"]["factions"]) == 3
    assert len(camp["public_state"]["player_hand"]) == 5

    # 3. Verify committing a turn WITHOUT locking the Ex-Ante Model Tray fails with 400
    first_card_id = camp["public_state"]["player_hand"][0]["card_id"]
    premature_res = client.post(
        f"/api/strategy/{cid}/commit-turn",
        headers=headers,
        json={"card_id": first_card_id, "mode": "MODE_A_TACTICAL_VECTOR", "target_node_id": "P0"},
    )
    assert premature_res.status_code == 400

    # 4. POST /api/strategy/{campaign_id}/simulate-ghost
    ghost_res = client.post(
        f"/api/strategy/{cid}/simulate-ghost",
        headers=headers,
        json={
            "candidate_card_id": first_card_id,
            "mode": "MODE_B_TABLEAU_WELD",
            "target_node_id": "P2",
            "wired_model": {
                "slot_1_spatial_law_id": "D1_01_HYDRAULIC_AMBER_GRADIENT",
                "slot_2_thermo_law_id": "D2_01_SCORCHED_LEVY_DECAY",
                "white_prediction_cube": {"target_node": "P4", "cube_color": "iron", "predicted_value": 1},
            },
        },
    )
    assert ghost_res.status_code == 200
    ghost = ghost_res.json()
    assert "horizon_t1" in ghost and "horizon_t2" in ghost
    assert "ghost_cube_deltas" in ghost["horizon_t1"]
    assert "ghost_artery_states" in ghost

    # 5. Lock Ex-Ante Model on Turn 1 to earn Emerald Precision Dividend (+1 Cyan) and weld Tableau Slot #1
    lock_res = client.post(
        f"/api/strategy/{cid}/lock-model",
        headers=headers,
        json={
            "slot_1_spatial_law_id": "D1_01_HYDRAULIC_AMBER_GRADIENT",
            "slot_2_thermo_law_id": "D2_01_SCORCHED_LEVY_DECAY",
            "slot_3_faction_prediction": {
                "target_faction_id": "wei",
                "predicted_posture": "STRIKE",
                "predicted_target_node": "P0",
            },
            "white_prediction_cube": {
                "target_node": "P4",
                "cube_color": "violet",
                "predicted_value": 0,
                "confidence_pct": 90,
            },
            "obsidian_falsifier_cube": {
                "trigger_node": "P0",
                "cube_color": "violet",
                "threshold": 0,
                "comparator": ">=",
                "amputate_tableau_slot": 1,
                "armed": False,
            },
        },
    )
    assert lock_res.status_code == 200
    assert lock_res.json()["current_phase"] == "CARD_COMMIT_READY"

    # Commit Turn 1: Weld card into Institutional Tableau Slot #1
    t1_res = client.post(
        f"/api/strategy/{cid}/commit-turn",
        headers=headers,
        json={
            "card_id": first_card_id,
            "mode": "MODE_B_TABLEAU_WELD",
            "target_node_id": "P2",
            "tableau_slot_index": 1,
        },
    )
    assert t1_res.status_code == 200
    t1_state = t1_res.json()
    assert t1_state["current_turn"] == 1
    assert t1_state["turn_ledger"][-1]["emerald_dividend_earned"] is True
    assert t1_state["model_tray"]["total_emerald_dividends"] >= 1
    assert t1_state["public_state"]["tableau_welds"][0]["active"] is True

    # 6. Advance Turns 2..5, testing Crimson Model-Fracture Diff when prediction deliberately mismatches
    for turn_no in range(2, 6):
        cur_hand_card = t1_state["public_state"]["player_hand"][0]["card_id"]
        t_res = client.post(
            f"/api/strategy/{cid}/commit-turn",
            headers=headers,
            json={
                "card_id": cur_hand_card,
                "mode": "MODE_A_TACTICAL_VECTOR",
                "target_node_id": "P0",
                "wired_model": {
                    "slot_1_spatial_law_id": "D1_02_IRON_PARITY_CONDUCTANCE",
                    "slot_2_thermo_law_id": "D2_02_SUMPTUARY_PEASANT_REVOLT",
                    "white_prediction_cube": {
                        "target_node": "P0",
                        "cube_color": "amber",
                        "predicted_value": 9,
                        "confidence_pct": 80,
                    },
                    "obsidian_falsifier_cube": {
                        "trigger_node": "P0",
                        "cube_color": "violet",
                        "threshold": 9,
                        "comparator": ">=",
                        "amputate_tableau_slot": 1,
                        "armed": False,
                    },
                },
            },
        )
        assert t_res.status_code == 200
        t1_state = t_res.json()
        assert t1_state["current_turn"] == turn_no

    assert len(t1_state["model_tray"]["crimson_fracture_diffs_history"]) >= 1

    # 7. Turn 6: Arm Obsidian Falsifier on Slot #1 and verify:
    #    - Bimodal Hegemony Dominance Reset fires (t == 6 mod 6)
    #    - Constitutional Mandate Polygon rotates +60 degrees to next D4 law
    #    - Tableau Slot #1 (welded under old D4 law at Turn 1) turns Zombie and is automatically amputated!
    pillars_before_t6 = float(t1_state["public_state"]["victory_pillars"]["player"])
    angle_before_t6 = int(t1_state["public_state"]["constitutional_polygon_angle_deg"])
    card_t6 = t1_state["public_state"]["player_hand"][0]["card_id"]

    t6_res = client.post(
        f"/api/strategy/{cid}/commit-turn",
        headers=headers,
        json={
            "card_id": card_t6,
            "mode": "MODE_A_TACTICAL_VECTOR",
            "target_node_id": "P0",
            "wired_model": {
                "slot_1_spatial_law_id": "D1_01_HYDRAULIC_AMBER_GRADIENT",
                "slot_2_thermo_law_id": "D2_01_SCORCHED_LEVY_DECAY",
                "white_prediction_cube": {
                    "target_node": "P0",
                    "cube_color": "amber",
                    "predicted_value": 3,
                    "confidence_pct": 75,
                },
                "obsidian_falsifier_cube": {
                    "trigger_node": "P0",
                    "cube_color": "violet",
                    "threshold": 0,
                    "comparator": ">=",
                    "amputate_tableau_slot": 1,
                    "armed": True,
                },
            },
        },
    )
    assert t6_res.status_code == 200
    t6_state = t6_res.json()
    assert t6_state["current_turn"] == 6
    last_turn_log = t6_state["turn_ledger"][-1]
    assert last_turn_log["dominance_reset_triggered"] is True
    assert last_turn_log["obsidian_amputation_triggered"] is True
    assert t6_state["public_state"]["constitutional_polygon_angle_deg"] == (angle_before_t6 + 60) % 360
    assert t6_state["public_state"]["tableau_welds"][0]["active"] is False
    assert float(t6_state["public_state"]["victory_pillars"]["player"]) >= pillars_before_t6

    # 8. Non-destructive Counterfactual DAG Branching from Turn 2 snapshot
    snaps = t6_state["snapshots"]
    t2_snap = next(s for s in snaps if s["turn_index"] == 2 and s["branch_id"] == "main")
    branch_res = client.post(
        f"/api/strategy/{cid}/branch",
        headers=headers,
        json={
            "snapshot_id": t2_snap["snapshot_id"],
            "new_branch_name": "what_if_cyan_pivot",
        },
    )
    assert branch_res.status_code == 200
    branched = branch_res.json()
    assert branched["active_branch_id"] == "what_if_cyan_pivot"
    assert branched["current_turn"] == 2
    main_snaps = [s for s in branched["snapshots"] if s["branch_id"] == "main"]
    assert len(main_snaps) == 7


def test_four_orthogonal_games_tutorials_15_skills_and_4key_parallel_nim(tmp_path: Path) -> None:
    """Verify all 4 games, 6-card tutorial decks, 15 deliberate thinking skills, and 4-key parallel NVIDIA NIM council."""
    client, store, headers = _build_test_client(tmp_path)

    assert VALID_GAME_IDS == (
        "mandala_mandate",
        "sovereign_clearinghouse",
        "causal_panopticon",
        "chronos_reactor",
    )

    # 1. Verify /api/strategy/rules & /api/strategy/nim-status
    rules_res = client.get("/api/strategy/rules", headers=headers)
    assert rules_res.status_code == 200
    rules = rules_res.json()
    assert set(rules["valid_game_ids"]) == set(VALID_GAME_IDS)
    assert len(rules["skill_radar_15_spec"]) == 15

    nim_res = client.get("/api/strategy/nim-status", headers=headers)
    assert nim_res.status_code == 200
    nim_status = nim_res.json()
    assert nim_status["max_workers"] == 4
    assert nim_status["total_key_slots"] == 4
    assert nim_status["deterministic_solver_fallback_ready"] is True
    assert len(nim_status["agents"]) == 4
    assert NIM_4KEY_AGENT_SPEC["key_1_adversary"]["primary_model"] == "nvidia/nemotron-3-ultra-550b-a55b"
    assert NIM_4KEY_AGENT_SPEC["key_2_governor"]["primary_model"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert NIM_4KEY_AGENT_SPEC["key_3_auditor"]["primary_model"] == "nvidia/nemotron-3.5-super-vl-120b-a12b"
    assert NIM_4KEY_AGENT_SPEC["key_4_memory_rag"]["primary_model"] == "nvidia/llama-nemotron-embed-vl-1b-v2"

    expected_15_skill_keys = {
        "inference",
        "assertions",
        "planning",
        "judgment",
        "evaluation",
        "analysis",
        "synthesis",
        "model_building",
        "model_breaking",
        "rebuilding_models",
        "multi_state_lookahead",
        "second_order_thinking",
        "third_order_thinking",
        "fourth_order_thinking",
        "first_principles_thinking",
    }
    assert {s["key"] for s in FIFTEEN_THINKING_SKILLS_SPEC} == expected_15_skill_keys

    expected_node_counts = {
        "mandala_mandate": 7,
        "sovereign_clearinghouse": 8,
        "causal_panopticon": 9,
        "chronos_reactor": 8,
    }

    unified_required_keys = (
        "game_id",
        "game_meta",
        "board_nodes",
        "arteries",
        "rivals",
        "temporal_queue",
        "player_hand",
        "active_charter",
        "skill_radar_15",
        "cognitive_telemetry",
        "game_specific_state",
        "tutorial_deck",
        "nim_4key_orchestration",
    )

    for gid in VALID_GAME_IDS:
        # Check 36-card deck with both legacy and normalized fields
        deck = GAME_DECKS_BY_ID[gid]
        assert len(deck) == 36
        for card in deck:
            assert "modes" in card and "temporal_payloads" in card
            assert "mode_a" in card and "mode_b" in card and "mode_c" in card
            assert "immediate_deltas" in card and "delayed_effects" in card

        # Check 6-card tutorial deck
        tdeck = TUTORIAL_DECKS_BY_GAME[gid]
        assert len(tdeck) == 6
        for idx, tcard in enumerate(tdeck, start=1):
            assert tcard["card_index"] == idx
            assert tcard["badge"] and tcard["title"] and tcard["subtitle"]
            assert tcard["diagram_type"]
            assert isinstance(tcard["bullets"], list) and len(tcard["bullets"]) == 3
            assert tcard["try_first_move"] and tcard["mindware_transfer_insight"]

        # Create campaign for this game_id
        c_res = client.post(
            "/api/strategy/campaigns",
            headers=headers,
            json={
                "game_id": gid,
                "horizon_mode": "1h_tactical",
                "seed": 424242,
                "difficulty_tier": "L3_MCTS",
            },
        )
        assert c_res.status_code == 200
        camp = c_res.json()
        cid = camp["campaign_id"]
        assert camp["game_id"] == gid

        # Check unified keys at top-level and inside public_state
        for uk in unified_required_keys:
            assert uk in camp, f"Missing top-level unified key {uk} for {gid}"
            assert uk in camp["public_state"], f"Missing public_state unified key {uk} for {gid}"

        assert len(camp["board_nodes"]) == expected_node_counts[gid]
        assert len(camp["arteries"]) == 12
        assert len(camp["rivals"]) == 3
        assert len(camp["tutorial_deck"]) == 6
        assert set(camp["skill_radar_15"].keys()) == expected_15_skill_keys

        # Check game_specific_state per game
        gs = camp["game_specific_state"]
        if gid == "sovereign_clearinghouse":
            assert "order_book_beams" in gs and "shadow_prices" in gs
            assert "debt_ratio" in gs and "liquidity_spread_bps" in gs and "contagion_stress_index" in gs
            for beam in gs["order_book_beams"].values():
                assert beam["theta_m"] in (-2, -1, 0, 1, 2)
        elif gid == "causal_panopticon":
            assert len(gs["candidate_dags"]) == 6
            assert abs(sum(gs["posterior_distribution"].values()) - 1.0) < 1e-3
            assert "conduit_observations" in gs and "core_stability" in gs and "shannon_entropy_bits" in gs
        elif gid == "chronos_reactor":
            assert "chambers" in gs and "delay_pipelines" in gs and "slag_pips" in gs
            assert "seismograph_horizon" in gs and "antifragility_index" in gs
            assert all(0 <= s <= 3 for s in gs["slag_pips"].values())

        # Test `/api/strategy/campaigns/{campaign_id}/*` endpoints for this game
        first_card = camp["player_hand"][0]["card_id"]
        first_node = camp["board_nodes"][0]["node_id"]
        first_edge = camp["arteries"][0]["edge_id"]

        ghost_r = client.post(
            f"/api/strategy/campaigns/{cid}/simulate-ghost",
            headers=headers,
            json={"card_id": first_card, "mode": "C", "target_node_id": first_node, "target_edge_id": first_edge},
        )
        assert ghost_r.status_code == 200

        lock_r = client.post(
            f"/api/strategy/campaigns/{cid}/lock-model",
            headers=headers,
            json={
                "slot_1_spatial_law_id": "D1_01_HYDRAULIC_AMBER_GRADIENT",
                "slot_2_thermo_law_id": "D2_01_SCORCHED_LEVY_DECAY",
                "white_prediction_cube": {"target_node": first_node, "cube_color": "amber", "predicted_value": 3},
            },
        )
        assert lock_r.status_code == 200

        commit_r = client.post(
            f"/api/strategy/campaigns/{cid}/commit-turn",
            headers=headers,
            json={"card_id": first_card, "mode": "C", "target_node_id": first_node, "target_edge_id": first_edge},
        )
        assert commit_r.status_code == 200
        after_turn = commit_r.json()
        assert after_turn["current_turn"] == 1

        # Verify 4-Key Parallel NVIDIA NIM council endpoint (<50ms local deterministic fallback)
        council_r = client.post(
            f"/api/strategy/campaigns/{cid}/nim-council",
            headers=headers,
            json={"live_network": False},
        )
        assert council_r.status_code == 200
        council = council_r.json()
        assert council["parallel_workers"] == 4
        assert len(council["agents"]) == 4
        assert council["total_elapsed_ms"] < 50.0
