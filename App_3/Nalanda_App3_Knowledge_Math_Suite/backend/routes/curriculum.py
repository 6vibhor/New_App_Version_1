"""Curriculum progression, cached Knowledge Pack session lookup, Class 10 NCERT Math seeding, and random conundrum generator routes."""

from __future__ import annotations

from pathlib import Path
import random
import sqlite3
from typing import Any

from fastapi import APIRouter, Depends

from backend.import_curriculum import ensure_class10_and_track_integrity
from backend.nemotron_control_plane.nim_proxy import parse_llm_json, strip_think_tags
from backend.routes.deps import StudioContext, get_ctx, normalize_curriculum_row

router = APIRouter()

_RANDOM_CONUNDRUM_POOL = [
    {
        "title": "Is 'Mahatma' Gandhi truly Mahatma?",
        "prompt": "Evaluate whether historical leaders like Mahatma Gandhi should be judged by the moral standards of their own era, the net political freedom they enabled, or an invariant ethical standard—and build a general framework for judging flawed moral icons.",
        "angle": "Moral Philosophy · Political Judgment · Historical Causality",
    },
    {
        "title": "When should you buy gold?",
        "prompt": "People buy gold when they want it, when they feel they need a hedge, or when the price dips. Build a first-principles decision framework separating consumption, insurance, and speculation—without relying on folk wisdom or price-chart hindsight.",
        "angle": "Personal Finance · Opportunity Cost · Monetary Regimes",
    },
    {
        "title": "Does specialization make you fragile?",
        "prompt": "Modern society rewards hyper-specialization, yet rapid AI and market shifts can obsolete narrow expertise overnight. When does deep specialization create durable leverage versus catastrophic fragility?",
        "angle": "Career Strategy · Antifragility · Epistemology",
    },
    {
        "title": "Should cities ban private cars in historic cores?",
        "prompt": "Banning private cars improves air quality and pedestrian life, yet risks hurting small merchants, elderly access, and peripheral congestion. Build an incentive-compatible urban mobility framework.",
        "angle": "Urban Economics · Incentives · Second-Order Effects",
    },
    {
        "title": "When is tradition rational?",
        "prompt": "We inherit countless daily habits—marriage norms, savings rules, diet customs, deference to elders—without ever deriving them from first principles. Build a framework to distinguish Chesterton's Fence wisdom from dead path-dependence.",
        "angle": "Everyday Epistemology · Evolutionary Game Theory · Culture",
    },
    {
        "title": "Should an AI tutor ever give the answer directly?",
        "prompt": "Pure Socratic questioning builds deep reasoning but can frustrate learners under time pressure; direct answers speed up delivery but breed illusion of competence. Where is the exact boundary?",
        "angle": "Pedagogy · Cognitive Load · Incentive Design",
    },
]


