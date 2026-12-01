import type { components, paths } from "./openapi.d";

export type OpenApiSchemas = components["schemas"];
export type OpenApiPaths = paths;

export interface HealthResponse {
  status: string;
  nim_rpm_ceiling: number;
  nim_circuit: "closed" | "open" | "half_open" | string;
  fallback_configured: boolean;
  lancedb_books_rows: number;
  lancedb_live_rows: number;
}

export interface ApiErrorBody {
  error_code: string;
  message: string;
  request_id: string;
}

export type UnitTrack = "math_drill" | "conundrum_spar" | "master_conundrum_viva";

export interface CurriculumUnit {
  unit_id: string;
  unit_kind?: "curriculum" | "nalanda_conundrum";
  track?: UnitTrack;
  source_workbook?: string;
  seq_order?: number;
  seq_num?: number;
  phase?: number | null;
  wave?: number | null;
  study_arc?: string | null;
  pillar?: string | null;
  domain?: string;
  domain_l1?: string;
  title: string;
  target_mastery_tier?: string | null;
  knowledge_type?: string | null;
  competing_povs?: string | null;
  reading_range?: string | null;
  status?: string;
  study_status?: string;
  has_study_pack?: boolean;
  cached_session_id?: string | null;
  is_class10_foundation?: boolean;
}

export interface CurriculumNextResponse {
  units: CurriculumUnit[];
  count: number;
}

export type RunType = "turn0_start" | "phase_gate" | "final_grade";
export type SessionMode = "curriculum" | "nalanda" | "live_research";

export interface RunCreateRequest {
  run_type: RunType;
  idempotency_key: string;
  mode?: SessionMode;
  unit_id?: string;
  conundrum_prompt?: string;
  session_id?: string;
  final_thesis?: string;
  falsifier?: string;
  allow_unresolved_gap?: boolean;
  force_regenerate?: boolean;
}

export interface RunCreateResponse {
  job_id: string;
  session_id: string;
  status: string;
  events_url: string;
  cached?: boolean;
}

export interface JobStatusResponse {
  job_id: string;
  session_id: string | null;
  run_type: RunType;
  status: "queued" | "running" | "interrupted" | "succeeded" | "failed";
  checkpoint_stage: string | null;
  result_summary: Record<string, unknown> | null;
  error_code: string | null;
}

export interface ActiveJobTelemetryItem {
  job_id: string;
  session_id?: string | null;
  unit_id?: string | null;
  title?: string;
  track?: UnitTrack | string;
  run_type?: string;
  status: string;
  stage?: string | null;
  checkpoint_stage?: string | null;
  progress_pct?: number;
  sections_built?: number;
  sections_target?: number;
  words_built?: number;
  words_target?: number;
  exercises_built?: number;
  exercises_target?: number;
  sqlite_pages_read?: number;
  sqlite_pages_written?: number;
  lancedb_chunks_scanned?: number;
  lancedb_rows_written?: number;
  api_calls_count?: number;
  bytes_out?: number;
  bytes_in?: number;
  elapsed_sec?: number;
  detail?: string;
}

export interface ClosureGates {
  lint_passed: boolean;
  purvapaksa_steelman: boolean;
  empirical_collision: boolean;
  obligationes_bounded: boolean;
  falsifier_4part_valid: boolean;
}

export interface SessionHud {
  stuck_rung: number;
  active_obligationes_count: number;
  active_zombies_count: number;
  packets_used: number;
  micro_repair_count: number;
  requires_forfeit_confirm?: boolean;
  closure_gates: ClosureGates;
}

export interface TurnLogEntry {
  id?: number;
  session_id: string;
  turn_index: number;
  client_turn_id?: string | null;
  role: "learner" | "tutor" | "system";
  move_selected?: string | null;
  raw_text: string;
  sympy_audit?: SympyAudit | null;
  latency_ms?: number | null;
  created_at: string;
}

export interface SympyAudit {
  ran: boolean;
  status?: string;
  computed_summary?: string;
}

export interface TurnResponse {
  session_id: string;
  turn_index: number;
  phase: string;
  move_selected: string;
  tutor_message: string;
  hud: SessionHud;
  sympy_audit: SympyAudit;
  latency_ms: number;
}

export interface InvariantJudgment {
  invariant: string;
  verdict: "PASS" | "FAIL";
  gatekeeper: boolean;
  evidence_quote?: string;
  repair_demand?: string;
  gap_pointer?: {
    pointer?: string;
    word_count?: number;
    target_invariant?: string;
    gap_category?: string;
    learner_excerpt?: string;
  } | null;
}

export interface RubricAuditRecord {
  audit_id: string;
  overall_pass: boolean;
  zombies_detected: string[];
  invariants: InvariantJudgment[];
  created_at: string;
}

export interface PredictionRecord {
  prediction_id: string;
  claim: string;
  confidence_pct: number;
  due_date: string;
  resolved: number;
  outcome: "true" | "false" | "ambiguous" | null;
  obsidian_note_path?: string | null;
}

export interface PostMortemSummary {
  overall_pass?: boolean;
  transfer_law?: string;
  broken_operation?: string;
  predictions?: Array<{
    prediction_id?: string;
    claim?: string;
    confidence_pct?: number;
    due_date?: string;
  }>;
  debate_log_rel_path?: string;
}

export interface StudyPackCitation {
  id?: string;
  label: string;
  source_type?: "book_rag" | "open_web" | "curriculum" | "primary_text" | string;
  book_title?: string;
  page_ref?: string;
  url?: string;
  credibility?: string;
  excerpt?: string;
}

export interface StudyPackSection {
  id: string;
  index: number;
  title: string;
  level: 2 | 3;
  markdown: string;
  word_count: number;
  citations?: StudyPackCitation[];
}

