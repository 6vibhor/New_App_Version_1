"""Unit and integration tests for Track C — Puzzle Armory."""

from __future__ import annotations

import asyncio
import contextlib
import json
import sqlite3
from pathlib import Path
from typing import Any

import openpyxl
from fastapi.testclient import TestClient

from backend.config import settings
from backend.import_puzzles import import_all_puzzles, normalize_image_paths
from backend.nemotron_control_plane.storage import ADDITIVE_DDL, StateStore, utc_now_iso
from backend.rag_store import BookRAGStore
from backend.server import create_app


def _write_xlsx(path: Path, headers: list[str], rows: list[list[Any]]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    assert ws is not None
    ws.append(headers)
    for row in rows:
        ws.append(row)
    wb.save(path)
    wb.close()


def _build_synthetic_puzzle_workbooks(wb_dir: Path) -> None:
    wb_dir.mkdir(parents=True, exist_ok=True)

    _write_xlsx(
        wb_dir / "ibm_ponder_this.xlsx",
        [
            "Index",
            "Title",
            "Published_Date",
            "Month_Year",
            "URL",
            "Topics",
            "Challenge_Text",
            "Challenge_Image_Files",
            "Solution_Text",
            "Solution_Image_Files",
        ],
        [
            [
                "101",
                "Prime Grid Walk",
                "2026-01",
                "Jan 2026",
                "https://research.ibm.com/haifa/ponderthis/challenges/January2026.html",
                "Number Theory",
                "Find the minimal prime grid walk on a 5x5 lattice.",
                r"C:\Users\6vibh\Desktop\extracted_websites\images\ibm\grid_101.png",
                "The minimal length is 19.",
                r"C:\Users\6vibh\Desktop\extracted_websites\images\ibm\grid_101_sol.png",
            ],
            [
                "102",
                "Modular Coin Flip",
                "2026-02",
                "Feb 2026",
                "https://research.ibm.com/haifa/ponderthis/challenges/February2026.html",
                "Probability",
                "Compute the expected stopping time modulo 7.",
                "(no image)",
                "Expected stopping time is 14.",
                None,
            ],
        ],
    )

    _write_xlsx(
        wb_dir / "jane_street_puzzles.xlsx",
        [
            "Index",
            "Title",
            "Month_Year",
            "Puzzle_URL",
            "Puzzle_Statement",
            "Puzzle_Image_Files",
            "Solution_Text",
            "Solution_Image_Files",
        ],
        [
            [
                "1",
                "Hooks Ten",
                "March 2026",
                "https://www.janestreet.com/puzzles/hooks-10-index/",
                "Partition the 9x9 grid into L-shaped hooks satisfying the sum clues.",
                "images/janestreet/hooks10.png",
                "Unique sum of empty region products is 420.",
                "images/janestreet/hooks10_sol.png",
            ],
            [
                "2",
                "Robot Tug-of-War",
                "April 2026",
                "https://www.janestreet.com/puzzles/robot-tug-of-war-index/",
                "Determine the Nash equilibrium threshold for two robots pulling a rope.",
                "",
                "The equilibrium threshold is 0.2846.",
                "",
            ],
        ],
    )

    _write_xlsx(
        wb_dir / "project_euler_archives.xlsx",
        [
            "Problem_ID",
            "Title",
            "Problem_URL",
            "Solved_By",
            "Problem_Statement",
            "Diagram_Image_Files",
        ],
        [
            [
                "1",
                "Multiples of 3 or 5",
                "https://projecteuler.net/problem=1",
                "990000",
                "Find the sum of all multiples of 3 or 5 below 1000.",
                "",
            ],
            [
                "2",
                "Even Fibonacci Numbers",
                "https://projecteuler.net/problem=2",
                "810000",
                "Find the sum of even-valued Fibonacci terms not exceeding four million.",
                "images/euler/fib_diagram.png",
            ],
        ],
    )

    _write_xlsx(
        wb_dir / "quanta_pradeep_insights.xlsx",
        [
            "Index",
            "Title",
            "Published_Date",
            "URL",
            "Article_And_Puzzle_Text",
            "Diagram_Image_Files",
        ],
        [
            [
                "1",
                "Random Walks on Graphs",
                "2026-03-15",
                "https://www.quantamagazine.org/random-walks-puzzle/",
                "A walker starts at vertex A of a dodecahedron. What is the expected return time?",
                r"c:\Users\6vibh\Desktop\extracted_websites_batch2\images\quanta\dodec.png",
            ],
        ],
    )

    _write_xlsx(
        wb_dir / "the_fiddler_on_the_proof.xlsx",
        [
            "Index",
            "Title",
            "Published_Date",
            "URL",
            "This_Weeks_Fiddler",
            "This_Weeks_Extra_Credit",
            "Puzzle_Image_Files",
            "Last_Weeks_Fiddler_Solution",
            "Last_Weeks_Extra_Credit_Solution",
            "Solution_Image_Files",
        ],
        [
            [
                "1",
                "Fiddler Triangle Cut",
                "2026-05-01",
                "https://thefiddler.substack.com/p/triangle-cut",
                "Cut a unit stick at two uniform random points. What is the probability of forming an acute triangle?",
                "What if you cut into four segments instead?",
                "images/fiddler/tri_1.png",
                "Prior week solution (unused for row 1).",
                "",
                "",
            ],
            [
                "2",
                "Fiddler Dice Duel",
                "2026-05-08",
                "https://thefiddler.substack.com/p/dice-duel",
                "Two players roll fair 6-sided dice until someone hits a 6 twice in a row.",
                "",
                "images/fiddler/dice_2.png",
                "The acute triangle probability is 3*ln(2) - 2.",
                "Four-segment extra credit solution.",
                "images/fiddler/tri_1_sol.png",
            ],
        ],
    )


class _FakePuzzleRouter:
    def __init__(self, *, leak_first_clue: bool = False, mutate_clean_number: bool = False) -> None:
        from backend.nemotron_control_plane.router import SingleAccountAIMDScheduler

        self.scheduler = SingleAccountAIMDScheduler(max_rpm=32)
        self.proxy = type("_P", (), {"close": staticmethod(lambda: asyncio.sleep(0))})()
        self.leak_first_clue = leak_first_clue
        self.mutate_clean_number = mutate_clean_number
        self.clue_calls = 0
        self.clean_calls: list[dict[str, Any]] = []

    async def dispatch_chat(self, *, task_type: str, messages: list[dict[str, Any]], **kwargs: Any) -> dict[str, Any]:
        content = str(messages[-1]["content"])
        if task_type == "intake_classify" and "strict mathematical markdown formatter" in content:
            self.clean_calls.append({"content": content, "kwargs": kwargs})
            if "puzzle solution" in content:
                return {"choices": [{"message": {"content": "Clean solution: $x = 17 - 1 = 16$."}}]}
            if self.mutate_clean_number:
                return {"choices": [{"message": {"content": "Find $x$ when $x + 1 = 18$."}}]}
            return {"choices": [{"message": {"content": "Find $x$ when $x + 1 = 17$."}}]}
        if "Socratic math & puzzle coach" in content:
            self.clue_calls += 1
            if self.leak_first_clue and self.clue_calls == 1:
                return {"choices": [{"message": {"content": "The final answer is 1337."}}]}
            return {
                "choices": [
                    {
                        "message": {
                            "content": "Consider testing small cases first and looking for an invariant."
                        }
                    }
                ]
            }
        if "exact mathematical & puzzle grader" in content:
            return {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "canonical_answer": "42",
                                    "verdict": "pass",
                                    "feedback": "Exact match.",
                                }
                            )
                        }
                    }
                ]
            }
        return {"choices": [{"message": {"content": "{}"}}]}


