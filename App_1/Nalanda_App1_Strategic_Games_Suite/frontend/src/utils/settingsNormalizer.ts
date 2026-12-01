import type {
  DatabaseStatusDetail,
  KeyTestResult,
  PathSettingKey,
  SecretSettingKey,
  SettingKeyEntry,
  SettingKeyName,
  SettingsDatabasesResponse,
  SettingsKeysResponse,
  SettingsKeysUpdateRequest,
  SettingsTestKeysResponse,
} from "../api/types";

export const SECRET_SETTING_KEYS: readonly SecretSettingKey[] = [
  "NVIDIA_API_KEY",
  "NVIDIA_API_KEY_2",
  "NVIDIA_API_KEY_3",
  "NVIDIA_API_KEY_4",
  "TAVILY_API_KEY",
  "TAVILY_API_KEY_2",
  "TAVILY_API_KEY_3",
  "TAVILY_API_KEYS",
  "CHATTERBOX_API_KEY",
  "OPENROUTER_API_KEY",
  "GEMINI_API_KEY",
] as const;

export const PATH_SETTING_KEYS: readonly PathSettingKey[] = [
  "LANCEDB_PATH",
  "SQLITE_PATH",
  "OBSIDIAN_VAULT_PATH",
] as const;

export interface SettingKeyMeta {
  label: string;
  description: string;
  placeholder: string;
  envKey: SettingKeyName;
  isSecret: boolean;
}

export const SETTING_KEY_META: Record<SettingKeyName, SettingKeyMeta> = {
  NVIDIA_API_KEY: {
    label: "NVIDIA NIM API Key #1 (Primary · 40 RPM)",
    description: "Primary NVIDIA NIM key for Ultra 550B, Super 120B, Lightning 30B, embeddings, rerank & OCR.",
    placeholder: "nvapi-...",
    envKey: "NVIDIA_API_KEY",
    isSecret: true,
  },
  NVIDIA_API_KEY_2: {
    label: "NVIDIA NIM API Key #2 (Fallback Slot 2 · 40 RPM)",
    description: "Automatic sequential failover key #2 when Key #1 hits 429 rate limits or timeouts (80 RPM combined).",
    placeholder: "nvapi-...",
    envKey: "NVIDIA_API_KEY_2",
    isSecret: true,
  },
  NVIDIA_API_KEY_3: {
    label: "NVIDIA NIM API Key #3 (Fallback Slot 3 · 40 RPM)",
    description: "Automatic sequential failover key #3 when Keys #1–2 are cooling down (120 RPM combined).",
    placeholder: "nvapi-...",
    envKey: "NVIDIA_API_KEY_3",
    isSecret: true,
  },
  NVIDIA_API_KEY_4: {
    label: "NVIDIA NIM API Key #4 (Fallback Slot 4 · 40 RPM)",
    description: "Automatic sequential failover key #4 for 160 RPM total NVIDIA throughput across long study packs.",
    placeholder: "nvapi-...",
    envKey: "NVIDIA_API_KEY_4",
    isSecret: true,
  },
  TAVILY_API_KEY: {
    label: "Tavily API Key #1 (Primary)",
    description: "Primary live open-web research key for Track 1 & Track 2 synthesis.",
    placeholder: "tvly-...",
    envKey: "TAVILY_API_KEY",
    isSecret: true,
  },
  TAVILY_API_KEY_2: {
    label: "Tavily API Key #2 (Fallback Slot 2)",
    description: "Automatic failover Tavily search key when Key #1 hits quota or rate limits.",
    placeholder: "tvly-...",
    envKey: "TAVILY_API_KEY_2",
    isSecret: true,
  },
  TAVILY_API_KEY_3: {
    label: "Tavily API Key #3 (Fallback Slot 3)",
    description: "Third fallback Tavily search key for uninterrupted live web discovery.",
    placeholder: "tvly-...",
    envKey: "TAVILY_API_KEY_3",
    isSecret: true,
  },
  TAVILY_API_KEYS: {
    label: "Tavily Additional Key Pool (Optional CSV)",
    description: "Optional comma-separated list of extra Tavily keys appended after Slots 1–3.",
    placeholder: "tvly-key4,tvly-key5",
    envKey: "TAVILY_API_KEYS",
    isSecret: true,
  },
  CHATTERBOX_API_KEY: {
    label: "Chatterbox Expressive Voice TTS API Key (Track 5)",
    description: "Expressive neural voice synthesis for Track 5 interpersonal & high-stakes communication counterparts.",
    placeholder: "cb-...",
    envKey: "CHATTERBOX_API_KEY",
    isSecret: true,
  },
  OPENROUTER_API_KEY: {
    label: "OpenRouter API Key (Cloud Fallback)",
    description: "Optional secondary LLM fallback if all 4 NVIDIA keys are simultaneously exhausted.",
    placeholder: "sk-or-...",
    envKey: "OPENROUTER_API_KEY",
    isSecret: true,
  },
  GEMINI_API_KEY: {
    label: "Gemini API Key (Cloud Fallback)",
    description: "Optional Google Gemini fallback for reasoning and synthesis.",
    placeholder: "AIza...",
    envKey: "GEMINI_API_KEY",
    isSecret: true,
  },
  LANCEDB_PATH: {
    label: "LanceDB Vector Store Path",
    description: "Directory containing library.lancedb (book RAG & live research vectors).",
    placeholder: "./databases/library.lancedb",
    envKey: "LANCEDB_PATH",
    isSecret: false,
  },
  SQLITE_PATH: {
    label: "SQLite Catalog Path",
    description: "Path to catalog.sqlite (sessions, curriculum, puzzles, mastery attempts).",
    placeholder: "./databases/catalog.sqlite",
    envKey: "SQLITE_PATH",
    isSecret: false,
  },
  OBSIDIAN_VAULT_PATH: {
    label: "Obsidian Vault Path",
    description: "Local Obsidian vault root for syncing study manuals, debates, and predictions.",
    placeholder: "~/Documents/ObsidianVault",
    envKey: "OBSIDIAN_VAULT_PATH",
    isSecret: false,
  },
};

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function asString(value: unknown): string {
  return typeof value === "string" ? value : "";
}

