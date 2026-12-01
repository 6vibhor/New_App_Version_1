# App 3: Nalanda Knowledge Pack & Quantitative Math Lab (Port 8783)

## Overview
Dedicated standalone application for **Track 1A (Deep 70/30 Knowledge Pack Synthesis & Apple-Editorial Reading Room)** and **Track 1B (Quantitative Math & Logic Drill Lab)**.

## Core Architectural Upgrades
1. **Innermost Layer — 70/30 Progressive-Disclosure Knowledge Pack Engine (`live_assembler.py`, `content_depth_engine.py`, `live_researcher.py`)**:
   - Synthesizes ~8,000-word study packs combining **70% Canonical Foundational Theory** and **30% Empirical Collision Cases** (Delta-RAG via 3-key Tavily failover + LanceDB/SQLite FTS5).
   - Structured into 8 progressive-disclosure section slots with 3-bullet Executive Digests, formal derivations, first-principles intuition callouts, and historical failure post-mortems.
2. **Innermost Layer — 3-Tier Progressive Difficulty Quant Math Engine (`math_drill_engine.py`, `quant_verifier.py`)**:
   - Progressive Difficulty Climb across **Tier 1 (Foundation Warmup)** -> **Tier 2 (Intermediate Synthesis)** -> **Tier 3 (Oxford Tutorial / Olympiad Mastery)**.
   - 4-Step Socratic Hint Ladder (`Conceptual Anchor` -> `Structural Setup` -> `Intermediate Invariant` -> `Near-Terminal Check`) guarded by a 5-vector zero-leak symbolic & AST verifier.
3. **Middle Layer — Auto-Start & Auto-Close Browser Lifecycle (`Port 8783`)**:
   - Starting `Start_App3_Knowledge_Math_Lab.bat` (Windows), `./Start_App3_Knowledge_Math_Lab.command` (macOS/Linux), or `python installer/launcher.py` automatically boots FastAPI on `127.0.0.1:8783` and opens Chrome.
   - Closing the Chrome window/tab sends `navigator.sendBeacon('/api/lifecycle/client-closed')` and cleanly shuts down the backend server after a 12-second F5-refresh grace period (while automatically deferring shutdown if a background Knowledge Pack synthesis job is running).
4. **Outermost Layer — Apple Human Interface Guidelines (Clarity, Deference, Depth)**:
   - Refined Warm Obsidian (`#090A0F`), Cupertino Translucent Glass (`backdrop-filter: blur(24px)`), Warm Ivory (`#F5F5F7`), and Sovereign Gold (`#E5B84B`) design.
   - Includes **Focused Progressive Mode** in the Reading Room (collapsible chapter accordions + 3-bullet Executive Digests) and compact domain filter dropdowns.
