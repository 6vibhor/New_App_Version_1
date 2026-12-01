"""Comprehensive Integration & Regression Tests for Unified Master Track (`master_conundrum_viva`) and Batch 2 Repairs (BUG-01..10, LEAK-01..07, FE-01..06)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from backend.case_engine import ARENA_SLUG_ALIASES, _normalize_command_brief
from backend.config import settings
from backend.krishna_persona import (
    build_5dim_scorecard,
    build_five_dimension_rubric_scorecard,
    build_krishna_system_prompt,
    classify_learner_demeanor,
)
from backend.master_conundrum_engine import (
    QUESTION_ARCHETYPES,
    SEED_CONUNDRUMS_CATALOG,
    TEN_THESIS_BRICK_SLOTS,
    TWELVE_AXIS_GRADIENT_KEYS,
    VIVA_DEFENSE_ROUNDS_SPEC,
)
from backend.nemotron_control_plane.linter import lint_tutor_turn
from backend.nemotron_control_plane.models import (
    IntakeSignal,
    MoveType,
    Phase,
    SealedConceptBlocklist,
    SessionState,
)
from backend.nemotron_control_plane.storage import (
    UNIVERSAL_CODEX_35_NODES,
    StateStore,
)
from backend.nemotron_control_plane.transition import select_next_move
from backend.rag_store import BookRAGStore
from backend.server import create_app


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


def test_v4_schema_migration_and_35_node_universal_codex_seed(tmp_path: Path) -> None:
    _, store, _ = _build_test_client(tmp_path)
    nodes = store.get_codex_taxonomy()
    assert len(nodes) == 35
    assert len(UNIVERSAL_CODEX_35_NODES) == 35
    node_ids = {n["node_id"] for n in nodes}
    assert "SYS-01" in node_ids and "CAUS-05" in node_ids

    # Verify all V4 Master Track tables and unified 24-column curriculum_units exist
    with store.read_conn() as conn:
        tables = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        for required_tbl in (
            "conundrum_codex_taxonomy",
            "session_open_box_sources",
            "epistemic_state_ledgers",
            "master_theses",
            "adversarial_viva_defenses",
            "curriculum_units",
        ):
            assert required_tbl in tables, f"Missing table: {required_tbl}"

        cu_cols = {
            r[1] for r in conn.execute("PRAGMA table_info(curriculum_units)").fetchall()
        }
        for required_col in (
            "unit_id",
            "seq_num",
            "seq_order",
            "domain_l1",
            "domain",
            "unit_title_l5",
            "title",
            "curation_payload_json",
            "competing_povs",
            "offline_math_flag",
            "knowledge_type",
            "target_mastery_tier",
        ):
            assert required_col in cu_cols, f"Missing unified curriculum_units column: {required_col}"


@pytest.mark.asyncio
async def test_audit_bug_and_leak_repairs(tmp_path: Path) -> None:
    # BUG-01..03: krishna_persona helpers & flexible scorecard kwargs
    sys_prompt = build_krishna_system_prompt(track="written_comm", extra_instructions="Test mode")
    assert "Krishna" in sys_prompt and "Test mode" in sys_prompt

    cat, rebuke = classify_learner_demeanor("Can you explain where I should look in the brief?")
    assert isinstance(cat, str) and (rebuke is None or isinstance(rebuke, str))

    sc1 = build_5dim_scorecard(
        track="written_comm",
        raw_dimensions={"first_principles": 17.0, "quantitative_rigor": 16.0},
        strengths=["Clear structure"],
        flaws=["Needs boundary check"],
        krishna_verdict="Solid synthesis.",
    )
    assert sc1["total_score_100"] > 0
    assert build_5dim_scorecard is build_five_dimension_rubric_scorecard

    # BUG-06: Learner questions route to MoveType.GUIDING_POINTER instead of INTAKE_REPAIR / STUCK_LADDER
    sess = SessionState(
        session_id="s_q",
        mode="nalanda",
        topic_slug="cbdc",
        title="CBDC Conundrum",
        phase=Phase.SPARRING,
        turn_index=2,
    )
    sig_q = IntakeSignal(
        word_count=5,
        has_substantive_claim=False,
        learner_question_detected=True,
    )
    decision_q = select_next_move(sess, "Where should I look?", sig_q, None)
    assert decision_q.move == MoveType.GUIDING_POINTER

    lint_res = lint_tutor_turn(
        "Examine the Liquidity Coverage Ratio table in Section 2; how does a 2.5% tier cap shift the deposit migration boundary?",
        SealedConceptBlocklist(),
        allow_guiding_explanation=True,
    )
    assert lint_res.passed is True

    # FE-04: Case Engine arena slug aliases & dual brief keys
    assert ARENA_SLUG_ALIASES["military_command"] == "battlefield_command"
    assert ARENA_SLUG_ALIASES["hospital_triage"] == "pandemic_ward_collapse"
    norm_brief = _normalize_command_brief(
        {"role_and_command": "Commander", "situation_summary": "Supply line cut"},
        fallback_role="Fallback",
        fallback_situation="Fallback",
    )
    assert norm_brief["authority_role"] == "Commander"
    assert norm_brief["role_and_command"] == "Commander"
    assert norm_brief["crisis_situation"] == "Supply line cut"
    assert norm_brief["situation_summary"] == "Supply line cut"

    # LEAK-01: O(1) get_recent_session_turns returns chronological tail slice
    _, store, _ = _build_test_client(tmp_path)
    await store.create_session(sess)
    for idx in range(1, 15):
        await store.log_turn(
            session_id="s_q",
            turn_index=idx,
            role="learner",
            raw_text=f"Learner turn {idx}",
        )
    recent_5 = store.get_recent_session_turns("s_q", limit=5)
    assert len(recent_5) == 5
    assert [t["turn_index"] for t in recent_5] == [10, 11, 12, 13, 14]


def test_master_conundrum_viva_end_to_end_lifecycle(tmp_path: Path) -> None:
    client, store, headers = _build_test_client(tmp_path)

    # 1. Catalog endpoint
    r_cat = client.get("/api/master-conundrum/catalog", headers=headers)
    assert r_cat.status_code == 200
    cat_data = r_cat.json()
    assert len(cat_data["conundrums"]) == len(SEED_CONUNDRUMS_CATALOG)
    assert len(cat_data["codex_taxonomy"]) == 35
    assert len(QUESTION_ARCHETYPES) == 10
    assert len(TWELVE_AXIS_GRADIENT_KEYS) == 12
    assert len(TEN_THESIS_BRICK_SLOTS) == 10
    assert len(VIVA_DEFENSE_ROUNDS_SPEC) == 5

    # 2. Start a Master Conundrum session
    r_start = client.post(
        "/api/master-conundrum/start",
        json={"conundrum_id": "CON-2026-XBOX-001"},
        headers=headers,
    )
    assert r_start.status_code == 200
    state: dict[str, Any] = r_start.json()
    session_id = state["session_id"]
    assert state["track"] == "master_conundrum_viva"
    assert state["phase"] == "INQUIRY"
    assert "30%" in state["knowledge_pack_md"] or "Deliberate Negative-Space Cruxes" in state["knowledge_pack_md"]
    assert len(state["guiding_pointers"]) >= 3
    assert len(state["open_box_sources"]) >= 4
    assert len(state["locked_pillars"]) == 4
    assert len(state["thesis_bricks"]) == 10
    assert len(state["gradient_axes"]) == 12

    # 3. Turn 1: Learner asks a probing question -> triggers ARCHETYPE_07 & Open-Box Delta-RAG source injection
    sources_before = len(state["open_box_sources"])
    r_t1 = client.post(
        f"/api/master-conundrum/{session_id}/turn",
        json={
            "message": "Where should I look to evaluate the UK CMA B2P cannibalization evidence and the post-ABK $82.9B ROIC/WACC hurdle?"
        },
        headers=headers,
    )
    assert r_t1.status_code == 200
    t1_data = r_t1.json()
    assert (
        t1_data["active_archetype"]
        == "ARCHETYPE_07_USER_DEEP_PROBE_AND_GUIDING_POINTER"
    )
    assert len(t1_data["open_box_sources"]) > sources_before

    # 4. Turns 2..6: Substantive structural inquiry turns -> triggers 5-turn O(1) EpistemicStateLedger compaction at Turn 5
    rich_turns = [
        (
            "Because the 2013 Gen-8 digital library lock-in did not prevent Xbox Series X|S from selling "
            "9.8M units in 2023, the 51% collapse in 2024 and 58% collapse in 2025 require a dual trigger: "
            "Game Pass Day-One B2P cannibalization plus post-ABK ROIC/WACC margin enforcement."
        ),
        (
            "However, the empirical counterexample from the UK CMA Provisional Findings proves that adding "
            "AAA titles to Game Pass Day-One cannibalized full-price $70 inframarginal buyers while subscriber "
            "growth stalled at 34M-40M against the 74M-77M target."
        ),
        (
            "From a corporate finance perspective, expanding Xbox's invested capital denominator by $82.9B "
            "(ZeniMax + Activision Blizzard) during Microsoft's Azure AI CapEx surge forced CFO Amy Hood to "
            "impose a 30% accountability margin target—nearly double the 12%-17% industry mean."
        ),
        (
            "Therefore, once ROIC = NOPAT / Invested Capital had to clear corporate WACC on an $82.9B denominator, "
            "foregoing an 84M+ PS5 install base became mathematically impossible, triggering Project Latitude "
            "multiplatform ports (Forza, Indiana Jones, Doom) onto PlayStation 5."
        ),
        (
            "Pruning the naive 'bad marketing' branch, our 4-pillar causal chain links (1) Gen-8 switching-cost "
            "asymmetry, (2) Day-One B2P cannibalization, (3) the $82.9B ROIC denominator shock, and (4) Project "
            "Latitude exclusive erosion destroying the remaining reason to buy Xbox hardware."
        ),
    ]
    latest_turn_resp: dict[str, Any] = {}
    for msg in rich_turns:
        r_turn = client.post(
            f"/api/master-conundrum/{session_id}/turn",
            json={"message": msg},
            headers=headers,
        )
        assert r_turn.status_code == 200
        latest_turn_resp = r_turn.json()

    assert latest_turn_resp["turn_index"] == 6
    assert latest_turn_resp["codex_coverage_pct"] > 0
    assert latest_turn_resp["compacted_summary"] != ""
    assert len(latest_turn_resp["episodic_era_digests"]) >= 1

    # Verify O(1) ledger checkpoints exist in SQLite
    latest_ledger = store.get_epistemic_ledger(session_id)
    assert latest_ledger is not None
    assert latest_ledger["turn_index"] == 6

    # 5. Press [STOP & UPLOAD THESIS] with a .md thesis file
    thesis_md = """# Three-Stage Coupled Dynamical Collapse of Xbox Hardware (2013-2026)

