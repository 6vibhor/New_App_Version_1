"""Obsidian Vault Writer & Reconciler: atomic writes, HTML/image/injection stripping, Bases & Home.md."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import yaml

from backend.config import settings
from backend.nemotron_control_plane.storage import StateStore, utc_now_iso

_EXT_IMAGE_RE = re.compile(r"!\[[^\]]*\]\(https?://[^)]+\)", re.IGNORECASE)
_BAD_LINK_RE = re.compile(r"\[([^\]]*)\]\((?:javascript|file|vbscript):[^)]*\)", re.IGNORECASE)
_HTML_BLOCK_RE = re.compile(r"<(?:script|style|iframe|object|embed)[^>]*>.*?</(?:script|style|iframe|object|embed)>", re.DOTALL | re.IGNORECASE)
_HTML_TAG_RE = re.compile(r"</?[a-zA-Z][a-zA-Z0-9-]*(?:\s+[^<>]*)?/?>")
_NONCE_WRAP_RE = re.compile(r"</?UNTRUSTED_WEB_SOURCE_[^>]*>", re.IGNORECASE)


def sanitize_obsidian_markdown(md: str) -> str:
    """Strip raw HTML, javascript:/file: links, external Markdown images, and nonce tags before Obsidian write."""
    text = md or ""
    text = _NONCE_WRAP_RE.sub("", text)
    text = _EXT_IMAGE_RE.sub("", text)
    text = _BAD_LINK_RE.sub(r"[\1](#blocked)", text)
    text = _HTML_BLOCK_RE.sub("", text)
    text = _HTML_TAG_RE.sub("", text)
    return text.strip()


def atomic_vault_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)


def ensure_vault_structure(vault_path: Path | None = None) -> Path:
    vp = Path(vault_path or settings.expanded_obsidian_path())
    for sub in (
        "00_Dashboard",
        "01_Briefs",
        "02_Live_Conundrums",
        "03_Reference_Vaults/Domains",
        "03_Reference_Vaults/Transfer_Laws",
        "03_Reference_Vaults/Broken_Premises",
        "04_Debate_Logs",
    ):
        (vp / sub).mkdir(parents=True, exist_ok=True)

    queue_base = vp / "00_Dashboard" / "Queue.base"
    if not queue_base.exists():
        atomic_vault_write(
            queue_base,
            "filters:\n  and:\n    - 'file.inFolder(\"01_Briefs\")'\nviews:\n  - type: table\n    name: Study Queue\n",
        )

    pred_base = vp / "00_Dashboard" / "Predictions.base"
    if not pred_base.exists():
        atomic_vault_write(
            pred_base,
            "filters:\n  and:\n    - 'prediction_id != null'\nviews:\n  - type: table\n    name: Predictions Ledger\n",
        )

    home_md = vp / "00_Dashboard" / "Home.md"
    if not home_md.exists():
        atomic_vault_write(
            home_md,
            "# Nalanda-Oxford Active Thinking Studio — Home\n\n## Recent Sessions\n",
        )

    obsidian_dir = vp / ".obsidian"
    obsidian_dir.mkdir(parents=True, exist_ok=True)
    core_plugins_path = obsidian_dir / "core-plugins.json"
    if not core_plugins_path.exists():
        atomic_vault_write(
            core_plugins_path,
            json.dumps(
                [
                    "file-explorer",
                    "global-search",
                    "switcher",
                    "graph",
                    "backlink",
                    "properties",
                    "bookmarks",
                    "bases",
                ],
                indent=2,
            )
            + "\n",
        )
    community_plugins_path = obsidian_dir / "community-plugins.json"
    if not community_plugins_path.exists():
        atomic_vault_write(community_plugins_path, "[]\n")

    return vp


def write_learner_brief(
    *,
    vault_path: Path,
    mode: str,
    topic_slug: str,
    title: str,
    session_id: str,
    brief_md: str,
    epistemology_class: str = "empirical_policy",
    track: str = "conundrum_spar",
) -> Path:
    ensure_vault_structure(vault_path)
    folder = "02_Live_Conundrums" if mode == "live_research" else "01_Briefs"
    date_prefix = utc_now_iso()[:10]
    short_id = session_id[:8]
    target = vault_path / folder / f"{date_prefix}_{topic_slug}_{short_id}" / "01_learner_brief.md"
    fm = yaml.safe_dump(
        {
            "session_id": session_id,
            "date": date_prefix,
            "mode": mode,
            "track": track,
            "topic_slug": topic_slug,
            "title": title,
            "epistemology_class": epistemology_class,
            "status": "active",
        },
        sort_keys=False,
    ).strip()
    clean_body = sanitize_obsidian_markdown(brief_md)
    atomic_vault_write(target, f"---\n{fm}\n---\n\n{clean_body}\n")
    return target


def write_debate_log(
    *,
    vault_path: Path,
    session_id: str,
    topic_slug: str,
    title: str,
    final_thesis: str,
    falsifier: str,
    transfer_law: str,
    broken_operation: str,
    overall_pass: bool,
    predictions: list[dict[str, Any]] | None = None,
) -> Path:
    ensure_vault_structure(vault_path)
    date_prefix = utc_now_iso()[:10]
    short_id = session_id[:8]
    target = vault_path / "04_Debate_Logs" / f"{date_prefix}_{topic_slug}_{short_id}_DebateLog.md"
    fm_data: dict[str, Any] = {
        "session_id": session_id,
        "date": date_prefix,
        "topic_slug": topic_slug,
        "title": title,
        "broken_operation": broken_operation,
        "overall_pass": overall_pass,
        "status": "completed" if overall_pass else "unresolved_gap",
    }
    if predictions:
        p0 = predictions[0]
        fm_data["prediction_id"] = p0.get("prediction_id", "")
        fm_data["prediction_resolved"] = False
        fm_data["outcome"] = None
        if len(predictions) > 1:
            fm_data["predictions"] = [
                {
                    "prediction_id": p.get("prediction_id", ""),
                    "claim": p.get("claim", ""),
                    "prediction_resolved": False,
                    "outcome": None,
                }
                for p in predictions
            ]

    fm = yaml.safe_dump(fm_data, sort_keys=False).strip()
    body = sanitize_obsidian_markdown(
        f"# {title}\n\n"
        f"## Final Defended Thesis\n{final_thesis}\n\n"
        f"## 4-Part Hard Falsifier\n{falsifier}\n\n"
        f"## Structure-Mapped Transfer Law\n{transfer_law}\n"
    )
    atomic_vault_write(target, f"---\n{fm}\n---\n\n{body}\n")
    return target


def write_math_drill_log(
    *,
    vault_path: Path,
    session_id: str,
    topic_slug: str,
    title: str,
    exercises: list[dict[str, Any]],
) -> Path:
    """Write a Track A math-drill completion summary to 04_Debate_Logs/."""
    ensure_vault_structure(vault_path)
    date_prefix = utc_now_iso()[:10]
    short_id = session_id[:8]
    target = vault_path / "04_Debate_Logs" / f"{date_prefix}_{topic_slug}_{short_id}_MathDrillLog.md"
    fm = yaml.safe_dump(
        {
            "session_id": session_id,
            "date": date_prefix,
            "track": "math_drill",
            "topic_slug": topic_slug,
            "title": title,
            "exercises_solved": sum(1 for e in exercises if e.get("solved")),
            "exercises_total": len(exercises),
            "overall_pass": all(bool(e.get("solved")) for e in exercises),
            "status": "completed",
        },
        sort_keys=False,
    ).strip()

    lines = [f"# {title} — Math Drill Completion Log", ""]
    for idx, ex in enumerate(exercises, start=1):
        lines.append(f"## Exercise {idx} ({ex.get('kind', 'computational')})")
        lines.append(ex.get("prompt_md", ""))
        lines.append("")
        lines.append(f"- **Canonical Answer:** `{ex.get('canonical_answer', '')}`")
        lines.append(f"- **Attempts:** {ex.get('attempts', 1)}")
        lines.append(f"- **Status:** {'SymPy Verified' if ex.get('solved') else 'Incomplete'}")
        lines.append("")

    body = sanitize_obsidian_markdown("\n".join(lines))
    atomic_vault_write(target, f"---\n{fm}\n---\n\n{body}\n")
    return target


def write_puzzle_log(
    vault_path: Path,
    *,
    puzzle_id: str,
    source_collection: str,
    title: str,
    answer_expr: str,
    reasoning_text: str,
    clues_used: int,
    attempts: int,
    feedback: str,
) -> Path:
    """Write a Track C Puzzle Armory solve summary to 04_Debate_Logs/."""
    ensure_vault_structure(vault_path)
    date_prefix = utc_now_iso()[:10]
    safe_id = re.sub(r"[^A-Za-z0-9_-]+", "_", puzzle_id)[:48]
    target = vault_path / "04_Debate_Logs" / f"{date_prefix}_{safe_id}_PuzzleLog.md"
    fm = yaml.safe_dump(
        {
            "puzzle_id": puzzle_id,
            "date": date_prefix,
            "track": "puzzle_armory",
            "source_collection": source_collection,
            "title": title,
            "clues_used": clues_used,
            "attempts": attempts,
            "status": "solved",
        },
        sort_keys=False,
    ).strip()

    lines = [
        f"# {title} — Puzzle Armory Solve Log",
        "",
        f"- **Source:** {source_collection}",
        f"- **Puzzle ID:** `{puzzle_id}`",
        f"- **Clues Used:** {clues_used} / 3",
        f"- **Attempts:** {attempts}",
        "",
        "## Submitted Answer",
        f"`{answer_expr or '(reasoning only)'}`",
        "",
        "## Reasoning",
        reasoning_text or "(none provided)",
        "",
        "## Verification Feedback",
        feedback or "Verified",
        "",
    ]
    body = sanitize_obsidian_markdown("\n".join(lines))
    atomic_vault_write(target, f"---\n{fm}\n---\n\n{body}\n")
    return target


def update_dashboard_home(vault_path: Path, store: StateStore) -> Path:
    ensure_vault_structure(vault_path)
    with store.read_conn() as conn:
        sessions = conn.execute(
            "SELECT session_id, title, mode, state, updated_at FROM sessions ORDER BY updated_at DESC LIMIT 10"
        ).fetchall()
    lines = ["# Nalanda-Oxford Active Thinking Studio — Home", "", "## Recent Sessions"]
    for s in sessions:
        lines.append(f"- **{s['title']}** (`{s['mode']}`, `{s['state']}`) — `{s['session_id']}`")
    home_p = vault_path / "00_Dashboard" / "Home.md"
    atomic_vault_write(home_p, "\n".join(lines) + "\n")
    return home_p


async def pull_back_predictions(vault_path: Path, store: StateStore) -> int:
    """Read Obsidian-edited prediction_resolved / outcome frontmatter matched by prediction_id."""
    import asyncio

    def _scan_files() -> list[tuple[str, str]]:
        vp = ensure_vault_structure(vault_path)
        res: list[tuple[str, str]] = []
        for md_file in (vp / "04_Debate_Logs").glob("*.md"):
            text = md_file.read_text(encoding="utf-8", errors="ignore")
            if not text.startswith("---"):
                continue
            parts = text.split("---", 2)
            if len(parts) < 3:
                continue
            try:
                meta = yaml.safe_load(parts[1]) or {}
            except yaml.YAMLError:
                continue
            entries = []
            if meta.get("prediction_id"):
                entries.append(
                    (meta.get("prediction_id"), meta.get("prediction_resolved"), meta.get("outcome"))
                )
            for p in meta.get("predictions") or []:
                if isinstance(p, dict) and p.get("prediction_id"):
                    entries.append(
                        (p.get("prediction_id"), p.get("prediction_resolved"), p.get("outcome"))
                    )
            for pid, resolved, outcome in entries:
                if pid and resolved is True and outcome in ("true", "false", "ambiguous"):
                    res.append((str(pid), str(outcome)))
        return res

    matches = await asyncio.to_thread(_scan_files)
    updated = 0
    for pid, outcome in matches:
        await store.resolve_prediction(pid, outcome)
        updated += 1
    return updated