export interface StudyPackQualityGate {
  passed: boolean;
  word_count: number;
  min_word_count?: number;
  section_count: number;
  missing_sections?: string[];
  latex_valid?: boolean;
  expansion_passes?: number;
  rag_source_count?: number;
  is_fallback?: boolean;
  prompt_version?: string;
}

export interface StudyPackMeta {
  unit_id?: string | null;
  title?: string;
  word_count?: number;
  version?: number;
  prompt_version?: string;
  rag_source_count?: number;
  is_fallback?: boolean;
  pack_manifest?: string;
  quality_gate?: StudyPackQualityGate;
  citations?: StudyPackCitation[];
  sections?: StudyPackSection[];
}

export interface HintLadderStep {
  level: number;
  label?: string;
  text: string;
  unlocked?: boolean;
}

export type ProblemDifficultyTier =
  | "foundational"
  | "computational"
  | "structural"
  | "trap"
  | "edge_case"
  | "derivation"
  | "proof"
  | "synthesis"
  | string;

export interface MathExercise {
  exercise_id: string;
  kind: "computational" | "derivation" | "edge_case" | string;
  prompt_md: string;
  answer_type: "symbolic" | "numeric" | "interval" | "set" | string;
  free_symbols: string[];
  attempts: number;
  solved: boolean;
  last_diagnosis?: string;
  last_student_answer?: string;
  solution_unlocked?: boolean;
  canonical_answer?: string;
  step_by_step_key?: string;
  difficulty?: ProblemDifficultyTier;
  tier?: number | string;
  order?: number;
  title?: string;
  concepts_tested?: string[];
  hints?: string[];
  hint_ladder?: HintLadderStep[];
  hints_used?: number;
  max_hints?: number;
  error_category?: string | null;
  mastery_delta?: number | null;
  score?: number | null;
}

export interface MathSubmitRequest {
  exercise_id: string;
  answer_expr: string;
  steps_text?: string;
  handwritten_image_b64?: string | null;
}

export interface MathSubmitResponse {
  exercise_id: string;
  passed: boolean;
  sympy_detail: string;
  attempts: number;
  solved: boolean;
  all_solved: boolean;
  diagnosis: string;
  transcribed_answer_expr?: string;
  transcribed_steps_text?: string;
  unlocked_solution?: {
    canonical_answer: string;
    step_by_step_key: string;
  } | null;
  error_category?: string | null;
  score?: number | null;
  mastery_delta?: number | null;
  hint_unlocked?: string | HintLadderStep | null;
  hints_used?: number;
  scorecard?: Record<string, unknown> | null;
}

export interface MathGenerateMoreResponse {
  session_id: string;
  added_count: number;
  total_exercises: number;
  new_exercises: MathExercise[];
  math_exercises: MathExercise[];
}

export interface SessionView {
  session_id: string;
  mode: SessionMode;
  track?: UnitTrack;
  unit_id?: string | null;
  topic_slug?: string;
  title: string;
  state: "initializing" | "active" | "phase_gating" | "grading" | "completed" | "failed";
  phase: string;
  active_job_id?: string | null;
  turn_index: number;
  brief_markdown: string;
  brief_vault_rel_path?: string;
  debate_log_vault_rel_path?: string;
  turns: TurnLogEntry[];
  math_exercises?: MathExercise[];
  hud: SessionHud;
  latest_audit?: RubricAuditRecord | null;
  post_mortem?: PostMortemSummary | null;
  predictions?: PredictionRecord[];
  study_pack?: StudyPackMeta | null;
  pack_manifest?: string | null;
  quality_gate?: StudyPackQualityGate | null;
  citations?: StudyPackCitation[];
}

export interface SessionListItem {
  session_id: string;
  mode: SessionMode;
  track?: UnitTrack;
  unit_id: string | null;
  topic_slug: string;
  title: string;
  state: string;
  phase: string;
  active_job_id: string | null;
  turn_index: number;
  created_at: string;
  updated_at: string;
}

export interface SessionListResponse {
  sessions: SessionListItem[];
}

export interface ObsidianSyncResponse {
  status: string;
  predictions_resolved: number;
  home_path: string;
}

export type PuzzleStatus = "unsolved" | "attempted" | "solved" | "revealed";

export interface PuzzleSummary {
  puzzle_id: string;
  source_collection: string;
  title: string;
  published_date: string;
  url: string;
  topics: string;
  difficulty_tier?: "tier_1" | "tier_2" | "tier_3";
  difficulty_label?: string;
  topic_tags?: string[];
  challenge_text: string;
  challenge_images_json: string;
  challenge_images: string[];
  status: PuzzleStatus;
  clues_used: number;
  clues?: string[];
  attempts: number;
  solved_at: string | null;
}

export interface PuzzleDetail extends PuzzleSummary {
  solution_text?: string;
  solution_images_json?: string;
  solution_images?: string[];
  chat_history?: PuzzleChatTurn[];
}

export interface PuzzleListResponse {
  puzzles: PuzzleSummary[];
}

export interface PuzzleMatchResponse {
  unit_id: string;
  puzzles: PuzzleSummary[];
}

export interface PuzzleClueResponse {
  puzzle_id: string;
  clue_number: number;
  clues_used: number;
  clues_remaining: number;
  clue_text: string;
}

export interface PuzzleSubmitRequest {
  answer_expr: string;
  reasoning_text: string;
  handwritten_image_b64?: string;
}

export interface PuzzleSubmitResponse {
  puzzle_id: string;
  solved: boolean;
  verdict: "pass" | "fail" | "dialogue";
  sympy_checked: boolean;
  feedback: string;
  status: PuzzleStatus;
  attempts: number;
  solved_at: string | null;
  obsidian_log_path: string;
  puzzle: PuzzleDetail;
  scorecard?: Record<string, unknown> | null;
}

export interface PuzzleChatTurn {
  role: "user" | "assistant";
  content: string;
}

export interface PuzzleChatResponse {
  puzzle_id: string;
  reply: string;
}

