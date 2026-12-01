import { useCallback, useEffect, useRef, useState } from "react";
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Database,
  Eye,
  EyeOff,
  FolderOpen,
  Key,
  Loader2,
  RefreshCw,
  Settings,
  ShieldCheck,
  X,
  XCircle,
} from "lucide-react";
import {
  ApiError,
  fetchHealth,
  fetchSettingsDatabases,
  fetchSettingsKeys,
  testSettingsKeys,
  updateSettingsKeys,
} from "../api/client";
import type {
  DatabaseStatusDetail,
  HealthResponse,
  KeyTestResult,
  SecretSettingKey,
  SettingKeyName,
  SettingsDatabasesResponse,
  SettingsKeysResponse,
  SettingsTestKeysResponse,
} from "../api/types";
import {
  PATH_SETTING_KEYS,
  SECRET_SETTING_KEYS,
  SETTING_KEY_META,
  buildSettingsUpdatePayload,
} from "../utils/settingsNormalizer";

export interface SettingsModalProps {
  open: boolean;
  onClose: () => void;
  onSaved?: () => void;
}

type SettingsTab = "keys" | "databases";

function formatBytes(bytes?: number): string {
  if (typeof bytes !== "number" || !Number.isFinite(bytes) || bytes < 0) return "";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  if (bytes < 1024 * 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  return `${(bytes / (1024 * 1024 * 1024)).toFixed(2)} GB`;
}

function sourceBadgeLabel(source?: string): string {
  switch (source) {
    case "drop_in_databases":
      return "Drop-in databases/";
    case "private_dir":
      return "Private dir (~/.nke_private)";
    case "custom_env":
      return "Custom .env path";
    case "default":
      return "Default path";
    default:
      return source || "";
  }
}

export function SettingsModal({ open, onClose, onSaved }: SettingsModalProps) {
  const [activeTab, setActiveTab] = useState<SettingsTab>("keys");
  const [loading, setLoading] = useState(false);

  const [keysData, setKeysData] = useState<SettingsKeysResponse | null>(null);
  const [dbData, setDbData] = useState<SettingsDatabasesResponse | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);

  const [keysEndpoint404, setKeysEndpoint404] = useState(false);
  const [dbEndpoint404, setDbEndpoint404] = useState(false);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [dbError, setDbError] = useState<string | null>(null);

  const [draft, setDraft] = useState<Partial<Record<SettingKeyName, string>>>({});
  const [dirtyKeys, setDirtyKeys] = useState<Set<SettingKeyName>>(new Set());
  const [revealedKeys, setRevealedKeys] = useState<Set<SecretSettingKey>>(new Set());

  const [saving, setSaving] = useState(false);
  const [saveBanner, setSaveBanner] = useState<{
    kind: "success" | "warning" | "error";
    text: string;
  } | null>(null);

  const [testing, setTesting] = useState(false);
  const [testResults, setTestResults] = useState<SettingsTestKeysResponse | null>(null);
  const [testError, setTestError] = useState<string | null>(null);

  const requestIdRef = useRef(0);

  const loadAll = useCallback(async () => {
    const reqId = ++requestIdRef.current;
    setLoading(true);
    setLoadError(null);
    setDbError(null);
    setKeysEndpoint404(false);
    setDbEndpoint404(false);

    const [keysRes, dbRes, healthRes] = await Promise.allSettled([
      fetchSettingsKeys(),
      fetchSettingsDatabases(),
      fetchHealth(),
    ]);

    if (reqId !== requestIdRef.current) return;

    if (healthRes.status === "fulfilled") {
      setHealth(healthRes.value);
    }

    if (keysRes.status === "fulfilled") {
      setKeysData(keysRes.value);
      const initialDraft: Partial<Record<SettingKeyName, string>> = {};
      for (const k of SECRET_SETTING_KEYS) {
        // NEVER pre-fill secret inputs with masked preview strings
        initialDraft[k] = "";
      }
      for (const k of PATH_SETTING_KEYS) {
        initialDraft[k] = keysRes.value.paths[k]?.preview ?? "";
      }
      setDraft(initialDraft);
      setDirtyKeys(new Set());
    } else {
      const err = keysRes.reason;
      if (err instanceof ApiError && err.status === 404) {
        setKeysEndpoint404(true);
        setKeysData(null);
      } else {
        setLoadError(err instanceof Error ? err.message : "Failed to load studio settings.");
      }
    }

    if (dbRes.status === "fulfilled") {
      setDbData(dbRes.value);
    } else {
      const err = dbRes.reason;
      if (err instanceof ApiError && err.status === 404) {
        setDbEndpoint404(true);
        setDbData(null);
      } else {
        setDbData(null);
        setDbError(err instanceof Error ? err.message : "Failed to load database status.");
      }
    }

    setLoading(false);
  }, []);

  useEffect(() => {
    if (!open) {
      requestIdRef.current += 1;
      setLoading(false);
      setDraft({});
      setDirtyKeys(new Set());
      setRevealedKeys(new Set());
      setSaveBanner(null);
      setTestError(null);
      setTestResults(null);
      setLoadError(null);
      setDbError(null);
      return;
    }
    setSaveBanner(null);
    setTestError(null);
    void loadAll();
  }, [open, loadAll]);

  useEffect(() => {
    if (!open) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [open, onClose]);

  if (!open) return null;

  const handleFieldChange = (key: SettingKeyName, value: string) => {
    const isSecret = SETTING_KEY_META[key].isSecret;
    const original = isSecret
      ? ""
      : (keysData?.paths[key as keyof SettingsKeysResponse["paths"]]?.preview ?? "");
    setDraft((prev) => ({ ...prev, [key]: value }));
    setDirtyKeys((prev) => {
      const next = new Set(prev);
      if (value === original) {
        next.delete(key);
      } else {
        next.add(key);
      }
      return next;
    });
    setSaveBanner(null);
  };

  const handleResetField = (key: SettingKeyName) => {
    const isSecret = SETTING_KEY_META[key].isSecret;
    const original = isSecret ? "" : (keysData?.paths[key as keyof SettingsKeysResponse["paths"]]?.preview ?? "");
    setDraft((prev) => ({ ...prev, [key]: original }));
    setDirtyKeys((prev) => {
      const next = new Set(prev);
      next.delete(key);
      return next;
    });
  };

  const toggleReveal = (key: SecretSettingKey) => {
    setRevealedKeys((prev) => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });
  };

  const handleSave = async () => {
    if (saving || dirtyKeys.size === 0 || keysEndpoint404) return;
    const payload = buildSettingsUpdatePayload(draft, dirtyKeys);
    if (Object.keys(payload).length === 0) {
      setSaveBanner({
        kind: "warning",
        text: "No valid changes to save. Untouched or masked secret fields are skipped.",
      });
      return;
    }

    setSaving(true);
    setSaveBanner(null);
    try {
      const res = await updateSettingsKeys(payload);
      const updatedCount = res.updated_keys?.length ?? Object.keys(payload).length;
      if (res.restart_required) {
        setSaveBanner({
          kind: "warning",
          text:
            res.message ||
            `Saved ${updatedCount} setting${updatedCount === 1 ? "" : "s"}. Restart required for database path changes to take full effect.`,
        });
      } else {
        setSaveBanner({
          kind: "success",
          text:
            res.message ||
            `Saved ${updatedCount} setting${updatedCount === 1 ? "" : "s"} — hot-reloaded in memory.`,
        });
      }
      setDirtyKeys(new Set());
      setRevealedKeys(new Set());
      await loadAll();
      onSaved?.();
    } catch (err) {
      setSaveBanner({
        kind: "error",
        text: err instanceof Error ? err.message : "Failed to save settings.",
      });
    } finally {
      setSaving(false);
    }
  };

  const handleTestConnectivity = async () => {
    if (testing || keysEndpoint404) return;
    setTesting(true);
    setTestError(null);
    setTestResults(null);
    try {
      const res = await testSettingsKeys();
      setTestResults(res);
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        setTestError("Connectivity test endpoint is not available yet (awaiting Team 1 backend merge).");
      } else {
        setTestError(err instanceof Error ? err.message : "Connectivity test failed.");
      }
    } finally {
      setTesting(false);
    }
  };

  // Fallback database details constructed from /api/health if /api/settings/databases returns 404
  const effectiveLanceDb: DatabaseStatusDetail = dbData?.lancedb ?? {
    name: "lancedb",
    path: "./databases/library.lancedb",
    exists: (health?.lancedb_books_rows ?? 0) > 0 || (health?.lancedb_live_rows ?? 0) > 0,
    readable: Boolean(health),
    books_rows: health?.lancedb_books_rows,
    live_rows: health?.lancedb_live_rows,
  };

  const effectiveSqlite: DatabaseStatusDetail | null = dbData?.sqlite ?? null;
  const effectiveObsidian: DatabaseStatusDetail | null = dbData?.obsidian ?? null;

  const needsDatabaseGuidance =
    !effectiveLanceDb.exists ||
    (effectiveLanceDb.books_rows ?? 0) === 0 ||
    (effectiveSqlite !== null && !effectiveSqlite.exists);

  const isInitialLoading =
    loading && !keysData && !keysEndpoint404 && !dbData && !dbEndpoint404 && !loadError && !dbError;

  const renderTestStatusPill = (item: KeyTestResult) => {
    if (item.ok || item.status === "ok") {
      return (
        <span className="pill pill-emerald">
          <CheckCircle2 className="h-3 w-3" /> OK
        </span>
      );
    }
    if (!item.configured || item.status === "unconfigured" || item.status === "skipped") {
      return (
        <span className="pill pill-amber">
          <AlertTriangle className="h-3 w-3" /> Unconfigured
        </span>
      );
    }
    return (
      <span className="pill pill-rose">
        <XCircle className="h-3 w-3" /> Error
      </span>
    );
  };

  const renderDbCard = (
    title: string,
    subtitle: string,
    detail: DatabaseStatusDetail,
    isFallbackHealth = false,
  ) => {
    const healthy = detail.exists && detail.readable && !detail.error;
    return (
      <div className="glass rounded-2xl p-4 space-y-3">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <span
              className={`grid h-8 w-8 shrink-0 place-items-center rounded-xl border ${
                healthy
                  ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-300"
                  : "border-[#e8b84b]/30 bg-[#e8b84b]/10 text-[#e8b84b]"
              }`}
            >
              {detail.name === "obsidian" ? (
                <FolderOpen className="h-4 w-4" />
              ) : (
                <Database className="h-4 w-4" />
              )}
            </span>
            <div>
              <h4 className="text-sm font-semibold text-[#f3efe4]">{title}</h4>
              <p className="text-[11px] text-[#f3efe4]/55">{subtitle}</p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            {detail.exists ? (
              <span className="pill pill-emerald">
                <CheckCircle2 className="h-3 w-3" /> Exists
              </span>
            ) : (
              <span className="pill pill-rose">
                <XCircle className="h-3 w-3" /> Missing
              </span>
            )}
            {detail.readable ? (
              <span className="pill pill-blue">Readable</span>
            ) : (
              <span className="pill pill-amber">Unreadable</span>
            )}
            {detail.source && (
              <span className="pill pill-violet">{sourceBadgeLabel(detail.source)}</span>
            )}
            {isFallbackHealth && <span className="pill pill-amber">Via /api/health</span>}
          </div>
        </div>

        <div className="rounded-xl bg-black/30 border border-[#e8b84b]/12 px-3 py-2 font-mono text-[11px] text-[#f3efe4]/80 break-all">
          {detail.path || "Path not reported"}
        </div>

        <div className="flex flex-wrap items-center gap-3 text-xs text-[#f3efe4]/75">
          {typeof detail.books_rows === "number" && (
            <span className="stat-number">
              <span className="text-[#f3efe4]/50">Books rows:</span>{" "}
              <strong className={detail.books_rows > 0 ? "text-emerald-300" : "text-[#e8b84b]"}>
                {detail.books_rows.toLocaleString()}
              </strong>
            </span>
          )}
          {typeof detail.live_rows === "number" && (
            <span className="stat-number">
              <span className="text-[#f3efe4]/50">Live RAG rows:</span>{" "}
              <strong className="text-[#f3efe4]">{detail.live_rows.toLocaleString()}</strong>
            </span>
          )}
          {typeof detail.table_count === "number" && (
            <span className="stat-number">
              <span className="text-[#f3efe4]/50">Tables:</span>{" "}
              <strong className="text-[#f3efe4]">{detail.table_count}</strong>
            </span>
          )}
          {typeof detail.size_bytes === "number" && detail.size_bytes > 0 && (
            <span className="stat-number">
              <span className="text-[#f3efe4]/50">Size:</span>{" "}
              <strong className="text-[#f3efe4]">{formatBytes(detail.size_bytes)}</strong>
            </span>
          )}
        </div>

        {detail.tables && Object.keys(detail.tables).length > 0 && (
          <div className="flex flex-wrap gap-1.5 pt-1">
            {Object.entries(detail.tables).map(([tableName, rowCount]) => (
              <span
                key={tableName}
                className="rounded-lg border border-[#e8b84b]/15 bg-white/[0.03] px-2 py-0.5 font-mono text-[10px] text-[#f3efe4]/75 stat-number"
              >
                {tableName}: {rowCount.toLocaleString()}
              </span>
            ))}
          </div>
        )}

        {detail.error && (
          <div className="flex items-start gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-xs text-rose-200">
            <XCircle className="h-3.5 w-3.5 mt-0.5 shrink-0 text-rose-400" />
            <span>{detail.error}</span>
          </div>
        )}
      </div>
    );
  };

  return (
    <div
      className="fixed inset-0 z-50 grid place-items-center bg-black/70 backdrop-blur-md p-4 print:hidden"
      role="dialog"
      aria-modal="true"
      aria-labelledby="settings-modal-title"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="glass-strong w-full max-w-3xl max-h-[88vh] flex flex-col rounded-2xl overflow-hidden animate-fade-up">
        {/* Header */}
        <div className="flex items-center justify-between gap-3 border-b border-[#e8b84b]/18 px-5 py-4">
          <div className="flex items-center gap-3">
            <span className="grid h-9 w-9 place-items-center rounded-xl border border-[#e8b84b]/35 bg-[#e8b84b]/12 text-[#e8b84b]">
              <Settings className="h-4.5 w-4.5" />
            </span>
            <div>
              <h2 id="settings-modal-title" className="text-base font-semibold text-[#f6dfa0]">
                Studio Settings & Storage
              </h2>
              <p className="text-[11px] text-[#f3efe4]/55">
                Configure API keys, database paths, and verify local connectivity (Ctrl+,)
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => void loadAll()}
              disabled={loading}
              className="btn-ghost flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-xs font-medium cursor-pointer disabled:opacity-40"
              title="Reload settings status"
            >
              <RefreshCw className={`h-3.5 w-3.5 text-[#e8b84b] ${loading ? "animate-spin" : ""}`} />
              <span className="hidden sm:inline">Refresh</span>
            </button>
            <button
              type="button"
              onClick={onClose}
              className="btn-ghost rounded-xl p-1.5 text-[#f3efe4]/70 hover:text-[#f3efe4] cursor-pointer"
              aria-label="Close settings"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* Tab Strip */}
        <div
          role="tablist"
          aria-label="Settings sections"
          className="flex items-center gap-2 border-b border-[#e8b84b]/12 px-5 py-2.5 bg-black/20"
        >
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "keys"}
            onClick={() => setActiveTab("keys")}
            className={`flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 text-xs font-medium transition cursor-pointer ${
              activeTab === "keys"
                ? "nav-active"
                : "text-[#f3efe4]/60 hover:bg-white/[0.05] hover:text-[#f3efe4]"
            }`}
          >
            <Key className="h-3.5 w-3.5" />
            <span>API Keys & Paths</span>
            {dirtyKeys.size > 0 && (
              <span className="ml-1 rounded-full bg-[#e8b84b]/25 px-1.5 py-0.5 text-[10px] font-semibold text-[#f6dfa0]">
                {dirtyKeys.size}
              </span>
            )}
          </button>

          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "databases"}
            onClick={() => setActiveTab("databases")}
            className={`flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 text-xs font-medium transition cursor-pointer ${
              activeTab === "databases"
                ? "nav-active"
                : "text-[#f3efe4]/60 hover:bg-white/[0.05] hover:text-[#f3efe4]"
            }`}
          >
            <Database className="h-3.5 w-3.5" />
            <span>Databases & Storage</span>
            {needsDatabaseGuidance && (
              <span className="h-2 w-2 rounded-full bg-[#e8b84b]" aria-hidden="true" />
            )}
          </button>
        </div>

        {/* Scrollable Body */}
        <div className="flex-1 overflow-y-auto px-5 py-4 space-y-4">
          {loadError && (
            <div className="flex items-start gap-2.5 rounded-xl border border-rose-500/30 bg-rose-500/10 px-3.5 py-2.5 text-xs text-rose-200">
              <XCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-400" />
              <span>{loadError}</span>
            </div>
          )}

          {isInitialLoading && (
            <div className="flex items-center justify-center gap-2 py-12 text-xs text-[#f3efe4]/65">
              <Loader2 className="h-4 w-4 animate-spin text-[#e8b84b]" />
              <span>Loading studio configuration…</span>
            </div>
          )}

          {!isInitialLoading && activeTab === "keys" && (
            <div className="space-y-5">
              {keysEndpoint404 && (
                <div className="glass rounded-2xl border-[#e8b84b]/35 p-4 space-y-2.5">
                  <div className="flex items-start gap-2.5">
                    <AlertTriangle className="h-4 w-4 mt-0.5 shrink-0 text-[#e8b84b]" />
                    <div className="space-y-1">
                      <p className="text-xs font-semibold text-[#f6dfa0]">
                        Settings API awaiting backend integration
                      </p>
                      <p className="text-xs leading-relaxed text-[#f3efe4]/70">
                        <code className="text-[#e8b84b]">/api/settings/keys</code> returned 404.
                        Once the Team 1 Settings backend route is merged, you can edit and
                        hot-reload API keys and storage paths directly here.
                      </p>
                    </div>
                  </div>
                  {health && (
                    <div className="flex flex-wrap items-center gap-2 pt-1 text-[11px]">
                      <span className="pill pill-emerald">
                        <CheckCircle2 className="h-3 w-3" /> Engine Live
                      </span>
                      <span className="pill pill-blue">Circuit: {health.nim_circuit}</span>
                      <span className="pill pill-amber stat-number">
                        LanceDB Books: {health.lancedb_books_rows.toLocaleString()}
                      </span>
                      <span className="pill pill-violet stat-number">
                        Live Rows: {health.lancedb_live_rows.toLocaleString()}
                      </span>
                    </div>
                  )}
                </div>
              )}

              {saveBanner && (
                <div
                  className={`flex items-start gap-2.5 rounded-xl border px-3.5 py-2.5 text-xs ${
                    saveBanner.kind === "success"
                      ? "border-emerald-400/30 bg-emerald-500/10 text-emerald-200"
                      : saveBanner.kind === "warning"
                        ? "border-[#e8b84b]/35 bg-[#e8b84b]/10 text-[#f6dfa0]"
                        : "border-rose-500/30 bg-rose-500/10 text-rose-200"
                  }`}
                >
                  {saveBanner.kind === "success" ? (
                    <ShieldCheck className="h-4 w-4 mt-0.5 shrink-0 text-emerald-400" />
                  ) : saveBanner.kind === "warning" ? (
                    <AlertTriangle className="h-4 w-4 mt-0.5 shrink-0 text-[#e8b84b]" />
                  ) : (
                    <XCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-400" />
                  )}
                  <span>{saveBanner.text}</span>
                </div>
              )}

              {/* Secret API Keys */}
              <section className="space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <div>
                    <h3 className="text-xs font-semibold uppercase tracking-[0.16em] text-[#e8b84b]">
                      API Keys (Secrets)
                    </h3>
                    <p className="text-[11px] text-[#f3efe4]/55">
                      Leave any field blank to keep its existing value. Untouched keys are never overwritten.
                    </p>
                  </div>
                  {keysData?.env_file_path && (
                    <span className="hidden sm:inline-block rounded-lg border border-[#e8b84b]/15 bg-black/25 px-2 py-0.5 font-mono text-[10px] text-[#f3efe4]/60">
                      {keysData.env_file_path}
                    </span>
                  )}
                </div>

                <div className="space-y-2.5">
                  {SECRET_SETTING_KEYS.map((key) => {
                    const meta = SETTING_KEY_META[key];
                    const entry = keysData?.keys[key];
                    const isDirty = dirtyKeys.has(key);
                    const isRevealed = revealedKeys.has(key);
                    const inputId = `setting-${key}`;

                    return (
                      <div
                        key={key}
                        className={`glass rounded-xl p-3.5 space-y-2 transition ${
                          isDirty ? "border-[#e8b84b]/45" : ""
                        }`}
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex flex-wrap items-center gap-2">
                            <label htmlFor={inputId} className="text-xs font-semibold text-[#f3efe4]">
                              {meta.label}
                            </label>
                            <code className="rounded bg-white/[0.06] px-1.5 py-0.5 font-mono text-[10px] text-[#e8b84b]/90">
                              {meta.envKey}
                            </code>
                          </div>

                          <div className="flex flex-wrap items-center gap-1.5">
                            {entry?.configured ? (
                              <span className="pill pill-emerald">
                                <CheckCircle2 className="h-3 w-3" /> Configured
                              </span>
                            ) : (
                              <span className="pill pill-amber">Not Set</span>
                            )}
                            {entry?.preview && (
                              <span className="rounded-full border border-[#e8b84b]/20 bg-black/35 px-2 py-0.5 font-mono text-[10px] text-[#f6dfa0]/85">
                                {entry.preview}
                              </span>
                            )}
                            {typeof entry?.count === "number" && entry.count > 0 && (
                              <span className="pill pill-violet stat-number">
                                {entry.count} {entry.count === 1 ? "key" : "keys"}
                              </span>
                            )}
                            {isDirty && (
                              <button
                                type="button"
                                onClick={() => handleResetField(key)}
                                className="text-[10px] text-[#e8b84b] hover:underline cursor-pointer"
                              >
                                Reset
                              </button>
                            )}
                          </div>
                        </div>

                        <p className="text-[11px] text-[#f3efe4]/55">{meta.description}</p>

                        <div className="relative flex items-center">
                          <input
                            id={inputId}
                            type={isRevealed ? "text" : "password"}
                            value={draft[key] ?? ""}
                            disabled={keysEndpoint404 || saving}
                            onChange={(e) => handleFieldChange(key, e.target.value)}
                            placeholder={
                              entry?.preview
                                ? `Configured (${entry.preview}) — enter new value to replace`
                                : meta.placeholder
                            }
                            autoComplete="off"
                            spellCheck={false}
                            className="glass-input w-full rounded-xl py-2 pl-3 pr-10 font-mono text-xs disabled:opacity-45"
                          />
                          <button
                            type="button"
                            onClick={() => toggleReveal(key)}
                            className="absolute right-2.5 rounded-lg p-1 text-[#f3efe4]/55 hover:text-[#e8b84b] cursor-pointer"
                            aria-label={isRevealed ? `Hide ${meta.label}` : `Show ${meta.label}`}
                            title={isRevealed ? "Hide value" : "Show value"}
                          >
                            {isRevealed ? (
                              <EyeOff className="h-3.5 w-3.5" />
                            ) : (
                              <Eye className="h-3.5 w-3.5" />
                            )}
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </section>

              {/* Storage & Vault Paths */}
              <section className="space-y-3">
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-[0.16em] text-[#e8b84b]">
                    Storage & Vault Paths
                  </h3>
                  <p className="text-[11px] text-[#f3efe4]/55">
                    Override auto-discovered database or Obsidian vault directories.
                  </p>
                </div>

                <div className="space-y-2.5">
                  {PATH_SETTING_KEYS.map((key) => {
                    const meta = SETTING_KEY_META[key];
                    const entry = keysData?.paths[key];
                    const isDirty = dirtyKeys.has(key);
                    const inputId = `setting-${key}`;

                    return (
                      <div
                        key={key}
                        className={`glass rounded-xl p-3.5 space-y-2 transition ${
                          isDirty ? "border-[#e8b84b]/45" : ""
                        }`}
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex flex-wrap items-center gap-2">
                            <label htmlFor={inputId} className="text-xs font-semibold text-[#f3efe4]">
                              {meta.label}
                            </label>
                            <code className="rounded bg-white/[0.06] px-1.5 py-0.5 font-mono text-[10px] text-[#e8b84b]/90">
                              {meta.envKey}
                            </code>
                          </div>

                          <div className="flex flex-wrap items-center gap-1.5">
                            {entry?.configured ? (
                              <span className="pill pill-emerald">
                                <CheckCircle2 className="h-3 w-3" /> Set
                              </span>
                            ) : (
                              <span className="pill pill-amber">Auto / Default</span>
                            )}
                            {entry?.source && (
                              <span className="pill pill-violet">{sourceBadgeLabel(entry.source)}</span>
                            )}
                            {isDirty && (
                              <button
                                type="button"
                                onClick={() => handleResetField(key)}
                                className="text-[10px] text-[#e8b84b] hover:underline cursor-pointer"
                              >
                                Reset
                              </button>
                            )}
                          </div>
                        </div>

                        <p className="text-[11px] text-[#f3efe4]/55">{meta.description}</p>

                        <input
                          id={inputId}
                          type="text"
                          value={draft[key] ?? ""}
                          disabled={keysEndpoint404 || saving}
                          onChange={(e) => handleFieldChange(key, e.target.value)}
                          placeholder={meta.placeholder}
                          spellCheck={false}
                          className="glass-input w-full rounded-xl px-3 py-2 font-mono text-xs disabled:opacity-45"
                        />
                      </div>
                    );
                  })}
                </div>
              </section>

              {/* Connectivity Test Results */}
              {(testResults || testError) && (
                <section className="glass rounded-2xl p-4 space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <Activity className="h-4 w-4 text-[#e8b84b]" />
                      <h4 className="text-xs font-semibold uppercase tracking-[0.14em] text-[#f6dfa0]">
                        Connectivity Diagnostics
                      </h4>
                    </div>
                    {testResults && (
                      <span
                        className={`pill ${
                          testResults.overall_ok ? "pill-emerald" : "pill-amber"
                        }`}
                      >
                        {testResults.overall_ok ? "All Configured OK" : "Attention Needed"}
                      </span>
                    )}
                  </div>

                  {testError && (
                    <div className="flex items-start gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-xs text-rose-200">
                      <XCircle className="h-3.5 w-3.5 mt-0.5 shrink-0 text-rose-400" />
                      <span>{testError}</span>
                    </div>
                  )}

                  {testResults && (
                    <div className="space-y-2">
                      {testResults.results.length === 0 ? (
                        <p className="text-xs text-[#f3efe4]/60">
                          No provider checks were returned by the backend.
                        </p>
                      ) : (
                        testResults.results.map((item, idx) => (
                          <div
                            key={`${item.provider}-${idx}`}
                            className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#e8b84b]/12 bg-black/25 px-3 py-2 text-xs"
                          >
                            <div className="flex flex-wrap items-center gap-2">
                              <span className="font-semibold capitalize text-[#f3efe4]">
                                {item.provider}
                              </span>
                              {item.key_name && (
                                <code className="font-mono text-[10px] text-[#e8b84b]/80">
                                  {item.key_name}
                                </code>
                              )}
                              <span className="text-[#f3efe4]/65">{item.message}</span>
                            </div>

                            <div className="flex items-center gap-2">
                              {typeof item.latency_ms === "number" && (
                                <span className="font-mono text-[11px] text-[#f3efe4]/55 stat-number">
                                  {Math.round(item.latency_ms)} ms
                                </span>
                              )}
                              {renderTestStatusPill(item)}
                            </div>
                          </div>
                        ))
                      )}
                    </div>
                  )}
                </section>
              )}
            </div>
          )}

          {!isInitialLoading && activeTab === "databases" && (
            <div className="space-y-4">
              {dbError && (
                <div className="flex items-start gap-2.5 rounded-xl border border-rose-500/30 bg-rose-500/10 px-3.5 py-2.5 text-xs text-rose-200">
                  <XCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-400" />
                  <span>{dbError}</span>
                </div>
              )}

              {dbEndpoint404 && (
                <div className="flex items-start gap-2.5 rounded-xl border border-[#e8b84b]/30 bg-[#e8b84b]/10 px-3.5 py-2.5 text-xs text-[#f6dfa0]">
                  <AlertTriangle className="h-4 w-4 mt-0.5 shrink-0 text-[#e8b84b]" />
                  <span>
                    <code className="font-mono">/api/settings/databases</code> returned 404.
                    Displaying LanceDB row telemetry from <code className="font-mono">/api/health</code>.
                  </span>
                </div>
              )}

              {renderDbCard(
                "LanceDB Vector Store (library.lancedb)",
                "Indexed textbook passages & live research embeddings for Book RAG",
                effectiveLanceDb,
                dbEndpoint404,
              )}

              {effectiveSqlite ? (
                renderDbCard(
                  "SQLite Studio Catalog (catalog.sqlite)",
                  "Curriculum sequence, sessions, puzzles, predictions, and mastery tracking",
                  effectiveSqlite,
                )
              ) : (
                <div className="glass rounded-2xl p-4 flex items-center justify-between gap-3">
                  <div className="flex items-center gap-2.5">
                    <span className="grid h-8 w-8 place-items-center rounded-xl border border-[#e8b84b]/25 bg-[#e8b84b]/10 text-[#e8b84b]">
                      <Database className="h-4 w-4" />
                    </span>
                    <div>
                      <h4 className="text-sm font-semibold text-[#f3efe4]">
                        SQLite Studio Catalog (catalog.sqlite)
                      </h4>
                      <p className="text-[11px] text-[#f3efe4]/55">
                        Detailed SQLite table counts will appear once /api/settings/databases is active.
                      </p>
                    </div>
                  </div>
                  <span className="pill pill-blue">{health ? "Backend Active" : "Unknown"}</span>
                </div>
              )}

              {effectiveObsidian &&
                renderDbCard(
                  "Obsidian Vault",
                  "Local Markdown vault for synced Study Packs, debates, and predictions",
                  effectiveObsidian,
                )}

              {needsDatabaseGuidance && (
                <div className="glass rounded-2xl border-[#e8b84b]/35 p-4 space-y-2.5">
                  <div className="flex items-start gap-2.5">
                    <AlertTriangle className="h-4 w-4 mt-0.5 shrink-0 text-[#e8b84b]" />
                    <div className="space-y-1.5 text-xs leading-relaxed text-[#f3efe4]/80">
                      <h4 className="font-semibold text-[#f6dfa0]">
                        How to connect your local databases
                      </h4>
                      <p>
                        {dbData?.guidance ||
                          "Your book vector store or SQLite catalog is missing or empty. You can connect them in either of two ways:"}
                      </p>
                      <ol className="list-decimal pl-4 space-y-1 text-[#f3efe4]/75">
                        <li>
                          Drop <code className="font-mono text-[#e8b84b]">library.lancedb</code> and{" "}
                          <code className="font-mono text-[#e8b84b]">catalog.sqlite</code> directly
                          into the app&apos;s{" "}
                          <code className="font-mono text-[#e8b84b]">
                            {dbData?.drop_in_dir || "databases/"}
                          </code>{" "}
                          folder for automatic discovery.
                        </li>
                        <li>
                          Or set custom <code className="font-mono text-[#e8b84b]">LANCEDB_PATH</code>{" "}
                          and <code className="font-mono text-[#e8b84b]">SQLITE_PATH</code> values
                          in the{" "}
                          <button
                            type="button"
                            onClick={() => setActiveTab("keys")}
                            className="font-semibold text-[#e8b84b] underline underline-offset-2 cursor-pointer"
                          >
                            API Keys &amp; Paths
                          </button>{" "}
                          tab.
                        </li>
                      </ol>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#e8b84b]/18 px-5 py-3.5 bg-black/25">
          <div className="flex items-center gap-2">
            {activeTab === "keys" && (
              <button
                type="button"
                onClick={() => void handleTestConnectivity()}
                disabled={testing || keysEndpoint404}
                className="btn-ghost-gold flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-medium cursor-pointer disabled:opacity-40"
              >
                {testing ? (
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <Activity className="h-3.5 w-3.5" />
                )}
                <span>{testing ? "Testing…" : "Test Connectivity"}</span>
              </button>
            )}
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={onClose}
              className="btn-ghost rounded-xl px-3.5 py-2 text-xs font-medium cursor-pointer"
            >
              Close
            </button>
            {activeTab === "keys" && (
              <button
                type="button"
                onClick={() => void handleSave()}
                disabled={saving || dirtyKeys.size === 0 || keysEndpoint404}
                className="btn-gold flex items-center gap-1.5 rounded-xl px-4 py-2 text-xs font-semibold cursor-pointer"
              >
                {saving ? (
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <ShieldCheck className="h-3.5 w-3.5" />
                )}
                <span>{saving ? "Saving…" : "Save Changes"}</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
