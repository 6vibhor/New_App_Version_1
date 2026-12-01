# App 1: Nalanda Strategic Crucible (`Nalanda_App1_Strategic_Games_Suite`)

**Port:** `http://127.0.0.1:8781`  
**Suite:** 4 Non-Ergodic Strategic Games · 5,760 Orthogonal Axiom Worlds · 4-Phase 30-Minute Progressive Difficulty Ramp (`progressive_30m`) · 6-Chapter Full-Page Interactive Tutorial Academy (`/tutorials`) · 4-Key Parallel NVIDIA NIM Multi-Agent Orchestrator

---

## 1. Quick Start & One-Click Launchers

You can launch **App 1: Nalanda Strategic Crucible** directly into a dedicated Google Chrome `--app` window using any of the root launchers:

- **Windows:** Double-click `Start_App1_Strategic_Crucible.bat` (or `Start_Studio.bat`)
- **macOS / Linux:** Double-click or run `./Start_App1_Strategic_Crucible.command` (or `./Start_Studio.command`)
- **Python Standalone Launcher:** Run `python installer/launcher.py`

### What Happens on Launch
1. Ensures your private state directory (`~/.nke_private`) and cryptographic session token (`~/.nke_private/.auth_token`) exist.
2. Starts the FastAPI backend (`backend.server:app`) on `http://127.0.0.1:8781`.
3. Polls `GET /api/health` until ready, then opens Google Chrome in chromeless application mode (`--app="http://127.0.0.1:8781/auth/bootstrap?token=..."`), which sets an `HttpOnly` SameSite session cookie and redirects to the Strategic Crucible workbench.

---

## 2. The 4 Non-Ergodic Strategic Games

| Game # | Game ID | Title | Topology & Core Domain Physics |
| :--- | :--- | :--- | :--- |
| **Game I** | `mandala_mandate` | **Mandala of the Shifting Mandate** | 7 Province Nodes (`P0..P6`), 12 Conductance Arteries (`w_ij ∈ {+1, 0, -1}`), 3 Rival Polyhedra (`wei`, `shu`, `wu`), 4-Horizon Epoch Wheel (`T+0..T+3`), and 5,760 Orthogonal Axiom Worlds (`12 D1 × 10 D2 × 8 D3 × 6 D4`). |
| **Game II** | `sovereign_clearinghouse` | **Sovereign Clearinghouse: Shadow-Price & Liquidity Crucible** | 8 Market Sectors (`S0..S7`), 12 Clearing Conduits, Order-Book Beams (`θ_m ∈ {-2..+2}` encoding clearing ratios `1:3` to `3:1`), Shadow Prices (`λ`), Liquidity Spread (bps), Contagion Stress Index, and 3 Market-Maker Rivals (`medici_syndicate`, `fugger_consortium`, `genoa_banco`). |
| **Game III** | `causal_panopticon` | **Causal Panopticon: Bayesian Intervention & Counter-Deception Web** | 9-Node Tripartite Causal Network (`U1..U3` Upstream Sources, `M1..M3` Intermediate Relays, `C1..C3` Critical Cores), 6 Candidate DAGs (`G1..G6`), Pearl Rung-1 `OBSERVE` vs. Rung-2 `do(X)` Interventions (`MODE_B` / `MODE_C`), Shannon Entropy (`H` in bits), and Berkson Collider Traps. |
| **Game IV** | `chronos_reactor` | **Chronos Reactor: Coupled Stock-Flow & Tail-Risk Cascade Engine** | 8 Interlocked Reactor Chambers (`S1,S2` Cryo-Reservoirs, `F1,F2` Injector Furnaces, `R1,R2` Catalytic Torus Rings, `D1,D2` 3-Tick FIFO Delay Pipelines), Endogenous Slag Fouling (`s ∈ {0..3}`), 3-Turn Fat-Tailed Seismograph Horizon, and Taleb Convex Antifragility Index (`AF`). |

---

## 3. The 30-Minute Progressive Difficulty Climb (`progressive_30m`)