// ── Track 4: Unconventional Case Engine ──────────────────────────────────────

export interface CaseFact {
  id: string;
  title: string;
  content: string;
  is_decoy?: boolean;
}

export interface CaseTranscriptTurn {
  role: "user" | "assistant";
  content: string;
  phase: string;
}

export interface CaseCommandBrief {
  role_and_command: string;
  situation_summary: string;
  primary_objective: string;
  hard_constraints: string[];
  fog_of_war_notice?: string;
}

export interface CaseSummary {
  case_id: string;
  arena: string;
  tier: number;
  title: string;
  phase: string;
  created_at: string;
  updated_at: string;
}

export interface CaseView {
  case_id: string;
  arena: string;
  tier: number;
  title: string;
  phase: string;
  messy_prompt: string;
  command_brief?: CaseCommandBrief | null;
  turn_index: number;
  lint_rewrites: number;
  micro_repair_turns: number;
  unlocked_facts: CaseFact[];
  total_facts: number;
  twist_triggered: boolean;
  closure_flags: Record<string, boolean>;
  open_tensions: string[];
  broken_or_updated: Array<{ claim: string; status: string; reason: string }>;
  transcript: CaseTranscriptTurn[];
  debrief?: {
    passed: boolean;
    unresolved_gap?: string;
    gatekeepers: Array<{ id: string; invariant: string }>;
  } | null;
  sealed_reveal?: {
    fact_sheet: CaseFact[];
    canonical_solution: string;
    rubric_gatekeepers: Array<{ id: string; invariant: string }>;
    isomorphic_transfer: string;
  };
}

// ── Track 5: Practicing Written & Spoken Communication ───────────────────────

export interface WrittenCommSummary {
  comm_id: string;
  game_family: string;
  tier: string;
  medium: string;
  topology: string;
  phase: string;
  created_at: string;
  updated_at: string;
}

export interface SpokenDeliveryMetrics {
  word_count: number;
  duration_sec: number;
  speaking_rate_wpm: number;
  filler_count: number;
  filler_pct: number;
  pace_verdict: string;
  tags_used: string[];
  nvidia_eval_model?: string;
}

export interface WrittenCommTurn {
  role: "user" | "assistant";
  turn: number;
  content: string;
  moves?: string[];
  events?: string[];
  tags_used?: string[];
  delivery_mode?: "written" | "spoken" | string;
  spoken_metrics?: SpokenDeliveryMetrics | null;
  krishna_whisper?: string | null;
}

export interface VoiceProfile {
  pitch: number;
  rate: number;
  emotion_style: string;
  chatterbox_exaggeration?: number;
}

export interface CommunicationTagItem {
  tag: string;
  canonical_move?: string;
  label: string;
  category: "Vocal & Emotional Tone" | "Constructive Tactical Move" | "Escalation / Trap to Avoid" | string;
  meaning: string;
  when_to_use: string;
  physics_effect: {
    arousal: string;
    trust: string;
    face_threat: string;
  };
  example_phrasing: string;
}

export interface MasterclassScenarioSummary {
  scenario_key: string;
  category: string;
  title: string;
  counterpart_name: string;
  counterpart_role: string;
  counterpart_personality: string;
  game_family: string;
  tier: string;
  medium: string;
  topology: string;
  voice_profile: VoiceProfile;
  scene_preview: string;
}

export interface WrittenCommCatalogResponse {
  scenarios: MasterclassScenarioSummary[];
  tag_dictionary: CommunicationTagItem[];
  capabilities: {
    chatterbox_tts_supported: boolean;
    webspeech_fallback_supported: boolean;
    spoken_recording_supported: boolean;
    nvidia_reasoning_sufficient: boolean;
    nvidia_evaluation_architecture: string;
  };
}

export interface WrittenCommTTSResponse {
  mode: "chatterbox_audio" | "webspeech_expressive";
  audio_data_url?: string;
  text?: string;
  voice_profile: VoiceProfile;
  chatterbox_configured?: boolean;
  latency_ms?: number;
  note?: string;
}

export interface WrittenCommView {
  comm_id: string;
  scenario_key?: string;
  category?: string;
  title: string;
  game_family: string;
  medium: string;
  win_mode?: string;
  phase: string;
  scene_setter: string;
  counterpart_name: string;
  counterpart_role: string;
  counterpart_personality?: string;
  voice_profile?: VoiceProfile;
  turn: number;
  status: string;
  transcript: WrittenCommTurn[];
  spoken_evaluations?: SpokenDeliveryMetrics[];
  reflection?: {
    skipped: boolean;
    counterpart_read: string;
    resolution_read: string;
    own_intent: string;
  } | null;
  debrief?: {
    forensic_summary: string;
    misread_vs_execution_slip?: string;
    highest_leverage_rewrite?: string;
    sample_masterclass_response?: string;
    error_categories?: string[];
    hard_caps_triggered: string[];
    bands: Array<{ band: string; score: number; note?: string }>;
    scorecard_5dim?: Record<string, unknown>;
  } | null;
  hidden_card?: Record<string, string>;
  trajectory?: Array<Record<string, unknown>>;
  canonical_exemplar?: {
    optimal_arc?: string[];
    sample_masterclass_response?: string;
    medium_checklist?: string[];
  };
}

// ── Team 3: Answer Tracking & Mastery Analytics ──────────────────────────────

export interface AttemptRecord {
  attempt_id?: string | number;
  session_id: string;
  unit_id?: string | null;
  track: string;
  question_id: string;
  attempt_no: number;
  submitted_answer?: string;
  is_correct: boolean;
  score?: number | null;
  error_category?: string | null;
  hints_used?: number;
  time_spent_ms?: number | null;
  mastery_delta?: number | null;
  timestamp: string;
}

export interface ErrorTaxonomyItem {
  error_category: string;
  count: number;
  pct?: number;
}

