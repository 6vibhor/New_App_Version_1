"""Idempotent ON CONFLICT DO UPDATE importer for curriculum Excel workbooks, domain-aware Track 1 classifier, and Class 10 NCERT CBSE Math seeder."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Literal

import openpyxl

from backend.class10_ncert_curriculum import CLASS_10_NCERT_MATH_UNITS
from backend.config import settings
from backend.nemotron_control_plane.storage import ADDITIVE_DDL, utc_now_iso

_STRICT_SPARRING_UNIT_PREFIXES: tuple[str, ...] = (
    "PHIL-",
    "PSYC-",
    "NEGO-",
    "POWR-",
    "GEOP-",
    "CLAW-",
    "HIST-",
    "PECO-",
)

_STRICT_SPARRING_DOMAINS: frozenset[str] = frozenset(
    {
        "philosophy",
        "political philosophy",
        "psychology & human behavior",
        "negotiation & strategic communication",
        "organizational & practical power dynamics",
        "comparative politics & geopolitics",
        "comparative politics & geo",
        "corporate & securities law",
        "history, civilizational & strategic studies",
        "political economy & institutions",
    }
)

_STRICT_MATH_UNIT_PREFIXES: tuple[str, ...] = (
    "MATH-",
    "STAT-",
)

_STRICT_MATH_DOMAINS: frozenset[str] = frozenset(
    {
        "mathematics & quantitative prerequisites",
        "mathematics",
        "class 10 ncert cbse mathematics",
    }
)


def classify_unit_track(unit_row: dict[str, Any]) -> Literal["math_drill", "conundrum_spar"]:
    """Route a curriculum unit deterministically to Track A (math_drill) or Track B (conundrum_spar).

    Enforces hard domain boundaries:
    - Philosophy & Humanities/Law/Politics/Psychology/Negotiation units are NEVER math_drill.
    - Mathematics & Quantitative Prerequisites units (MATH-*) are ALWAYS math_drill (never sparring).
    """
    unit_id = str(unit_row.get("unit_id") or "").strip().upper()
    domain = str(unit_row.get("domain") or unit_row.get("domain_l1") or "").strip().lower()
    unit_kind = str(unit_row.get("unit_kind") or "").strip().lower()

    if unit_kind == "nalanda_conundrum":
        return "conundrum_spar"

    # 1. Hard Domain / Prefix Guard: Philosophy & Humanities never have Math Drills
    if unit_id.startswith(_STRICT_SPARRING_UNIT_PREFIXES) or domain in _STRICT_SPARRING_DOMAINS:
        return "conundrum_spar"

    # 2. Hard Domain / Prefix Guard: Mathematics units are always Math Drills (never Sparring)
    if unit_id.startswith(_STRICT_MATH_UNIT_PREFIXES) or domain in _STRICT_MATH_DOMAINS:
        return "math_drill"

    # 3. Hybrid quantitative domains (Economics, Finance, Game Theory, Accounting): check offline flag & knowledge type
    offline_raw = unit_row.get("offline_math_flag")
    if offline_raw is None:
        offline_raw = unit_row.get("Offline Self-Study Flag")
    if isinstance(offline_raw, bool):
        offline_flag = 1 if offline_raw else 0
    elif isinstance(offline_raw, (int, float)):
        offline_flag = 1 if int(offline_raw) == 1 else 0
    else:
        raw_s = str(offline_raw or "").strip().lower()
        offline_flag = 1 if (raw_s in ("1", "true", "yes") or raw_s.startswith("yes")) else 0

    knowledge_type = str(unit_row.get("knowledge_type") or "").strip().lower()
    competing_povs = str(unit_row.get("competing_povs") or "").lower()

    if (
        offline_flag == 1
        or knowledge_type == "procedural"
        or "consensus formal result" in competing_povs
    ):
        return "math_drill"
    return "conundrum_spar"


def _existing_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return {r[1] for r in rows}


def ensure_class10_and_track_integrity(conn: sqlite3.Connection) -> int:
    """Idempotently seed the 14 NCERT CBSE Class 10 Mathematics units (MATH-C10-01..14) and repair misclassified flags."""
    cols = _existing_columns(conn, "curriculum_units")
    if not cols:
        return 0

    now = utc_now_iso()
    upserted = 0

    # Check if curriculum_units already has non-C10 units so we only seed C10 when curriculum table is active
    total_existing = int(conn.execute("SELECT COUNT(*) FROM curriculum_units").fetchone()[0] or 0)
    c10_existing = int(
        conn.execute("SELECT COUNT(*) FROM curriculum_units WHERE unit_id LIKE 'MATH-C10-%'").fetchone()[0] or 0
    )

    # Seed the 14 Class 10 NCERT CBSE Mathematics prerequisite units whenever the curriculum table is populated
    # (or when explicitly called during workbook import)
    if total_existing > 0 and c10_existing < len(CLASS_10_NCERT_MATH_UNITS):
        for idx, u in enumerate(CLASS_10_NCERT_MATH_UNITS, start=1):
            curation_payload = {
                "purpose_link": u["purpose_link"],
                "competency_benchmark": u["competency_benchmark"],
                "reading_range": u["exact_reading_range"],
                "primary_resource_title": u["primary_resource_title"],
                "verified_url": u["verified_url"],
                "canonical_book_fallback": u["canonical_book_fallback"],
                "prerequisites": u["prerequisites"],
                "subdomain_l2": u["subdomain_l2"],
                "topic_l3": u["topic_l3"],
                "subtopic_l4": u["subtopic_l4"],
            }
            if "unit_kind" in cols:
                conn.execute(
                    """
                    INSERT INTO curriculum_units (
                      unit_id, unit_kind, source_workbook, seq_order, phase, wave,
                      study_arc, pillar, domain, title, target_mastery_tier,
                      knowledge_type, offline_math_flag, prereq_unit_ids_json,
                      competing_povs, curation_payload_json, status, updated_at
                    ) VALUES (?, 'curriculum', 'Master_10Year_Interdisciplinary_Curriculum_v2_CFA_Resources.xlsx', ?, 1, 0, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?, 'unread', ?)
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
                        json.dumps(
                            [p.strip() for p in u["prerequisites"].split(",") if p.strip().startswith("MATH-")],
                            ensure_ascii=False,
                        ),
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
                        u["phase"],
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
            upserted += 1

    # Repair offline_math_flag on existing PHIL-* / Humanities units (set to 0) and MATH-* units (set to 1)
    if "offline_math_flag" in cols:
        dom_col = "domain" if "domain" in cols else ("domain_l1" if "domain_l1" in cols else "unit_id")
        conn.execute(
            f"""
            UPDATE curriculum_units
            SET offline_math_flag = 0
            WHERE unit_id LIKE 'PHIL-%'
               OR unit_id LIKE 'PSYC-%'
               OR unit_id LIKE 'NEGO-%'
               OR unit_id LIKE 'POWR-%'
               OR unit_id LIKE 'GEOP-%'
               OR unit_id LIKE 'CLAW-%'
               OR unit_id LIKE 'HIST-%'
               OR unit_id LIKE 'PECO-%'
               OR LOWER({dom_col}) IN (
                 'philosophy',
                 'political philosophy',
                 'psychology & human behavior',
                 'negotiation & strategic communication',
                 'organizational & practical power dynamics',
                 'comparative politics & geopolitics',
                 'comparative politics & geo',
                 'corporate & securities law',
                 'history, civilizational & strategic studies',
                 'political economy & institutions'
               )
            """
        )
        conn.execute(
            f"""
            UPDATE curriculum_units
            SET offline_math_flag = 1
            WHERE unit_id LIKE 'MATH-%'
               OR LOWER({dom_col}) = 'mathematics & quantitative prerequisites'
            """
        )

    return upserted