def _attach_pack_and_session_status(conn: sqlite3.Connection, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Enrich curriculum units with has_study_pack and cached_session_id so Track 1 re-opens saved packs immediately."""
    if not rows:
        return rows
    pack_units: set[str] = set()
    session_by_unit: dict[str, str] = {}
    try:
        for (uid,) in conn.execute("SELECT unit_id FROM study_packs WHERE LENGTH(TRIM(manual_md)) > 200").fetchall():
            if uid:
                pack_units.add(str(uid))
    except Exception:
        pass

    try:
        sess_rows = conn.execute(
            """
            SELECT session_id, unit_id, brief_path, state
            FROM sessions
            WHERE unit_id IS NOT NULL AND state IN ('active', 'completed', 'phase_gating', 'grading')
            ORDER BY updated_at DESC
            """
        ).fetchall()
        for sr in sess_rows:
            uid = str(sr["unit_id"] or "")
            if not uid or uid in session_by_unit:
                continue
            bp = str(sr["brief_path"] or "")
            if bp and Path(bp).is_file():
                session_by_unit[uid] = str(sr["session_id"])
    except Exception:
        pass

    for r in rows:
        uid = str(r.get("unit_id") or "")
        cached_sid = session_by_unit.get(uid)
        r["has_study_pack"] = bool(uid in pack_units or cached_sid)
        r["cached_session_id"] = cached_sid
    return rows


@router.get("/api/curriculum/next")
async def api_curriculum_next(
    kind: str = "all",
    domain: str = "",
    limit: int = 20,
    ctx: StudioContext = Depends(get_ctx),
):
    with ctx.store.read_conn() as conn:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(curriculum_units)").fetchall()}
        if "unit_kind" in cols:
            sql = "SELECT * FROM curriculum_units WHERE status = 'unread'"
            params: list[Any] = []
            if kind == "curriculum":
                sql += " AND unit_kind = 'curriculum'"
            elif kind == "nalanda":
                sql += " AND unit_kind = 'nalanda_conundrum'"
            if domain:
                sql += " AND domain = ?"
                params.append(domain)
            sql += " ORDER BY seq_order ASC LIMIT ?"
            params.append(min(200, max(1, limit)))
        else:
            sql = "SELECT * FROM curriculum_units WHERE study_status = 'NOT_STARTED'"
            params = []
            if domain:
                sql += " AND domain_l1 = ?"
                params.append(domain)
            sql += " ORDER BY seq_num ASC LIMIT ?"
            params.append(min(200, max(1, limit)))
        rows = [normalize_curriculum_row(dict(r)) for r in conn.execute(sql, params).fetchall()]
        rows = _attach_pack_and_session_status(conn, rows)
    return {"units": rows, "count": len(rows)}


@router.get("/api/curriculum/sequence")
async def api_curriculum_sequence(
    limit: int = 1200,
    ctx: StudioContext = Depends(get_ctx),
):
    """Return full linear curriculum sequence (completed, active, unread) in Excel seq_order."""
    with ctx.store.read_conn() as conn:
        cnt_row = conn.execute("SELECT COUNT(*) FROM curriculum_units").fetchone()
        is_empty = not cnt_row or int(cnt_row[0] or 0) == 0
    if is_empty:
        await api_seed_class10_curriculum(ctx)
    with ctx.store.read_conn() as conn:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(curriculum_units)").fetchall()}
        order_col = "seq_order" if "unit_kind" in cols else "seq_num"
        # Ensure Class 10 units (MATH-C10-01..14) sort first at the start of Phase 1
        rows = [
            normalize_curriculum_row(dict(r))
            for r in conn.execute(
                f"SELECT * FROM curriculum_units ORDER BY CASE WHEN unit_id LIKE 'MATH-C10-%' THEN 0 ELSE 1 END ASC, {order_col} ASC LIMIT ?",
                (min(2000, max(1, limit)),),
            ).fetchall()
        ]
        rows = _attach_pack_and_session_status(conn, rows)
    return {"units": rows, "count": len(rows)}


@router.post("/api/curriculum/seed-class10")
async def api_seed_class10_curriculum(ctx: StudioContext = Depends(get_ctx)):
    """Explicitly seed or refresh the 14 NCERT CBSE Class 10 Mathematics prerequisite chapters."""
    from backend.class10_ncert_curriculum import CLASS_10_NCERT_MATH_UNITS
    from backend.nemotron_control_plane.storage import utc_now_iso
    import json

    def _op(conn: sqlite3.Connection) -> int:
        # Force seed even if table was empty
        cols = {r[1] for r in conn.execute("PRAGMA table_info(curriculum_units)").fetchall()}
        now = utc_now_iso()
        cnt = 0
        for idx, u in enumerate(CLASS_10_NCERT_MATH_UNITS, start=1):
            curation_payload = {
                "purpose_link": u["purpose_link"],
                "competency_benchmark": u["competency_benchmark"],
                "reading_range": u["exact_reading_range"],
                "primary_resource_title": u["primary_resource_title"],
                "verified_url": u["verified_url"],
                "canonical_book_fallback": u["canonical_book_fallback"],
                "prerequisites": u["prerequisites"],
            }
            if "unit_kind" in cols:
                conn.execute(
                    """
                    INSERT INTO curriculum_units (
                      unit_id, unit_kind, source_workbook, seq_order, phase, wave,
                      study_arc, pillar, domain, title, target_mastery_tier,
                      knowledge_type, offline_math_flag, prereq_unit_ids_json,
                      competing_povs, curation_payload_json, status, updated_at
                    ) VALUES (?, 'curriculum', 'Master_10Year_Interdisciplinary_Curriculum_v2_CFA_Resources.xlsx', ?, 1, 0, ?, ?, ?, ?, ?, ?, 1, '[]', ?, ?, 'unread', ?)
                    ON CONFLICT(unit_id) DO UPDATE SET
                      title = excluded.title,
                      domain = excluded.domain,
                      study_arc = excluded.study_arc,
                      offline_math_flag = 1,
                      curation_payload_json = excluded.curation_payload_json,
                      updated_at = excluded.updated_at
                    """,
                    (
                        u["unit_id"],
                        idx,
                        u["study_arc"],
                        u["pillar"],
                        u["domain_l1"],
                        u["unit_title_l5"],
                        u["mastery_tier"],
                        u["knowledge_type"],
                        u["competing_povs"],
                        json.dumps(curation_payload, ensure_ascii=False),
                        now,
                    ),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO curriculum_units (
                      unit_id, seq_num, phase, study_arc, pillar, domain_l1,
                      subdomain_l2, topic_l3, subtopic_l4, unit_title_l5,
                      purpose_link, mastery_tier, knowledge_type, study_mode,
                      offline_math_flag, prerequisites, competency_benchmark,
                      primary_resource_title, verified_url, exact_reading_range,
                      llm_readability, canonical_book_fallback, competing_povs, study_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '1', ?, ?, ?, ?, ?, 'HIGH', ?, ?, 'NOT_STARTED')
                    ON CONFLICT(unit_id) DO UPDATE SET
                      unit_title_l5 = excluded.unit_title_l5,
                      domain_l1 = excluded.domain_l1,
                      study_arc = excluded.study_arc,
                      offline_math_flag = '1',
                      competing_povs = excluded.competing_povs
                    """,
                    (
                        u["unit_id"],
                        idx,
                        str(u["phase"]),
                        u["study_arc"],
                        u["pillar"],
                        u["domain_l1"],
                        u["subdomain_l2"],
                        u["topic_l3"],
                        u["subtopic_l4"],
                        u["unit_title_l5"],
                        u.get("purpose_link", ""),
                        u.get("mastery_tier", ""),
                        u.get("knowledge_type", ""),
                        u.get("study_mode", "offline_drill"),
                        u.get("prerequisites", ""),
                        u.get("competency_benchmark", ""),
                        u.get("primary_resource_title", ""),
                        u.get("verified_url", ""),
                        u.get("exact_reading_range", ""),
                        u.get("canonical_book_fallback", ""),
                        u["competing_povs"],
                    ),
                )
            cnt += 1
        ensure_class10_and_track_integrity(conn)
        return cnt

    seeded = await ctx.store.write_queue.write(_op)
    return {"status": "ok", "seeded_units": seeded}