export interface MasteryUnitSummary {
  unit_id: string;
  title?: string;
  domain?: string;
  mastery_score: number;
  mastery_delta?: number;
  attempts_total: number;
  accuracy_pct: number;
  last_practiced_at?: string | null;
  needs_review?: boolean;
  top_error_category?: string | null;
}

export interface MasteryDomainSummary {
  domain: string;
  mastery_score: number;
  units_practiced: number;
  attempts_total: number;
  accuracy_pct: number;
}

export interface AnswerTrackingAnalytics {
  total_attempts: number;
  correct_attempts: number;
  accuracy_pct: number;
  avg_hints_used?: number;
  avg_time_spent_ms?: number | null;
  error_taxonomy: ErrorTaxonomyItem[];
  by_domain: MasteryDomainSummary[];
  weak_spots: MasteryUnitSummary[];
  recent_attempts: AttemptRecord[];
}

export interface TrackPerformanceRow {
  track_key: string;
  track_label: string;
  attempts: number;
  correct: number;
  accuracy_pct: number;
  avg_score_pct: number;
  completed_items: number;
  total_items: number;
  trend_delta_pct: number;
  recent_scores: number[];
}

export interface ScoreProgressionPoint {
  attempt_index: number;
  created_at: string;
  track: string;
  unit_id: string;
  question_id: string;
  score_pct: number;
  rolling_avg_pct: number;
  is_correct: boolean;
  error_category: string;
  hints_used: number;
}

export interface AnalyticsOverview {
  curriculum: {
    total: number;
    completed: number;
    active: number;
    unread: number;
    track_a_total: number;
    track_a_completed: number;
    track_b_total: number;
    track_b_completed: number;
    class10_math_total?: number;
    class10_math_completed?: number;
    class10_math_active?: number;
    cached_study_packs?: number;
  };
  sessions: {
    total: number;
    completed: number;
    active: number;
    total_turns: number;
  };
  puzzles: {
    total: number;
    solved: number;
    revealed: number;
    clues_used_total: number;
    by_collection: { source_collection: string; total: number; solved: number }[];
  };
  cases?: {
    total: number;
    completed: number;
    active: number;
    catalog_size: number;
  };
  written_comm?: {
    total: number;
    completed: number;
    active: number;
    catalog_size: number;
  };
  predictions: {
    total: number;
    open: number;
    resolved: number;
  };
  answer_tracking?: AnswerTrackingAnalytics;
  mastery?: {
    overall_score?: number;
    total_attempts?: number;
    correct_attempts?: number;
    overall_accuracy_pct?: number;
    avg_score_pct?: number;
    by_track?: Array<{
      track: string;
      attempts: number;
      correct: number;
      accuracy_pct: number;
      avg_score_pct: number;
      avg_hints_used?: number;
    }>;
    by_domain?: MasteryDomainSummary[];
    by_unit?: MasteryUnitSummary[];
    weak_spots?: MasteryUnitSummary[];
    error_breakdown?: ErrorTaxonomyItem[];
  };
  track_summary?: TrackPerformanceRow[];
  score_progression?: ScoreProgressionPoint[];
  rubric_dimension_averages?: Record<string, number>;
  error_taxonomy?: ErrorTaxonomyItem[];
  recent_attempts?: AttemptRecord[];
}

export interface RandomConundrumResponse {
  title: string;
  prompt: string;
  angle: string;
}

export interface TranscribeNotesResponse {
  transcribed_text: string;
  steps_text: string;
  answer_expr: string;
}

// ── Team 1: Settings, Databases & Multi-Key Fallback Contracts ───────────────

export type SecretSettingKey =
  | "NVIDIA_API_KEY"
  | "NVIDIA_API_KEY_2"
  | "NVIDIA_API_KEY_3"
  | "NVIDIA_API_KEY_4"
  | "TAVILY_API_KEY"
  | "TAVILY_API_KEY_2"
  | "TAVILY_API_KEY_3"
  | "TAVILY_API_KEYS"
  | "CHATTERBOX_API_KEY"
  | "OPENROUTER_API_KEY"
  | "GEMINI_API_KEY";

export type PathSettingKey =
  | "LANCEDB_PATH"
  | "SQLITE_PATH"
  | "OBSIDIAN_VAULT_PATH";

export type SettingKeyName = SecretSettingKey | PathSettingKey;

export interface SettingKeyEntry {
  key: SettingKeyName;
  is_secret: boolean;
  configured: boolean;
  preview: string;
  count?: number;
  source?: string;
}

export interface SettingsKeysResponse {
  keys: Record<SecretSettingKey, SettingKeyEntry>;
  paths: Record<PathSettingKey, SettingKeyEntry>;
  env_file_path?: string;
  hot_reloaded?: boolean;
  updated_at?: string;
}

export interface SettingsKeysUpdateRequest {
  NVIDIA_API_KEY?: string;
  NVIDIA_API_KEY_2?: string;
  NVIDIA_API_KEY_3?: string;
  NVIDIA_API_KEY_4?: string;
  TAVILY_API_KEY?: string;
  TAVILY_API_KEY_2?: string;
  TAVILY_API_KEY_3?: string;
  TAVILY_API_KEYS?: string;
  CHATTERBOX_API_KEY?: string;
  OPENROUTER_API_KEY?: string;
  GEMINI_API_KEY?: string;
  LANCEDB_PATH?: string;
  SQLITE_PATH?: string;
  OBSIDIAN_VAULT_PATH?: string;
}

export interface SettingsKeysUpdateResponse {
  status: string;
  updated_keys: string[];
  hot_reloaded: boolean;
  restart_required?: boolean;
  message?: string;
  keys?: SettingsKeysResponse["keys"];
  paths?: SettingsKeysResponse["paths"];
}

