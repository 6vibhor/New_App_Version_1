"""Session listing, retrieval, and Socratic sparring turn routes."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends

from backend.debate_engine import process_debate_turn
from backend.math_drill_engine import load_session_exercises, sanitize_exercises_for_client
from backend.nemotron_control_plane.models import TurnRequest
from backend.routes.deps import StudioContext, get_ctx, resolve_server_hook, sanitized_error

router = APIRouter()


@router.get("/api/sessions")
async def api_list_sessions(limit: int = 20, ctx: StudioContext = Depends(get_ctx)):
    return {"sessions": ctx.store.list_sessions(limit=limit)}


@router.get("/api/session/{session_id}")
async def api_get_session(session_id: str, ctx: StudioContext = Depends(get_ctx)):
    sess = ctx.store.get_session(session_id)
    if not sess:
        return sanitized_error(404, "SESSION_NOT_FOUND", "Session not found.")
    brief_md = ""
    if sess.brief_path and Path(sess.brief_path).exists():
        brief_md = Path(sess.brief_path).read_text(encoding="utf-8")

    latest_audit = None
    post_mortem = None
    predictions: list[dict[str, Any]] = []
    created_date = ""
    with ctx.store.read_conn() as conn:
        s_row = conn.execute(
            "SELECT created_at FROM sessions WHERE session_id = ?", (session_id,)
        ).fetchone()
        if s_row and s_row["created_at"]:
            created_date = str(s_row["created_at"])[:10]

        a_row = conn.execute(
            "SELECT audit_id, overall_pass, zombies_detected_json, invariants_json, created_at "
            "FROM rubric_audits WHERE session_id = ? ORDER BY created_at DESC LIMIT 1",
            (session_id,),
        ).fetchone()
        if a_row:
            latest_audit = {
                "audit_id": a_row["audit_id"],
                "overall_pass": bool(a_row["overall_pass"]),
                "zombies_detected": json.loads(a_row["zombies_detected_json"] or "[]"),
                "invariants": json.loads(a_row["invariants_json"] or "[]"),
                "created_at": a_row["created_at"],
            }

        j_row = conn.execute(
            "SELECT result_summary_json FROM jobs "
            "WHERE session_id = ? AND run_type = 'final_grade' AND status = 'succeeded' "
            "ORDER BY updated_at DESC LIMIT 1",
            (session_id,),
        ).fetchone()
        if j_row and j_row["result_summary_json"]:
            post_mortem = json.loads(j_row["result_summary_json"])

        p_rows = conn.execute(
            "SELECT prediction_id, claim, confidence_pct, due_date, resolved, outcome, obsidian_note_path "
            "FROM predictions WHERE session_id = ?",
            (session_id,),
        ).fetchall()
        predictions = [dict(r) for r in p_rows]

    folder = "02_Live_Conundrums" if sess.mode == "live_research" else "01_Briefs"
    date_prefix = created_date or time.strftime("%Y-%m-%d")
    brief_vault_rel_path = f"{folder}/{date_prefix}_{sess.topic_slug}_{sess.session_id[:8]}/01_learner_brief.md"

    math_exercises: list[dict[str, Any]] = []
    if sess.track == "math_drill":
        math_exercises = sanitize_exercises_for_client(load_session_exercises(ctx.store, session_id))

    quality_gate_report: dict[str, Any] | None = None
    qg_path = ctx.store.session_dir(session_id) / "quality_gate_report.json"
    if qg_path.exists():
        try:
            quality_gate_report = json.loads(qg_path.read_text(encoding="utf-8"))
        except Exception:
            quality_gate_report = None

    return {
        "session_id": sess.session_id,
        "mode": sess.mode,
        "track": sess.track,
        "unit_id": sess.unit_id,
        "topic_slug": sess.topic_slug,
        "title": sess.title,
        "state": sess.state,
        "phase": sess.phase.value,
        "active_job_id": sess.active_job_id,
        "turn_index": sess.turn_index,
        "brief_markdown": brief_md,
        "brief_vault_rel_path": brief_vault_rel_path,
        "turns": ctx.store.get_session_turns(session_id),
        "math_exercises": math_exercises,
        "quality_gate_report": quality_gate_report,
        "hud": {
            "stuck_rung": sess.stuck_rung,
            "active_obligationes_count": sum(1 for lk in sess.obligationes_locks if lk.active),
            "active_zombies_count": len(sess.zombies),
            "packets_used": sess.packets_used,
            "micro_repair_count": sess.micro_repair_count,
            "requires_forfeit_confirm": sess.requires_forfeit_confirm,
            "closure_gates": sess.closure_gates.model_dump(),
        },
        "latest_audit": latest_audit,
        "post_mortem": post_mortem,
        "predictions": predictions,
    }


@router.post("/api/session/{session_id}/turn")
async def api_post_turn(
    session_id: str,
    req: TurnRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    lock = ctx.get_resource_lock(f"turn:{session_id}")
    async with lock:
        sess = ctx.store.get_session(session_id)
        if not sess:
            return sanitized_error(404, "SESSION_NOT_FOUND", "Session not found.")
        if sess.state != "active" or sess.active_job_id is not None:
            return sanitized_error(
                409,
                "SESSION_LOCKED_BY_JOB",
                "A background research, phase-gate, or grading job is running for this session.",
            )

        dup = ctx.store.get_turn_by_client_id(session_id, req.client_turn_id)
        if dup:
            return sanitized_error(409, "DUPLICATE_CLIENT_TURN", "Turn already processed.")

        debate_turn_fn = resolve_server_hook("process_debate_turn", process_debate_turn)
        resp = await debate_turn_fn(
            router=ctx.router,
            store=ctx.store,
            state=sess,
            req=req,
        )
        return resp.model_dump()