function asOptionalNumber(value: unknown): number | undefined {
  return typeof value === "number" && Number.isFinite(value) ? value : undefined;
}

function lookupRawEntry(
  containers: Array<Record<string, unknown>>,
  arrayEntries: Map<string, unknown>,
  key: SettingKeyName,
): unknown {
  const lower = key.toLowerCase();
  if (arrayEntries.has(key)) return arrayEntries.get(key);
  if (arrayEntries.has(lower)) return arrayEntries.get(lower);

  for (const obj of containers) {
    if (Object.prototype.hasOwnProperty.call(obj, key) && obj[key] !== undefined && obj[key] !== null) {
      return obj[key];
    }
    if (Object.prototype.hasOwnProperty.call(obj, lower) && obj[lower] !== undefined && obj[lower] !== null) {
      return obj[lower];
    }
  }
  return undefined;
}

function normalizeEntry(key: SettingKeyName, isSecret: boolean, rawEntry: unknown): SettingKeyEntry {
  if (typeof rawEntry === "string") {
    const trimmed = rawEntry.trim();
    return {
      key,
      is_secret: isSecret,
      configured: trimmed.length > 0,
      preview: trimmed,
    };
  }

  if (typeof rawEntry === "boolean") {
    return {
      key,
      is_secret: isSecret,
      configured: rawEntry,
      preview: "",
    };
  }

  if (isRecord(rawEntry)) {
    const preview = (
      asString(rawEntry.masked) ||
      asString(rawEntry.preview) ||
      asString(rawEntry.masked_value) ||
      asString(rawEntry.value) ||
      asString(rawEntry.path)
    ).trim();
    const configuredRaw = rawEntry.configured ?? rawEntry.is_set ?? rawEntry.present;
    const configured =
      typeof configuredRaw === "boolean" ? configuredRaw : preview.length > 0;
    const count = asOptionalNumber(rawEntry.count);
    const source = asString(rawEntry.source).trim() || asString(rawEntry.origin).trim() || undefined;

    const entry: SettingKeyEntry = {
      key,
      is_secret: isSecret,
      configured,
      preview,
    };
    if (count !== undefined) entry.count = count;
    if (source !== undefined) entry.source = source;
    return entry;
  }

  return {
    key,
    is_secret: isSecret,
    configured: false,
    preview: "",
  };
}

