"""Batch 3 Adversarial QA, Multi-Agent Dialectical Pipeline Verification, and Apple HIG UI/UX Polish Test Suite
for App 2: Nalanda Conundrum & Viva Voce Studio (port 8782).

Tests all required endpoints using FastAPI TestClient(app, base_url="http://127.0.0.1:8782"):
1. GET /api/master-conundrum/catalog and POST /api/master-conundrum/sessions (70/30 Collision Pack, 12-axis epistemic phase-space vector, non-phased Guiding-Hand Reciprocity Loop from Turn 1).
2. POST /api/master-conundrum/sessions/{session_id}/turn (Socratic Maieutic / Nyaya Vitanda questions targeting the weakest epistemic axis, Steelman/Popperian counter-arguments, and updated 12-axis trajectory).
3. POST /api/master-conundrum/sessions/{session_id}/analyze-answer (decomposes learner arguments into all 5 semantic dimensions: Explicit Claim, Deductive/Inductive Warrant, Unstated Assumption, Causal/Quantitative Mechanism, Epistemic Blind Spot).
4. POST /api/master-conundrum/sessions/{session_id}/thesis-forge (executes the 3-stage Thesis Generation, Pathology Analysis, and Popperian/Steelman Critique pipeline).
5. POST /api/master-conundrum/sessions/{session_id}/stop-and-upload-thesis and the 5-Round Viva Voce defense loop (/viva-turn).
6. POST /api/lifecycle/heartbeat and POST /api/lifecycle/client-closed.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

try:
    import pytest
except ImportError:
    pytest = None
from fastapi.testclient import TestClient

from backend.debate_engine import TWELVE_EPISTEMIC_AXES
from backend.master_conundrum_engine import (
    QUESTION_ARCHETYPES,
    SEED_CONUNDRUMS_CATALOG,
    TEN_THESIS_BRICK_SLOTS,
    TWELVE_AXIS_GRADIENT_KEYS,
    VIVA_DEFENSE_ROUNDS_SPEC,
)
from backend.nemotron_control_plane.storage import UNIVERSAL_CODEX_35_NODES, StateStore
from backend.rag_store import BookRAGStore
from backend.server import create_app


def _make_app2_client(tmp_path: Path) -> tuple[TestClient, StateStore, dict[str, str]]:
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
        "Host": "127.0.0.1:8782",
        "Authorization": f"Bearer {app.state.auth_secret}",
        "Sec-Fetch-Site": "same-origin",
    }
    client = TestClient(app, base_url="http://127.0.0.1:8782")
    return client, store, headers


def test_catalog_and_session_initialization_70_30_pack_12_axis_and_guiding_hand(
    tmp_path: Path,
) -> None:
    """Verify GET /api/master-conundrum/catalog and POST /api/master-conundrum/sessions initialize
    the 70/30 Collision Pack, 12-axis epistemic phase-space vector, and non-phased Guiding-Hand Reciprocity Loop from Turn 1.
    """
    client, _store, headers = _make_app2_client(tmp_path)

    # 1. Verify Catalog
    r_cat = client.get("/api/master-conundrum/catalog", headers=headers)
    assert r_cat.status_code == 200
    cat_body = r_cat.json()
    assert len(cat_body["conundrums"]) == len(SEED_CONUNDRUMS_CATALOG)
    assert len(cat_body["codex_taxonomy"]) == len(UNIVERSAL_CODEX_35_NODES) == 35
    assert len(QUESTION_ARCHETYPES) == 10
    assert len(TWELVE_AXIS_GRADIENT_KEYS) == 12
    assert len(TEN_THESIS_BRICK_SLOTS) == 10
    assert len(VIVA_DEFENSE_ROUNDS_SPEC) == 5

    # 2. Verify POST /api/master-conundrum/sessions initializes 70/30 Collision Pack, 12-axis vector, and Guiding-Hand Reciprocity Loop
    r_sess = client.post(
        "/api/master-conundrum/sessions",
        json={"conundrum_id": "CON-2026-XBOX-001"},
        headers=headers,
    )
    assert r_sess.status_code == 200
    sess_view: dict[str, Any] = r_sess.json()
    assert sess_view["session_id"].startswith("mcv_")
    assert sess_view["track"] == "master_conundrum_viva"
    assert sess_view["conundrum_id"] == "CON-2026-XBOX-001"
    assert sess_view["phase"] == "INQUIRY"

    # 70/30 Collision Pack checks
    pack_md = sess_view["knowledge_pack_md"]
    assert "70%" in pack_md or "30%" in pack_md
    assert "Deliberate Negative-Space Cruxes" in pack_md
    assert len(sess_view["open_box_sources"]) >= 4

    # 12-axis epistemic phase-space vector checks
    grad_vec = sess_view["gradient_vector"]
    grad_axes = sess_view["gradient_axes"]
    assert len(grad_vec) == 12
    assert len(grad_axes) == 12
    for axis_key in TWELVE_EPISTEMIC_AXES:
        assert axis_key in grad_vec
        assert 0.0 < float(grad_vec[axis_key]) <= 1.0

    # Non-phased Guiding-Hand Reciprocity Loop from Turn 1 checks
    assert len(sess_view["guiding_pointers"]) >= 3
    first_ptr = sess_view["guiding_pointers"][0]
    assert first_ptr["where_to_look"]
    assert first_ptr["what_to_read"]
    assert first_ptr["guiding_question"].endswith("?")
    assert len(sess_view["turns"]) == 1
    opening_msg = sess_view["turns"][0]["raw_text"]
    assert "GUIDING-HAND READING POINTER" in opening_msg
    assert "OPENING BIDIRECTIONAL INVITATION" in opening_msg


def test_dialectical_turn_socratic_vitanda_counter_arguments_and_12_axis_trajectory(
    tmp_path: Path,
) -> None:
    """Verify POST /api/master-conundrum/sessions/{session_id}/turn returns Socratic Maieutic / Nyaya Vitanda
    questions targeting the weakest epistemic axis, Steelman/Popperian counter-arguments, and updated 12-axis trajectory.
    """
    client, _store, headers = _make_app2_client(tmp_path)

    r_sess = client.post(
        "/api/master-conundrum/sessions",
        json={"conundrum_id": "CON-2026-XBOX-001"},
        headers=headers,
    )
    assert r_sess.status_code == 200
    initial_state = r_sess.json()
    session_id = initial_state["session_id"]
    initial_grad = dict(initial_state["gradient_vector"])
    initial_sources_count = len(initial_state["open_box_sources"])

    # Turn 1: Learner asks a guiding inquiry question (Non-phased Guiding-Hand Reciprocity Loop)
    r_t1 = client.post(
        f"/api/master-conundrum/sessions/{session_id}/turn",
        json={
            "message": "Where should I look in the UK CMA findings to evaluate Game Pass B2P cannibalization vs the $82.9B ROIC denominator?"
        },
        headers=headers,
    )
    assert r_t1.status_code == 200
    t1 = r_t1.json()
    assert t1["turn_index"] == 1
    assert t1["active_archetype"] == "ARCHETYPE_07_USER_DEEP_PROBE_AND_GUIDING_POINTER"
    assert len(t1["open_box_sources"]) > initial_sources_count
    assert t1["targeted_weakest_axis"] in TWELVE_EPISTEMIC_AXES
    assert t1["synthesized_socratic_question"].strip().endswith("?")

    # Turn 2: Learner submits a substantive causal argument -> verify Socratic Maieutic / Nyaya Vitanda question,
    # Steelman/Popperian counter-arguments, and updated 12-axis trajectory
    r_t2 = client.post(
        f"/api/master-conundrum/sessions/{session_id}/turn",
        json={
            "message": (
                "Because Xbox Series X|S sold 9.8M units in 2023 despite the 2013 Gen-8 digital library lock-in, "
                "the 51% collapse in 2024 and 58% collapse in 2025 were triggered by Game Pass Day-One B2P "
                "cannibalization colliding with CFO Amy Hood's 30% ROIC/WACC margin mandate on the $82.9B post-ABK denominator."
            ),
            "pruned_branch_note": "Pruned single-cause 2013 digital library hysteresis hypothesis.",
        },
        headers=headers,
    )
    assert r_t2.status_code == 200
    t2 = r_t2.json()
    assert t2["turn_index"] == 2
    assert t2["targeted_weakest_axis"] in TWELVE_EPISTEMIC_AXES
    assert t2["dialectical_mode"] in (
        "socratic_maieutic_midwifery",
        "nyaya_vitanda_destructive_refutation",
        "tarka_counterfactual_reductio",
        "open_box_guiding_hand_pointer",
    )
    assert t2["tutor_message"].strip().endswith("?")

    # Verify Steelman & Popperian counter-arguments bundle
    counter_args = t2["counter_arguments"]
    assert "steelman_counter_model" in counter_args
    assert "popperian_falsificationist_challenger" in counter_args
    assert "empirical_historical_counter_example" in counter_args
    assert counter_args["steelman_counter_model"]["purvapaksa_thesis"]
    assert counter_args["popperian_falsificationist_challenger"]["crucial_experiment_design"]
    assert counter_args["popperian_falsificationist_challenger"]["four_part_falsifier_demand"]["observable_metric"]

    # Verify updated 12-axis epistemic phase-space trajectory increased from initial baseline
    updated_grad = t2["gradient_vector"]
    assert sum(updated_grad.values()) > sum(initial_grad.values())
    assert len(t2["pruned_branches"]) >= 1


def test_analyze_answer_5_semantic_dimensions(tmp_path: Path) -> None:
    """Verify POST /api/master-conundrum/sessions/{session_id}/analyze-answer decomposes learner arguments
    into all 5 semantic dimensions (Explicit Claim, Deductive/Inductive Warrant, Unstated Assumption,
    Causal/Quantitative Mechanism, Epistemic Blind Spot).
    """
    client, _store, headers = _make_app2_client(tmp_path)

    r_sess = client.post(
        "/api/master-conundrum/sessions",
        json={"conundrum_id": "CON-2026-GANDHI-002"},
        headers=headers,
    )
    assert r_sess.status_code == 200
    session_id = r_sess.json()["session_id"]

    learner_argument = (
        "Gandhi's Satyagraha functioned as an asymmetric political technology that generated leverage only when "
        "the adversary faced domestic parliamentary and free-press reputation costs (Britain 1930), whereas in "
        "the 1932 Poona Pact fast unto death against B.R. Ambedkar it operated as coercive moral brinkmanship."
    )
    r_an = client.post(
        f"/api/master-conundrum/sessions/{session_id}/analyze-answer",
        json={"message": learner_argument, "turn_index": 1},
        headers=headers,
    )
    assert r_an.status_code == 200
    data = r_an.json()
    assert data["session_id"] == session_id
    assert data["analyzed_message"] == learner_argument

    # Dimension 1: Explicit Claim
    ec = data["explicit_claim"]
    assert isinstance(ec, dict)
    assert ec.get("proposition_verbatim_or_paraphrase")
    assert isinstance(ec.get("predicate_definitions_locked"), bool)
    assert ec.get("scope_quantifier") in (
        "universal",
        "conditional_regime_bounded",
        "existential",
        "vague_unbounded",
    )

    # Dimension 2: Deductive/Inductive Warrant
    diw = data["deductive_inductive_warrant"]
    assert isinstance(diw, dict)
    assert diw.get("inference_mode")
    assert diw.get("warrant_rule_statement")
    assert "nyaya_hetvabhasa_fallacy" in diw

    # Dimension 3: Unstated Assumption / Hidden Premise
    ua = data["unstated_assumption"]
    hp = data["hidden_premise_unstated_assumption"]
    assert isinstance(ua, dict) and isinstance(hp, dict)
    assert ua.get("smuggled_co_premise")
    assert ua.get("ceteris_paribus_fragility")
    assert ua.get("lucas_critique_vulnerability")

    # Dimension 4: Causal/Quantitative Mechanism
    cqm = data["causal_quantitative_mechanism"]
    qcm = data["quantitative_causal_mechanism"]
    assert isinstance(cqm, dict) and isinstance(qcm, dict)
    assert isinstance(cqm.get("causal_dag_edges"), list) and len(cqm["causal_dag_edges"]) >= 1
    assert cqm.get("stock_flow_or_equilibrium_relation")
    assert cqm.get("omitted_denominator_or_base_rate")

    # Dimension 5: Epistemic Blind Spot
    ebs = data["epistemic_blind_spot"]
    assert isinstance(ebs, dict)
    assert ebs.get("primary_blind_spot")
    assert ebs.get("weakest_epistemic_axis") in TWELVE_EPISTEMIC_AXES
    assert ebs.get("answer_asking_probe", "").endswith("?")


def test_thesis_forge_3_stage_pipeline(tmp_path: Path) -> None:
    """Verify POST /api/master-conundrum/sessions/{session_id}/thesis-forge executes the 3-stage
    Thesis Generation, Pathology Analysis, and Popperian/Steelman Critique pipeline.
    """
    client, _store, headers = _make_app2_client(tmp_path)

    r_sess = client.post(
        "/api/master-conundrum/sessions",
        json={"conundrum_id": "CON-2026-GOLD-003"},
        headers=headers,
    )
    assert r_sess.status_code == 200
    session_id = r_sess.json()["session_id"]

    # Execute a turn first to populate a brick/pillar
    client.post(
        f"/api/master-conundrum/sessions/{session_id}/turn",
        json={
            "message": (
                "We must partition an inelastic fixed-date bridal gold consumption liability at deadline T "
                "from an infinite-horizon sovereign macro hedge governed by real TIPS yields and USD/INR drift."
            )
        },
        headers=headers,
    )

    # Execute 3-Stage Thesis Forge
    r_forge = client.post(
        f"/api/master-conundrum/sessions/{session_id}/thesis-forge",
        json={
            "thesis_markdown": (
                "# Two-Regime Optimal Stopping & Minimax-Regret Gold Accumulation Thesis\n\n"
                "## Pillar 1: Ontological Partition\n"
                "Inelastic dated wedding liabilities must be hedged via tranche averaging before T, whereas "
                "long-horizon portfolio gold competes against compounding equity opportunity cost e^(r * delta_t)."
            ),
            "falsifier_statement": (
                "Falsified if US 10Y TIPS real yields rise by >200 bps over 6 quarters while spot USD gold appreciates >25% without sovereign default tail risk."
            ),
            "persist_updates": True,
        },
        headers=headers,
    )
    assert r_forge.status_code == 200
    forge = r_forge.json()
    assert forge["session_id"] == session_id
    assert forge["synthesized_thesis_markdown"]
    assert forge["falsifier_statement"]

    # Stage 1: Thesis Generation & Brick/Pillar Crystallization
    s1 = forge["stage1_thesis_generation"]
    assert isinstance(s1, dict)
    assert s1.get("target_brick_slot_id")
    assert s1.get("crystallized_brick_statement")
    assert isinstance(s1.get("candidate_pillar"), dict)

    # Stage 2: Thesis Pathology Analysis (4 formal pathologies)
    s2 = forge["stage2_thesis_analysis"]
    assert isinstance(s2, dict)
    for pathology_key in (
        "internal_contradiction_audit",
        "scope_overreach_audit",
        "unfalsifiable_tautology_audit",
        "missing_counterfactual_bounds_audit",
    ):
        assert pathology_key in s2
        assert isinstance(s2[pathology_key], dict)
    assert 0.0 <= float(s2["forge_readiness_score_100"]) <= 100.0
    assert s2["highest_priority_repair_directive"]

    # Stage 3: Popperian & Steelman Critique + 5-Round Viva Preview
    s3 = forge["stage3_popperian_steelman_critique"]
    assert isinstance(s3, dict)
    assert "steelman_counter_model" in s3
    assert "popperian_falsificationist_challenger" in s3
    assert "empirical_historical_counter_example" in s3
    viva_preview = s3["viva_cross_examination_preview"]
    assert isinstance(viva_preview, dict)
    assert len(viva_preview.get("rounds", [])) == 5


def test_stop_and_upload_thesis_and_5_round_viva_voce_defense_loop(
    tmp_path: Path,
) -> None:
    """Verify POST /api/master-conundrum/sessions/{session_id}/stop-and-upload-thesis
    and the 5-Round Viva Voce defense loop (/viva-turn).
    """
    client, _store, headers = _make_app2_client(tmp_path)

    r_sess = client.post(
        "/api/master-conundrum/sessions",
        json={"conundrum_id": "CON-2026-XBOX-001"},
        headers=headers,
    )
    assert r_sess.status_code == 200
    session_id = r_sess.json()["session_id"]

    # Stop at any turn and upload thesis
    thesis_md = (
        "# Coupled Three-Stage Dynamical Collapse of Xbox Hardware (2013-2026)\n\n"
        "1. **Stage 1 (2013 Gen-8 Hysteresis):** Created asymmetric digital switching costs but Series X|S still reached 9.8M units in 2023.\n"
        "2. **Stage 2 (Game Pass Day-One B2P Cannibalization):** UK CMA telemetry confirms Day-One inclusion eroded $70 B2P sales while subs stalled at 34M-40M.\n"
        "3. **Stage 3 ($82.9B ROIC/WACC Hurdle Collision):** Post-ABK invested capital expansion triggered a 30% CFO margin mandate, forcing PS5 multiplatform ports."
    )
    r_stop = client.post(
        f"/api/master-conundrum/sessions/{session_id}/stop-and-upload-thesis",
        json={
            "thesis_markdown": thesis_md,
            "filename": "xbox_viva_thesis.md",
            "falsifier_statement": (
                "Falsified if a console with zero exclusive software maintains >8M annual hardware sales without price subsidy under a 30% division margin requirement."
            ),
        },
        headers=headers,
    )
    assert r_stop.status_code == 200
    stop_view = r_stop.json()
    assert stop_view["phase"] == "ADVERSARIAL_VIVA_DEFENSE"
    assert stop_view["thesis"]["filename"] == "xbox_viva_thesis.md"
    assert len(stop_view["viva_rounds"]) == 5
    assert [r["round_code"] for r in stop_view["viva_rounds"]] == [
        "D01",
        "D02",
        "D03",
        "D04",
        "D05",
    ]
    assert stop_view["viva_rounds"][0]["verdict"] == "active"

    # Execute all 5 Viva Voce defense rounds via /viva-turn
    rebuttals = [
        "At the boundary where invested capital exceeds $80B and WACC is 9.5%, clearing a 30% operating margin requires $7B+ annual NOPAT, impossible on a 30M Xbox install base without selling onto Sony's 84M PS5 base.",
        "Against the Netflix streaming counterexample, video streaming requires zero dedicated $499 console hardware; once console exclusives go multiplatform, hardware unit demand collapses.",
        "Our Toulmin warrant linking Pillar 2 (Game Pass B2P cannibalization) and Pillar 3 (post-ABK ROIC mandate) avoids collider bias because UK CMA internal data predates the October 2023 ABK close.",
        "Under cross-domain transfer to Kodak's 1990s digital camera paradox, Microsoft's multiplatform software pivot rescues division NOPAT by sacrificing the proprietary hardware ecosystem razor.",
        "We price the irreversible fiduciary trade-off: porting flagship exclusives to PS5 permanently surrenders the 30% third-party Xbox Store tax on future hardware generations to satisfy near-term ROIC hurdles.",
    ]

    latest_view: dict[str, Any] = {}
    for idx, reb in enumerate(rebuttals, start=1):
        r_viva = client.post(
            f"/api/master-conundrum/sessions/{session_id}/viva-turn",
            json={"rebuttal_message": reb},
            headers=headers,
        )
        assert r_viva.status_code == 200
        latest_view = r_viva.json()
        if idx < 5:
            assert latest_view["phase"] == "ADVERSARIAL_VIVA_DEFENSE"
        else:
            assert latest_view["phase"] == "COMPLETED"

    # Verify final 100-point Cold-Grader scorecard
    thesis_rec = latest_view["thesis"]
    assert thesis_rec is not None
    assert thesis_rec["final_score_100"] >= 70.0
    scorecard = thesis_rec["scorecard"]
    assert scorecard["passed"] is True
    assert len(scorecard["dimensions"]) == 5
    assert "thesis_forge_stage2_pathology_audit" in scorecard


def test_lifecycle_heartbeat_and_client_closed(tmp_path: Path) -> None:
    """Verify POST /api/lifecycle/heartbeat and POST /api/lifecycle/client-closed."""
    client, _store, headers = _make_app2_client(tmp_path)

    # 1. Register two active browser tabs via heartbeat
    r_hb1 = client.post(
        "/api/lifecycle/heartbeat",
        json={"client_id": "tab_alpha", "page": "/master-conundrum", "active_job_running": False},
        headers=headers,
    )
    assert r_hb1.status_code == 200
    hb1 = r_hb1.json()
    assert hb1["status"] == "alive"
    assert hb1["client_id"] == "tab_alpha"
    assert hb1["active_clients"] == 1

    r_hb2 = client.post(
        "/api/lifecycle/heartbeat",
        json={"client_id": "tab_beta", "page": "/master-conundrum", "active_job_running": True},
        headers=headers,
    )
    assert r_hb2.status_code == 200
    assert r_hb2.json()["active_clients"] == 2

    # 2. Close tab_alpha via /api/lifecycle/client-closed
    r_close1 = client.post(
        "/api/lifecycle/client-closed",
        json={"client_id": "tab_alpha", "reason": "pagehide"},
        headers=headers,
    )
    assert r_close1.status_code == 200
    c1 = r_close1.json()
    assert c1["status"] == "client_closed_recorded"
    assert c1["client_id"] == "tab_alpha"
    assert c1["remaining_clients"] == 1

    # 3. Close tab_beta via /api/lifecycle/client-closed
    r_close2 = client.post(
        "/api/lifecycle/client-closed",
        json={"client_id": "tab_beta", "reason": "beforeunload"},
        headers=headers,
    )
    assert r_close2.status_code == 200
    c2 = r_close2.json()
    assert c2["status"] == "client_closed_recorded"
    assert c2["remaining_clients"] == 0
