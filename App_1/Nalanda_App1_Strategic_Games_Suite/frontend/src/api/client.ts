import type {
  ActiveJobTelemetryItem,
  AnalyticsOverview,
  ApiErrorBody,
  CaseSummary,
  CaseView,
  CurriculumNextResponse,
  HealthResponse,
  JobStatusResponse,
  MathGenerateMoreResponse,
  MathSubmitRequest,
  MathSubmitResponse,
  ModelAuditEntry,
  ObsidianSyncResponse,
  PuzzleChatResponse,
  PuzzleChatTurn,
  PuzzleClueResponse,
  PuzzleDetail,
  PuzzleListResponse,
  PuzzleMatchResponse,
  PuzzleSubmitRequest,
  PuzzleSubmitResponse,
  RandomConundrumResponse,
  RunCreateRequest,
  RunCreateResponse,
  SecretSettingKey,
  SessionListResponse,
  SessionView,
  SettingsDatabasesResponse,
  SettingsKeysResponse,
  SettingsKeysUpdateRequest,
  SettingsKeysUpdateResponse,
  SettingsTestKeysResponse,
  TelemetryOverviewResponse,
  TelemetryProbeRequest,
  TelemetryProbeResponse,
  TranscribeNotesResponse,
  TurnResponse,
  WrittenCommCatalogResponse,
  WrittenCommSummary,
  WrittenCommTTSResponse,
  WrittenCommView,
} from "./types";
import {
  normalizeSettingsDatabasesResponse,
  normalizeSettingsKeysResponse,
  normalizeSettingsTestKeysResponse,
} from "../utils/settingsNormalizer";

export class ApiError extends Error {
  status: number;
  errorCode: string;
  requestId: string;

  constructor(status: number, body: Partial<ApiErrorBody>) {
    super(body.message || `Request failed with status ${status}`);
    this.name = "ApiError";
    this.status = status;
    this.errorCode = body.error_code || "HTTP_ERROR";
    this.requestId = body.request_id || "";
  }
}

export function newUuid(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, (c) => {
    const r = (Math.random() * 16) | 0;
    const v = c === "x" ? r : (r & 0x3) | 0x8;
    return v.toString(16);
  });
}

function isAbortError(err: unknown): boolean {
  return err instanceof Error && err.name === "AbortError";
}