export interface DatabaseStatusDetail {
  name: "lancedb" | "sqlite" | "obsidian";
  path: string;
  exists: boolean;
  readable: boolean;
  writable?: boolean;
  source?: "drop_in_databases" | "private_dir" | "custom_env" | "default" | string;
  books_rows?: number;
  live_rows?: number;
  tables?: Record<string, number>;
  table_count?: number;
  size_bytes?: number;
  error?: string | null;
}

export interface SettingsDatabasesResponse {
  lancedb: DatabaseStatusDetail;
  sqlite: DatabaseStatusDetail;
  obsidian?: DatabaseStatusDetail;
  drop_in_dir?: string;
  guidance?: string;
}

export interface KeyTestResult {
  provider: string;
  key_name?: SecretSettingKey;
  configured: boolean;
  ok: boolean;
  status: "ok" | "error" | "unconfigured" | "skipped" | string;
  latency_ms?: number | null;
  message: string;
}

export interface SettingsTestKeysResponse {
  overall_ok: boolean;
  results: KeyTestResult[];
  tested_at?: string;
}

// ── New API, Model & Database Telemetry Page Contracts ───────────────────────

export interface ApiTelemetryEvent {
  event_id: string;
  timestamp: string;
  provider: string;
  model_id: string;
  endpoint: string;
  task_type: string;
  key_slot: string;
  fallback_attempt: number;
  status_code: number;
  ok: number | boolean;
  latency_ms: number;
  bytes_out: number;
  bytes_in: number;
  prompt_tokens_est: number;
  completion_tokens_est: number;
  request_preview: string;
  response_preview: string;
  error_message: string;
  job_id: string;
  session_id: string;
}

export interface DbTelemetryEvent {
  event_id: string;
  timestamp: string;
  db_engine: "sqlite" | "lancedb" | string;
  operation: string;
  table_name: string;
  rows_read: number;
  rows_written: number;
  bytes_in: number;
  bytes_out: number;
  pages_touched: number;
  latency_ms: number;
  job_id: string;
  session_id: string;
  detail: string;
}

export interface ModelAuditEntry {
  key: string;
  model_id: string;
  role: string;
  modality: string;
  optimal_tasks: string[];
  audit_verdict: string;
  calls?: number;
  success_calls?: number;
  error_calls?: number;
  bytes_out?: number;
  bytes_in?: number;
  prompt_tokens_est?: number;
  completion_tokens_est?: number;
  avg_latency_ms?: number;
}

export interface KeySlotStatus {
  provider: string;
  slot: string;
  env_key: string;
  configured: boolean;
  masked_preview: string;
  rpm_limit: number;
  rpm_used_last_60s: number;
  in_cooldown: boolean;
  cooldown_remaining_sec: number;
}

export interface TelemetryOverviewResponse {
  api_totals: {
    total_calls: number;
    success_calls: number;
    error_calls: number;
    total_bytes_out: number;
    total_bytes_in: number;
    total_prompt_tokens: number;
    total_completion_tokens: number;
    avg_latency_ms: number;
  };
  db_totals: Array<{
    db_engine: string;
    total_ops: number;
    total_rows_read: number;
    total_rows_written: number;
    total_bytes_in: number;
    total_bytes_out: number;
    total_pages_touched: number;
    avg_latency_ms: number;
  }>;
  model_breakdown: ModelAuditEntry[];
  provider_breakdown: Array<{
    provider: string;
    key_slot: string;
    calls: number;
    ok_calls: number;
    err_calls: number;
    bytes_out: number;
    bytes_in: number;
    avg_latency_ms: number;
  }>;
  key_pool: {
    nvidia_total_rpm_capacity: number;
    nvidia_configured_keys: number;
    tavily_configured_keys: number;
    chatterbox_configured: boolean;
    slots: KeySlotStatus[];
  };
  database_page_stats: {
    sqlite: Record<string, {
      path: string;
      exists: boolean;
      size_bytes?: number;
      page_size?: number;
      page_count?: number;
      freelist_count?: number;
      used_pages?: number;
      tables?: Record<string, number>;
    }>;
    lancedb: {
      path: string;
      exists: boolean;
      size_bytes: number;
      tables: Record<string, number>;
      estimated_vector_pages: number;
    };
  };
  active_jobs: ActiveJobTelemetryItem[];
  recent_api_events: ApiTelemetryEvent[];
  recent_db_events: DbTelemetryEvent[];
}

export interface TelemetryProbeRequest {
  target: string;
  model_id?: string | null;
  key_slot?: string | null;
  prompt?: string;
}

export interface TelemetryProbeResponse {
  target: string;
  model_id?: string;
  key_slot?: string;
  status_code?: number;
  ok: boolean;
  latency_ms: number;
  bytes_out?: number;
  bytes_in?: number;
  request_preview?: string;
  response_preview?: string;
  sqlite?: Record<string, unknown>;
  lancedb?: Record<string, unknown>;
  mode?: string;
  voice_profile?: VoiceProfile;
}

// Compile-time contract assertions tying hand-written interfaces to generated OpenAPI types.
type _AssertTrue<T extends true> = T;
export type _CheckRunReq = _AssertTrue<keyof RunCreateRequest extends keyof OpenApiSchemas["RunRequest"] ? true : false>;
export type _CheckMathReq = _AssertTrue<keyof MathSubmitRequest extends keyof OpenApiSchemas["MathSubmitRequest"] ? true : false>;
export type _CheckPuzzleReq = _AssertTrue<keyof PuzzleSubmitRequest extends keyof OpenApiSchemas["PuzzleSubmitRequest"] ? true : false>;

// ── Master Track (master_conundrum_viva) Types ───────────────────────────────

export interface MasterConundrumCatalogItem {
  conundrum_id: string;
  title: string;
  angle: string;
  prompt: string;
  activated_codex_nodes: string[];
  eighteen_axis_score: number;
}

