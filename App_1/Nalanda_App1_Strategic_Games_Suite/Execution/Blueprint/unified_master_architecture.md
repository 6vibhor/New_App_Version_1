# Unified Master Architecture — Nalanda-Oxford Active Thinking Studio

**Document Status:** Decision-Locked v2 (LanceDB + SQLite WAL Preserved, 12-Module Python Routing Locked)  
**Date:** 2026-11-29  
**Target Operator:** Solo non-technical learner on a personal laptop (macOS / Windows)  
**Core Invariant:** Python is the deterministic boss; Nemotron LLMs are strictly bounded workers called by Python. Your nearly finished **LanceDB (`library.lancedb/`) + SQLite WAL (`catalog.sqlite`)** embeddings are treated as **sacred and non-destructive** (zero re-embedding).

---

## 1. Decision Register: What Is KEPT vs. What Is CHANGED / REJECTED

| Original Hypothesis / Asset | Verdict | Binding Decision & Rationale |
| :--- | :--- | :--- |
| **Existing LanceDB (`library.lancedb/`) + SQLite WAL (`catalog.sqlite`) & Nearly Finished Embeddings** | **KEPT (LOCKED)** | Zero rebuild, zero re-embedding. Existing book table (`books_chunks`) stays **strictly frozen** for read-only queries. All live web research goes into a **dedicated companion LanceDB table (`live_research_chunks`)** inside the same `library.lancedb/` directory—eliminating O(N) global FTS rebuilds and protecting your finished book embeddings. |
| **Existing 3 Python Files (`rag_store.py`, `live_assembler.py`, `debate_engine.py`)** | **KEPT & SURGICALLY PATCHED** | Preserved as the core retrieval/assembly/audit layer and patched in-place to fix FTS filter bypasses, SQL interpolation, RRF stacking, double SQLite hydration, greedy `break` truncation, stale `"Gemini Hydrogen"` prompts, and `<think>`/`json.loads` crashes. |
| **Existing 7-Module Control Plane (`nemotron_control_plane.zip`, 19/19 tests)** | **KEPT & HARDENED** | Upgraded with Wave-2 fixes: compliant single-account `<= 32 RPM` AIMD scheduler, always-on `Lightning 30B` semantic intake, locked 7-tier anti-hint-farming precedence (`Zombie` never routes to Stuck Ladder), Buffer-Then-Emit SSE, rolling 3-turn drip check, sealed `MICRO_REPAIR`, and shared `SQLiteWriteQueue`. |
| **Google AI Studio Build + Cloudflare Tunnel** | **REJECTED** | Quick Tunnels block SSE and rotate URLs; Named Tunnels require a custom domain; Cloudflare's 100–125s `524` timeout kills `Ultra 550B`; remote iframes add CORS/cache bugs and public internet exposure. **Replaced with:** FastAPI on `127.0.0.1:8788` directly serving a pre-built local React SPA on the same origin. Optional Phase-2 mobile sparring uses `tailscale serve --bg 8788`. |
| **4-Account NIM Key Striping (140–160 RPM)** | **REJECTED** | NVIDIA NIM enforces limits **per account** (~40 RPM dynamic, zero `Retry-After` headers) and prohibits multi-account circumvention under Section 4.8 of its Trial ToS. **Replaced with:** Compliant single-account NIM lane (`<= 32 RPM` headerless AIMD + fast-429 circuit breaker) + 1 optional cloud fallback (`OpenRouter` or `Gemini API`). |
| **Self-Hosted SearXNG (Docker) + 9-API Sprawl** | **REJECTED** | Docker SearXNG gets CAPTCHA-suspended on residential IPs, and 9 accounts guarantee Day-1 fatigue. **Replaced with:** Zero-Docker Python research using **1 free search key (`Tavily`, 1,000 cr/mo, no card)** + zero-key open feeds (**Google News RSS**, **Crossref**, **arXiv**, **Wikipedia**). |
| **Gemini Hydrogen High as Live Runtime Examiner** | **CHANGED** | Antigravity IDE (Gemini 4 Hydrogen High) is strictly **Build-Time** (builds/maintains code). **Runtime** is 100% FastAPI + Python Control Plane + Nemotron NIM (with optional `EXAMINER_BACKEND=gemini_api` HTTP fallback). |
| **Background OS Daemons (`launchd` / Task Scheduler) & Tray App in v1** | **DEFERRED** | Replaced in v1 with a single double-clickable desktop launcher (`Start_Studio.command` / `Start_Studio.bat`) + one-click **"Shut Down Studio"** button in the web header. |
| **Obsidian Reading Room + Hard Spoiler Firewall** | **KEPT & HARDENED** | Zero community plugins (native Obsidian Properties, Backlinks, Bookmarks, and Obsidian Bases + backend-regenerated `00_Dashboard/Home.md`). Strict physical separation: `~/Documents/ObsidianVault/` (synced to phone) vs. `~/.nke_private/` (`chmod 0700`, never synced). |

