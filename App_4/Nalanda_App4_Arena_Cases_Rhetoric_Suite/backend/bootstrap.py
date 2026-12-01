"""Idempotent bootstrapper for curriculum_units and puzzle_armory."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from backend.config import settings
from backend.import_curriculum import import_all_workbooks
from backend.import_puzzles import import_all_puzzles
from backend.nemotron_control_plane.storage import ADDITIVE_DDL


def _table_count(conn: sqlite3.Connection, table: str) -> int:
    try:
        row = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
        return int(row[0]) if row else 0
    except sqlite3.Error:
        return 0


def ensure_bootstrapped(
    sqlite_path: Path | None = None,
    *,
    min_puzzles_threshold: int = 5,
) -> dict[str, Any]:
    """Ensure curriculum_units and puzzle_armory are seeded if empty/uninitialized."""
    db_path = Path(sqlite_path or settings.expanded_sqlite_path())
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.execute("PRAGMA busy_timeout=10000")
    conn.executescript(ADDITIVE_DDL)
    try:
        units_count = _table_count(conn, "curriculum_units")
        puzzles_count = _table_count(conn, "puzzle_armory")
    finally:
        conn.close()

    result: dict[str, Any] = {
        "sqlite_path": str(db_path),
        "curriculum_before": units_count,
        "puzzles_before": puzzles_count,
        "curriculum_imported": {},
        "puzzles_imported": {},
    }
    if units_count == 0:
        result["curriculum_imported"] = import_all_workbooks(sqlite_path=db_path)
    if puzzles_count < min_puzzles_threshold:
        result["puzzles_imported"] = import_all_puzzles(sqlite_path=db_path)
    return result


if __name__ == "__main__":
    print(json.dumps(ensure_bootstrapped(), indent=2))