def _make_test_client(
    tmp_path: Path,
    *,
    leak_first_clue: bool = False,
    mutate_clean_number: bool = False,
) -> tuple[TestClient, StateStore, Path, dict[str, str], _FakePuzzleRouter]:
    pdir = tmp_path / "private"
    vault = tmp_path / "vault"
    images_dir = tmp_path / "images"
    (images_dir / "fiddler").mkdir(parents=True, exist_ok=True)
    (images_dir / "_cache").mkdir(parents=True, exist_ok=True)
    (images_dir / "fiddler" / "chal.png").write_bytes(b"\x89PNG\r\n\x1a\nchal")
    (images_dir / "fiddler" / "sol.png").write_bytes(b"\x89PNG\r\n\x1a\nsol")
    (images_dir / "_cache" / "hidden.png").write_bytes(b"\x89PNG\r\n\x1a\ncache")
    (tmp_path / "secret.txt").write_text("top-secret", encoding="utf-8")

    store = StateStore(
        sqlite_path=pdir / "catalog.sqlite",
        private_dir=pdir,
        obsidian_vault_path=vault,
    )
    rag = BookRAGStore(lancedb_dir=pdir / "test.lancedb", sqlite_path=store.sqlite_path)
    router = _FakePuzzleRouter(
        leak_first_clue=leak_first_clue,
        mutate_clean_number=mutate_clean_number,
    )
    app = create_app(
        store=store,
        rag=rag,
        router=router,  # type: ignore[arg-type]
        private_dir=pdir,
        puzzle_images_dir=images_dir,
    )
    port = settings.studio_port
    headers = {
        "Host": f"127.0.0.1:{port}",
        "Authorization": f"Bearer {app.state.auth_secret}",
        "Origin": f"http://127.0.0.1:{port}",
    }
    return TestClient(app, base_url=f"http://127.0.0.1:{port}"), store, vault, headers, router