---

## 2. Complete 12-Module Python Ownership & Routing Map

`nemotron_control_plane/models.py` serves as the shared Pydantic schema layer; the 12 runtime modules below enforce strict Python-driven deterministic routing:

| Module | Owns | Calls | Called By |
| :--- | :--- | :--- | :--- |
| `nemotron_control_plane/models.py` *(shared)* | Pydantic schemas (`SessionState`, `ClosureGates`, `IntakeSignal`, `AmmoSlice`, `PackManifest`, `SealedConceptBlocklist`, `QuantClaim`) | None | All modules |
| `nemotron_control_plane/storage.py` | `StateStore`, single-writer `SQLiteWriteQueue` (`catalog.sqlite` WAL), atomic JSON mirror, `assert_outside_vault()` | `sqlite3`, `models` | `server`, `debate_engine`, `live_assembler`, `cold_grader` |
| `nemotron_control_plane/router.py` | `ModelRegistry` (fixed API slugs), `ModelRouter.select_model()`, `SingleAccountAIMDScheduler` (`<= 32 RPM`), fast-429 circuit breaker + cloud fallback | `nim_proxy` | `debate_engine`, `live_assembler`, `cold_grader`, `live_researcher` |
| `nim_proxy.py` | HTTP transport & exact verified endpoint adapters (`/v1/parse` multipart, `ai.api.nvidia.com` OCR, Super-VL `reasoning_effort="low"`, Lightning `json_schema`, Ultra fenced JSON + LaTeX `\\` escape, OpenRouter/Gemini fallback) | External HTTPS APIs | `router` |
| `nemotron_control_plane/transition.py` | Pure 7-tier FSM `select_next_move()` (`P0`–`P6`) & single-slice `AmmoSlice` isolation | `models` | `debate_engine` |
| `nemotron_control_plane/linter.py` | Buffer-Then-Emit `lint_tutor_turn()`, stateful `<think>` strip, `60–140w`, `<= 1 ?`, imperative smuggling, verbatim quote anchor, seal-time atomic blocklist, 3-turn rolling cosine drip check, `run_with_bounded_retry()` | `router`, `rag_store`, `models` | `debate_engine`, `cold_grader` |
| `nemotron_control_plane/quant_verifier.py` | Safe AST-to-SymPy claim evaluator (zero `eval()`, 2s timeout; Finance, Economics, Game Theory) | `sympy`, `ast` | `debate_engine` |
| `nemotron_control_plane/cold_grader.py` | `ColdGradingFSM`, HMAC/SHA-256 `unseal_rubric()`, nonce-tagged submission wrapper, 2-pass Yin et al. audit, deterministic `recompute_pass_verdict()`, sealed `MICRO_REPAIR` (`<= 15w`) | `router`, `linter`, `storage` | `server`, `debate_engine` |
| `live_researcher.py` | Phase-0 Epistemology Recon (`Bolt E4B`), Tavily + zero-key open feeds, SSRF-proof & DoS-proof 1-hop fetcher (`PyMuPDF` 512 MB / 15s subprocess), 0–100 anti-SEO-slop scoring (cutoff `>= 55`), nonce wrapping | `router`, `storage`, `rag_store` | `live_assembler` |
| `rag_store.py` *(patched)* | Frozen read-only `books_chunks` queries + companion `live_research_chunks` upserts/TTL purge, prefiltered Vector + FTS, max-pooled RRF, safe Markdown trimming | LanceDB, `catalog.sqlite` | `live_assembler`, `linter`, `live_researcher` |
| `live_assembler.py` *(patched)* | Turn-0 async job runner: parallel `asyncio.gather` Leg-A (`live_research_chunks`) + Leg-B (`books_chunks`) collision, budget-aware span trimming, `Ultra 550B` 3-artifact synthesis, HMAC rubric sealing, Obsidian brief write | `live_researcher`, `rag_store`, `router`, `storage` | `server` (background job) |
| `debate_engine.py` *(patched)* | Sync `/turn` hot-path orchestrator + context-isolated 2-pass phase-gate & rubric audits (all `"Gemini Hydrogen"` prompts removed; all calls routed via `control_plane`) | `router`, `quant_verifier`, `transition`, `linter`, `storage`, `cold_grader` | `server` |
| `server.py` | FastAPI gateway (`127.0.0.1:8788`), static SPA serving, `Host`/`Sec-Fetch-Site`/cookie auth, sanitized error envelopes, SSE `Last-Event-ID` replay, dead-PID job reaper, sleep-jump watchdog, Obsidian sync | `storage`, `live_assembler`, `debate_engine`, `cold_grader` | Browser SPA |

