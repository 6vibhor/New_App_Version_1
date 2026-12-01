"""Real headless Chromium Playwright E2E tests across Tracks 1-5 and Settings/Brand UI."""

from __future__ import annotations

import asyncio
import contextlib
import json
import os
import re
import socket
import sqlite3
import sys
import threading
import time
from pathlib import Path
from typing import Any

import pytest
import uvicorn

from backend.config import settings
from backend.nemotron_control_plane.storage import StateStore
from backend.rag_store import BookRAGStore
from backend.server import create_app
from tests.conftest import launch_headless_chromium, require_or_skip

sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright


class _PlaywrightMockRouter:
    def __init__(self) -> None:
        from backend.nemotron_control_plane.router import SingleAccountAIMDScheduler

        self.scheduler = SingleAccountAIMDScheduler(max_rpm=64)
        self.proxy = type("_P", (), {"close": staticmethod(lambda: asyncio.sleep(0))})()

    async def dispatch_chat(self, *, task_type: str, messages: list[dict[str, Any]], **kwargs: Any) -> dict[str, Any]:
        joined = "\n".join(str(m.get("content", "")) for m in messages)
        if "math_drill" in task_type or ("Generate" in joined and "exercises" in joined):
            return {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "lesson_brief": "Power rule differentiates x^n to n*x^(n-1).",
                                    "exercises": [
                                        {
                                            "exercise_id": "ex_pw_1",
                                            "kind": "computational",
                                            "prompt_md": "Differentiate $x^2$ with respect to $x$.",
                                            "answer_type": "symbolic",
                                            "free_symbols": ["x"],
                                            "canonical_answer": "2*x",
                                            "step_by_step_key": "Apply power rule: 2*x^(2-1) = 2*x.",
                                        }
                                    ],
                                }
                            )
                        }
                    }
                ]
            }
        if task_type == "intake_classify" and "thesis_delta" in joined:
            return {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "thesis_delta": "advance",
                                    "stall_signal": False,
                                    "exit_intent": False,
                                    "jargon_density": 0.1,
                                    "claimed_mechanisms": ["price elasticity"],
                                    "claimed_numbers": [],
                                }
                            )
                        }
                    }
                ]
            }
        if "Socratic math & puzzle coach" in joined:
            return {"choices": [{"message": {"content": "Check n=1 and n=2 on paper, Vibhor. What invariant holds?"}}]}
        if "active Track 3 Armory puzzle" in joined:
            return {"choices": [{"message": {"content": "Your blade is close, Vibhor. How does parity constrain n=2?"}}]}
        if "exact mathematical & puzzle grader" in joined:
            return {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {"canonical_answer": "42", "verdict": "pass", "feedback": "Sound proof."}
                            )
                        }
                    }
                ]
            }
        if task_type == "intake_classify" and "canonical move tags" in joined:
            if "walk away" in joined.lower() or "step back" in joined.lower():
                return {"choices": [{"message": {"content": json.dumps({"moves": ["clean_dignified_walk_away"]})}}]}
            return {
                "choices": [{"message": {"content": json.dumps({"moves": ["genuine_ownership_and_impact_ack"]})}}]
            }
        return {"choices": [{"message": {"content": "I hear your concern, Vibhor. Let us examine the constraint."}}]}


def _bind_loopback_host_and_port() -> tuple[str, int, socket.socket]:
    """Bind a free loopback socket and return (host, port, sock) to eliminate TOCTOU port races."""
    env_host = os.environ.get("NALANDA_TEST_HOST", "").strip()
    if env_host:
        candidates: tuple[str, ...] = (env_host,)
    elif sys.platform == "win32":
        candidates = ("127.0.0.1", "127.0.0.2")
    else:
        candidates = ("127.0.0.2", "127.0.0.1")

    for host in candidates:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((host, 0))
            port = int(sock.getsockname()[1])
            return host, port, sock
        except OSError:
            sock.close()
            continue
    raise RuntimeError(f"Could not bind a free loopback port on {', '.join(candidates)}")


