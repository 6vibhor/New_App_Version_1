"""Shared pytest configuration, markers, and Team 6 integration helpers for Nalanda-Oxford Studio.

Usage:
    - Baseline / unmerged repo (default):
        pytest
      Runs all baseline + newly added regression/unit/Playwright tests. Contract tests
      targeting not-yet-merged Team 1-4 features probe for the target symbol/route:
      if present, they execute full assertions; if absent, they skip with a clear
      Team-N diagnostic.

    - Post-merge strict integration verification (Team 6):
        NALANDA_STRICT_INTEGRATION=1 pytest
      Turns every missing Team 1-4 contract feature into a hard AssertionError so
      zero contract tests can be silently skipped.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Any

import pytest


STRICT_INTEGRATION: bool = os.environ.get("NALANDA_STRICT_INTEGRATION", "").strip().lower() in {
    "1",
    "true",
    "yes",
    "on",
}


def pytest_configure(config: pytest.Config) -> None:
    """Register custom markers so pytest runs with zero UnknownMarkWarning."""
    markers = [
        "team1_contract: Contract tests for Team 1 (modular routers, config hot-reload, DB auto-discovery, /api/settings/*)",
        "team2_contract: Contract tests for Team 2 (deep Knowledge Pack quality gates, multi-problem sets, hint ladders)",
        "team3_contract: Contract tests for Team 3 (answer tracking persistence, mastery analytics, Tracks 2-5 grading & zero-leak)",
        "team4_contract: Contract tests for Team 4 (Settings UI modal, long-form Study Pack UX, Krishna.png branding)",
        "playwright_e2e: Real headless Chromium Playwright end-to-end tests",
    ]
    for marker in markers:
        config.addinivalue_line("markers", marker)


def require_or_skip(condition: bool, reason: str) -> None:
    """Enforce a contract precondition strictly in Team 6 mode, or skip cleanly on unmerged baseline.

    Args:
        condition: Truthy when the target Team 1-4 feature/route/symbol is present.
        reason: Concise diagnostic naming the owning team and expected contract.
    """
    if condition:
        return
    if STRICT_INTEGRATION:
        pytest.fail(f"[STRICT_INTEGRATION] Missing required integration contract: {reason}")
    pytest.skip(f"Awaiting merge ({reason}). Set NALANDA_STRICT_INTEGRATION=1 to enforce.")


def find_chromium_executable() -> str | None:
    """Locate a runnable Chromium/Chrome executable for headless Playwright.

    Returns ``None`` when Playwright's own managed browser should be used (the default
    when installed), or an explicit system browser path as a portable fallback on
    offline/CI/sandbox environments.
    """
    env_override = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH", "").strip()
    if env_override and Path(env_override).exists():
        return env_override

    # Check if Playwright's managed Chromium binary exists first.
    cache_roots: list[Path] = []
    custom_browsers_path = os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "").strip()
    if custom_browsers_path and custom_browsers_path != "0":
        cache_roots.append(Path(custom_browsers_path))
    cache_roots.append(Path.home() / ".cache" / "ms-playwright")
    local_app_data = os.environ.get("LOCALAPPDATA", "").strip()
    if local_app_data:
        cache_roots.append(Path(local_app_data) / "ms-playwright")

    managed_patterns = (
        "chromium*/chrome-linux/chrome",
        "chromium_headless_shell*/chrome-linux/headless_shell",
        "chromium_headless_shell*/chrome-headless-shell-linux64/chrome-headless-shell",
        "chromium*/chrome-win/chrome.exe",
        "chromium*/chrome-win64/chrome.exe",
        "chromium_headless_shell*/chrome-win/headless_shell.exe",
        "chromium_headless_shell*/chrome-headless-shell-win64/chrome-headless-shell.exe",
    )
    for root in cache_roots:
        if root.exists():
            for pattern in managed_patterns:
                if list(root.glob(pattern)):
                    return None  # Let Playwright use its managed browser

    # Portable fallback to system Chromium / Chrome / Edge (Linux + Windows).
    win_candidates: list[str] = []
    for env_key in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        root_str = os.environ.get(env_key, "").strip()
        if root_str:
            root_path = Path(root_str)
            win_candidates.append(str(root_path / "Google" / "Chrome" / "Application" / "chrome.exe"))
            win_candidates.append(str(root_path / "Microsoft" / "Edge" / "Application" / "msedge.exe"))

    for candidate in (
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("google-chrome"),
        shutil.which("chrome"),
        shutil.which("msedge"),
        *win_candidates,
    ):
        if candidate and Path(candidate).exists():
            return str(candidate)
    return None


def launch_headless_chromium(playwright_instance: Any) -> Any:
    """Launch headless Chromium using managed Playwright browser or system fallback."""
    exe = find_chromium_executable()
    launch_kwargs: dict[str, Any] = {"headless": True}
    if exe:
        launch_kwargs["executable_path"] = exe
    return playwright_instance.chromium.launch(**launch_kwargs)
