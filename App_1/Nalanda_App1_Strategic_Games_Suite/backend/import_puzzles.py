"""Idempotent ON CONFLICT DO UPDATE importer for Track C Puzzle Armory Excel workbooks."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any

import openpyxl

from backend.config import settings
from backend.nemotron_control_plane.storage import ADDITIVE_DDL

DEFAULT_WORKBOOKS_DIR = (
    Path(__file__).resolve().parent.parent / "Execution" / "extracted_websites"
)

_IMAGES_SPLIT_RE = re.compile(r"(?i)/images/")


def normalize_image_paths(raw: Any) -> list[str]:
    """Normalize newline-separated workbook image paths to relative paths under images/."""
    if raw is None:
        return []
    text = str(raw).strip()
    if not text or text.lower() in {"(no image)", "none", "nan"}:
        return []

    out: list[str] = []
    seen: set[str] = set()
    for line in re.split(r"[\r\n]+", text):
        item = line.strip().replace("\\", "/")
        if not item or item.lower() in {"(no image)", "none", "nan"}:
            continue
        parts = _IMAGES_SPLIT_RE.split(item, maxsplit=1)
        if len(parts) == 2:
            rel = parts[1].lstrip("/")
        elif item.lower().startswith("images/"):
            rel = item[7:].lstrip("/")
        else:
            rel = item.lstrip("/")
        if rel and rel not in seen:
            seen.add(rel)
            out.append(rel)
    return out


def _clean_str(val: Any) -> str:
    if val is None:
        return ""
    s = str(val).strip()
    return "" if s.lower() == "nan" else s


def _normalize_row(workbook_name: str, row_dict: dict[str, Any], seq: int) -> dict[str, Any] | None:
    """Map a row from one of the 5 known puzzle workbooks into the canonical puzzle_armory schema."""
    name = workbook_name.lower()

    if "ibm_ponder_this" in name:
        idx = _clean_str(row_dict.get("Index")) or str(seq)
        title = _clean_str(row_dict.get("Title"))
        challenge = _clean_str(row_dict.get("Challenge_Text"))
        if not title and not challenge:
            return None
        return {
            "puzzle_id": f"ibm_{idx}",
            "source_collection": "IBM Ponder This",
            "title": title or f"IBM Ponder This #{idx}",
            "published_date": _clean_str(row_dict.get("Published_Date")) or _clean_str(row_dict.get("Month_Year")),
            "url": _clean_str(row_dict.get("URL")),
            "topics": _clean_str(row_dict.get("Topics")) or "IBM Ponder This",
            "challenge_text": challenge or title,
            "challenge_images_json": json.dumps(normalize_image_paths(row_dict.get("Challenge_Image_Files"))),
            "solution_text": _clean_str(row_dict.get("Solution_Text")),
            "solution_images_json": json.dumps(normalize_image_paths(row_dict.get("Solution_Image_Files"))),
        }

    if "jane_street" in name:
        idx = _clean_str(row_dict.get("Index")) or str(seq)
        title = _clean_str(row_dict.get("Title"))
        challenge = _clean_str(row_dict.get("Puzzle_Statement"))
        if not title and not challenge:
            return None
        return {
            "puzzle_id": f"janestreet_{idx}",
            "source_collection": "Jane Street",
            "title": title or f"Jane Street Puzzle #{idx}",
            "published_date": _clean_str(row_dict.get("Month_Year")),
            "url": _clean_str(row_dict.get("Puzzle_URL")),
            "topics": "Jane Street",
            "challenge_text": challenge or title,
            "challenge_images_json": json.dumps(normalize_image_paths(row_dict.get("Puzzle_Image_Files"))),
            "solution_text": _clean_str(row_dict.get("Solution_Text")),
            "solution_images_json": json.dumps(normalize_image_paths(row_dict.get("Solution_Image_Files"))),
        }

    if "project_euler" in name:
        pid = _clean_str(row_dict.get("Problem_ID")) or str(seq)
        title = _clean_str(row_dict.get("Title"))
        challenge = _clean_str(row_dict.get("Problem_Statement"))
        if not title and not challenge:
            return None
        solved_by = _clean_str(row_dict.get("Solved_By"))
        topics = f"Project Euler (Solved by {solved_by})" if solved_by else "Project Euler"
        return {
            "puzzle_id": f"pe_{pid}",
            "source_collection": "Project Euler",
            "title": title or f"Project Euler #{pid}",
            "published_date": "",
            "url": _clean_str(row_dict.get("Problem_URL")),
            "topics": topics,
            "challenge_text": challenge or title,
            "challenge_images_json": json.dumps(normalize_image_paths(row_dict.get("Diagram_Image_Files"))),
            "solution_text": "",
            "solution_images_json": "[]",
        }

    if "quanta" in name:
        idx = _clean_str(row_dict.get("Index")) or str(seq)
        title = _clean_str(row_dict.get("Title"))
        challenge = _clean_str(row_dict.get("Article_And_Puzzle_Text"))
        if not title and not challenge:
            return None
        return {
            "puzzle_id": f"quanta_{idx}",
            "source_collection": "Quanta",
            "title": title or f"Quanta Insights #{idx}",
            "published_date": _clean_str(row_dict.get("Published_Date")),
            "url": _clean_str(row_dict.get("URL")),
            "topics": "Quanta Insights",
            "challenge_text": challenge or title,
            "challenge_images_json": json.dumps(normalize_image_paths(row_dict.get("Diagram_Image_Files"))),
            "solution_text": "",
            "solution_images_json": "[]",
        }

    if "fiddler" in name:
        idx = _clean_str(row_dict.get("Index")) or str(seq)
        title = _clean_str(row_dict.get("Title"))
        fiddler_main = _clean_str(row_dict.get("This_Weeks_Fiddler"))
        extra_credit = _clean_str(row_dict.get("This_Weeks_Extra_Credit"))
        parts = [p for p in (fiddler_main, f"### Extra Credit\n{extra_credit}" if extra_credit else "") if p]
        challenge = "\n\n".join(parts)
        if not title and not challenge:
            return None

        sol_main = _clean_str(row_dict.get("Last_Weeks_Fiddler_Solution"))
        sol_extra = _clean_str(row_dict.get("Last_Weeks_Extra_Credit_Solution"))
        sol_parts = [p for p in (sol_main, f"### Extra Credit Solution\n{sol_extra}" if sol_extra else "") if p]
        return {
            "puzzle_id": f"fiddler_{idx}",
            "source_collection": "Fiddler",
            "title": title or f"The Fiddler #{idx}",
            "published_date": _clean_str(row_dict.get("Published_Date")),
            "url": _clean_str(row_dict.get("URL")),
            "topics": "The Fiddler on the Proof",
            "challenge_text": challenge or title,
            "challenge_images_json": json.dumps(normalize_image_paths(row_dict.get("Puzzle_Image_Files"))),
            "solution_text": "\n\n".join(sol_parts),
            "solution_images_json": json.dumps(normalize_image_paths(row_dict.get("Solution_Image_Files"))),
        }

    return None


def import_puzzle_workbook(conn: sqlite3.Connection, xlsx_path: Path) -> int:
    """Import a single puzzle Excel workbook idempotently into puzzle_armory."""
    if not xlsx_path.exists():
        return 0
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    try:
        ws = wb.active
        if ws is None:
            return 0
        rows_iter = ws.iter_rows(values_only=True)
        headers = [str(h or "").strip() for h in next(rows_iter, [])]
        if not headers:
            return 0

        raw_rows = list(rows_iter)
        normalized_recs: list[dict[str, Any]] = []
        fiddler_raw_sols: list[tuple[str, str]] = []
        for seq, raw_row in enumerate(raw_rows, start=1):
            row_dict = {
                headers[i]: raw_row[i] if i < len(raw_row) else None
                for i in range(len(headers))
            }
            rec = _normalize_row(xlsx_path.name, row_dict, seq)
            if not rec:
                continue
            if rec["source_collection"] == "Fiddler":
                fiddler_raw_sols.append((rec["solution_text"], rec["solution_images_json"]))
            normalized_recs.append(rec)

        # Fix Fiddler off-by-one: Last_Weeks_Fiddler_Solution on row i belongs to puzzle on row i-1
        if normalized_recs and normalized_recs[0]["source_collection"] == "Fiddler":
            for i in range(len(normalized_recs)):
                if i + 1 < len(fiddler_raw_sols):
                    normalized_recs[i]["solution_text"] = fiddler_raw_sols[i + 1][0]
                    normalized_recs[i]["solution_images_json"] = fiddler_raw_sols[i + 1][1]
                else:
                    normalized_recs[i]["solution_text"] = ""
                    normalized_recs[i]["solution_images_json"] = "[]"

        imported = 0
        for rec in normalized_recs:
            conn.execute(
                """
                INSERT INTO puzzle_armory (
                  puzzle_id, source_collection, title, published_date, url, topics,
                  challenge_text, challenge_images_json, solution_text, solution_images_json,
                  status, clues_used, attempts, solved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'unsolved', 0, 0, NULL)
                ON CONFLICT(puzzle_id) DO UPDATE SET
                  source_collection = excluded.source_collection,
                  title = excluded.title,
                  published_date = excluded.published_date,
                  url = excluded.url,
                  topics = excluded.topics,
                  challenge_text = excluded.challenge_text,
                  challenge_images_json = excluded.challenge_images_json,
                  solution_text = excluded.solution_text,
                  solution_images_json = excluded.solution_images_json,
                  clean_challenge_md = CASE WHEN puzzle_armory.challenge_text != excluded.challenge_text THEN NULL ELSE puzzle_armory.clean_challenge_md END,
                  clean_solution_md = CASE WHEN IFNULL(puzzle_armory.solution_text, '') != IFNULL(excluded.solution_text, '') THEN NULL ELSE puzzle_armory.clean_solution_md END
                """,
                (
                    rec["puzzle_id"],
                    rec["source_collection"],
                    rec["title"],
                    rec["published_date"],
                    rec["url"],
                    rec["topics"],
                    rec["challenge_text"],
                    rec["challenge_images_json"],
                    rec["solution_text"],
                    rec["solution_images_json"],
                ),
            )
            imported += 1
        return imported
    finally:
        wb.close()


def import_all_puzzles(
    sqlite_path: Path | None = None,
    workbooks_dir: Path | None = None,
) -> dict[str, int]:
    """Import all 5 puzzle workbooks into SQLite idempotently with zero LanceDB writes."""
    db_path = sqlite_path or settings.expanded_sqlite_path()
    wb_dir = workbooks_dir or DEFAULT_WORKBOOKS_DIR
    workbook_files = [
        "ibm_ponder_this.xlsx",
        "jane_street_puzzles.xlsx",
        "project_euler_archives.xlsx",
        "quanta_pradeep_insights.xlsx",
        "the_fiddler_on_the_proof.xlsx",
    ]

    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.execute("PRAGMA busy_timeout=10000")
    conn.executescript(ADDITIVE_DDL)
    counts: dict[str, int] = {}
    try:
        conn.execute("BEGIN IMMEDIATE")
        for fname in workbook_files:
            counts[fname] = import_puzzle_workbook(conn, wb_dir / fname)
        conn.execute("COMMIT")
    except Exception:
        try:
            conn.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        raise
    finally:
        conn.close()
    return counts


if __name__ == "__main__":
    summary = import_all_puzzles()
    print(json.dumps(summary, indent=2))
