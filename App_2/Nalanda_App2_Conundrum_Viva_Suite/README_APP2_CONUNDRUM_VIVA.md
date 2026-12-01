# Nalanda App 2: Conundrum & Viva Voce Disputation Studio (`master_conundrum_viva` & `conundrum_spar`)

**Default Port:** `http://127.0.0.1:8782`  
**Launchers:** `Start_App2_Conundrum_Viva_Studio.bat` (Windows) · `Start_App2_Conundrum_Viva_Studio.command` (macOS/Linux) · `Start_Studio.bat` / `Start_Studio.command`

---

## 1. Multi-Agent Dialectical Engine Architecture (NVIDIA NIM Control Plane)

App 2 runs a zero-shortcut multi-agent dialectical pipeline powered by the 4-key NVIDIA NIM failover router (`NVIDIA_API_KEY` .. `NVIDIA_API_KEY_4`) and 3-key Tavily Delta-RAG failover (`TAVILY_API_KEY` .. `TAVILY_API_KEY_3`):

| Sub-Engine | Primary NIM Model | Dialectical Role |
| :--- | :--- | :--- |
| **Question Generation & Question Asking Engine** | `ULTRA` (`nvidia/nemotron-3-ultra-550b-a55b`) | Synthesizes **Socratic Maieutic** (midwifery of latent premises) and **Nyaya Vitanda** (*Prasanga* destructive refutation of incoherent assumptions) questions targeting the weakest axis in the learner's 12-axis epistemic phase-space vector. |
| **Argument Generation & Argumentation Engine** | `SUPER_TEXT` (`nvidia/nemotron-3-super-120b-a12b`) | Generates a tri-vector adversarial bundle on every turn: (1) **Purvapaksa Steelman Counter-Model**, (2) **Popperian Falsificationist Challenger** (crucial experiment + 4-part falsifier demand), and (3) **Empirical Historical/Institutional Counter-Example**. |
| **Answer Analysis & Answer Asking Engine** | `LIGHTNING` (`nvidia/nemotron-3.5-lightning-30b-a3b`) + `SUPER_TEXT` | Performs deep semantic decomposition of learner arguments into 5 formal dimensions: **(a) Explicit Claim**, **(b) Deductive/Inductive Warrant** (with Nyaya *Hetvabhasa* fallacy diagnosis), **(c) Unstated Assumption / Hidden Premise** (smuggled co-premise, *ceteris paribus* fragility, Lucas Critique vulnerability), **(d) Causal/Quantitative Mechanism** (directed DAG edges `A -> M -> Y`, stock-flow inequality, omitted denominator/base rate), and **(e) Epistemic Blind Spot** + 12-Axis Phase-Space Vector update. |
| **3-Stage Interactive Thesis Forge** | `LIGHTNING` + `SUPER_TEXT` + `ULTRA` | **Stage 1 (Brick & Pillar Crystallizer):** Maps reasoning into 10 Universal Codex Thesis Bricks (`BRICK_01_ONTOLOGY` .. `BRICK_10_TRANSFER_LAW`) and 4 Load-Bearing Pillars (Cowan's $4\pm 1$ working-memory slots). **Stage 2 (4-Pathology Structural Audit):** Audits for *Internal Contradiction*, *Scope Overreach*, *Unfalsifiable Tautology*, and *Missing Counterfactual Bounds*. **Stage 3 (Popperian/Steelman Critique & Viva Architect):** Synthesizes tailored 5-Round *Viva Voce* challenges (`D01..D05`). |
| **Persona Fidelity & Zero-Leak Gate** | `REWARD` (`nvidia/llama-3.1-nemotron-70b-reward`) | Enforces Krishanji's composed, soft-spoken yet uncompromising Sabha mentor persona while blocking any leakage of sealed rubric terms or canonical causal chains. |

---

## 2. Core Dialectical Workflows & API Endpoints

### A. 70/30 Collision Pack, 35-Node Universal Codex & Non-Phased Guiding-Hand Reciprocity Loop
- **`GET /api/master-conundrum/catalog`**: Returns the 18-Axis Goldmine Conundrums catalog (`CON-2026-XBOX-001`, `CON-2026-GANDHI-002`, `CON-2026-GOLD-003`, `CON-2026-KODAK-004`, `CON-2026-COPULA-005`, `CON-2026-BOEING-006`) and the **35-Node Universal Codex Taxonomy** (`SYS-01` .. `CAUS-05`).
- **`POST /api/master-conundrum/sessions`** (alias `/api/master-conundrum/start`): Initializes an unbounded session (`1..200+` turns) with:
  - **70/30 Dialectical-Anomaly Starter Collision Pack**: 70% verified primary empirical telemetry and cohort tables + 30% deliberate negative-space cruxes.
  - **12-Axis Epistemic Phase-Space Vector**: Tracks `stasis_definition`, `abductive_framing`, `mece_orthogonality`, `causal_dag_rigor`, `stock_flow_dynamics`, `game_theoretic_incentives`, `quantitative_base_rates`, `incommensurable_tradeoffs`, `purvapaksa_steelman`, `popperian_falsifiability`, `crux_pillar_pruning`, and `isomorphic_transfer`.
  - **Non-Phased Guiding-Hand Reciprocity Loop from Turn 1**: At any turn, the learner can ask a probing question (triggering `ARCHETYPE_07_USER_DEEP_PROBE_AND_GUIDING_POINTER`, live Open-Box Delta-RAG source injection, and a Guiding-Hand *"Where to Look / What to Read"* pointer) or advance a causal strike.

### B. Unbounded Inquiry Turn, 5-Dimension Answer Analysis & 3-Stage Thesis Forge
- **`POST /api/master-conundrum/sessions/{session_id}/turn`**: Executes the 5-engine dialectical turn pipeline with O(1) every-5-turn `EpistemicStateLedger` compaction (`4,000`-token VMECA budget) and returns Socratic Maieutic / Nyaya Vitanda questions, Steelman/Popperian counter-arguments, and updated 12-axis scores.
- **`POST /api/master-conundrum/sessions/{session_id}/analyze-answer`**: Decomposes any learner utterance or turn into all 5 semantic dimensions (`explicit_claim`, `deductive_inductive_warrant`, `unstated_assumption`, `causal_quantitative_mechanism`, `epistemic_blind_spot`).
- **`POST /api/master-conundrum/sessions/{session_id}/thesis-forge`**: Runs the 3-stage Thesis Generation (`stage1_thesis_generation`), 4-Pathology Structural Analysis (`stage2_thesis_analysis`), and Popperian/Steelman Critique (`stage3_popperian_steelman_critique`) pipeline on demand.

### C. User-Controlled `[STOP & UPLOAD THESIS]` & 5-Round *Viva Voce* Defense (`D01..D05`)
- **`POST /api/master-conundrum/sessions/{session_id}/stop-and-upload-thesis`**: Transitions the session to `ADVERSARIAL_VIVA_DEFENSE` at any turn $t \in [1, \infty)$ and synthesizes 5 tailored adversarial cross-examination rounds:
  - `D01` · *The Boundary-Threshold Razor* (`boundary_threshold_razor`)
  - `D02` · *Hostile Out-of-Corpus RAG Counterexample* (`hostile_rag_counterexample`)
  - `D03` · *Toulmin Warrant & Hetvabhasa Inversion* (`toulmin_warrant_inversion`)
  - `D04` · *Cross-Domain Isomorphism Rupture* (`cross_domain_isomorphism_rupture`)
  - `D05` · *Tragic Cost & Fiduciary Skin-in-the-Game* (`tragic_cost_fiduciary_pledge`)
- **`POST /api/master-conundrum/sessions/{session_id}/viva-turn`** (alias `/defend`): Evaluates each defense rebuttal (`thesis_held`, `thesis_amended`, `thesis_falsified`) and compiles the truncation-free 100-Point Cold-Grader 5-Dimension Diagnostic Scorecard upon completion of `D05`.

---

## 3. Apple HIG Cupertino UI/UX & Progressive-Disclosure Drawers

The frontend (`frontend/src/pages/MasterConundrumPage.tsx`, compiled to `backend/static/assets/index-BzSdJeED.js`) implements an Apple HIG dark-obsidian Cupertino glass layout that keeps the center Socratic Dialogue & *Viva Voce* stream distraction-free while exposing three progressive-disclosure drawers and per-turn semantic inspection pills:

1. **Drawer 1 — 70/30 Collision Pack Reader (`showCollisionPackDrawer`)**:
   - Tabbed progressive-disclosure reader for the **70/30 Collision Pack** (with executive digest + 1-click full dossier expansion), **Guiding-Hand Reading Pointers** (*Where to Look* / *What to Read* / *Guiding Question*), and **Open-Box Delta-RAG Sources** with credibility badges and clickable external links.
2. **Drawer 2 — 3-Stage Thesis Forge & Popperian Critique (`showThesisForgeDrawer`)**:
   - Interactive 4-tab workbench: **Stage 1 (Thesis Generation & Brick/Pillar Crystallization)**, **Stage 2 (4-Pathology Structural Audit & Forge Readiness Score)**, **Stage 3 (Steelman Counter-Model, Popperian 4-Part Falsifier Challenger, Historical Counter-Example & 5-Round Viva Preview)**, and **Stop & Upload Thesis** (`.md`/`.txt` file upload or 1-click auto-compilation from locked pillars and codex bricks).
3. **Drawer 3 — 12-Axis Epistemic Phase-Space Radar & 4 Pillars (`showPhaseSpaceRadarDrawer`)**:
   - Houses the **12-Axis Epistemic Phase-Space Vector** progress bars, weakest-axis target badge, **4 Load-Bearing Pillars** editor (Cowan's $4\pm 1$ working-memory constraint), **10 Thesis Bricks** tracker, and **35-Node Universal Codex Taxonomy** activation matrix.
4. **Per-Turn Expandable 5-Dimension Answer Analysis Pills**:
   - Every learner turn in the dialogue stream includes an on-demand **"Inspect 5-Part Semantic Answer & Assumption Analysis"** toggle pill that renders Explicit Claim, Toulmin Warrant & Nyaya *Hetvabhasa* status, Smuggled Hidden Premise & Lucas Critique vulnerability, Causal DAG & Stock-Flow Mechanism, and Epistemic Blind Spot.

---

## 4. Auto-Start & Auto-Close Lifecycle on Port `8782`

- **Single-Click Auto-Start (`Start_App2_Conundrum_Viva_Studio.bat` / `.command`)**:
  - Automatically provisions `%USERPROFILE%\.nke_private` (or `~/.nke_private`) with `0700` permissions and a 256-bit `.auth_token`.
  - Starts the FastAPI/Uvicorn backend on `127.0.0.1:8782`, polls `/api/health` until ready, and launches the browser directly into `/auth/bootstrap?token=<TOKEN>` to set an `HttpOnly`, `SameSite=Strict` session cookie.
- **Heartbeat & Graceful Auto-Close Watchdog**:
  - Active browser tabs send periodic heartbeats to `POST /api/lifecycle/heartbeat` with their `client_id`.
  - When a browser tab closes, `navigator.sendBeacon` fires `POST /api/lifecycle/client-closed`.
  - Once `remaining_clients == 0` and no background generation tasks remain active, the server waits for the configurable grace period (`grace_period_sec`, default `12.0s` via `/api/lifecycle/config`) before cleanly terminating the process via `SIGTERM` (automatically disabled under `pytest` or `NALANDA_TESTING=1`).

---

## 5. Running the Integration Test Suite

```bash
pytest tests/test_app2_conundrum_viva_and_thesis_forge.py tests/test_master_conundrum_viva.py -v
```