export interface CodexTaxonomyNode {
  node_id: string;
  domain_code: string;
  domain_name: string;
  primitive_name: string;
  formal_mechanism: string;
  diagnostic_question: string;
  canonical_example?: string;
  activated?: boolean;
}

export interface GuidingHandPointer {
  pointer_id: string;
  where_to_look: string;
  what_to_read: string;
  codex_node_id: string;
  guiding_question: string;
}

export interface OpenBoxSourceItem {
  source_id: string;
  session_id: string;
  ingested_at_turn: number;
  source_type: "book" | "article" | "opinion" | "website" | "youtube" | string;
  epistemic_stance: string;
  codex_node_id: string;
  title: string;
  url: string;
  author_or_channel: string;
  excerpt_md: string;
  credibility_score: number;
  created_at: string;
}

export interface MasterLockedPillar {
  slot: number;
  pillar_id: string;
  title: string;
  codex_node_id: string;
  mechanism_claim: string;
  empirical_anchor: string;
  falsifier: string;
  locked: boolean;
}

export interface MasterThesisBrick {
  brick_id: string;
  label: string;
  content: string;
  status: "pending" | "locked" | string;
  updated_at_turn: number;
}

export interface MasterGradientAxis {
  key: string;
  label: string;
  value: number;
}

export interface MasterThesisRecord {
  thesis_id: string;
  session_id: string;
  stopped_at_turn: number;
  filename: string;
  thesis_markdown: string;
  falsifier_statement: string;
  locked_pillars: MasterLockedPillar[];
  thesis_bricks: MasterThesisBrick[];
  status: string;
  final_score_100: number;
  scorecard: {
    total_score_100?: number;
    overall_score_10?: number;
    grade_band?: string;
    passed?: boolean;
    executive_verdict?: string;
    what_held_strong?: string;
    exact_fault_line?: string;
    repair_prescription?: string;
    dimensions?: Array<{
      id: string;
      label: string;
      max_score: number;
      score: number;
      note: string;
    }>;
  };
  created_at?: string;
  updated_at?: string;
}

export interface AdversarialVivaDefenseRound {
  defense_id: string;
  session_id: string;
  thesis_id: string;
  round_code: string;
  round_number: number;
  attack_title: string;
  attack_vector_type: string;
  examiner_challenge: string;
  learner_rebuttal: string;
  round_score_20: number;
  verdict: "queued" | "active" | "pending" | "thesis_held" | "thesis_amended" | "thesis_falsified" | string;
  diagnostic_feedback: string;
}

export interface MasterConundrumSessionView {
  session_id: string;
  track: "master_conundrum_viva";
  conundrum_id: string;
  title: string;
  prompt: string;
  phase: "INQUIRY" | "ADVERSARIAL_VIVA_DEFENSE" | "COMPLETED" | string;
  state: string;
  turn_index: number;
  active_archetype: string;
  archetypes_catalog: Array<{
    id: string;
    short_label: string;
    prompt_pattern: string;
    cognitive_target: string;
  }>;
  knowledge_pack_md: string;
  guiding_pointers: GuidingHandPointer[];
  open_box_sources: OpenBoxSourceItem[];
  locked_pillars: MasterLockedPillar[];
  thesis_bricks: MasterThesisBrick[];
  pruned_branches: Array<{ turn: number; branch: string }>;
  gradient_vector: Record<string, number>;
  gradient_axes: MasterGradientAxis[];
  activated_codex_nodes: string[];
  codex_taxonomy: CodexTaxonomyNode[];
  codex_coverage_pct: number;
  codex_sufficiency_target_pct: number;
  codex_sufficient: boolean;
  marginal_info_gain: number;
  reassurance_loop_warning: boolean;
  pillar_consolidation_due: boolean;
  episodic_era_digests: Array<{ era: string; summary: string }>;
  compacted_summary: string;
  turns: TurnLogEntry[];
  thesis?: MasterThesisRecord | null;
  viva_rounds: AdversarialVivaDefenseRound[];
  updated_at: string;
}

// ── Track 6: Mandala of the Shifting Mandate (Strategy Crucible) Types ───────

export type StrategyHorizonPreset =
  | "1h_tactical_blitz"
  | "6h_operational"
  | "3d_strategic_war"
  | "7d_grand_mandate"
  | string;

export type StrategyCubeColor = "amber" | "iron" | "cyan" | "crimson";

export interface StrategyCubeCounts {
  amber: number;
  iron: number;
  cyan: number;
  crimson: number;
}

export interface StrategyAxiomOption {
  axiom_id: string;
  slot_id: "D1" | "D2" | "D3" | "D4" | string;
  code: string;
  title: string;
  short_glyph: string;
  formula_summary: string;
}

export interface StrategyAxiomSlot {
  slot_id: "D1" | "D2" | "D3" | "D4" | string;
  slot_label: string;
  axiom_id: string;
  code: string;
  title: string;
  formula_summary: string;
  revealed: boolean;
  probed_confidence: number;
  candidate_options: StrategyAxiomOption[];
}

export interface StrategyProvinceNode {
  node_id: "P0" | "P1" | "P2" | "P3" | "P4" | "P5" | "P6" | string;
  label: string;
  geometry: "hexagon" | "triangle" | "square" | string;
  terrain_class: string;
  controller: "player" | "wei" | "shu" | "wu" | "neutral" | string;
  cubes: StrategyCubeCounts;
  capacity_max: number;
  mandate_collapsed?: boolean;
  x?: number;
  y?: number;
}

export interface StrategyArteryEdge {
  edge_id: string;
  from_node: string;
  to_node: string;
  edge_kind: "radial_spoke" | "perimeter_ring" | string;
  conductance: 1 | 0 | -1 | number;
  probed: boolean;
  hypothesized_conductance: 1 | 0 | -1 | number | null;
}