export function normalizeSettingsKeysResponse(raw: unknown): SettingsKeysResponse {
  const root = isRecord(raw) ? raw : {};
  const containers: Array<Record<string, unknown>> = [];
  const arrayEntries = new Map<string, unknown>();

  const collectFromField = (field: unknown) => {
    if (isRecord(field)) {
      containers.push(field);
    } else if (Array.isArray(field)) {
      for (const item of field) {
        if (!isRecord(item)) continue;
        const name = (asString(item.key) || asString(item.name) || asString(item.env_key)).trim();
        if (name) {
          arrayEntries.set(name, item);
          arrayEntries.set(name.toLowerCase(), item);
        }
      }
    }
  };

  if (Array.isArray(raw)) {
    collectFromField(raw);
  } else {
    collectFromField(root.keys);
    collectFromField(root.paths);
    collectFromField(root.items);
    collectFromField(root.settings);
    if (isRecord(root.settings)) {
      collectFromField(root.settings.keys);
      collectFromField(root.settings.paths);
    }
    containers.push(root);
  }

  const keys = {} as Record<SecretSettingKey, SettingKeyEntry>;
  for (const key of SECRET_SETTING_KEYS) {
    keys[key] = normalizeEntry(key, true, lookupRawEntry(containers, arrayEntries, key));
  }

  const paths = {} as Record<PathSettingKey, SettingKeyEntry>;
  for (const key of PATH_SETTING_KEYS) {
    paths[key] = normalizeEntry(key, false, lookupRawEntry(containers, arrayEntries, key));
  }

  const result: SettingsKeysResponse = { keys, paths };
  const envFilePath = asString(root.env_file_path) || asString(root.env_path);
  if (envFilePath) result.env_file_path = envFilePath;
  if (typeof root.hot_reloaded === "boolean") result.hot_reloaded = root.hot_reloaded;
  const updatedAt = asString(root.updated_at);
  if (updatedAt) result.updated_at = updatedAt;

  return result;
}

const SECRET_KEY_SET = new Set<string>(SECRET_SETTING_KEYS);

export function buildSettingsUpdatePayload(
  draft: Partial<Record<SettingKeyName, string>>,
  dirtyKeys: Set<SettingKeyName>,
): SettingsKeysUpdateRequest {
  const payload: SettingsKeysUpdateRequest = {};
  for (const key of dirtyKeys) {
    const rawVal = draft[key];
    if (typeof rawVal !== "string") continue;
    const trimmed = rawVal.trim();
    if (
      SECRET_KEY_SET.has(key) &&
      (trimmed.includes("•") || trimmed.includes("●") || trimmed.includes("***"))
    ) {
      continue;
    }
    if (SECRET_KEY_SET.has(key) && trimmed.length === 0) {
      continue;
    }
    payload[key] = trimmed;
  }
  return payload;
}