## 1. Stage 1 Vulnerability: Gen-8 Digital Library Hysteresis
Losing the 2013 Xbox One launch created an asymmetric digital switching-cost moat for PlayStation, but Series X|S still achieved 9.8M annual units in 2023 when subsidized by exclusive content expectations.

## 2. Stage 2 Hollowing: Game Pass Day-One B2P Cannibalization
Per the UK CMA Provisional Findings, Day-One AAA inclusion substituted $70 inframarginal buyers into flat-rate month-hoppers while subscriptions plateaued at 34M-40M, starving standalone hardware + B2P unit economics.

## 3. Stage 3 Coup de Grace: The $82.9B M&A Denominator & 30% Margin Mandate
Adding $7.5B (ZeniMax) + $75.4B (Activision Blizzard) to Xbox's invested capital denominator forced corporate CFO enforcement of a 30% margin hurdle, compelling Project Latitude PS5 ports and collapsing Xbox hardware shipments by 51% in 2024 and 58% in 2025.
"""
    r_stop = client.post(
        f"/api/master-conundrum/{session_id}/stop-and-upload-thesis",
        json={
            "thesis_markdown": thesis_md,
            "filename": "xbox_collapse_thesis.md",
            "falsifier_statement": "Falsified if a zero-exclusives console retains >8M annual shipments without subsidy while charging a 30% software margin.",
        },
        headers=headers,
    )
    assert r_stop.status_code == 200
    stop_data = r_stop.json()
    assert stop_data["phase"] == "ADVERSARIAL_VIVA_DEFENSE"
    assert stop_data["thesis"] is not None
    assert stop_data["thesis"]["filename"] == "xbox_collapse_thesis.md"
    assert len(stop_data["viva_rounds"]) == 5
    assert stop_data["viva_rounds"][0]["round_code"] == "D01"
    assert stop_data["viva_rounds"][0]["verdict"] == "active"

    # 6. Complete all 5 Adversarial Viva Voce Defense rounds (D01..D05)
    defense_answers = [
        "At the exact boundary where invested capital crosses $80B and corporate WACC is 9.5%, clearing a 30% operating margin requires $7B+ annual NOPAT, which is unreachable on a 30M Xbox install base without selling onto Sony's 84M PS5 base.",
        "Against the hostile counterexample of Netflix originals, video streaming has near-zero marginal hardware friction, whereas console gaming requires a $499 dedicated box whose value proposition collapses once exclusives go day-and-date or multiplatform.",
        "Our Toulmin warrant linking Pillar 2 (Game Pass cannibalization) and Pillar 3 (post-ABK ROIC mandate) avoids collider bias because the UK CMA internal telemetry predates the October 2023 ABK close, proving B2P erosion was already binding.",
        "Under the cross-domain isomorphism to Kodak's 1990s digital camera dilemma, Microsoft's multiplatform pivot saves software division NOPAT by sacrificing the proprietary hardware razor, whereas Sony preserves hardware lock-in via Windowed B2P exclusivity.",
        "We accept the irreversible strategic trade-off that porting Halo/Forza/Indiana Jones to PS5 permanently forfeits high-margin 30% third-party Xbox Store platform tax on future console generations, pricing the 30% tail risk of SteamOS commoditizing Windows PC gaming.",
    ]
    final_viva_state: dict[str, Any] = {}
    for idx, ans in enumerate(defense_answers, start=1):
        r_def = client.post(
            f"/api/master-conundrum/{session_id}/defend",
            json={"rebuttal_message": ans},
            headers=headers,
        )
        assert r_def.status_code == 200
        final_viva_state = r_def.json()
        if idx < 5:
            assert final_viva_state["phase"] == "ADVERSARIAL_VIVA_DEFENSE"
        else:
            assert final_viva_state["phase"] == "COMPLETED"

    # 7. Verify 100-Point Cold-Grader Diagnostic Rubric & 5-Dimension Scorecard
    graded_thesis = final_viva_state["thesis"]
    assert graded_thesis is not None
    assert graded_thesis["final_score_100"] >= 70.0
    scorecard = graded_thesis["scorecard"]
    assert scorecard["passed"] is True
    assert scorecard["total_score_100"] >= 70.0
    assert len(scorecard["dimensions"]) == 5