def _stop_test_server(server: uvicorn.Server, thread: threading.Thread, sock: socket.socket) -> None:
    """Gracefully shut down the Uvicorn server thread and always close the bound socket."""
    try:
        server.should_exit = True
        thread.join(timeout=10)
        if thread.is_alive():
            server.force_exit = True
            thread.join(timeout=5)
    finally:
        with contextlib.suppress(OSError):
            sock.close()


def _start_test_server(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[Any, uvicorn.Server, threading.Thread, str, socket.socket]:
    host, port, sock = _bind_loopback_host_and_port()
    try:
        monkeypatch.setattr(settings, "studio_port", port)
        if host != "127.0.0.1":
            monkeypatch.setattr(settings, "tailscale_host", f"{host}:{port}")
        monkeypatch.setattr(type(settings), "ordered_tavily_keys", lambda self: [])
        pdir = tmp_path / "private"
        vault = tmp_path / "vault"
        pdir.mkdir(parents=True, exist_ok=True)
        vault.mkdir(parents=True, exist_ok=True)
        store = StateStore(tmp_path / "studio.sqlite", pdir, vault)
        with contextlib.closing(sqlite3.connect(store.sqlite_path)) as conn:
            with conn:
                conn.execute(
                    """
                    INSERT INTO puzzle_armory (
                      puzzle_id, source_collection, title, challenge_text, solution_text, status
                    ) VALUES ('pw_puz_1', 'Jane Street', 'Browser Parity Test', 'Find $x$ when $x = 42$.', 'Answer is 42.', 'unsolved')
                    """
                )
                conn.execute(
                    """
                    INSERT INTO curriculum_units (
                      unit_id, unit_kind, source_workbook, seq_order, phase, domain, title,
                      knowledge_type, offline_math_flag, competing_povs, status, updated_at
                    ) VALUES
                      ('PW_MATH_1', 'curriculum', 'Master_10Year.xlsx', 1, 1, 'Mathematics', 'Power Rule Browser Drill', 'Procedural', 1, 'Consensus', 'unread', '2026-01-01T00:00:00Z'),
                      ('PW_CON_2', 'curriculum', 'Master_10Year.xlsx', 2, 1, 'Economics', 'Fiscal Multiplier Browser Spar', 'Analytical', 0, 'Keynesian vs Ricardian', 'unread', '2026-01-01T00:00:00Z')
                    """
                )

        rag = BookRAGStore(lancedb_dir=tmp_path / "empty_ldb", sqlite_path=store.sqlite_path)
        app = create_app(store=store, rag=rag, router=_PlaywrightMockRouter(), private_dir=pdir)  # type: ignore[arg-type]
        config = uvicorn.Config(app, host=host, port=port, log_level="warning")
        server = uvicorn.Server(config)
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()

        deadline = time.monotonic() + 10.0
        while not server.started:
            if not thread.is_alive():
                raise RuntimeError(f"Uvicorn test server thread exited before becoming ready on {host}:{port}")
            if time.monotonic() >= deadline:
                server.should_exit = True
                server.force_exit = True
                thread.join(timeout=5)
                raise RuntimeError(f"Uvicorn test server failed to start within 10s on {host}:{port}")
            time.sleep(0.05)

        base = f"http://{host}:{port}"
        return app, server, thread, base, sock
    except Exception:
        with contextlib.suppress(OSError):
            sock.close()
        raise


def _submit_form_for(input_box: Any) -> None:
    """Click the submit button scoped strictly to the form containing input_box."""
    input_box.locator("xpath=ancestor::form").locator("button[type='submit']").click()


@pytest.mark.playwright_e2e
def test_playwright_tracks_3_4_5_real_browser(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    app, server, thread, base, sock = _start_test_server(tmp_path, monkeypatch)

    try:
        with sync_playwright() as p:
            browser = launch_headless_chromium(p)
            try:
                context = browser.new_context()
                try:
                    page = context.new_page()

                    # Authenticate via bootstrap cookie
                    page.goto(
                        f"{base}/auth/bootstrap?token={app.state.auth_secret}&redirect=1",
                        wait_until="domcontentloaded",
                    )

                    # 0a. Track 1: Math Drill + SymPy verification + reload persistence
                    page.goto(f"{base}/?tab=track1", wait_until="domcontentloaded")
                    page.get_by_text("Power Rule Browser Drill").first.wait_for(timeout=8000)
                    page.get_by_role("button", name="Power Rule Browser Drill").first.click()
                    page.wait_for_url("**/session/**", timeout=15000)

                    math_box = page.get_by_placeholder(re.compile(r"derivation steps", re.I))
                    math_box.wait_for(timeout=8000)
                    math_box.fill("2*x")
                    _submit_form_for(math_box)

                    page.get_by_text("Verified · SymPy Pass", exact=False).first.wait_for(timeout=8000)
                    page.get_by_text("1/1 Verified", exact=False).first.wait_for(timeout=5000)
                    page.get_by_text("Completed", exact=False).first.wait_for(timeout=5000)
                    page.get_by_text("Ex 1 ✓", exact=False).first.wait_for(timeout=5000)

                    # Reload and verify persisted math drill state + Codex tab
                    page.reload(wait_until="domcontentloaded")
                    page.get_by_text("1/1 Verified", exact=False).first.wait_for(timeout=8000)
                    page.get_by_text("Completed", exact=False).first.wait_for(timeout=5000)
                    page.get_by_text("Ex 1 ✓", exact=False).first.wait_for(timeout=5000)
                    page.get_by_role("button", name="Codex", exact=False).first.click()
                    page.get_by_text("100%", exact=False).first.wait_for(timeout=5000)
                    page.get_by_text("Passed", exact=False).first.wait_for(timeout=5000)

                    # 0b. Track 2: Conundrum Spar + turn + reload persistence
                    page.goto(f"{base}/?tab=track1", wait_until="domcontentloaded")
                    page.get_by_text("Fiscal Multiplier Browser Spar").first.wait_for(timeout=8000)
                    page.get_by_role("button", name="Fiscal Multiplier Browser Spar").first.click()
                    page.wait_for_url("**/session/**", timeout=15000)

                    t2_box = page.get_by_placeholder(re.compile(r"causal chain", re.I))
                    t2_box.wait_for(timeout=8000)
                    t2_box.fill("Ricardian equivalence fails when households are credit-constrained.")
                    _submit_form_for(t2_box)

                    tutor_reply = page.get_by_text("Let us examine the constraint", exact=False).or_(
                        page.get_by_text("Which single observable threshold", exact=False)
                    )
                    tutor_reply.first.wait_for(timeout=8000)
                    page.reload(wait_until="domcontentloaded")
                    page.get_by_text("Ricardian equivalence fails", exact=False).first.wait_for(timeout=8000)
                    tutor_reply.first.wait_for(timeout=8000)

                    # 1. Track 3: Puzzle Armory + Discuss + reload persistence + Clue + Grade Answer
                    page.goto(f"{base}/puzzles/pw_puz_1", wait_until="domcontentloaded")
                    page.get_by_text("Browser Parity Test").first.wait_for(timeout=8000)
                    page.get_by_role("button", name="Discuss with Krishna").click()
                    discuss_box = page.get_by_placeholder(re.compile(r"invariant, symmetry", re.I))
                    discuss_box.wait_for(timeout=8000)
                    discuss_box.fill("I tested n=1 on paper.")
                    _submit_form_for(discuss_box)
                    page.get_by_text("How does parity constrain n=2?").first.wait_for(timeout=8000)

                    # Reload page and verify Krishna chat persisted in SQLite!
                    page.reload(wait_until="domcontentloaded")
                    page.get_by_text("How does parity constrain n=2?").first.wait_for(timeout=8000)

                    # Test Request Clue button
                    page.get_by_role("button", name="Request Clue", exact=False).click()
                    page.get_by_text("Clue 1", exact=False).first.wait_for(timeout=8000)
                    page.get_by_role("button", name="Request Clue (1/3)").wait_for(timeout=5000)

                    # Switch to Grade Answer mode and submit a reasoned proof
                    page.get_by_role("button", name="Grade Answer").click()
                    grade_box = page.get_by_placeholder(re.compile(r"Explain your proof", re.I))
                    grade_box.wait_for(state="visible", timeout=8000)
                    grade_box.fill("By direct inspection x = 42 so the unique solution is:\n42")
                    _submit_form_for(grade_box)
                    page.get_by_text("Sound proof.", exact=False).first.wait_for(timeout=8000)

                    # 2. Track 4: Unconventional Case Engine + Codex unlocked facts + reload persistence
                    page.goto(f"{base}/cases", wait_until="domcontentloaded")
                    page.get_by_role("button", name="New Case").click()
                    page.get_by_text("Kaveri Tail-End Canal Weir").first.wait_for(timeout=8000)
                    case_box = page.get_by_placeholder(re.compile(r"Decompose the physical system", re.I))
                    case_box.wait_for(timeout=8000)
                    case_box.fill(
                        "Hypothesis 1: unauthorized mid-reach pump extraction rate -> tail-end flow deficit. "
                        "Hypothesis 2: canal siltation and seepage -> physical bottleneck. "
                        "Can we check reservoir stock and flow logs?"
                    )
                    _submit_form_for(case_box)
                    # Wait for Codex tab badge to show at least 1 unlocked fact, then open Codex tab
                    codex_tab = page.get_by_role("button", name=re.compile(r"Codex \([1-9]\d*"))
                    codex_tab.first.wait_for(timeout=8000)
                    codex_tab.first.click()
                    page.get_by_text(re.compile(r"Unlocked Facts \([1-9]\d*")).first.wait_for(timeout=5000)

                    # Reload and verify unlocked facts persisted
                    page.reload(wait_until="domcontentloaded")
                    codex_tab = page.get_by_role("button", name=re.compile(r"Codex \([1-9]\d*"))
                    codex_tab.first.wait_for(timeout=8000)
                    codex_tab.first.click()
                    page.get_by_text(re.compile(r"Unlocked Facts \([1-9]\d*")).first.wait_for(timeout=5000)

                    # 3. Track 5: Practicing Written Communication + Rewind + REFLECTION_GATE -> Forensic Evaluation
                    page.goto(f"{base}/written-comm", wait_until="domcontentloaded")
                    page.get_by_role("button", name="Roll New Scenario").click()
                    page.get_by_text("Communication Scenario").first.wait_for(timeout=8000)

                    # Turn 1: live exchange -> Draft #1 renders
                    comm_box = page.get_by_placeholder(re.compile(r"Write your message\/memo\/email", re.I))
                    comm_box.wait_for(timeout=8000)
                    comm_box.fill("I understand your deadline pressure. What constraint is tightest?")
                    _submit_form_for(comm_box)
                    page.get_by_text("Draft #1").first.wait_for(timeout=8000)

                    # Exercise Rewind Last Turn
                    rewind_btn = page.get_by_role("button", name="Rewind Last Turn")
                    rewind_btn.wait_for(timeout=5000)
                    rewind_btn.click()
                    rewind_btn.wait_for(state="hidden", timeout=8000)

                    # Trigger CLEAN_WALK_AWAY -> REFLECTION_GATE -> Complete & Grade -> Forensic Evaluation in Codex
                    comm_box = page.get_by_placeholder(re.compile(r"Write your message\/memo\/email", re.I))
                    comm_box.wait_for(timeout=8000)
                    comm_box.fill("Given these unworkable terms, I will step back and walk away cleanly.")
                    _submit_form_for(comm_box)
                    complete_btn = page.get_by_role("button", name="Complete & Grade")
                    complete_btn.wait_for(timeout=8000)
                    complete_btn.click()

                    page.get_by_role("button", name="Codex", exact=False).first.click()
                    page.get_by_text("Forensic Evaluation").first.wait_for(timeout=8000)
                finally:
                    context.close()
            finally:
                browser.close()
    finally:
        _stop_test_server(server, thread, sock)


@pytest.mark.playwright_e2e
@pytest.mark.team4_contract
def test_playwright_settings_modal_and_krishna_brand(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    app, server, thread, base, sock = _start_test_server(tmp_path, monkeypatch)

    try:
        with sync_playwright() as p:
            browser = launch_headless_chromium(p)
            try:
                context = browser.new_context()
                try:
                    page = context.new_page()

                    # Authenticate via bootstrap cookie
                    page.goto(
                        f"{base}/auth/bootstrap?token={app.state.auth_secret}&redirect=1",
                        wait_until="domcontentloaded",
                    )
                    page.goto(f"{base}/", wait_until="domcontentloaded")

                    # Wait for TopBar hydration before probing for Settings / API Keys control
                    page.locator("header").first.wait_for(state="visible", timeout=8000)

                    settings_name_re = re.compile(r"settings|api\s*keys", re.I)
                    settings_btn = page.get_by_role("button", name=settings_name_re).or_(
                        page.get_by_role("link", name=settings_name_re)
                    )
                    require_or_skip(
                        settings_btn.count() > 0,
                        "Team 4: TopBar Settings / API Keys button & modal not yet merged",
                    )

                    # Open Settings modal and scope checks to dialog container when present
                    settings_btn.first.click()
                    dialog_locator = page.locator("[role='dialog'], dialog[open], [data-testid*='settings']").first
                    try:
                        dialog_locator.wait_for(state="visible", timeout=3000)
                        scope: Any = dialog_locator
                    except Exception:
                        scope = page

                    # Verify masked API key fields are rendered
                    key_inputs = scope.locator(
                        "input[type='password'], input[placeholder*='nvapi' i], "
                        "input[placeholder*='tvly' i], input[placeholder*='key' i]"
                    ).or_(scope.get_by_label(re.compile(r"api\s*key|nvidia|tavily", re.I)))
                    key_inputs.first.wait_for(state="visible", timeout=5000)
                    assert key_inputs.count() > 0, "Expected at least one masked API key input field in Settings modal"

                    # Verify Database status section is rendered
                    db_section = scope.get_by_text(re.compile(r"Database|SQLite|LanceDB", re.IGNORECASE))
                    db_section.first.wait_for(timeout=5000)

                    # Verify connectivity test button is present
                    connectivity_btn = scope.get_by_role(
                        "button",
                        name=re.compile(r"(test|check|verify)\s+(connectivity|connection|keys|api)", re.I),
                    )
                    connectivity_btn.first.wait_for(timeout=5000)

                    # Verify Krishna.png favicon or TopBar brand icon (case-insensitive,
                    # Vite hashed filenames & data URIs) plus load integrity
                    brand_assets = page.evaluate(
                        """() => {
                            const krishnaRe = /krishna[^/]*\\.(png|webp|jpg|jpeg|svg|ico)/i;
                            const dataUriRe = /^data:image\\//i;
                            const imgs = Array.from(document.querySelectorAll("img"))
                                .filter((el) => {
                                    const src = el.getAttribute("src") || "";
                                    return krishnaRe.test(src) || (
                                        dataUriRe.test(src) &&
                                        (/krishna|nalanda/i.test(el.alt || "") || Boolean(el.closest("header")))
                                    );
                                })
                                .map((el) => ({
                                    src: el.getAttribute("src") || "",
                                    complete: Boolean(el.complete),
                                    naturalWidth: Number(el.naturalWidth || 0),
                                }));
                            const favicons = Array.from(document.querySelectorAll("link[rel*='icon']"))
                                .filter((el) => {
                                    const href = el.getAttribute("href") || "";
                                    return krishnaRe.test(href) || dataUriRe.test(href);
                                })
                                .map((el) => ({
                                    href: el.href || el.getAttribute("href") || "",
                                    isDataUri: dataUriRe.test(el.getAttribute("href") || ""),
                                }));
                            return { imgs, favicons };
                        }"""
                    )
                    valid_img = any(img["complete"] and img["naturalWidth"] > 0 for img in brand_assets["imgs"])
                    valid_favicon = False
                    for fav in brand_assets["favicons"]:
                        if fav["isDataUri"]:
                            valid_favicon = True
                            break
                        resp = context.request.get(fav["href"])
                        if resp.status == 200:
                            valid_favicon = True
                            break
                    assert valid_img or valid_favicon, (
                        f"Expected loaded Krishna brand icon or HTTP 200 favicon in DOM; found {brand_assets}"
                    )
                finally:
                    context.close()
            finally:
                browser.close()
    finally:
        _stop_test_server(server, thread, sock)
