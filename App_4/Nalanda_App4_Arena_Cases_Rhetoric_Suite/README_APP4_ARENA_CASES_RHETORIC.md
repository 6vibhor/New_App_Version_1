# App 4: Nalanda Arena — Puzzle Armory, Case Engine & Executive Rhetoric Studio (Port 8784)

## Overview
Dedicated standalone application for **Track 3 (1,000-Puzzle Epistemic & Game-Theoretic Armory)**, **Track 4 (Unconventional Command & Executive Case Engine)**, and **Track 5 (Written & Spoken Executive Rhetoric Studio)**.

## Core Architectural Upgrades
1. **Innermost Layer — Epistemic Puzzle Armory (`puzzle_engine.py`)**:
   - 4-Tier Progressive Difficulty Ramp (`Warmup Tier 1` -> `Tactical Tier 2` -> `Olympiad Tier 3` -> `Grandmaster Tier 4`) so learners start with high-clarity foundational invariants and scale smoothly in complexity.
   - Multi-agent Socratic clue generator with strict zero-leak verification and a 5-class Epistemic Error Taxonomy (`Boundary Error`, `Invariant Miss`, `Equivocation`, `Base-Rate Neglect`, `Non-Monotonic Jump`).
2. **Innermost Layer — Unconventional Command Case Engine (`case_engine.py`, `unconventional_command_cases.py`)**:
   - Multi-turn adversarial decision crucible auditing quantitative invariants, second-order incentive side-effects, and resurrected zombie premises, generating dynamic ministerial/board pushback and surgical micro-repair prompts.
3. **Innermost Layer — Written & Spoken Executive Rhetoric Studio (`written_comm_engine.py`, `cold_grader.py`)**:
   - Multi-agent rhetorical analysis evaluating Minto Pyramid SCQA structure, Aristotelian Logos/Ethos/Pathos balance, epistemic hedging vs. decisiveness, and line-by-line surgical rewrite critiques.
4. **Middle Layer — Auto-Start & Auto-Close Browser Lifecycle (`Port 8784`)**:
   - Starting `Start_App4_Arena_Cases_Rhetoric.bat` (Windows), `./Start_App4_Arena_Cases_Rhetoric.command` (macOS/Linux), or `python installer/launcher.py` automatically starts FastAPI on `127.0.0.1:8784` and launches Chrome.
   - Closing Chrome triggers `navigator.sendBeacon('/api/lifecycle/client-closed')` and cleanly shuts down the server after a 12-second refresh grace period.
5. **Outermost Layer — Apple Human Interface Guidelines (Clarity, Deference, Depth)**:
   - Warm Obsidian (`#090A0F`), Cupertino Translucent Glass (`backdrop-filter: blur(24px)`), Warm Ivory (`#F5F5F7`), and Sovereign Gold (`#E5B84B`) palette with collapsible progressive-disclosure drawers for Dossier Exhibits, Quantitative Invariants, Socratic Clues, and Cold-Grading Rubrics.
