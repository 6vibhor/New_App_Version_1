"""FastAPI routes for the Unified Master Track (`master_conundrum_viva` — Master Guiding-Hand Conundrum & Viva Voce Studio)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from backend.debate_engine import (
    decompose_learner_response_5part,
    generate_dialectical_counter_arguments,
)
from backend.master_conundrum_engine import (
    SEED_CONUNDRUMS_CATALOG,
    get_master_conundrum_catalog,
    get_master_conundrum_session_view,
    process_master_conundrum_turn,
    process_master_viva_defense_turn,
    run_thesis_forge_stage1_crystallizer,
    run_thesis_forge_stage2_pathology_audit,
    run_thesis_forge_stage3_viva_synthesizer,
    start_master_conundrum_session,
    stop_and_upload_master_thesis,
)
from backend.routes.deps import StudioContext, get_ctx, sanitized_error

router = APIRouter()


class MasterConundrumStartRequest(BaseModel):
    conundrum_id: str | None = None
    custom_title: str | None = None
    custom_prompt: str | None = None
    custom_angle: str | None = None


class MasterConundrumTurnRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=15000)
    client_turn_id: str | None = None
    locked_pillars: list[dict[str, Any]] | None = None
    thesis_bricks: list[dict[str, Any]] | None = None
    pruned_branch_note: str | None = None


class MasterConundrumStopUploadThesisRequest(BaseModel):
    thesis_markdown: str = Field(..., min_length=20, max_length=120000)
    filename: str = "submitted_thesis.md"
    falsifier_statement: str = ""
    locked_pillars: list[dict[str, Any]] | None = None
    thesis_bricks: list[dict[str, Any]] | None = None


class MasterConundrumDefendRequest(BaseModel):
    rebuttal_message: str | None = Field(default=None, max_length=25000)
    message: str | None = Field(default=None, max_length=25000)
    round_code: str | None = None
    finalize_now: bool = False

    def resolved_rebuttal(self) -> str:
        text = (self.rebuttal_message or self.message or "").strip()
        if not text:
            raise ValueError("Defense rebuttal cannot be empty.")
        return text


class MasterConundrumAnalyzeAnswerRequest(BaseModel):
    message: str | None = Field(default=None, max_length=20000)
    turn_index: int | None = None


class MasterConundrumThesisForgeRequest(BaseModel):
    thesis_markdown: str | None = Field(default=None, max_length=120000)
    falsifier_statement: str | None = Field(default=None, max_length=10000)
    locked_pillars: list[dict[str, Any]] | None = None
    thesis_bricks: list[dict[str, Any]] | None = None
    persist_updates: bool = False


@router.get("/api/master-conundrum/catalog")
async def api_master_conundrum_catalog(ctx: StudioContext = Depends(get_ctx)):
    """Return the seed catalog of 18-Axis Goldmine Conundrums and the 35-Node Universal Codex Taxonomy."""
    return {
        "conundrums": get_master_conundrum_catalog(),
        "codex_taxonomy": ctx.store.get_codex_taxonomy(),
    }


@router.post("/api/master-conundrum/sessions")
@router.post("/api/master-conundrum/start")
async def api_master_conundrum_start(
    req: MasterConundrumStartRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    """Launch a seeded or custom Goldmine Conundrum with 70/30 Starter Knowledge Pack, 35-Node Codex mapping, and Guiding-Hand Reading Pointers."""
    payload = req or MasterConundrumStartRequest()
    try:
        return await start_master_conundrum_session(
            router=ctx.router,
            store=ctx.store,
            rag=ctx.rag,
            conundrum_id=payload.conundrum_id,
            custom_title=payload.custom_title,
            custom_prompt=payload.custom_prompt,
            custom_angle=payload.custom_angle,
        )
    except Exception as exc:
        return sanitized_error(400, "MASTER_START_FAILED", str(exc))


async def _handle_analyze_answer(
    session_id: str,
    req: MasterConundrumAnalyzeAnswerRequest | None,
    ctx: StudioContext,
) -> dict[str, Any]:
    ledger = ctx.store.get_epistemic_ledger(session_id)
    if not ledger:
        raise KeyError(f"Master Conundrum session not found: {session_id}")

    payload = req or MasterConundrumAnalyzeAnswerRequest()
    turns = ctx.store.get_session_turns(session_id)
    learner_turns = [t for t in turns if t.get("role") == "learner"]

    target_msg = (payload.message or "").strip()
    resolved_turn_idx = payload.turn_index
    if not target_msg:
        if payload.turn_index is not None:
            matched = next(
                (t for t in learner_turns if int(t.get("turn_index") or -1) == payload.turn_index),
                None,
            )
            if matched:
                target_msg = str(matched.get("raw_text") or "").strip()
                resolved_turn_idx = int(matched.get("turn_index") or 0)
        if not target_msg and learner_turns:
            last_learner = learner_turns[-1]
            target_msg = str(last_learner.get("raw_text") or "").strip()
            resolved_turn_idx = int(last_learner.get("turn_index") or 0)
        if not target_msg:
            target_msg = str(ledger.get("prompt") or ledger.get("title") or "Initial conundrum framing")
            resolved_turn_idx = int(ledger.get("turn_index") or 0)

    prior_grad = dict(ledger.get("gradient_vector") or {})
    decomp = await decompose_learner_response_5part(
        ctx.router,
        learner_msg=target_msg,
        conundrum_title=str(ledger.get("title") or ""),
        conundrum_prompt=str(ledger.get("prompt") or ""),
        prior_gradient=prior_grad,
        compacted_ledger_summary=str(ledger.get("compacted_summary") or ""),
    )

    return {
        "session_id": session_id,
        "turn_index": resolved_turn_idx if resolved_turn_idx is not None else int(ledger.get("turn_index") or 0),
        "analyzed_message": target_msg,
        "explicit_claim": decomp.get("explicit_claim", {}),
        "deductive_inductive_warrant": decomp.get("deductive_inductive_warrant", {}),
        "hidden_premise_unstated_assumption": decomp.get("hidden_premise_unstated_assumption", {}),
        "unstated_assumption": decomp.get("hidden_premise_unstated_assumption", {}),
        "quantitative_causal_mechanism": decomp.get("quantitative_causal_mechanism", {}),
        "causal_quantitative_mechanism": decomp.get("quantitative_causal_mechanism", {}),
        "epistemic_blind_spot": decomp.get("epistemic_blind_spot", {}),
        "twelve_axis_scores": decomp.get("twelve_axis_scores", prior_grad),
        "speech_act_classification": decomp.get("speech_act_classification", {}),
        "model_used": decomp.get("model_used", "offline_structural_analyzer"),
    }


async def _handle_thesis_forge(
    session_id: str,
    req: MasterConundrumThesisForgeRequest | None,
    ctx: StudioContext,
) -> dict[str, Any]:
    ledger = ctx.store.get_epistemic_ledger(session_id)
    if not ledger:
        raise KeyError(f"Master Conundrum session not found: {session_id}")

    payload = req or MasterConundrumThesisForgeRequest()
    eff_pillars = (
        payload.locked_pillars
        if (payload.locked_pillars and len(payload.locked_pillars) > 0)
        else list(ledger.get("locked_pillars") or [])
    )
    eff_bricks = (
        payload.thesis_bricks
        if (payload.thesis_bricks and len(payload.thesis_bricks) > 0)
        else list(ledger.get("thesis_bricks") or [])
    )

    draft_thesis = (payload.thesis_markdown or "").strip()
    draft_falsifier = (payload.falsifier_statement or "").strip()

    if not draft_thesis:
        existing_thesis = ctx.store.get_master_thesis(session_id)
        if existing_thesis and str(existing_thesis.get("thesis_markdown") or "").strip():
            draft_thesis = str(existing_thesis.get("thesis_markdown") or "").strip()
            if not draft_falsifier:
                draft_falsifier = str(existing_thesis.get("falsifier_statement") or "").strip()

    if not draft_thesis:
        populated_p = [
            f"### {p.get('title', 'Pillar')} ({p.get('codex_node_id', 'SYS-01')})\n"
            f"- **Mechanism:** {p.get('mechanism_claim') or 'Core structural transmission chain isolated from 70/30 Knowledge Pack.'}\n"
            f"- **Empirical Anchor:** {p.get('empirical_anchor') or 'Primary cohort telemetry.'}\n"
            f"- **Falsifier:** {p.get('falsifier') or 'Threshold deviation >25% over 4-8 quarters.'}"
            for p in eff_pillars
            if p.get("locked") or p.get("mechanism_claim")
        ]
        populated_b = [
            f"- **{b.get('label', b.get('brick_id', 'Brick'))}:** {b.get('content')}"
            for b in eff_bricks
            if str(b.get("content") or "").strip()
        ]
        draft_thesis = (
            f"# Synthesized Master Thesis: {ledger.get('title')}\n\n"
            f"## I. Four-Pillar Causal Architecture\n"
            + ("\n\n".join(populated_p) if populated_p else "- **Pillar 1 (SYS-01):** Endogenous stock-flow constraint governs the observed anomaly.\n")
            + "\n\n## II. Universal Codex Thesis Bricks\n"
            + ("\n".join(populated_b) if populated_b else "- **Ontology & Equilibrium Law:** Competing optimization rulers collide under binding capital and institutional constraints.\n")
            + "\n\n## III. Four-Part Popperian Hard Falsifier\n"
            + (
                draft_falsifier
                or "If the primary outcome metric diverges by >25% across a 4-to-8 quarter shock window while the mediating denominator remains constant, this thesis is falsified and must be replaced by a two-regime threshold model."
            )
        )

    if not draft_falsifier:
        draft_falsifier = (
            "If the primary outcome metric diverges by >25% across a 4-to-8 quarter shock window while the mediating denominator remains constant, this thesis is falsified."
        )

    # 1. Decompose the draft thesis
    decomp = await decompose_learner_response_5part(
        ctx.router,
        learner_msg=draft_thesis[:3000],
        conundrum_title=str(ledger.get("title") or ""),
        conundrum_prompt=str(ledger.get("prompt") or ""),
        prior_gradient=dict(ledger.get("gradient_vector") or {}),
        compacted_ledger_summary=str(ledger.get("compacted_summary") or ""),
    )

    # 2. Stage 1: Thesis Generation & Brick/Pillar Crystallization
    seed = next(
        (c for c in SEED_CONUNDRUMS_CATALOG if c["conundrum_id"] == ledger.get("conundrum_id")),
        SEED_CONUNDRUMS_CATALOG[0],
    )
    seed_nodes = list(seed.get("activated_codex_nodes") or ["SYS-01"])
    active_nodes = list(dict.fromkeys(ledger.get("activated_codex_nodes") or []))
    stage1_generation = await run_thesis_forge_stage1_crystallizer(
        ctx.router,
        turn_index=max(1, int(ledger.get("turn_index") or 1)),
        learner_msg=draft_thesis[:2500],
        answer_decomposition=decomp,
        seed_codex_nodes=seed_nodes,
        active_codex_nodes=active_nodes,
        current_pillars=eff_pillars,
        current_bricks=eff_bricks,
    )

    # 3. Stage 2: Thesis Analysis (4-Pathology Structural Audit)
    stage2_analysis = await run_thesis_forge_stage2_pathology_audit(
        ctx.router,
        conundrum_title=str(ledger.get("title") or ""),
        conundrum_prompt=str(ledger.get("prompt") or ""),
        locked_pillars=eff_pillars,
        thesis_bricks=eff_bricks,
        thesis_markdown=draft_thesis,
        falsifier_statement=draft_falsifier,
    )

    # 4. Stage 3: Popperian & Steelman Thesis Critique + Viva Preview
    tri_vector_critique = await generate_dialectical_counter_arguments(
        ctx.router,
        conundrum_title=str(ledger.get("title") or ""),
        conundrum_prompt=str(ledger.get("prompt") or ""),
        learner_msg=draft_thesis[:2500],
        answer_decomposition=decomp,
        knowledge_pack_digest=str(ledger.get("knowledge_pack_md") or "")[:1500],
    )
    stage3_viva_preview = await run_thesis_forge_stage3_viva_synthesizer(
        ctx.router,
        conundrum_title=str(ledger.get("title") or ""),
        conundrum_prompt=str(ledger.get("prompt") or ""),
        thesis_markdown=draft_thesis,
        falsifier_statement=draft_falsifier,
        locked_pillars=eff_pillars,
        thesis_bricks=eff_bricks,
        stage2_pathology_audit=stage2_analysis,
        knowledge_pack_md=str(ledger.get("knowledge_pack_md") or ""),
    )

    if payload.persist_updates:
        ledger["locked_pillars"] = eff_pillars
        ledger["thesis_bricks"] = eff_bricks
        await ctx.store.upsert_epistemic_ledger(ledger)

    return {
        "session_id": session_id,
        "synthesized_thesis_markdown": draft_thesis,
        "falsifier_statement": draft_falsifier,
        "stage1_thesis_generation": {
            **stage1_generation,
            "synthesized_thesis_markdown": draft_thesis,
            "falsifier_statement": draft_falsifier,
        },
        "stage2_thesis_analysis": stage2_analysis,
        "stage3_popperian_steelman_critique": {
            "steelman_counter_model": tri_vector_critique.get("steelman_counter_model", {}),
            "popperian_falsificationist_challenger": tri_vector_critique.get(
                "popperian_falsificationist_challenger", {}
            ),
            "empirical_historical_counter_example": tri_vector_critique.get(
                "empirical_historical_counter_example", {}
            ),
            "selected_primary_attack_vector": tri_vector_critique.get(
                "selected_primary_attack_vector", "popperian_falsificationist_challenger"
            ),
            "viva_cross_examination_preview": stage3_viva_preview,
        },
    }


@router.post("/api/master-conundrum/sessions/{session_id}/analyze-answer")
@router.post("/api/master-conundrum/{session_id}/analyze-answer")
async def api_master_conundrum_analyze_answer(
    session_id: str,
    req: MasterConundrumAnalyzeAnswerRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    """Return 5-part semantic answer analysis: Explicit Claim, Deductive/Inductive Warrant, Unstated Assumption, Causal/Quantitative Mechanism, and Epistemic Blind Spot."""
    try:
        return await _handle_analyze_answer(session_id, req, ctx)
    except KeyError as exc:
        return sanitized_error(404, "MASTER_SESSION_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_ANALYZE_REQUEST", str(exc))


@router.post("/api/master-conundrum/sessions/{session_id}/thesis-forge")
@router.post("/api/master-conundrum/{session_id}/thesis-forge")
async def api_master_conundrum_thesis_forge(
    session_id: str,
    req: MasterConundrumThesisForgeRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    """Run the 3-stage Thesis Generation, Thesis Analysis, and Popperian/Steelman Thesis Critique engine on the learner's draft thesis or codex bricks."""
    try:
        return await _handle_thesis_forge(session_id, req, ctx)
    except KeyError as exc:
        return sanitized_error(404, "MASTER_SESSION_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_THESIS_FORGE_REQUEST", str(exc))