---

## 3. Surgical Patch Plan for Your 3 Existing Python Files (Zero Re-Embedding)

### 3.1 `rag_store.py` (Non-Destructive LanceDB Companion Table Strategy)
1. **Freeze `books_chunks` & Add Companion `live_research_chunks` Table:** Never call `add_columns()` or rebuild FTS on your finished book table. Open `books_chunks` read-only for queries, and create a companion table `live_research_chunks` in `library.lancedb/` storing `markdown_text` directly (zero `catalog.sqlite` writes for ephemeral news, O(K) FTS rebuilds over ~50–500 rows, instant TTL purges via `live_table.delete("expires_at < ...")`).
2. **Eliminate SQL Filter Injection:** Add `_sanitize_token(val)` (`^[a-zA-Z0-9_\-:./]+$`) and `_build_where_clause(domains, source_types, topic_slug, now_iso)` replacing raw `f"array_has(domains, '{d}')"` interpolation.
3. **Enforce Prefiltering on FTS + Vector:** Apply `.where(where_clause, prefilter=True)` to **both** `query_type="fts"` and `query_type="vector"`, plus a lightweight Python post-filter assertion.
4. **Fix `index_book()` Lock Storms & Duplicates:** Lower semaphore from `10` to `4`, pre-delete `book_id` before insert, and gate `create_fts_index(..., replace=True)` + `optimize()` behind `defer_index_rebuild=True` (expose `finalize_books_index()` for one-shot post-batch rebuilds).
5. **Fix RRF Stacking & Rerank Clipping:** Replace additive `rrf_scores[pid] += score` with max-pooling (`max(prev, score) + 0.10 * min(prev, score)`), replace `markdown_text[:18000]` with paragraph/table-safe trimming, and allow up to `max_visual_pages=2` within the `400_000`-byte cap.

### 3.2 `live_assembler.py`
1. **Parallel Dual-Leg Collision:** Replace sequential `for q in queries:` with `asyncio.gather` over **Leg A** (`table_target="live"`, `topic_slug`) and **Leg B** (`table_target="books"`, `domains`), wrapping sync LanceDB calls in `asyncio.to_thread(..., return_exceptions=True)` with explicit budget quotas (`leg_a_ratio=0.45`, `leg_b_ratio=0.55`).
2. **Eliminate Double SQLite Hydration:** Use `span["expanded_markdown"]` returned by `rag.hybrid_retrieve_and_expand` directly; only fall back to `db.get_expanded_pages` if empty on Leg B. Leg A never touches `catalog.sqlite`.
3. **Replace Greedy `break` With Smart Trimming:** Remove `if (total_words + w_cnt) > max_words: break`; instead trim oversized spans at paragraph/table boundaries (`slot_cap = max(min_span_words, remaining_words // remaining_slots)`) so later competing-POV spans are never dropped.