export interface StrategyFactionPolyhedron {
  faction_id: "wei" | "shu" | "wu" | string;
  name: string;
  polyhedron_kind: "octahedron" | "tetrahedron" | "icosahedron" | string;
  color_hex: string;
  visible_posture: "STRIKE" | "TRADE" | "FORTIFY" | "SUBVERT" | string;
  hegemony_share: number;
  dominance_threshold: number;
  victory_pillars: number;
  estimated_level_k: number;
  probed_level_k: boolean;
  controlled_nodes: string[];
  target_node_id: string;
}

export interface StrategyEpochWheelToken {
  token_id: string;
  color: StrategyCubeColor | "torque";
  count: number;
  target_node_id?: string;
  source_label?: string;
}

export interface StrategyEpochWheelSlot {
  horizon: "T+0" | "T+1" | "T+2" | "T+3" | string;
  title: string;
  subtitle: string;
  tokens: StrategyEpochWheelToken[];
  torque_deg: number;
}

export interface StrategySchematicCard {
  card_id: string;
  code: string;
  title: string;
  input_ports: Array<{ color: StrategyCubeColor; count: number }>;
  output_ports: Array<{ color: StrategyCubeColor; count: number }>;
  transform_glyph: "FLOW_SURGE" | "BASTION_WELD" | "CYAN_PROBE" | "ENTROPY_SIPHON" | "RING_TORQUE" | string;
  temporal_footprint: {
    t0: string;
    t1: string;
    t2: string;
    t3: string;
  };
  mode_a_label: string;
  mode_b_label: string;
  mode_c_label: string;
  recommended_node_id: string;
  recommended_edge_id: string;
  recommended_faction_id: "wei" | "shu" | "wu" | string;
}

export interface StrategyTableauWeldSlot {
  slot_index: 1 | 2 | 3 | number;
  card_id: string | null;
  card_code: string | null;
  card_title: string | null;
  target_node_id: string;
  input_color: StrategyCubeColor;
  output_color: StrategyCubeColor;
  yield_per_turn: number;
  is_zombie_parasitic: boolean;
  zombie_reason?: string;
  turns_active: number;
}

export interface StrategyWhitePredictionCube {
  target_node_id: string;
  cube_color: StrategyCubeColor;
  predicted_t1_count: number;
  confidence_pct: number;
}

export interface StrategyObsidianFalsifierCube {
  trigger_node_id: string;
  cube_color: StrategyCubeColor;
  threshold_ge: number;
  amputate_tableau_slot: 1 | 2 | 3 | number;
}

export interface StrategyExAnteModelState {
  slot1_d1_axiom_id: string;
  slot2_d2_axiom_id: string;
  slot3_faction_id: "wei" | "shu" | "wu" | string;
  slot3_predicted_level_k: number;
  slot3_predicted_target_node: string;
  white_prediction_cube: StrategyWhitePredictionCube;
  obsidian_falsifier_cube: StrategyObsidianFalsifierCube;
  locked: boolean;
  locked_at_turn?: number;
}

export interface StrategyGhostNodeDelta {
  node_id: string;
  t1_deltas: StrategyCubeCounts;
  t2_deltas: StrategyCubeCounts;
  projected_t1_cubes: StrategyCubeCounts;
}

export interface StrategyGhostVector {
  from_node: string;
  to_node: string;
  horizon: "T+1" | "T+2" | string;
  color: StrategyCubeColor | "wei" | "shu" | "wu" | string;
  label: string;
}

export interface StrategyGhostOverlay {
  node_deltas: StrategyGhostNodeDelta[];
  ghost_vectors: StrategyGhostVector[];
  projected_ring_torque_deg: number;
  zombie_warning_slots: number[];
  summary_formula?: string;
}

export interface StrategyFractureVector {
  node_id: string;
  cube_color: StrategyCubeColor;
  expected_count: number;
  actual_count: number;
  delta: number;
  causal_explanation: string;
}

export interface StrategyTurnResolutionDiff {
  turn_resolved: number;
  outcome: "VALIDATED_EMERALD_DIVIDEND" | "CRIMSON_MODEL_FRACTURE" | "NEUTRAL" | string;
  cyan_dividend_awarded: number;
  brier_score_delta: number;
  amputated_tableau_slot: number | null;
  axiom_rotation_fired: boolean;
  dominance_reset_fired: boolean;
  ring_angle_before_deg: number;
  ring_angle_after_deg: number;
  fracture_vectors: StrategyFractureVector[];
  krishna_arbiter_debrief: string;
}

export interface StrategyCognitiveGradientAxis {
  axis_id: string;
  short_code: string;
  label: string;
  symbol: string;
  value: number;
  max_value: number;
  pct: number;
  description: string;
}

export interface StrategyThinkingSkillItem {
  skill_id: number;
  code: string;
  name: string;
  cluster: string;
  triggered_this_turn: boolean;
  trigger_count: number;
}

export interface StrategySnapshotItem {
  snapshot_id: string;
  parent_snapshot_id: string | null;
  branch_label: string;
  turn_index: number;
  ring_angle_deg: number;
  player_vp: number;
  brier_calibration: number;
  outcome_tag: string;
  summary: string;
  created_at: string;
}

export interface StrategyHorizonPresetMeta {
  preset_id: StrategyHorizonPreset;
  label: string;
  max_turns: number;
  dominance_checkpoints: number[];
  description: string;
}

export interface StrategyCatalogResponse {
  horizon_presets: StrategyHorizonPresetMeta[];
  total_orthogonal_worlds: number;
  axiom_decks: {
    D1: StrategyAxiomOption[];
    D2: StrategyAxiomOption[];
    D3: StrategyAxiomOption[];
    D4: StrategyAxiomOption[];
  };
  thinking_skills: StrategyThinkingSkillItem[];
  campaigns?: Array<{
    campaign_id: string;
    title: string;
    horizon_preset: StrategyHorizonPreset;
    turn_index: number;
    max_turns: number;
    player_vp: number;
    brier_calibration: number;
    status: string;
    updated_at: string;
  }>;
}