@router.get("/api/master-conundrum/sessions/{session_id}")
@router.get("/api/master-conundrum/{session_id}")
async def api_master_conundrum_get(
    session_id: str,
    ctx: StudioContext = Depends(get_ctx),
):
    """Fetch complete 3-Pane IDE state for an active or completed Master Conundrum & Viva Voce session."""
    try:
        return get_master_conundrum_session_view(ctx.store, session_id)
    except KeyError as exc:
        return sanitized_error(404, "MASTER_SESSION_NOT_FOUND", str(exc))


@router.post("/api/master-conundrum/sessions/{session_id}/turn")
@router.post("/api/master-conundrum/{session_id}/turn")
async def api_master_conundrum_turn(
    session_id: str,
    req: MasterConundrumTurnRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    """Unbounded (1..200+ turns) bidirectional inquiry turn handler with O(1) 5-turn compaction and Open-Box Delta-RAG."""
    try:
        return await process_master_conundrum_turn(
            router=ctx.router,
            store=ctx.store,
            rag=ctx.rag,
            session_id=session_id,
            message=req.message,
            client_turn_id=req.client_turn_id,
            locked_pillars_update=req.locked_pillars,
            thesis_bricks_update=req.thesis_bricks,
            pruned_branch_note=req.pruned_branch_note,
        )
    except KeyError as exc:
        return sanitized_error(404, "MASTER_SESSION_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_MASTER_TURN", str(exc))


@router.post("/api/master-conundrum/sessions/{session_id}/stop-and-upload-thesis")
@router.post("/api/master-conundrum/{session_id}/stop-and-upload-thesis")
async def api_master_conundrum_stop_and_upload_thesis(
    session_id: str,
    req: MasterConundrumStopUploadThesisRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    """Triggered when the user presses [STOP & UPLOAD THESIS] at any turn t in [1, infinity)."""
    try:
        return await stop_and_upload_master_thesis(
            router=ctx.router,
            store=ctx.store,
            session_id=session_id,
            thesis_markdown=req.thesis_markdown,
            filename=req.filename,
            falsifier_statement=req.falsifier_statement,
            locked_pillars=req.locked_pillars,
            thesis_bricks=req.thesis_bricks,
        )
    except KeyError as exc:
        return sanitized_error(404, "MASTER_SESSION_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_THESIS_SUBMISSION", str(exc))


@router.post("/api/master-conundrum/sessions/{session_id}/viva-turn")
@router.post("/api/master-conundrum/{session_id}/viva-turn")
@router.post("/api/master-conundrum/sessions/{session_id}/defend")
@router.post("/api/master-conundrum/{session_id}/defend")
async def api_master_conundrum_defend(
    session_id: str,
    req: MasterConundrumDefendRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    """Process each Viva Voce defense round (D01..D05) and execute the 100-Point Cold-Grader Diagnostic Rubric."""
    try:
        rebuttal = req.resolved_rebuttal()
        return await process_master_viva_defense_turn(
            router=ctx.router,
            store=ctx.store,
            session_id=session_id,
            rebuttal_message=rebuttal,
            round_code=req.round_code,
            finalize_now=req.finalize_now,
        )
    except KeyError as exc:
        return sanitized_error(404, "MASTER_SESSION_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_DEFENSE_TURN", str(exc))