def test_workbook_normalization_and_idempotency(tmp_path: Path) -> None:
    assert normalize_image_paths(
        "c:\\Users\\6vibh\\Desktop\\Strategy_&_Math\\extracted_websites\\images\\fiddler\\a_p_1.png\n"
        "c:\\Users\\6vibh\\Desktop\\Strategy_&_Math\\extracted_websites_batch2\\images\\quanta\\b_1.png"
    ) == ["fiddler/a_p_1.png", "quanta/b_1.png"]

    expected_files = [
        "ibm_ponder_this.xlsx",
        "jane_street_puzzles.xlsx",
        "project_euler_archives.xlsx",
        "quanta_pradeep_insights.xlsx",
        "the_fiddler_on_the_proof.xlsx",
    ]
    wb_dir = tmp_path / "workbooks"
    _build_synthetic_puzzle_workbooks(wb_dir)

    db_path = tmp_path / "puzzles_test.sqlite"
    counts = import_all_puzzles(sqlite_path=db_path, workbooks_dir=wb_dir)
    for fname in expected_files:
        assert counts[fname] > 0, f"Expected >0 rows imported for {fname}, got {counts[fname]}"

    with contextlib.closing(sqlite3.connect(str(db_path))) as conn:
        total_before = conn.execute("SELECT COUNT(*) FROM puzzle_armory").fetchone()[0]
        fts_before = conn.execute("SELECT COUNT(*) FROM puzzle_armory_fts").fetchone()[0]
        assert total_before == fts_before
        assert total_before == sum(counts.values())
        # Verify Fiddler off-by-one solution shift on synthetic data
        f1_sol = conn.execute(
            "SELECT solution_text FROM puzzle_armory WHERE puzzle_id = 'fiddler_1'"
        ).fetchone()[0]
        assert "3*ln(2) - 2" in f1_sol

        # Simulate user progress on one puzzle and verify re-import is idempotent and preserves status
        first_id = conn.execute("SELECT puzzle_id FROM puzzle_armory LIMIT 1").fetchone()[0]
        conn.execute("UPDATE puzzle_armory SET status = 'solved', clues_used = 2 WHERE puzzle_id = ?", (first_id,))
        conn.commit()

    import_all_puzzles(sqlite_path=db_path, workbooks_dir=wb_dir)
    with contextlib.closing(sqlite3.connect(str(db_path))) as conn2:
        total_after = conn2.execute("SELECT COUNT(*) FROM puzzle_armory").fetchone()[0]
        fts_after = conn2.execute("SELECT COUNT(*) FROM puzzle_armory_fts").fetchone()[0]
        row = conn2.execute(
            "SELECT status, clues_used FROM puzzle_armory WHERE puzzle_id = ?", (first_id,)
        ).fetchone()

    assert total_after == total_before
    assert fts_after == fts_before
    assert row == ("solved", 2)


