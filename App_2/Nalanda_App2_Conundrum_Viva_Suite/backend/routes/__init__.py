"""Modular FastAPI APIRouter registry for Nalanda-Oxford Active Thinking Studio."""

from __future__ import annotations

from backend.routes import (
    analytics,
    cases,
    curriculum,
    health,
    master_conundrum,
    math_drills,
    obsidian,
    puzzles,
    runs,
    sessions,
    settings,
    strategy,
    telemetry,
    written_comm,
)

API_ROUTERS = (
    health.router,
    curriculum.router,
    analytics.router,
    sessions.router,
    runs.router,
    math_drills.router,
    puzzles.router,
    cases.router,
    written_comm.router,
    master_conundrum.router,
    strategy.router,
    obsidian.router,
    settings.router,
    telemetry.router,
)

__all__ = [
    "API_ROUTERS",
    "analytics",
    "cases",
    "curriculum",
    "health",
    "master_conundrum",
    "math_drills",
    "obsidian",
    "puzzles",
    "runs",
    "sessions",
    "settings",
    "strategy",
    "telemetry",
    "written_comm",
]