export interface StrategyCampaignView {
  campaign_id: string;
  title: string;
  horizon_preset: StrategyHorizonPreset;
  turn_index: number;
  max_turns: number;
  session_number: number;
  anti_heuristic_counter_seeded: boolean;
  world_seed_hash: string;
  orthogonal_world_index: number;
  total_orthogonal_worlds: number;
  status: "active" | "completed" | string;
  ring_rotation_deg: number;
  next_dominance_checkpoint: number;
  player_victory_pillars: number;
  player_hegemony_share: number;
  brier_calibration_score: number;
  cyan_precision_dividends_total: number;
  axiom_slots: StrategyAxiomSlot[];
  nodes: StrategyProvinceNode[];
  edges: StrategyArteryEdge[];
  factions: StrategyFactionPolyhedron[];
  epoch_wheel: StrategyEpochWheelSlot[];
  hand_cards: StrategySchematicCard[];
  tableau_slots: StrategyTableauWeldSlot[];
  ex_ante_model: StrategyExAnteModelState;
  ghost_overlay: StrategyGhostOverlay;
  last_resolution_diff: StrategyTurnResolutionDiff | null;
  cognitive_gradient_axes: StrategyCognitiveGradientAxis[];
  thinking_skills_matrix: StrategyThinkingSkillItem[];
  snapshots_dag: StrategySnapshotItem[];
  krishna_debrief_log: Array<{
    turn: number;
    outcome: string;
    message: string;
  }>;
  updated_at: string;
}


export interface MasterAnswerAnalysis5Part {
  session_id: string;
  turn_index: number;
  analyzed_message: string;
  explicit_claim: {
    proposition_verbatim_or_paraphrase?: string;
    predicate_definitions_locked?: boolean;
    scope_quantifier?: string;
  };
  deductive_inductive_warrant: {
    inference_mode?: string;
    warrant_rule_statement?: string;
    nyaya_hetvabhasa_fallacy?: string;
    logical_validity_score?: number;
  };
  hidden_premise_unstated_assumption: {
    smuggled_co_premise?: string;
    ceteris_paribus_fragility?: string;
    lucas_critique_vulnerability?: string;
  };
  unstated_assumption?: {
    smuggled_co_premise?: string;
    ceteris_paribus_fragility?: string;
    lucas_critique_vulnerability?: string;
  };
  quantitative_causal_mechanism: {
    causal_dag_edges?: string[];
    stock_flow_or_equilibrium_relation?: string;
    omitted_denominator_or_base_rate?: string;
    has_explicit_transmission_chain?: boolean;
    mechanism_rigor_score?: number;
  };
  causal_quantitative_mechanism?: {
    causal_dag_edges?: string[];
    stock_flow_or_equilibrium_relation?: string;
    omitted_denominator_or_base_rate?: string;
    has_explicit_transmission_chain?: boolean;
    mechanism_rigor_score?: number;
  };
  epistemic_blind_spot: {
    primary_blind_spot?: string;
    unpriced_second_order_feedback?: string;
    weakest_epistemic_axis?: string;
    answer_asking_probe?: string;
  };
  twelve_axis_scores?: Record<string, number>;
  model_used?: string;
}

export interface MasterThesisForgeResult {
  session_id: string;
  synthesized_thesis_markdown: string;
  falsifier_statement: string;
  stage1_thesis_generation: {
    activated_codex_node_ids?: string[];
    target_brick_slot_id?: string;
    crystallized_brick_statement?: string;
    should_lock_pillar?: boolean;
    candidate_pillar?: {
      title?: string;
      codex_node_id?: string;
      mechanism_claim?: string;
      empirical_anchor?: string;
      falsifier?: string;
    };
    synthesized_thesis_markdown?: string;
    falsifier_statement?: string;
    model_used?: string;
  };
  stage2_thesis_analysis: {
    internal_contradiction_audit?: {
      contradiction_detected?: boolean;
      conflicting_elements?: string;
      logical_joint_rupture?: string;
    };
    scope_overreach_audit?: {
      overreach_detected?: boolean;
      unbounded_universal_claim?: string;
      missing_regime_partition?: string;
    };
    unfalsifiable_tautology_audit?: {
      tautology_or_immunizing_stratagem_detected?: boolean;
      circular_definition_or_elastic_hedge?: string;
      missing_falsifier_components?: string[];
    };
    missing_counterfactual_bounds_audit?: {
      missing_bounds_detected?: boolean;
      unpriced_parameter_threshold?: string;
      counterfactual_inversion_point?: string;
    };
    forge_readiness_score_100?: number;
    highest_priority_repair_directive?: string;
    model_used?: string;
  };
  stage3_popperian_steelman_critique: {
    steelman_counter_model?: {
      purvapaksa_thesis?: string;
      rational_actor_incentive_invariant?: string;
      governing_causal_equation_or_dag?: string;
      best_supporting_evidence_anchor?: string;
    };
    popperian_falsificationist_challenger?: {
      crucial_experiment_design?: string;
      boundary_parameter_inversion?: string;
      four_part_falsifier_demand?: {
        observable_metric?: string;
        threshold_direction?: string;
        time_horizon?: string;
        mandatory_model_revision?: string;
      };
    };
    empirical_historical_counter_example?: {
      historical_or_institutional_case?: string;
      shared_antecedent_conditions?: string;
      divergent_outcome_and_base_rate?: string;
      collision_hinge?: string;
    };
    selected_primary_attack_vector?: string;
    viva_cross_examination_preview?: {
      thesis_structural_summary?: string;
      rounds?: Array<{
        round_code: string;
        targeted_pillar_or_brick: string;
        exposed_pathology_type: string;
        examiner_challenge_markdown: string;
      }>;
    };
  };
}