def test_spoiler_firewall_and_image_path_traversal(tmp_path: Path) -> None:
    client, store, _, headers, _ = _make_test_client(tmp_path)
    with client:
        with contextlib.closing(sqlite3.connect(str(store.sqlite_path))) as conn:
            conn.execute(
                """
                INSERT INTO puzzle_armory (
                  puzzle_id, source_collection, title, published_date, url, topics,
                  challenge_text, challenge_images_json, solution_text, solution_images_json,
                  status, clues_used, attempts, solved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'unsolved', 0, 0, NULL)
                """,
                (
                    "fiddler_999",
                    "Fiddler",
                    "Secret Triangle Game",
                    "2026-11-20",
                    "https://example.com",
                    "Probability",
                    "Find the expected value of $X$.",
                    json.dumps(["fiddler/chal.png"]),
                    "The exact answer is 1337.",
                    json.dumps(["fiddler/sol.png"]),
                ),
            )
            conn.commit()

        # 1. List endpoint never returns solution_text or solution_images_json
        list_resp = client.get("/api/puzzles", params={"source_collection": "Fiddler", "q": "Triangle"}, headers=headers)
        assert list_resp.status_code == 200
        items = list_resp.json()["puzzles"]
        assert len(items) == 1
        assert "solution_text" not in items[0]
        assert "solution_images_json" not in items[0]

        # 2. Detail endpoint blocks solution_text and solution_images_json while unsolved
        detail_resp = client.get("/api/puzzles/fiddler_999", headers=headers)
        assert detail_resp.status_code == 200
        detail = detail_resp.json()
        assert "solution_text" not in detail
        assert "solution_images_json" not in detail

        # 3. Challenge image is served, solution-only image is blocked (403)
        chal_img = client.get("/api/puzzles/image", params={"file": "fiddler/chal.png"}, headers=headers)
        assert chal_img.status_code == 200
        sol_img = client.get("/api/puzzles/image", params={"file": "fiddler/sol.png"}, headers=headers)
        assert sol_img.status_code == 403
        assert sol_img.json()["error_code"] == "SPOILER_FIREWALL_BLOCKED"

        # 4. Path-traversal and _cache rejection
        for bad in ("../secret.txt", "..\\secret.txt", "_cache/hidden.png", "/etc/passwd", "C:\\Windows\\win.ini"):
            r = client.get("/api/puzzles/image", params={"file": bad}, headers=headers)
            assert r.status_code == 400, f"Expected 400 for {bad}, got {r.status_code}"
            assert r.json()["error_code"] == "INVALID_IMAGE_PATH"

        # 5. Reveal requires confirm=true
        bad_rev = client.post("/api/puzzles/fiddler_999/reveal", json={"confirm": False}, headers=headers)
        assert bad_rev.status_code == 400

        rev = client.post("/api/puzzles/fiddler_999/reveal", json={"confirm": True}, headers=headers)
        assert rev.status_code == 200
        rev_data = rev.json()
        assert rev_data["status"] == "revealed"
        assert rev_data["solution_text"] == "The exact answer is 1337."
        assert rev_data["solution_images"] == ["fiddler/sol.png"]

        # Solution image is now unlocked
        sol_img_after = client.get("/api/puzzles/image", params={"file": "fiddler/sol.png"}, headers=headers)
        assert sol_img_after.status_code == 200