To prevent cognitive overload on Turn 1 while preserving full Grandmaster depth by Turn 10, every game supports the **`progressive_30m`** preset (the default onboarding mode):

### Phase 1 · Foundation / Apprentice Mode (`0–10 min` · `Turns 1–3`)
- **Complexity Dampeners:** `shock_multiplier == 0.35`, `fog_of_war_active == False` (all 12 arteries/conduits probed and visible with `σ_obs = 0.0`), and rivals held at **Level-0 passive `FORTIFY`**.
- **2 Primary Levers Active:** Players focus exclusively on **Lever 1** (`MODE_A_TACTICAL_VECTOR` immediate `T+0`/`T+1` resource injection) and **Lever 2** (wiring Slot 1 Spatial Law + locking the **White Prediction Cube** to earn the `+1 Cyan` Emerald Precision Dividend).
- **Auto-Stabilized Secondary Levers:** Slot 2 Thermodynamic Law, Slot 3 Rival Prediction, and Obsidian Falsifier Slots are automatically pre-seeded and stabilized (`secondary_levers_auto_stabilized == True`).
- **Live Guided Coach Preview:** The inline Guided Coach (`guided_coach_preview` / `POST /api/strategy/guided-preview`) computes exact deterministic `T+1` stock projections so players can verify conservation arithmetic before committing.

### Phase 2 · Secondary Mechanics Unlock (`10–20 min` · `Turns 4–6`)
- **Turn 4 Unlock & Oncoming Briefing Banner:** At Turn 4, the workbench surfaces the **`oncoming_mechanic_briefing`** banner explaining how to weld permanent `T+1` converters using **`MODE_B_TABLEAU_WELD`** across Institutional Tableau Slots `#1–#3`, and how to arm the **Obsidian Falsifier Cube** before Turn 6.
- **Turn 6 Constitutional Axiom Torque (+60°) & Bimodal Hegemony Reset:** At Turn 6, the Mandate Polygon rotates `+60°` to a new `D4` Victory Charter (`player_hegemony_share >= 0.30` converts into `+1.0` permanent Victory Pillar while shedding `32%` frontier overextension). Any un-amputated Mode B weld forged under the Turn 0–5 charter inverts into a parasitic **Zombie Engine**—unless the armed **Obsidian Falsifier Cube** automatically amputates it in `0` actions (`+1 Cyan`, `-1 Violet`).
- **Dampeners:** `shock_multiplier == 0.65`, `fog_of_war_active == False`, Rival cognitive depth `Level-1` (`FORTIFY`, `TRADE`).

### Phase 3 · Partial Fog & Adversarial Counter-Moves (`20–30 min` · `Turns 7–9`)
- **Turn 7 Unlock & Oncoming Briefing Banner:** At Turn 7, the Phase 3 **`oncoming_mechanic_briefing`** banner introduces **Partial Observation Fog of War** (`fog_of_war_active == True`, Gaussian observation noise `σ_obs = 0.25` on unprobed perimeter conduits) and **4-Key Parallel NVIDIA NIM Level-2/3 Adversarial Counter-Moves** (`STRIKE`, `SUBVERT`, `TRADE`, `FORTIFY`).
- **Mode C Polyhedron Pivot:** Players unlock **`MODE_C_POLYHEDRON_PIVOT`** to actively probe/invert conduit polarity (`w_ij`), rotate rival polyhedra to `TRADE`, scrub reactor slag, or execute Rung-2 `do(X)` causal surgeries.
- **Dampeners:** `shock_multiplier == 0.85`, `fog_of_war_active == True`, Rival cognitive depth `Level-2/3`.

### Phase 4 · Full Grandmaster Crucible (`30+ min` · `Turns 10–12`)
- **Full Tail-Risk Regime Shocks:** At Turn 10, `shock_multiplier == 1.0`, `observation_noise_sigma == 0.40`, and Rival cognitive depth escalates to **Level-4 Counterfactual Regret Minimization (`CFR_meta`)** with automatic anti-leader coalitions when `player_hegemony_share > 0.38`.
- **Non-Linear Boundary Hazards & Sabha Viva Voce Triggers:** Full enforcement of non-linear phase transitions (`non_linear_boundary_hazards`) and Socratic **Sabha Viva Voce** oral defense audit triggers (`sabha_viva_voce_audit_triggers`).