@router.post("/api/conundrum/random")
async def api_random_conundrum(ctx: StudioContext = Depends(get_ctx)):
    """Generate a fresh broad/everyday framework-building conundrum via Lightning 30B (with curated fallback)."""
    prompt = (
        "Generate ONE sharp, thought-provoking everyday or cross-disciplinary framework-building conundrum "
        "(not tied to a single narrow academic textbook—something like judging historical icons, when to buy gold, "
        "rationality of inherited traditions, housing vs renting, or AI vs human judgment). "
        'Return STRICT JSON: {"title": "<short 5-10 word title>", "prompt": "<2-3 sentence open conundrum demanding a first-principles framework>", "angle": "<3 short cross-disciplinary lenses separated by ·>"}'
    )
    try:
        resp = await ctx.router.dispatch_chat(
            task_type="intake_classify",
            messages=[{"role": "user", "content": prompt}],
            priority=1,
            temperature=0.85,
            max_tokens=300,
            enable_thinking=False,
        )
        raw = strip_think_tags(resp["choices"][0]["message"]["content"])
        parsed = parse_llm_json(raw)
        if isinstance(parsed, dict) and str(parsed.get("prompt") or "").strip():
            return {
                "title": str(parsed.get("title") or "Everyday Conundrum").strip(),
                "prompt": str(parsed["prompt"]).strip(),
                "angle": str(parsed.get("angle") or "First Principles · Incentives · Trade-Offs").strip(),
            }
    except Exception:
        pass
    return random.choice(_RANDOM_CONUNDRUM_POOL)