function normalizeDbDetail(
  name: "lancedb" | "sqlite" | "obsidian",
  raw: unknown,
): DatabaseStatusDetail {
  const obj = isRecord(raw) ? raw : {};
  const path = (
    asString(obj.path) ||
    asString(obj.resolved_path) ||
    asString(obj.db_path) ||
    asString(obj.location)
  ).trim();
  const exists = typeof obj.exists === "boolean" ? obj.exists : path.length > 0;
  const readable =
    typeof obj.readable === "boolean"
      ? obj.readable
      : typeof obj.connected === "boolean"
        ? obj.connected
        : typeof obj.ok === "boolean"
          ? obj.ok
          : exists;

  const detail: DatabaseStatusDetail = {
    name,
    path,
    exists,
    readable,
  };

  if (typeof obj.writable === "boolean") detail.writable = obj.writable;
  const source = asString(obj.source) || asString(obj.origin) || asString(obj.resolution);
  if (source) detail.source = source;

  const booksRows =
    asOptionalNumber(obj.books_rows) ??
    asOptionalNumber(obj.lancedb_books_rows) ??
    asOptionalNumber(obj.book_chunks) ??
    asOptionalNumber(obj.row_count);
  if (booksRows !== undefined) detail.books_rows = booksRows;

  const liveRows =
    asOptionalNumber(obj.live_rows) ??
    asOptionalNumber(obj.lancedb_live_rows) ??
    asOptionalNumber(obj.live_chunks);
  if (liveRows !== undefined) detail.live_rows = liveRows;

  if (isRecord(obj.tables)) {
    const tables: Record<string, number> = {};
    for (const [k, v] of Object.entries(obj.tables)) {
      const n = asOptionalNumber(v);
      if (n !== undefined) tables[k] = n;
    }
    detail.tables = tables;
    detail.table_count = Object.keys(tables).length;
  } else if (Array.isArray(obj.tables)) {
    const tables: Record<string, number> = {};
    for (const item of obj.tables) {
      if (typeof item === "string" && item.trim()) {
        tables[item.trim()] = 0;
      } else if (isRecord(item)) {
        const tName = (asString(item.name) || asString(item.table)).trim();
        if (tName) {
          tables[tName] = asOptionalNumber(item.rows) ?? asOptionalNumber(item.count) ?? 0;
        }
      }
    }
    detail.tables = tables;
    detail.table_count = Object.keys(tables).length;
  }

  const explicitTableCount = asOptionalNumber(obj.table_count);
  if (explicitTableCount !== undefined) detail.table_count = explicitTableCount;

  const sizeBytes = asOptionalNumber(obj.size_bytes) ?? asOptionalNumber(obj.bytes);
  if (sizeBytes !== undefined) detail.size_bytes = sizeBytes;

  const errStr = asString(obj.error).trim();
  if (errStr) detail.error = errStr;

  return detail;
}

export function normalizeSettingsDatabasesResponse(raw: unknown): SettingsDatabasesResponse {
  const root = isRecord(raw) ? raw : {};
  const dbContainer = isRecord(root.databases) ? root.databases : root;

  const lancedbRaw =
    dbContainer.lancedb ??
    dbContainer.lance_db ??
    (root.lancedb_path !== undefined
      ? {
          path: root.lancedb_path,
          exists: root.lancedb_exists,
          readable: root.lancedb_readable,
          books_rows: root.lancedb_books_rows,
          live_rows: root.lancedb_live_rows,
          source: root.lancedb_source,
        }
      : {});

  const sqliteRaw =
    dbContainer.sqlite ??
    dbContainer.sqlite_db ??
    dbContainer.catalog ??
    (root.sqlite_path !== undefined
      ? {
          path: root.sqlite_path,
          exists: root.sqlite_exists,
          readable: root.sqlite_readable,
          tables: root.sqlite_tables,
          source: root.sqlite_source,
        }
      : {});

  const obsidianRaw =
    dbContainer.obsidian ??
    dbContainer.obsidian_vault ??
    (root.obsidian_vault_path !== undefined
      ? {
          path: root.obsidian_vault_path,
          exists: root.obsidian_exists,
          readable: root.obsidian_readable,
          writable: root.obsidian_writable,
        }
      : undefined);

  const response: SettingsDatabasesResponse = {
    lancedb: normalizeDbDetail("lancedb", lancedbRaw),
    sqlite: normalizeDbDetail("sqlite", sqliteRaw),
  };

  if (obsidianRaw !== undefined) {
    response.obsidian = normalizeDbDetail("obsidian", obsidianRaw);
  }

  const dropInDir =
    asString(root.drop_in_dir) ||
    asString(root.databases_dir) ||
    asString(dbContainer.drop_in_dir);
  if (dropInDir) response.drop_in_dir = dropInDir;

  const guidance = asString(root.guidance) || asString(root.instructions);
  if (guidance) response.guidance = guidance;

  return response;
}

const KNOWN_SECRET_KEYS = new Set<string>(SECRET_SETTING_KEYS);