def test_clue_cap_antilink_submit_and_unit_match(tmp_path: Path) -> None:
    client, store, vault, headers, _ = _make_test_client(tmp_path, leak_first_clue=True)
    with client:
        with contextlib.closing(sqlite3.connect(str(store.sqlite_path))) as conn:
            conn.execute(
                """
                INSERT INTO curriculum_units (
                  unit_id, unit_kind, source_workbook, seq_order, phase, domain, title,
                  knowledge_type, offline_math_flag, status, updated_at
                ) VALUES ('u_prob_1', 'curriculum', 'test.xlsx', 1, 1, 'Probability', 'Expected Value & Martingales', 'procedural', 1, 'unread', ?)
                """,
                (utc_now_iso(),),
            )
            conn.execute(
                """
                INSERT INTO puzzle_armory (
                  puzzle_id, source_collection, title, published_date, url, topics,
                  challenge_text, challenge_images_json, solution_text, solution_images_json,
                  status, clues_used, attempts, solved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, '[]', ?, '[]', 'unsolved', 0, 0, NULL)
                """,
                (
                    "js_42",
                    "Jane Street",
                    "Expected Value Dice",
                    "November 2026",
                    "https://janestreet.com",
                    "Probability",
                    "Compute the expected value of the martingale stopping game.",
                    "The final answer is 42 (not 1337).",
                ),
            )
            conn.commit()

        # Match endpoint returns up to 2 matching puzzles without spoilers
        match_resp = client.get("/api/puzzles/match", params={"unit_id": "u_prob_1"}, headers=headers)
        assert match_resp.status_code == 200
        matched = match_resp.json()["puzzles"]
        assert len(matched) == 1
        assert matched[0]["puzzle_id"] == "js_42"
        assert "solution_text" not in matched[0]

        # 3-clue cap + anti-leakage (first draft leaks 1337, linter rejects & retries cleanly)
        for expected_n in (1, 2, 3):
            c_resp = client.post("/api/puzzles/js_42/clue", json={}, headers=headers)
            assert c_resp.status_code == 200
            c_data = c_resp.json()
            assert c_data["clues_used"] == expected_n
            assert "1337" not in c_data["clue_text"]

        c4 = client.post("/api/puzzles/js_42/clue", json={}, headers=headers)
        assert c4.status_code == 400
        assert c4.json()["error_code"] == "CLUE_CAP_REACHED"

        # Submit wrong symbolic answer -> Krishna dialogue (not a cold fail)
        wrong = client.post(
            "/api/puzzles/js_42/submit",
            json={"answer_expr": "41", "reasoning_text": "Tried 41"},
            headers=headers,
        )
        assert wrong.status_code == 200
        assert wrong.json()["solved"] is False
        assert wrong.json()["verdict"] == "dialogue"

        # Submit right number with no proof -> Krishna asks for the invariant before declaring victory
        bare_guess = client.post(
            "/api/puzzles/js_42/submit",
            json={"answer_expr": "42", "reasoning_text": ""},
            headers=headers,
        )
        assert bare_guess.status_code == 200
        assert bare_guess.json()["solved"] is False
        assert bare_guess.json()["verdict"] == "dialogue"

        # Krishna Socratic puzzle chat endpoint
        chat_resp = client.post(
            "/api/puzzles/js_42/chat",
            json={"message": "I tested n=1 and n=2 on paper.", "history": []},
            headers=headers,
        )
        assert chat_resp.status_code == 200
        assert "reply" in chat_resp.json()

        # Submit correct answer -> solved + Obsidian log written
        right = client.post(
            "/api/puzzles/js_42/submit",
            json={"answer_expr": "6*7", "reasoning_text": "By linearity of expectation, 6*7 = 42."},
            headers=headers,
        )
        assert right.status_code == 200
        r_data = right.json()
        assert r_data["solved"] is True
        assert r_data["status"] == "solved"
        assert "solution_text" in r_data["puzzle"]
        logs = list((vault / "04_Debate_Logs").glob("*_PuzzleLog.md"))
        assert len(logs) == 1