function extractFastApiDetailMessage(detail: unknown): string | undefined {
  if (typeof detail === "string" && detail.trim()) {
    return detail.trim();
  }
  if (Array.isArray(detail) && detail.length > 0) {
    const parts: string[] = [];
    for (const item of detail) {
      if (typeof item === "string" && item.trim()) {
        parts.push(item.trim());
      } else if (typeof item === "object" && item !== null) {
        const rec = item as { loc?: unknown; msg?: unknown };
        const msg = typeof rec.msg === "string" ? rec.msg.trim() : "";
        const loc = Array.isArray(rec.loc)
          ? rec.loc.filter((seg) => seg !== "body").map(String).join(".")
          : "";
        if (loc && msg) {
          parts.push(`${loc}: ${msg}`);
        } else if (msg) {
          parts.push(msg);
        }
      }
    }
    if (parts.length > 0) {
      return parts.join("; ");
    }
  }
  if (typeof detail === "object" && detail !== null && !Array.isArray(detail)) {
    const rec = detail as { message?: unknown; msg?: unknown; error?: unknown };
    for (const candidate of [rec.message, rec.msg, rec.error]) {
      if (typeof candidate === "string" && candidate.trim()) {
        return candidate.trim();
      }
    }
  }
  return undefined;
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = new Headers(init?.headers);
  if (!headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const resp = await fetch(path, {
    ...init,
    credentials: "same-origin",
    headers,
  });

  if (!resp.ok) {
    let errBody: Partial<ApiErrorBody> = {};
    let rawText = "";
    try {
      rawText = await resp.text();
    } catch (err) {
      if (isAbortError(err)) {
        throw err;
      }
    }

    const trimmed = rawText.trim();
    if (trimmed) {
      try {
        const parsed: unknown = JSON.parse(trimmed);
        if (typeof parsed === "object" && parsed !== null && !Array.isArray(parsed)) {
          const obj = parsed as Partial<ApiErrorBody> & { detail?: unknown };
          errBody = {
            error_code: typeof obj.error_code === "string" ? obj.error_code : undefined,
            message:
              (typeof obj.message === "string" && obj.message.trim() ? obj.message.trim() : undefined) ||
              extractFastApiDetailMessage(obj.detail),
            request_id: typeof obj.request_id === "string" ? obj.request_id : undefined,
          };
          if (!errBody.error_code && resp.status === 422 && obj.detail !== undefined) {
            errBody.error_code = "VALIDATION_ERROR";
          }
        } else if (typeof parsed === "string" && parsed.trim()) {
          errBody = { message: parsed.trim() };
        }
      } catch {
        const looksLikeHtml = /<[a-z!/][^>]*>/i.test(trimmed);
        errBody = {
          message: looksLikeHtml
            ? resp.statusText || `Request failed with status ${resp.status}`
            : trimmed.slice(0, 240),
        };
      }
    }

    if (!errBody.message) {
      errBody.message = resp.statusText || `Request failed with status ${resp.status}`;
    }
    throw new ApiError(resp.status, errBody);
  }

  if (resp.status === 204) {
    return {} as T;
  }

  const text = await resp.text();
  if (!text.trim()) {
    return {} as T;
  }

  try {
    return JSON.parse(text) as T;
  } catch {
    throw new ApiError(resp.status, {
      error_code: "INVALID_JSON",
      message: "Server returned an invalid JSON response",
    });
  }
}

export function fetchHealth(): Promise<HealthResponse> {
  return requestJson<HealthResponse>("/api/health", { method: "GET" });
}

export function shutdownStudio(): Promise<{ status: string }> {
  return requestJson<{ status: string }>("/api/system/shutdown", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export function syncObsidian(): Promise<ObsidianSyncResponse> {
  return requestJson<ObsidianSyncResponse>("/api/obsidian/sync", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export function fetchNextCurriculum(params: {
  kind?: "all" | "curriculum" | "nalanda";
  domain?: string;
  limit?: number;
}): Promise<CurriculumNextResponse> {
  const qs = new URLSearchParams();
  if (params.kind) qs.set("kind", params.kind);
  if (params.domain) qs.set("domain", params.domain);
  if (params.limit) qs.set("limit", String(params.limit));
  return requestJson<CurriculumNextResponse>(`/api/curriculum/next?${qs.toString()}`, {
    method: "GET",
  });
}

export function createRun(payload: RunCreateRequest): Promise<RunCreateResponse> {
  return requestJson<RunCreateResponse>("/api/runs", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchRunStatus(jobId: string): Promise<JobStatusResponse> {
  return requestJson<JobStatusResponse>(`/api/runs/${encodeURIComponent(jobId)}`, {
    method: "GET",
  });
}

export function fetchActiveRuns(): Promise<{ active_jobs: ActiveJobTelemetryItem[] }> {
  return requestJson<{ active_jobs: ActiveJobTelemetryItem[] }>("/api/runs/active", {
    method: "GET",
  });
}

export function cancelRun(jobId: string): Promise<{ job_id: string; status: string; cancelled: boolean }> {
  return requestJson<{ job_id: string; status: string; cancelled: boolean }>(
    `/api/runs/${encodeURIComponent(jobId)}/cancel`,
    {
      method: "POST",
      body: JSON.stringify({}),
    },
  );
}

export function fetchSession(sessionId: string): Promise<SessionView> {
  return requestJson<SessionView>(`/api/session/${encodeURIComponent(sessionId)}`, {
    method: "GET",
  });
}

export function fetchSessions(limit = 20): Promise<SessionListResponse> {
  return requestJson<SessionListResponse>(`/api/sessions?limit=${limit}`, {
    method: "GET",
  });
}

export function submitTurn(
  sessionId: string,
  payload: {
    client_turn_id: string;
    message: string;
    request_packet?: boolean;
    confirm_forfeit?: boolean;
  },
): Promise<TurnResponse> {
  return requestJson<TurnResponse>(`/api/session/${encodeURIComponent(sessionId)}/turn`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function submitMathExercise(
  sessionId: string,
  payload: MathSubmitRequest,
): Promise<MathSubmitResponse> {
  return requestJson<MathSubmitResponse>(`/api/session/${encodeURIComponent(sessionId)}/math-submit`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function generateMoreMathExercises(
  sessionId: string,
  count = 3,
): Promise<MathGenerateMoreResponse> {
  return requestJson<MathGenerateMoreResponse>(
    `/api/session/${encodeURIComponent(sessionId)}/math-generate-more`,
    {
      method: "POST",
      body: JSON.stringify({ count }),
    },
  );
}

export function requestMathExerciseHint(
  sessionId: string,
  exerciseId: string,
  hintLevel?: number,
): Promise<{
  exercise_id: string;
  hint_level: number;
  hint_text: string;
  hints_unlocked: number;
  available_hint_count: number;
  unlocked_hints: string[];
}> {
  return requestJson(`/api/session/${encodeURIComponent(sessionId)}/math-hint`, {
    method: "POST",
    body: JSON.stringify({ exercise_id: exerciseId, hint_level: hintLevel }),
  });
}

export function fetchPuzzles(params: {
  source_collection?: string;
  status?: string;
  q?: string;
  limit?: number;
}): Promise<PuzzleListResponse> {
  const qs = new URLSearchParams();
  if (params.source_collection && params.source_collection !== "All") {
    qs.set("source_collection", params.source_collection);
  }
  if (params.status && params.status !== "all") {
    qs.set("status", params.status);
  }
  if (params.q && params.q.trim()) {
    qs.set("q", params.q.trim());
  }
  if (params.limit) {
    qs.set("limit", String(params.limit));
  }
  return requestJson<PuzzleListResponse>(`/api/puzzles?${qs.toString()}`, { method: "GET" });
}

export function fetchMatchedPuzzles(unitId: string): Promise<PuzzleMatchResponse> {
  return requestJson<PuzzleMatchResponse>(
    `/api/puzzles/match?unit_id=${encodeURIComponent(unitId)}`,
    { method: "GET" },
  );
}

export function fetchPuzzleDetail(puzzleId: string): Promise<PuzzleDetail> {
  return requestJson<PuzzleDetail>(`/api/puzzles/${encodeURIComponent(puzzleId)}`, {
    method: "GET",
  });
}

export function requestPuzzleClue(puzzleId: string): Promise<PuzzleClueResponse> {
  return requestJson<PuzzleClueResponse>(`/api/puzzles/${encodeURIComponent(puzzleId)}/clue`, {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export function submitPuzzleAnswer(
  puzzleId: string,
  payload: PuzzleSubmitRequest,
): Promise<PuzzleSubmitResponse> {
  return requestJson<PuzzleSubmitResponse>(`/api/puzzles/${encodeURIComponent(puzzleId)}/submit`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function revealPuzzleSolution(puzzleId: string): Promise<PuzzleDetail> {
  return requestJson<PuzzleDetail>(`/api/puzzles/${encodeURIComponent(puzzleId)}/reveal`, {
    method: "POST",
    body: JSON.stringify({ confirm: true }),
  });
}

export function fetchCurriculumSequence(limit = 600): Promise<CurriculumNextResponse> {
  return requestJson<CurriculumNextResponse>(`/api/curriculum/sequence?limit=${limit}`, {
    method: "GET",
  });
}

export function seedClass10Curriculum(): Promise<{ status: string; seeded_count: number }> {
  return requestJson<{ status: string; seeded_count: number }>("/api/curriculum/seed-class10", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export function fetchAnalyticsOverview(): Promise<AnalyticsOverview> {
  return requestJson<AnalyticsOverview>("/api/analytics/overview", {
    method: "GET",
  });
}

export function generateRandomConundrum(): Promise<RandomConundrumResponse> {
  return requestJson<RandomConundrumResponse>("/api/conundrum/random", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export function transcribeSessionNotes(
  sessionId: string,
  handwrittenImageB64: string,
): Promise<TranscribeNotesResponse> {
  return requestJson<TranscribeNotesResponse>(
    `/api/session/${encodeURIComponent(sessionId)}/transcribe-notes`,
    {
      method: "POST",
      body: JSON.stringify({ handwritten_image_b64: handwrittenImageB64 }),
    },
  );
}

export function sendPuzzleChat(
  puzzleId: string,
  message: string,
  history: PuzzleChatTurn[],
): Promise<PuzzleChatResponse> {
  return requestJson<PuzzleChatResponse>(`/api/puzzles/${encodeURIComponent(puzzleId)}/chat`, {
    method: "POST",
    body: JSON.stringify({ message, history }),
  });
}

export function puzzleImageUrl(relPath: string, puzzleId?: string, title?: string): string {
  const qs = new URLSearchParams({ file: relPath });
  if (puzzleId) qs.set("puzzle_id", puzzleId);
  if (title) qs.set("title", title);
  return `/api/puzzles/image?${qs.toString()}`;
}

// ── Track 4: Unconventional Case Engine ──────────────────────────────────────

export function fetchCases(): Promise<{ arenas: string[]; cases: CaseSummary[] }> {
  return requestJson<{ arenas: string[]; cases: CaseSummary[] }>("/api/cases", { method: "GET" });
}

export function createCase(arena?: string, tier: number = 1): Promise<CaseView> {
  return requestJson<CaseView>("/api/cases", {
    method: "POST",
    body: JSON.stringify({ arena: arena || null, tier }),
  });
}

export function fetchCaseView(caseId: string): Promise<CaseView> {
  return requestJson<CaseView>(`/api/cases/${encodeURIComponent(caseId)}`, { method: "GET" });
}

export function stepCase(caseId: string, message: string, action: string = "message"): Promise<CaseView> {
  return requestJson<CaseView>(`/api/cases/${encodeURIComponent(caseId)}/step`, {
    method: "POST",
    body: JSON.stringify({ message, action }),
  });
}

// ── Track 5: Practicing Written & Spoken Communication ───────────────────────

export function fetchWrittenCommCatalog(): Promise<WrittenCommCatalogResponse> {
  return requestJson<WrittenCommCatalogResponse>("/api/written-comm/catalog", { method: "GET" });
}

export function fetchWrittenComms(): Promise<{ sessions: WrittenCommSummary[] }> {
  return requestJson<{ sessions: WrittenCommSummary[] }>("/api/written-comm", { method: "GET" });
}

export function createWrittenComm(params?: {
  game?: string;
  tier?: string;
  medium?: string;
  topology?: string;
  seed?: string;
  scenario_key?: string;
}): Promise<WrittenCommView> {
  return requestJson<WrittenCommView>("/api/written-comm", {
    method: "POST",
    body: JSON.stringify(params || {}),
  });
}

export function fetchWrittenCommView(commId: string): Promise<WrittenCommView> {
  return requestJson<WrittenCommView>(`/api/written-comm/${encodeURIComponent(commId)}`, { method: "GET" });
}

export function stepWrittenComm(
  commId: string,
  message: string,
  opts?: { delivery_mode?: "written" | "spoken"; audio_duration_sec?: number },
): Promise<WrittenCommView> {
  return requestJson<WrittenCommView>(`/api/written-comm/${encodeURIComponent(commId)}/step`, {
    method: "POST",
    body: JSON.stringify({
      message,
      delivery_mode: opts?.delivery_mode || "written",
      audio_duration_sec: opts?.audio_duration_sec ?? null,
    }),
  });
}

export function synthesizeWrittenCommTTS(
  commId: string,
  payload?: { turn?: number; text?: string },
): Promise<WrittenCommTTSResponse> {
  return requestJson<WrittenCommTTSResponse>(`/api/written-comm/${encodeURIComponent(commId)}/tts`, {
    method: "POST",
    body: JSON.stringify(payload || {}),
  });
}

export function rewindWrittenComm(commId: string, toTurn: number): Promise<WrittenCommView> {
  return requestJson<WrittenCommView>(`/api/written-comm/${encodeURIComponent(commId)}/rewind`, {
    method: "POST",
    body: JSON.stringify({ to_turn: toTurn }),
  });
}

export function reflectWrittenComm(
  commId: string,
  payload: { counterpart_read: string; resolution_read: string; own_intent: string; skip?: boolean },
): Promise<WrittenCommView> {
  return requestJson<WrittenCommView>(`/api/written-comm/${encodeURIComponent(commId)}/reflect`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function transcribeNotesMulti(imagesB64: string[]): Promise<TranscribeNotesResponse> {
  return requestJson<TranscribeNotesResponse>("/api/ocr/transcribe", {
    method: "POST",
    body: JSON.stringify({ images_b64: imagesB64 }),
  });
}

// ── Team 1: Studio Settings, Databases & API Key Connectivity ────────────────

export async function fetchSettingsKeys(): Promise<SettingsKeysResponse> {
  const raw = await requestJson<unknown>("/api/settings/keys", { method: "GET" });
  return normalizeSettingsKeysResponse(raw);
}

export async function updateSettingsKeys(
  payload: SettingsKeysUpdateRequest,
): Promise<SettingsKeysUpdateResponse> {
  const raw = await requestJson<Record<string, unknown>>("/api/settings/keys", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  const normalized =
    raw &&
    typeof raw === "object" &&
    (raw.keys !== undefined ||
      raw.paths !== undefined ||
      raw.items !== undefined ||
      raw.settings !== undefined)
      ? normalizeSettingsKeysResponse(raw)
      : null;

  const updatedKeys = Array.isArray(raw?.updated_keys)
    ? raw.updated_keys.map(String)
    : Object.keys(payload);

  const response: SettingsKeysUpdateResponse = {
    status: typeof raw?.status === "string" ? raw.status : "ok",
    updated_keys: updatedKeys,
    hot_reloaded: typeof raw?.hot_reloaded === "boolean" ? raw.hot_reloaded : true,
  };
  if (typeof raw?.restart_required === "boolean") {
    response.restart_required = raw.restart_required;
  }
  if (typeof raw?.message === "string") {
    response.message = raw.message;
  }
  if (normalized) {
    response.keys = normalized.keys;
    response.paths = normalized.paths;
  }
  return response;
}

export async function fetchSettingsDatabases(): Promise<SettingsDatabasesResponse> {
  const raw = await requestJson<unknown>("/api/settings/databases", { method: "GET" });
  return normalizeSettingsDatabasesResponse(raw);
}

export async function testSettingsKeys(
  payload?: { keys?: SecretSettingKey[] },
): Promise<SettingsTestKeysResponse> {
  const body = JSON.stringify(payload ?? {});
  try {
    const raw = await requestJson<unknown>("/api/settings/test-keys", {
      method: "POST",
      body,
    });
    return normalizeSettingsTestKeysResponse(raw);
  } catch (err) {
    if (err instanceof ApiError && (err.status === 404 || err.status === 405)) {
      const raw = await requestJson<unknown>("/api/settings/validate", {
        method: "POST",
        body,
      });
      return normalizeSettingsTestKeysResponse(raw);
    }
    throw err;
  }
}

// ── New API, Model & Database Telemetry Endpoints ────────────────────────────

export function fetchTelemetryOverview(limit = 60): Promise<TelemetryOverviewResponse> {
  return requestJson<TelemetryOverviewResponse>(`/api/telemetry/overview?limit=${limit}`, {
    method: "GET",
  });
}

export function fetchTelemetryJobs(): Promise<{ active_jobs: ActiveJobTelemetryItem[] }> {
  return requestJson<{ active_jobs: ActiveJobTelemetryItem[] }>("/api/telemetry/jobs", {
    method: "GET",
  });
}

export function fetchTelemetryModelsAudit(): Promise<{
  models: ModelAuditEntry[];
  router_optimizations_applied: string[];
}> {
  return requestJson<{
    models: ModelAuditEntry[];
    router_optimizations_applied: string[];
  }>("/api/telemetry/models-audit", {
    method: "GET",
  });
}

export function probeTelemetryTarget(
  payload: TelemetryProbeRequest,
): Promise<TelemetryProbeResponse> {
  return requestJson<TelemetryProbeResponse>("/api/telemetry/probe", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

// ── Master Track (master_conundrum_viva) API Client Methods ──────────────────

export function fetchMasterConundrumCatalog(): Promise<{
  conundrums: MasterConundrumCatalogItem[];
  codex_taxonomy: CodexTaxonomyNode[];
}> {
  return requestJson("/api/master-conundrum/catalog", { method: "GET" });
}

export function startMasterConundrumSession(payload: {
  conundrum_id?: string | null;
  custom_title?: string | null;
  custom_prompt?: string | null;
  custom_angle?: string | null;
}): Promise<MasterConundrumSessionView> {
  return requestJson<MasterConundrumSessionView>("/api/master-conundrum/start", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchMasterConundrumSession(
  sessionId: string,
): Promise<MasterConundrumSessionView> {
  return requestJson<MasterConundrumSessionView>(
    `/api/master-conundrum/${encodeURIComponent(sessionId)}`,
    { method: "GET" },
  );
}

export function submitMasterConundrumTurn(
  sessionId: string,
  payload: {
    message: string;
    client_turn_id?: string;
    locked_pillars?: MasterLockedPillar[];
    thesis_bricks?: MasterThesisBrick[];
    pruned_branch_note?: string;
  },
): Promise<MasterConundrumSessionView> {
  return requestJson<MasterConundrumSessionView>(
    `/api/master-conundrum/${encodeURIComponent(sessionId)}/turn`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

export function stopAndUploadMasterThesis(
  sessionId: string,
  payload: {
    thesis_markdown: string;
    filename?: string;
    falsifier_statement?: string;
    locked_pillars?: MasterLockedPillar[];
    thesis_bricks?: MasterThesisBrick[];
  },
): Promise<MasterConundrumSessionView> {
  return requestJson<MasterConundrumSessionView>(
    `/api/master-conundrum/${encodeURIComponent(sessionId)}/stop-and-upload-thesis`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

export function submitMasterVivaDefense(
  sessionId: string,
  payload: {
    rebuttal_message: string;
    round_code?: string;
    finalize_now?: boolean;
  },
): Promise<MasterConundrumSessionView> {
  return requestJson<MasterConundrumSessionView>(
    `/api/master-conundrum/${encodeURIComponent(sessionId)}/defend`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

// ── Track 6: Mandala of the Shifting Mandate (Strategy Crucible) API Client ─

import type {
  CodexTaxonomyNode,
  MasterConundrumCatalogItem,
  MasterConundrumSessionView,
  MasterLockedPillar,
  MasterThesisBrick,
  StrategyCampaignView,
  StrategyCatalogResponse,
  StrategyCubeColor,
  StrategyGhostOverlay,
  StrategyHorizonPreset,
} from "./types";

export function fetchStrategyCatalog(): Promise<StrategyCatalogResponse> {
  return requestJson<StrategyCatalogResponse>("/api/strategy/catalog", { method: "GET" });
}

export function createStrategyCampaign(payload?: {
  game_id?: string;
  duration_preset?: string;
  difficulty_tier?: string;
  horizon_preset?: StrategyHorizonPreset;
  anti_heuristic_counter_seeded?: boolean;
  title?: string;
  session_number?: number;
  seed?: string;
}): Promise<StrategyCampaignView> {
  return requestJson<StrategyCampaignView>("/api/strategy/campaigns", {
    method: "POST",
    body: JSON.stringify(payload || {}),
  });
}

export function fetchStrategyCampaign(campaignId: string): Promise<StrategyCampaignView> {
  return requestJson<StrategyCampaignView>(
    `/api/strategy/${encodeURIComponent(campaignId)}`,
    { method: "GET" },
  );
}

export function simulateStrategyGhost(
  campaignId: string,
  payload: {
    card_id?: string | null;
    mode?: "A" | "B" | "C" | string;
    target_node_id?: string;
    target_edge_id?: string;
    target_faction_id?: string;
    tableau_slot?: number;
    slot1_d1_axiom_id?: string;
    slot2_d2_axiom_id?: string;
    slot3_faction_id?: string;
    slot3_predicted_level_k?: number;
    slot3_predicted_target_node?: string;
  },
): Promise<{ ghost_overlay?: StrategyGhostOverlay } & Partial<StrategyCampaignView>> {
  return requestJson(`/api/strategy/${encodeURIComponent(campaignId)}/simulate-ghost`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function lockStrategyExAnteModel(
  campaignId: string,
  payload: {
    slot1_d1_axiom_id: string;
    slot2_d2_axiom_id: string;
    slot3_faction_id: string;
    slot3_predicted_level_k: number;
    slot3_predicted_target_node: string;
    white_prediction_cube: {
      target_node_id: string;
      cube_color: StrategyCubeColor;
      predicted_t1_count: number;
      confidence_pct: number;
    };
    obsidian_falsifier_cube: {
      trigger_node_id: string;
      cube_color: StrategyCubeColor;
      threshold_ge: number;
      amputate_tableau_slot: number;
    };
    card_id?: string | null;
    mode?: "A" | "B" | "C" | string;
    target_node_id?: string;
    target_edge_id?: string;
  },
): Promise<StrategyCampaignView> {
  return requestJson<StrategyCampaignView>(
    `/api/strategy/${encodeURIComponent(campaignId)}/lock-model`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

export function commitStrategyTurn(
  campaignId: string,
  payload: {
    card_id: string;
    mode: "A" | "B" | "C" | string;
    target_node_id?: string;
    target_edge_id?: string;
    target_faction_id?: string;
    tableau_slot?: number;
    ex_ante_model?: Record<string, unknown>;
  },
): Promise<StrategyCampaignView> {
  return requestJson<StrategyCampaignView>(
    `/api/strategy/${encodeURIComponent(campaignId)}/commit-turn`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

export function branchStrategyCampaign(
  campaignId: string,
  payload: {
    snapshot_id?: string;
    to_turn?: number;
    branch_label?: string;
  },
): Promise<StrategyCampaignView> {
  return requestJson<StrategyCampaignView>(
    `/api/strategy/${encodeURIComponent(campaignId)}/branch`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}


// ── App 1: Tutorial Academy, Progressive 30m Guided Preview & Lifecycle API ──

export interface TutorialAcademyPayload {
  game_id?: string;
  route_path?: string;
  valid_game_ids?: string[];
  progressive_30m_ramp?: Record<string, any>;
  tutorial_academy?: Record<string, any>;
  progressive_30m_by_game?: Record<string, any>;
  tutorial_academy_by_game?: Record<string, any>;
}

export interface GuidedCoachPreviewResponse {
  game_id: string;
  turn_index: number;
  phase_key: string;
  phase_index: number;
  phase_title: string;
  time_window_minutes: [number, number];
  turn_window: [number, number];
  shock_multiplier_gamma: number;
  fog_of_war_active: boolean;
  only_primary_levers_required: boolean;
  target_node: string;
  cube_color: string;
  projected_value_t1: number;
  rendered_coach_banner: string;
  oncoming_mechanic_briefing?: Record<string, any> | null;
}

export function fetchStrategyTutorials(gameId?: string): Promise<TutorialAcademyPayload> {
  if (gameId) {
    return requestJson<TutorialAcademyPayload>(`/api/strategy/tutorials/${encodeURIComponent(gameId)}`, {
      method: "GET",
    });
  }
  return requestJson<TutorialAcademyPayload>("/api/strategy/tutorials", { method: "GET" });
}

export function fetchGuidedCoachPreview(payload: {
  campaign_id?: string;
  game_id?: string;
  turn_index?: number;
  node_id?: string;
  cube_color?: string;
  q_t?: number;
  d_t0?: number;
  d_t1?: number;
  d_flow?: number;
  d_thermo_raw?: number;
  d_fifo?: number;
  extra_context?: Record<string, any>;
}): Promise<GuidedCoachPreviewResponse> {
  return requestJson<GuidedCoachPreviewResponse>("/api/strategy/guided-preview", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function sendLifecycleHeartbeat(payload: {
  client_id: string;
  route?: string;
  visibility?: string;
}): Promise<{
  status: string;
  client_id: string;
  active_clients: number;
  auto_shutdown_on_close: boolean;
}> {
  return requestJson("/api/lifecycle/heartbeat", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateLifecycleConfig(autoShutdownOnClose: boolean): Promise<{
  status: string;
  auto_shutdown_on_close: boolean;
  active_clients: number;
}> {
  return requestJson("/api/lifecycle/config", {
    method: "POST",
    body: JSON.stringify({ auto_shutdown_on_close: autoShutdownOnClose }),
  });
}
