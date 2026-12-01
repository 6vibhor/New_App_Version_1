"""Unified progress, per-track performance, longitudinal improvement, and completion analytics routes."""

from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, Depends

from backend.import_curriculum import classify_unit_track
from backend.routes.deps import StudioContext, get_ctx

router = APIRouter()


@router.get("/api/analytics/overview")
async def api_analytics_overview(ctx: StudioContext = Depends(get_ctx)):
    """Return unified progress and completion analytics across all tracks (Tracks 1A, 1B, 2, 3, 4, and 5)."""
    with ctx.store.read_conn() as conn:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(curriculum_units)").fetchall()}
        cur_rows = [dict(r) for r in conn.execute("SELECT * FROM curriculum_units").fetchall()]
        status_key = "status" if "unit_kind" in cols else "study_status"

        cur_total = len(cur_rows)
        cur_completed = 0
        cur_active = 0
        cur_unread = 0
        track_a_total = 0
        track_a_completed = 0
        track_b_total = 0
        track_b_completed = 0
        c10_total = 0
        c10_completed = 0
        c10_active = 0

        for r in cur_rows:
            st = str(r.get(status_key) or "unread").lower()
            uid = str(r.get("unit_id") or "").upper()
            is_done = st in ("completed", "done")
            is_act = st in ("active", "in_progress")
            if is_done:
                cur_completed += 1
            elif is_act:
                cur_active += 1
            else:
                cur_unread += 1
            if uid.startswith("MATH-C10-"):
                c10_total += 1
                if is_done:
                    c10_completed += 1
                elif is_act:
                    c10_active += 1
            tr = classify_unit_track(r)
            if tr == "math_drill":
                track_a_total += 1
                if is_done:
                    track_a_completed += 1
            else:
                track_b_total += 1
                if is_done:
                    track_b_completed += 1

        sess_row = conn.execute(
            """
            SELECT
              COUNT(*) AS total,
              SUM(CASE WHEN state = 'completed' THEN 1 ELSE 0 END) AS completed,
              SUM(CASE WHEN state IN ('active', 'initializing', 'phase_gating', 'grading') THEN 1 ELSE 0 END) AS active,
              COALESCE(SUM(turn_index), 0) AS total_turns
            FROM sessions
            """
        ).fetchone()

        puz_row = conn.execute(
            """
            SELECT
              COUNT(*) AS total,
              SUM(CASE WHEN status = 'solved' THEN 1 ELSE 0 END) AS solved,
              SUM(CASE WHEN status = 'revealed' THEN 1 ELSE 0 END) AS revealed,
              COALESCE(SUM(clues_used), 0) AS clues_used_total
            FROM puzzle_armory
            """
        ).fetchone()

        puz_cols = [
            dict(r)
            for r in conn.execute(
                """
                SELECT
                  source_collection,
                  COUNT(*) AS total,
                  SUM(CASE WHEN status = 'solved' THEN 1 ELSE 0 END) AS solved
                FROM puzzle_armory
                GROUP BY source_collection
                ORDER BY total DESC
                """
            ).fetchall()
        ]

        pred_row = conn.execute(
            """
            SELECT
              COUNT(*) AS total,
              SUM(CASE WHEN resolved = 0 THEN 1 ELSE 0 END) AS open_count,
              SUM(CASE WHEN resolved = 1 THEN 1 ELSE 0 END) AS resolved_count
            FROM predictions
            """
        ).fetchone()

        # Track 4 Cases
        case_row = conn.execute(
            """
            SELECT
              COUNT(*) AS total,
              SUM(CASE WHEN phase = 'COMPLETED' THEN 1 ELSE 0 END) AS completed,
              SUM(CASE WHEN phase != 'COMPLETED' THEN 1 ELSE 0 END) AS active
            FROM case_sessions
            """
        ).fetchone()

        # Track 5 Written & Spoken Communication
        comm_row = conn.execute(
            """
            SELECT
              COUNT(*) AS total,
              SUM(CASE WHEN phase = 'COMPLETED' THEN 1 ELSE 0 END) AS completed,
              SUM(CASE WHEN phase != 'COMPLETED' THEN 1 ELSE 0 END) AS active
            FROM written_comm_sessions
            """
        ).fetchone()

        # Master Track (master_conundrum_viva)
        mcv_row = None
        try:
            mcv_row = conn.execute(
                """
                SELECT
                  COUNT(*) AS total,
                  SUM(CASE WHEN phase = 'COMPLETED' THEN 1 ELSE 0 END) AS completed,
                  SUM(CASE WHEN phase != 'COMPLETED' THEN 1 ELSE 0 END) AS active
                FROM epistemic_state_ledgers
                """
            ).fetchone()
        except Exception:
            mcv_row = None

        # Cached Study Packs count
        pack_tables = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        study_packs_total = 0
        if "study_packs" in pack_tables:
            sp_row = conn.execute("SELECT COUNT(*) AS cnt FROM study_packs").fetchone()
            study_packs_total = int(sp_row["cnt"] or 0) if sp_row else 0

        # Chronological Answer Attempts for longitudinal performance improvement
        attempt_rows = [
            dict(r)
            for r in conn.execute(
                """
                SELECT
                  attempt_id, session_id, unit_id, track, question_id,
                  is_correct, score, error_category, hints_used, dimension_scores_json, timestamp AS created_at
                FROM answer_attempts
                ORDER BY timestamp ASC
                LIMIT 300
                """
            ).fetchall()
        ]

    mastery = ctx.store.get_mastery_analytics_overview()
    by_track_map: dict[str, dict[str, Any]] = {}
    for r in (mastery.get("by_track") or []):
        raw_t = str(r.get("track") or "")
        norm_t = "puzzle_armory" if raw_t in ("puzzle", "puzzle_armory") else raw_t
        if norm_t not in by_track_map:
            by_track_map[norm_t] = dict(r)
            by_track_map[norm_t]["track"] = norm_t
        else:
            prev = by_track_map[norm_t]
            tot_att = int(prev.get("attempts") or 0) + int(r.get("attempts") or 0)
            tot_cor = int(prev.get("correct") or 0) + int(r.get("correct") or 0)
            prev["attempts"] = tot_att
            prev["correct"] = tot_cor
            prev["accuracy_pct"] = round((tot_cor / max(1, tot_att)) * 100.0, 1)
    if "puzzle_armory" in by_track_map:
        by_track_map["puzzle"] = dict(by_track_map["puzzle_armory"])

    # Build chronological score progression & per-track trend series
    score_progression: list[dict[str, Any]] = []
    track_history: dict[str, list[float]] = {}
    dim_accum: dict[str, list[float]] = {
        "first_principles": [],
        "structural_rigor": [],
        "quantitative_precision": [],
        "adversarial_resilience": [],
        "epistemic_calibration": [],
    }
    rolling_window: list[float] = []

    for idx, ar in enumerate(attempt_rows, start=1):
        raw_tr = str(ar.get("track") or "conundrum_spar")
        tr = "puzzle_armory" if raw_tr in ("puzzle", "puzzle_armory") else raw_tr
        raw_score = float(ar.get("score") or 0.0)
        score_pct = round(raw_score * 100.0 if raw_score <= 1.0 else raw_score, 1)
        rolling_window.append(score_pct)
        if len(rolling_window) > 10:
            rolling_window.pop(0)
        rolling_avg = round(sum(rolling_window) / len(rolling_window), 1)
        track_history.setdefault(tr, []).append(score_pct)
        if tr == "puzzle_armory":
            track_history.setdefault("puzzle", []).append(score_pct)

        try:
            dims = json.loads(ar.get("dimension_scores_json") or "{}")
            if isinstance(dims, dict):
                for dk in dim_accum:
                    if dk in dims and isinstance(dims[dk], (int, float)):
                        val = float(dims[dk])
                        # Normalize 0-20 dimension score to 0-100%
                        dim_accum[dk].append(val * 5.0 if val <= 20.0 else val)
        except Exception:
            pass

        score_progression.append(
            {
                "attempt_index": idx,
                "created_at": ar.get("created_at"),
                "track": tr,
                "unit_id": ar.get("unit_id") or "",
                "question_id": ar.get("question_id") or "",
                "score_pct": score_pct,
                "rolling_avg_pct": rolling_avg,
                "is_correct": bool(ar.get("is_correct")),
                "error_category": ar.get("error_category") or "none",
                "hints_used": int(ar.get("hints_used") or 0),
            }
        )

    def _compute_trend_delta(scores: list[float]) -> float:
        if len(scores) < 2:
            return 0.0
        half = max(1, len(scores) // 2)
        early = sum(scores[:half]) / half
        late = sum(scores[-half:]) / half
        return round(late - early, 1)

    puz_total = int(puz_row["total"] or 0) if puz_row else 0
    puz_solved = int(puz_row["solved"] or 0) if puz_row else 0
    case_total = int(case_row["total"] or 0) if case_row else 0
    case_completed = int(case_row["completed"] or 0) if case_row else 0
    case_active = int(case_row["active"] or 0) if case_row else 0
    comm_total = int(comm_row["total"] or 0) if comm_row else 0
    comm_completed = int(comm_row["completed"] or 0) if comm_row else 0
    comm_active = int(comm_row["active"] or 0) if comm_row else 0

    mcv_total = int(mcv_row["total"] or 0) if mcv_row else 0
    mcv_completed = int(mcv_row["completed"] or 0) if mcv_row else 0

    track_catalog = [
        ("math_drill", "Track 1A · Quantitative & NCERT/Proof Math Drills", track_a_completed, track_a_total),
        ("conundrum_spar", "Track 1B · Socratic Conundrum & Philosophy Sparring", track_b_completed, track_b_total),
        ("puzzle_armory", "Track 3 · Krishna's 1,000-Puzzle Armory", puz_solved, puz_total),
        ("case_engine", "Track 4 · Unconventional Command & Crisis Cases", case_completed, max(8, case_total)),
        ("written_comm", "Track 5 · Masterclass Spoken & Written Simulator", comm_completed, max(10, comm_total)),
        ("master_conundrum_viva", "Master Track · Guiding-Hand Conundrum & Viva Voce Studio", mcv_completed, max(6, mcv_total)),
    ]

    track_summary: list[dict[str, Any]] = []
    for t_key, t_label, done_cnt, tot_cnt in track_catalog:
        m_row = by_track_map.get(t_key, {})
        att = int(m_row.get("attempts") or 0)
        corr = int(m_row.get("correct") or 0)
        acc = round(float(m_row.get("accuracy_pct") or 0.0), 1)
        avg_sc = round(float(m_row.get("avg_score_pct") or 0.0), 1)
        hist = track_history.get(t_key, [])
        track_summary.append(
            {
                "track_key": t_key,
                "track_label": t_label,
                "attempts": att,
                "correct": corr,
                "accuracy_pct": acc,
                "avg_score_pct": avg_sc,
                "completed_items": done_cnt,
                "total_items": tot_cnt,
                "trend_delta_pct": _compute_trend_delta(hist),
                "recent_scores": hist[-12:],
            }
        )

    rubric_dimension_averages = {
        dk: (round(sum(vals) / len(vals), 1) if vals else 0.0)
        for dk, vals in dim_accum.items()
    }

    return {
        "curriculum": {
            "total": cur_total,
            "completed": cur_completed,
            "active": cur_active,
            "unread": cur_unread,
            "track_a_total": track_a_total,
            "track_a_completed": track_a_completed,
            "track_b_total": track_b_total,
            "track_b_completed": track_b_completed,
            "class10_math_total": c10_total,
            "class10_math_completed": c10_completed,
            "class10_math_active": c10_active,
            "cached_study_packs": study_packs_total,
        },
        "sessions": {
            "total": int(sess_row["total"] or 0) if sess_row else 0,
            "completed": int(sess_row["completed"] or 0) if sess_row else 0,
            "active": int(sess_row["active"] or 0) if sess_row else 0,
            "total_turns": int(sess_row["total_turns"] or 0) if sess_row else 0,
        },
        "puzzles": {
            "total": puz_total,
            "solved": puz_solved,
            "revealed": int(puz_row["revealed"] or 0) if puz_row else 0,
            "clues_used_total": int(puz_row["clues_used_total"] or 0) if puz_row else 0,
            "by_collection": puz_cols,
        },
        "cases": {
            "total": case_total,
            "completed": case_completed,
            "active": case_active,
            "catalog_size": 8,
        },
        "written_comm": {
            "total": comm_total,
            "completed": comm_completed,
            "active": comm_active,
            "catalog_size": 10,
        },
        "predictions": {
            "total": int(pred_row["total"] or 0) if pred_row else 0,
            "open": int(pred_row["open_count"] or 0) if pred_row else 0,
            "resolved": int(pred_row["resolved_count"] or 0) if pred_row else 0,
        },
        "mastery": mastery,
        "track_summary": track_summary,
        "score_progression": score_progression[-60:],
        "rubric_dimension_averages": rubric_dimension_averages,
    }


@router.get("/api/analytics/attempts")
async def api_analytics_attempts(
    session_id: str | None = None,
    unit_id: str | None = None,
    track: str | None = None,
    question_id: str | None = None,
    error_category: str | None = None,
    limit: int = 100,
    ctx: StudioContext = Depends(get_ctx),
):
    return {
        "attempts": ctx.store.get_answer_attempts(
            session_id=session_id,
            unit_id=unit_id,
            track=track,
            question_id=question_id,
            error_category=error_category,
            limit=limit,
        )
    }


@router.get("/api/analytics/mastery")
async def api_analytics_mastery(
    unit_id: str | None = None,
    half_life_days: float = 21.0,
    ctx: StudioContext = Depends(get_ctx),
):
    if unit_id:
        return {"unit": ctx.store.compute_unit_mastery(unit_id, half_life_days=half_life_days)}
    return {"domains": ctx.store.compute_domain_mastery(half_life_days=half_life_days)}


@router.get("/api/analytics/weak-spots")
async def api_analytics_weak_spots(
    limit: int = 10,
    min_attempts: int = 1,
    max_mastery: float = 85.0,
    ctx: StudioContext = Depends(get_ctx),
):
    return {
        "weak_spots": ctx.store.get_weak_spots(
            limit=limit,
            min_attempts=min_attempts,
            max_mastery=max_mastery,
        )
    }


@router.get("/api/analytics/errors")
async def api_analytics_errors(
    track: str | None = None,
    unit_id: str | None = None,
    limit: int = 20,
    ctx: StudioContext = Depends(get_ctx),
):
    return {
        "errors": ctx.store.get_error_taxonomy_breakdown(
            track=track,
            unit_id=unit_id,
            limit=limit,
        )
    }