def test_lazy_puzzle_cleaning_cache_numeric_guard_and_spoiler_lock(tmp_path: Path) -> None:
    # (a) & (c): Lazy clean caches challenge on first load, skips LLM on second load,
    # and never cleans solution before solve/reveal.
    client, store, _, headers, router = _make_test_client(tmp_path, mutate_clean_number=False)
    with client:
        with contextlib.closing(sqlite3.connect(str(store.sqlite_path))) as conn:
            conn.execute(
                """
                INSERT INTO puzzle_armory (
                  puzzle_id, source_collection, title, published_date, url, topics,
                  challenge_text, challenge_images_json, solution_text, solution_images_json,
                  status, clues_used, attempts, solved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, '[]', ?, '[]', 'unsolved', 0, 0, NULL)
                """,
                (
                    "clean_1",
                    "IBM Ponder This",
                    "Linear Eq",
                    "2026-11",
                    "https://example.com",
                    "Algebra",
                    "<p>Find x when x + 1 = 17.</p>",
                    "<p>Solution: x = 17 - 1 = 16.</p>",
                ),
            )
            conn.commit()

        # First GET: cleans challenge via Lightning 30B (temp=0.0, enable_thinking=False), does NOT clean solution
        r1 = client.get("/api/puzzles/clean_1", headers=headers)
        assert r1.status_code == 200
        d1 = r1.json()
        assert d1["challenge_text"] == "Find $x$ when $x + 1 = 17$."
        assert "solution_text" not in d1
        assert len(router.clean_calls) == 1
        assert router.clean_calls[0]["kwargs"].get("temperature") == 0.0
        assert router.clean_calls[0]["kwargs"].get("enable_thinking") is False

        # Verify DB state: clean_challenge_md cached, clean_solution_md still NULL
        row_mid = store.get_puzzle("clean_1")
        assert row_mid is not None
        assert row_mid["clean_challenge_md"] == "Find $x$ when $x + 1 = 17$."
        assert row_mid["clean_solution_md"] is None

        # Second GET while unsolved: 0 additional LLM calls
        r2 = client.get("/api/puzzles/clean_1", headers=headers)
        assert r2.status_code == 200
        assert r2.json()["challenge_text"] == "Find $x$ when $x + 1 = 17$."
        assert len(router.clean_calls) == 1

        # Reveal solution, then GET: lazily cleans solution once, then caches it
        rev = client.post("/api/puzzles/clean_1/reveal", json={"confirm": True}, headers=headers)
        assert rev.status_code == 200

        r3 = client.get("/api/puzzles/clean_1", headers=headers)
        assert r3.status_code == 200
        assert r3.json()["solution_text"] == "Clean solution: $x = 17 - 1 = 16$."
        assert len(router.clean_calls) == 2

        r4 = client.get("/api/puzzles/clean_1", headers=headers)
        assert r4.status_code == 200
        assert r4.json()["solution_text"] == "Clean solution: $x = 17 - 1 = 16$."
        assert len(router.clean_calls) == 2

    # (b): Numeric mutation triggers fallback to raw text without caching broken output
    bad_dir = tmp_path / "bad_num"
    bad_client, bad_store, _, bad_headers, bad_router = _make_test_client(
        bad_dir, mutate_clean_number=True
    )
    with bad_client:
        with contextlib.closing(sqlite3.connect(str(bad_store.sqlite_path))) as conn:
            conn.execute(
                """
                INSERT INTO puzzle_armory (
                  puzzle_id, source_collection, title, published_date, url, topics,
                  challenge_text, challenge_images_json, solution_text, solution_images_json,
                  status, clues_used, attempts, solved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, '[]', '', '[]', 'unsolved', 0, 0, NULL)
                """,
                (
                    "clean_bad",
                    "Quanta",
                    "Bad Number",
                    "2026-11",
                    "https://example.com",
                    "Math",
                    "Find x when x + 1 = 17.",
                ),
            )
            conn.commit()

        rb = bad_client.get("/api/puzzles/clean_bad", headers=bad_headers)
        assert rb.status_code == 200
        assert rb.json()["challenge_text"] == "Find x when x + 1 = 17."
        assert len(bad_router.clean_calls) == 1
        row_bad = bad_store.get_puzzle("clean_bad")
        assert row_bad is not None
        assert row_bad["clean_challenge_md"] is None