function inferSecretKeyName(providerOrKey: string): SecretSettingKey | undefined {
  const upper = providerOrKey.trim().toUpperCase();
  if (KNOWN_SECRET_KEYS.has(upper)) return upper as SecretSettingKey;
  if (upper.includes("NVIDIA") || upper.includes("NIM")) {
    if (upper.includes("2")) return "NVIDIA_API_KEY_2";
    if (upper.includes("3")) return "NVIDIA_API_KEY_3";
    if (upper.includes("4")) return "NVIDIA_API_KEY_4";
    return "NVIDIA_API_KEY";
  }
  if (upper.includes("TAVILY") && upper.includes("POOL")) return "TAVILY_API_KEYS";
  if (upper.includes("TAVILY")) {
    if (upper.includes("2")) return "TAVILY_API_KEY_2";
    if (upper.includes("3")) return "TAVILY_API_KEY_3";
    return "TAVILY_API_KEY";
  }
  if (upper.includes("CHATTERBOX")) return "CHATTERBOX_API_KEY";
  if (upper.includes("OPENROUTER")) return "OPENROUTER_API_KEY";
  if (upper.includes("GEMINI") || upper.includes("GOOGLE")) return "GEMINI_API_KEY";
  return undefined;
}

function normalizeSingleTestResult(labelHint: string, raw: unknown): KeyTestResult {
  if (typeof raw === "boolean") {
    const keyName = inferSecretKeyName(labelHint);
    return {
      provider: labelHint,
      ...(keyName ? { key_name: keyName } : {}),
      configured: raw,
      ok: raw,
      status: raw ? "ok" : "error",
      message: raw ? "Connected" : "Check failed",
    };
  }

  const obj = isRecord(raw) ? raw : {};
  const provider = (
    asString(obj.provider) ||
    asString(obj.name) ||
    asString(obj.service) ||
    asString(obj.key) ||
    labelHint ||
    "provider"
  ).trim();

  const rawKeyName = asString(obj.key_name) || asString(obj.env_key) || asString(obj.key) || provider;
  const keyName = inferSecretKeyName(rawKeyName);

  const statusStr = (asString(obj.status) || "").trim().toLowerCase();
  const configured =
    typeof obj.configured === "boolean"
      ? obj.configured
      : statusStr !== "unconfigured" && statusStr !== "missing" && statusStr !== "not_configured";

  const ok =
    typeof obj.ok === "boolean"
      ? obj.ok
      : typeof obj.valid === "boolean"
        ? obj.valid
        : typeof obj.success === "boolean"
          ? obj.success
          : statusStr === "ok" || statusStr === "connected" || statusStr === "valid" || statusStr === "pass";

  const status =
    statusStr ||
    (!configured ? "unconfigured" : ok ? "ok" : "error");

  const latency =
    asOptionalNumber(obj.latency_ms) ??
    asOptionalNumber(obj.elapsed_ms) ??
    null;

  const message = (
    asString(obj.message) ||
    asString(obj.detail) ||
    asString(obj.error) ||
    (!configured ? "Not configured" : ok ? "Connectivity verified" : "Connectivity check failed")
  ).trim();

  return {
    provider,
    ...(keyName ? { key_name: keyName } : {}),
    configured,
    ok,
    status,
    latency_ms: latency,
    message,
  };
}

export function normalizeSettingsTestKeysResponse(raw: unknown): SettingsTestKeysResponse {
  const root = isRecord(raw) ? raw : {};
  const results: KeyTestResult[] = [];

  const rawResults = root.results ?? root.checks ?? root.providers ?? root.keys;
  if (Array.isArray(rawResults)) {
    for (const item of rawResults) {
      const hint = isRecord(item)
        ? asString(item.provider) || asString(item.key_name) || asString(item.key) || "provider"
        : "provider";
      results.push(normalizeSingleTestResult(hint, item));
    }
  } else if (isRecord(rawResults)) {
    for (const [k, v] of Object.entries(rawResults)) {
      results.push(normalizeSingleTestResult(k, v));
    }
  } else if (isRecord(raw)) {
    for (const [k, v] of Object.entries(root)) {
      if (k === "overall_ok" || k === "tested_at" || k === "status") continue;
      if (isRecord(v) || typeof v === "boolean") {
        results.push(normalizeSingleTestResult(k, v));
      }
    }
  }

  const overallOk =
    typeof root.overall_ok === "boolean"
      ? root.overall_ok
      : results.some((r) => r.configured && r.ok) &&
        !results.some((r) => r.configured && !r.ok);

  const response: SettingsTestKeysResponse = {
    overall_ok: overallOk,
    results,
  };
  const testedAt = asString(root.tested_at);
  if (testedAt) response.tested_at = testedAt;
  return response;
}