### 3.3 `debate_engine.py`
1. **Remove `"Gemini Hydrogen"` & Direct HTTP Calls:** Replace all `"live examiner (Gemini Hydrogen)"` strings with `"Socratic Examiner"` and route every model call through `control_plane` (`router.py` / `nim_proxy.py`).
2. **Context-Isolated 2-Pass Audits:** Split `run_phase_gate_audit()` into Pass 1 (Cold Claim Extractor seeing only learner turns + `tombstoned_claims`) and Pass 2 (Cold Evidence Judge seeing only extracted claims + matched spans trimmed with `slice_markdown_safely(max_chars=60000)`). Fail closed (`overall_pass=False, fail_closed=True`) on any parse error.
3. **Hardened JSON Parser & Deterministic Verdict Recompute:** Replace bare `json.loads()` with `parse_llm_json()` (reject empty content -> strip `<think>...</think>` including unclosed tags -> extract fenced ```` ```json ```` block -> escape unescaped LaTeX backslashes `re.sub(r'(?<!\\)\\(?!["\\/bfnrtu])', r'\\\\', text)` -> Pydantic validate). Ignore LLM `"overall_pass"` booleans; recompute deterministically in Python against `tombstoned_claims`, gatekeepers, and thresholds.

---

## 4. Exact Upgrade Patches on Existing `nemotron_control_plane.zip`

- **`models.py`:** Add `IntakeSignal(zombie_match_id, obligation_conflict_id, thesis_delta, stall_signal, exit_intent, quant_claims)`, `confirm_forfeit: bool`, `rung4_transfer_passed: bool`, `rolling_turn_embeddings` (max len 3), `SealedConceptBlocklist(atomic_terms, numeric_tokens)`, and opaque `gap_pointer`.
- **`router.py`:** Replace `FourKeyProxyScheduler` with `SingleAccountAIMDScheduler(max_rpm=32)` + fast-429 circuit breaker + optional `OpenRouter`/`Gemini API` fallback; fix `ModelRegistry.BOLT_E4B` to `"nvidia/nemotron-3.5-bolt-e4b"`.
- **`transition.py`:** Lock 7-tier anti-hint-farming precedence: `P0 Intake Lint` > `P1 Explicit FINAL_CALL` (requires `confirm_forfeit=True` if open contradictions exist) > `P2 Zombie Confront` (cap 2; **never** routes to Stuck Ladder) > `P3 Obligationes Lock` > `P4 Verified SymPy Refute` (attaches as proof inside P2/P3 when co-occurring) > `P5 Stuck Ladder` (Rung-4 reset gated on `rung4_transfer_passed`) > `P6 Active-Move Rotation + Packet Cap`.
- **`linter.py`:** Enforce strict **Buffer-Then-Emit** (`stream=False` buffered `Super-VL 120B` -> full lint -> emit); add `check_sealed_blocklist()` (atomic concept + normalized numeric + SymPy canonical check) and `check_rolling_drip()` (3-turn rolling cosine check vs rubric vectors).
- **`cold_grader.py`:** Pass **only** opaque `gap_pointer` + verbatim learner excerpt to `Lightning 30B` during `MICRO_REPAIR` (never unsealed rubric criteria), and enforce `<= 15w` + `check_sealed_blocklist()`.
- **`storage.py`:** Funnel all writes into `catalog.sqlite` through one shared `SQLiteWriteQueue` (`asyncio.Queue` + `BEGIN IMMEDIATE` + `busy_timeout=10000`).

---

## 5. Step-by-Step Python vs. LLM Execution Flows

### Flow A — Turn-0 Async Job (`POST /api/runs`, `run_type="turn0_start"`)
1. **[Python `server.py` -> `storage.py`]** Validate `Host`/`Sec-Fetch-Site`/cookie; eagerly create `sessions(state='initializing')` + `jobs(status='queued', worker_pid, lease_expires_at)`; return `202 Accepted` in `< 50ms`.
2. **[Python `live_researcher.py` + LLM `Bolt E4B`]** Phase-0 epistemology recon -> Tavily + zero-key feeds -> SSRF-proof 1-hop fetch -> score `>= 55` -> upsert into LanceDB `live_research_chunks`.
3. **[Python `live_assembler.py` -> `rag_store.py`]** Parallel `asyncio.gather` dual-leg collision (`live_research_chunks` + frozen `books_chunks`) with budget-aware trimming.
4. **[LLM `Ultra 550B` via `nim_proxy.py`]** Synthesize `01_learner_brief.md`, `03_tutor_ammo.md`, and rubric JSON (fenced JSON + LaTeX escape + Pydantic).
5. **[Python `live_assembler.py` -> `storage.py`]** HMAC/SHA-256 seal `.sealed_rubric.b64`, extract `SealedConceptBlocklist`, write private files atomically (`~/.nke_private/sessions/<id>/`), sanitize & write `01_learner_brief.md` to `~/Documents/ObsidianVault/`, commit `sessions(state='active')` + `job_events(done)`.

### Flow B — Interactive `/turn` Sync Hot Path (`POST /api/session/{id}/turn`, `~4–8s`)
1. **[Python `server.py` -> `storage.py`]** Verify cookie & reject `409 Conflict` if `active_job_id IS NOT NULL`; load `SessionState` via WAL read-only connection.
2. **[Python `debate_engine.py`]** Run `P0` lexical intake lint (short-circuit deterministically on failure).
3. **[LLM `Lightning 30B` — Always-On]** Run `call_lightning_json()` (`enable_thinking=False`, strict `json_schema`, `~1s`) on **every** turn (including plain prose) -> `IntakeSignal`.
4. **[Python `quant_verifier.py`]** If `intake.quant_claims` is non-empty, evaluate via AST-to-SymPy (`< 30ms`).
5. **[Python `transition.py`]** Pure `select_next_move()` resolves `P0`–`P6` and selects at most **one** unused `AmmoSlice`.
6. **[LLM `Super-VL 120B` -> Python `linter.py`]** Buffered generation (`reasoning_effort="low"`, `stream=False`) -> strip `<think>` -> `lint_tutor_turn()` (max 2 retries, then deterministic fallback).
7. **[Python `storage.py` -> `server.py`]** Commit updated `SessionState` + `turn_logs` via `SQLiteWriteQueue`, then emit vetted tutor response.

### Flow C — Fail-Closed Cold Grading (`POST /api/runs`, `run_type="final_grade"`)
1. **[Python `cold_grader.py`]** Enforce `ClosureGates` + HMAC/SHA-256 `unseal_rubric()` (abort fail-closed on tamper).
2. **[LLM `Ultra 550B` via `nim_proxy.py`]** Wrap submission in cryptographic nonce tags; run context-isolated 2-pass Yin et al. audit (`call_ultra_json()`).
3. **[Python `cold_grader.py`]** Recompute `PASS`/`FAIL` deterministically in Python (LLM `overall_pass` ignored).
4. **[Python + LLM `Lightning 30B`]** On `COMPLETE_DENIED` (`micro_repair_count < 2`), emit sealed `<= 15w` `MICRO_REPAIR` from opaque `gap_pointer` only.
5. **[Python `storage.py` -> Obsidian]** On `COMPLETE_OK` (or `--unresolved-gap` after cap 2), persist `rubric_audits` + `predictions`, write sanitized `04_Debate_Logs/` + `03_Reference_Vaults/` hubs + `00_Dashboard/Home.md`.

---

## 6. Simplified Daily Study Workflow (< 30 Seconds Overhead)

1. **Launch (5s):** Double-click `Start_Studio.command` (macOS) or `Start_Studio.bat` (Windows) -> browser opens `http://127.0.0.1:8788` already authenticated.
2. **Pick Rep (5s):** Click **"Start Next Unit"** (from your 1,107-unit / 37-conundrum queue) OR enter any live conundrum (*wedding gold timing*, *Himalayan hydro dams*, *SIR & Delimitation*).
3. **Read With Paper as RAM (10–20 min):** Read the clean brief in Obsidian (laptop or synced phone) with blank paper beside you; `03_tutor_ammo.md` and `.sealed_rubric.b64` stay physically invisible in `~/.nke_private/`.
4. **Spar Live (15–25 min):** Debate turn-by-turn (`~4–8s`/turn) in the split-screen cockpit.
5. **Close & Compound (5s):** Submit Final Thesis -> 2-pass `Ultra 550B` Cold Grader runs -> Obsidian logs, Transfer Laws, Broken Premises, and Predictions auto-update -> click **"Shut Down Studio"**.