def import_workbook(sqlite_path: Path, xlsx_path: Path) -> int:
    """Import Master Sequence / Nalanda / GitHub Resources workbook idempotently."""
    if not xlsx_path.exists():
        return 0
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    try:
        sheet_name = "Master Sequence" if "Master Sequence" in wb.sheetnames else wb.sheetnames[0]
        ws = wb[sheet_name]
        rows_iter = ws.iter_rows(values_only=True)
        headers: list[str] = []
        for _ in range(10):
            cand = [str(h or "").strip() for h in next(rows_iter, [])]
            if not cand and not any(cand):
                continue
            low_set = {c.lower() for c in cand if c}
            if any(k in low_set for k in ("unit_id", "unit id", "id", "title", "conundrum")):
                headers = cand
                break
        if not headers:
            return 0

        col_idx = {h.lower(): i for i, h in enumerate(headers)}

        def _get(row: tuple[Any, ...], *names: str, default: str = "") -> str:
            for n in names:
                idx = col_idx.get(n.lower())
                if idx is not None and idx < len(row) and row[idx] is not None:
                    return str(row[idx]).strip()
            return default

        conn = sqlite3.connect(str(sqlite_path), check_same_thread=False)
        conn.execute("PRAGMA busy_timeout=10000")
        conn.executescript(ADDITIVE_DDL)
        cols = _existing_columns(conn, "curriculum_units")
        now = utc_now_iso()
        imported = 0

        try:
            conn.execute("BEGIN IMMEDIATE")
            for seq_i, r in enumerate(rows_iter, start=1):
                unit_id = _get(r, "unit_id", "unit id", "id")
                if not unit_id:
                    continue
                title = _get(r, "unit_title_l5", "sub-subtopic / study unit (l5)", "title", "unit title", "conundrum", default=unit_id)
                domain = _get(r, "domain_l1", "domain (l1)", "domain", default="General")
                phase_raw = _get(r, "phase", default="1")
                phase_int = int("".join(ch for ch in phase_raw if ch.isdigit()) or "1")
                study_arc = _get(r, "study_arc", "study arc")
                pillar = _get(r, "pillar")
                competing = _get(r, "competing_povs", "competing povs", "competing povs / multiple angles")
                kind = "nalanda_conundrum" if "nalanda" in xlsx_path.name.lower() else "curriculum"
                curation_payload = {
                    k: v
                    for k, v in (
                        ("purpose_link", _get(r, "purpose_link", "purpose link", "purpose / integration link")),
                        ("competency_benchmark", _get(r, "competency_benchmark", "competency benchmark")),
                        ("reading_range", _get(r, "reading_range", "reading range", "exact reading range", "exact reading range (sec / ch / lecture)")),
                        ("primary_resource_title", _get(r, "primary_resource_title", "primary resource title", "primary open-source resource")),
                        ("verified_url", _get(r, "verified_url", "verified url")),
                        ("canonical_book_fallback", _get(r, "canonical_book_fallback", "canonical book fallback")),
                    )
                    if v
                }
                offline_raw_str = _get(r, "offline_math_flag", "offline self-study flag").lower()
                temp_row = {
                    "unit_id": unit_id,
                    "unit_kind": kind,
                    "domain": domain,
                    "offline_math_flag": 1 if (offline_raw_str in ("1", "true", "yes") or offline_raw_str.startswith("yes")) else 0,
                    "knowledge_type": _get(r, "knowledge_type", "knowledge type"),
                    "competing_povs": competing,
                }
                effective_track = classify_unit_track(temp_row)
                effective_offline_flag = 1 if effective_track == "math_drill" else 0

                if "unit_kind" in cols:
                    conn.execute(
                        """
                        INSERT INTO curriculum_units (
                          unit_id, unit_kind, source_workbook, seq_order, phase, wave,
                          study_arc, pillar, domain, title, target_mastery_tier,
                          knowledge_type, offline_math_flag, prereq_unit_ids_json,
                          competing_povs, curation_payload_json, status, updated_at
                        ) VALUES (?, ?, ?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, '[]', ?, ?, 'unread', ?)
                        ON CONFLICT(unit_id) DO UPDATE SET
                          unit_kind = excluded.unit_kind,
                          title = excluded.title,
                          domain = excluded.domain,
                          offline_math_flag = excluded.offline_math_flag,
                          competing_povs = excluded.competing_povs,
                          curation_payload_json = excluded.curation_payload_json,
                          updated_at = excluded.updated_at
                        """,
                        (
                            unit_id,
                            kind,
                            xlsx_path.name,
                            seq_i,
                            phase_int,
                            study_arc,
                            pillar,
                            domain,
                            title,
                            _get(r, "mastery_tier", "target_mastery_tier", "mastery tier"),
                            _get(r, "knowledge_type", "knowledge type"),
                            effective_offline_flag,
                            competing,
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
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'NOT_STARTED')
                        ON CONFLICT(unit_id) DO UPDATE SET
                          unit_title_l5 = excluded.unit_title_l5,
                          domain_l1 = excluded.domain_l1,
                          purpose_link = excluded.purpose_link,
                          mastery_tier = excluded.mastery_tier,
                          knowledge_type = excluded.knowledge_type,
                          offline_math_flag = excluded.offline_math_flag,
                          competency_benchmark = excluded.competency_benchmark,
                          primary_resource_title = excluded.primary_resource_title,
                          verified_url = excluded.verified_url,
                          exact_reading_range = excluded.exact_reading_range,
                          canonical_book_fallback = excluded.canonical_book_fallback,
                          competing_povs = excluded.competing_povs
                        """,
                        (
                            unit_id,
                            seq_i,
                            str(phase_int),
                            study_arc,
                            pillar,
                            domain,
                            _get(r, "subdomain_l2", "subdomain (l2)", default="General"),
                            _get(r, "topic_l3", "topic (l3)", default=title),
                            _get(r, "subtopic_l4", "subtopic (l4)", default=title),
                            title,
                            curation_payload.get("purpose_link", ""),
                            _get(r, "mastery_tier", "target_mastery_tier", "mastery tier"),
                            _get(r, "knowledge_type", "knowledge type"),
                            _get(r, "study_mode", "study mode"),
                            str(effective_offline_flag),
                            _get(r, "prerequisites"),
                            curation_payload.get("competency_benchmark", ""),
                            curation_payload.get("primary_resource_title", ""),
                            curation_payload.get("verified_url", ""),
                            curation_payload.get("reading_range", ""),
                            _get(r, "llm_readability", "llm readability"),
                            curation_payload.get("canonical_book_fallback", ""),
                            competing,
                        ),
                    )
                imported += 1

            ensure_class10_and_track_integrity(conn)
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()
        return imported
    finally:
        wb.close()


def import_all_workbooks(sqlite_path: Path | None = None, search_dirs: list[Path] | None = None) -> dict[str, int]:
    db_p = Path(sqlite_path or settings.expanded_sqlite_path())
    repo_root = Path(__file__).resolve().parent.parent
    dirs = search_dirs or [repo_root / "data_imports", repo_root / "Execution"]
    counts: dict[str, int] = {}
    for d in dirs:
        if not d.exists():
            continue
        for xlsx in d.glob("*.xlsx"):
            if xlsx.name.startswith("~$") or xlsx.name == "Models.xlsx":
                continue
            counts[xlsx.name] = import_workbook(db_p, xlsx)
    return counts


if __name__ == "__main__":
    import pprint

    pprint.pprint(import_all_workbooks())
