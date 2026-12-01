"""Track 1 Math & Procedural Drill submission, on-demand problem expansion, and OCR transcription routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from backend.math_drill_engine import (
    generate_additional_math_exercises,
    request_exercise_hint,
    sanitize_exercises_for_client,
    submit_math_exercise,
    transcribe_handwritten_pages,
    transcribe_handwritten_work,
)
from backend.nemotron_control_plane.models import MathSubmitRequest
from backend.routes.deps import StudioContext, get_ctx, sanitized_error

router = APIRouter()


class MathHintRequest(BaseModel):
    exercise_id: str
    hint_level: int | None = None


class MathGenerateMoreRequest(BaseModel):
    count: int = Field(default=4, ge=1, le=8)
    section_focus: str = ""


class TranscribeNotesRequest(BaseModel):
    handwritten_image_b64: str


class MultiPageTranscribeRequest(BaseModel):
    images_b64: list[str]


@router.post("/api/session/{session_id}/math-submit")
async def api_math_submit(
    session_id: str,
    req: MathSubmitRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    sess = ctx.store.get_session(session_id)
    if not sess:
        return sanitized_error(404, "SESSION_NOT_FOUND", "Session not found.")
    if sess.track != "math_drill":
        return sanitized_error(400, "INVALID_TRACK", "Session is not a Track A math drill.")
    if sess.state not in ("active", "completed") or sess.active_job_id is not None:
        return sanitized_error(409, "SESSION_LOCKED_BY_JOB", "A background job is running for this session.")
    try:
        res = await submit_math_exercise(
            router=ctx.router,
            store=ctx.store,
            sess=sess,
            exercise_id=req.exercise_id,
            answer_expr=req.answer_expr,
            steps_text=req.steps_text,
            handwritten_image_b64=req.handwritten_image_b64,
        )
        submitted_ans = (req.answer_expr or "").strip() or str(res.get("transcribed_answer_expr") or "").strip()
        if int(res.get("attempts") or 0) > 0 and (submitted_ans or (req.steps_text or "").strip()):
            await ctx.store.record_answer_attempt(
                session_id=session_id,
                unit_id=sess.unit_id,
                track="math_drill",
                question_id=str(res.get("exercise_id") or req.exercise_id),
                attempt_no=int(res.get("attempts") or 1),
                submitted_answer=submitted_ans or (req.steps_text or "").strip()[:200],
                is_correct=bool(res.get("passed")),
                score=1.0 if res.get("passed") else 0.0,
                error_category=str(res.get("error_category") or "none"),
                hints_used=int(res.get("hints_unlocked") or 0),
                diagnostic_summary=str(res.get("diagnosis") or "")[:500],
            )
        return res
    except KeyError as exc:
        return sanitized_error(404, "EXERCISE_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_MATH_SUBMISSION", str(exc))


@router.post("/api/session/{session_id}/math-generate-more")
async def api_math_generate_more(
    session_id: str,
    req: MathGenerateMoreRequest | None = None,
    ctx: StudioContext = Depends(get_ctx),
):
    """Generate additional non-repeating, SymPy-verified math questions for this section on demand."""
    sess = ctx.store.get_session(session_id)
    if not sess:
        return sanitized_error(404, "SESSION_NOT_FOUND", "Session not found.")
    if sess.track != "math_drill":
        return sanitized_error(400, "INVALID_TRACK", "Session is not a Track 1 math drill.")
    if sess.active_job_id is not None:
        return sanitized_error(409, "SESSION_LOCKED_BY_JOB", "A background job is running for this session.")

    payload = req or MathGenerateMoreRequest()
    combined = await generate_additional_math_exercises(
        router=ctx.router,
        rag=ctx.rag,
        store=ctx.store,
        sess=sess,
        count=payload.count,
        section_focus=payload.section_focus,
    )
    sanitized = sanitize_exercises_for_client(combined)
    return {
        "session_id": session_id,
        "added_count": payload.count,
        "total_exercises": len(sanitized),
        "math_exercises": sanitized,
    }


@router.post("/api/session/{session_id}/math-hint")
async def api_math_hint(
    session_id: str,
    req: MathHintRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    sess = ctx.store.get_session(session_id)
    if not sess:
        return sanitized_error(404, "SESSION_NOT_FOUND", "Session not found.")
    if sess.track != "math_drill":
        return sanitized_error(400, "INVALID_TRACK", "Session is not a Track A math drill.")
    if sess.active_job_id is not None:
        return sanitized_error(409, "SESSION_LOCKED_BY_JOB", "A background job is running for this session.")
    try:
        return await request_exercise_hint(
            store=ctx.store,
            sess=sess,
            exercise_id=req.exercise_id,
            hint_level=req.hint_level,
        )
    except KeyError as exc:
        return sanitized_error(404, "EXERCISE_NOT_FOUND", str(exc))
    except ValueError as exc:
        return sanitized_error(400, "INVALID_HINT_LEVEL", str(exc))


@router.post("/api/session/{session_id}/transcribe-notes")
async def api_transcribe_notes(
    session_id: str,
    req: TranscribeNotesRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    sess = ctx.store.get_session(session_id)
    if not sess:
        return sanitized_error(404, "SESSION_NOT_FOUND", "Session not found.")
    try:
        steps_text, answer_expr = await transcribe_handwritten_work(
            ctx.router, req.handwritten_image_b64
        )
        combined = "\n".join(p for p in (steps_text, answer_expr) if p).strip()
        return {"transcribed_text": combined, "steps_text": steps_text, "answer_expr": answer_expr}
    except ValueError as exc:
        return sanitized_error(400, "INVALID_IMAGE", str(exc))


@router.post("/api/ocr/transcribe")
async def api_ocr_transcribe(
    req: MultiPageTranscribeRequest,
    ctx: StudioContext = Depends(get_ctx),
):
    try:
        steps_text, answer_expr = await transcribe_handwritten_pages(ctx.router, req.images_b64)
        combined = "\n".join(p for p in (steps_text, answer_expr) if p).strip()
        return {"transcribed_text": combined, "steps_text": steps_text, "answer_expr": answer_expr}
    except ValueError as exc:
        return sanitized_error(400, "INVALID_IMAGE", str(exc))