---

## 4. Dedicated Full-Page Interactive Tutorial Academy (`/tutorials` & `/tutorials/:gameId`)

Accessible from the top navigation bar (**Tutorial Academy**) or the **Open Full-Page 6-Chapter Tutorial Academy** button inside the Progressive Ramp bar:

- **API Endpoints:**
  - `GET /api/strategy/tutorials` — Returns the full 6-chapter Academy curriculum and 4-phase `progressive_30m` specification across all 4 games.
  - `GET /api/strategy/tutorials/{game_id}` — Returns the game-specific 6-chapter curriculum and `progressive_30m_ramp` timeline for `mandala_mandate`, `sovereign_clearinghouse`, `causal_panopticon`, or `chronos_reactor`.
  - `POST /api/strategy/guided-preview` — Computes real-time deterministic Guided Coach `T+1` stock and domain metric previews for the interactive sandbox.
- **The 6 Progressive-Disclosure Chapters per Game:**
  1. **Chapter 1 (`CH1_STRATEGIC_PREMISE_AND_INVARIANTS`):** Epigraph, Strategic Premise, and formal quantitative Win & Loss Invariants.
  2. **Chapter 2 (`CH2_STATE_VECTOR_AND_GOVERNING_EQUATIONS`):** Formal LaTeX State-Vector Tuple (`S_t`), state components, and step-by-step Governing Conservation & Transition Equations.
  3. **Chapter 3 (`CH3_30M_PROGRESSIVE_RAMP_ROADMAP`):** Complete 4-Phase (0–10m, 10–20m, 20–30m, 30+m) progressive difficulty roadmap table.
  4. **Chapter 4 (`CH4_WORKED_WALKTHROUGH_TURNS_1_TO_4`):** Interactive Turn 1 → Turn 4 worked numerical walkthrough showing initial state snapshots, Ex-Ante Model Locks, committed actions, and step-by-step numerical resolution.
  5. **Chapter 5 (`CH5_LEVER_AND_CARD_SYNERGY_MATRIX`):** High-yield primary + partner lever combinations and quantitative yields.
  6. **Chapter 6 (`CH6_FAILURE_TRAPS_AND_VIVA_VOCE_PREP`):** Classic non-ergodic failure traps, countermeasures, and Sabha Viva Voce examiner prompts with model quantitative defenses.

---

## 5. Automatic Chrome Open/Close Server Lifecycle

App 1 includes a zero-orphan browser lifecycle manager so the background Python Uvicorn process shuts down automatically when you close the app window:

1. **Active Tab Heartbeat (`POST /api/lifecycle/heartbeat`):** Every open tab sends a lightweight heartbeat every `7 seconds` with its unique `client_id`, active route, and visibility state.
2. **Instant Close Beacon (`POST /api/lifecycle/client-closed`):** On `pagehide` / `beforeunload`, the browser fires `navigator.sendBeacon("/api/lifecycle/client-closed", ...)` to deregister the closing tab immediately.
3. **12-Second Refresh Grace Period & 28-Second Watchdog:**
   - If the last active tab closes (`remaining_clients == 0`), the server waits **12 seconds** so `F5` / `Cmd+R` page reloads reconnect seamlessly without killing the server.
   - If no tab reconnects within 12 seconds (or if all heartbeats cease for 28 seconds) and no background job is running, the lifespan watchdog cleanly terminates the Uvicorn server (`SIGTERM`).
4. **Live Toggle (`GET /api/lifecycle/config` & `POST /api/lifecycle/config`):** You can inspect or toggle `auto_shutdown_on_close` at any time from the TopBar **`Auto-Close ON/OFF`** pill.

---

## 6. Verification & Automated Test Suite

Run the comprehensive multi-turn progressive difficulty and Tutorial Academy test suite:

```bash
pytest tests/test_app1_progressive_30m_and_tutorials.py tests/test_strategy_mandala_engine.py -v
```
