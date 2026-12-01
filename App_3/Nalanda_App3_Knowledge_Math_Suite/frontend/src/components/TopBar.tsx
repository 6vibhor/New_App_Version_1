import { useEffect, useRef, useState } from "react";
import { Link, useLocation, useSearchParams } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BookOpen,
  Calculator,
  CheckCircle2,
  Cpu,
  Layers,
  Power,
  RefreshCw,
  Settings,
} from "lucide-react";
import { ApiError, fetchHealth, shutdownStudio, syncObsidian } from "../api/client";
import type { HealthResponse } from "../api/types";

export interface TopBarProps {
  activeJobRunning?: boolean;
  jobRunning?: boolean;
  onOpenSettings?: () => void;
  settingsVersion?: number;
}

export function TopBar({
  activeJobRunning = false,
  jobRunning = false,
  onOpenSettings,
  settingsVersion = 0,
}: TopBarProps) {
  const isJobRunning = activeJobRunning || jobRunning;
  const location = useLocation();
  const [searchParams] = useSearchParams();

  const isAnalyticsTab = location.pathname.startsWith("/analytics");
  const isTelemetryTab = location.pathname.startsWith("/telemetry");
  const isSessionTab = location.pathname.startsWith("/session/");
  const isHome = location.pathname === "/";
  const homeMode = searchParams.get("mode") || "all";

  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [offline, setOffline] = useState(false);
  const [unauthorized, setUnauthorized] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [syncNotice, setSyncNotice] = useState<string | null>(null);
  const [showShutdownModal, setShowShutdownModal] = useState(false);
  const [shuttingDown, setShuttingDown] = useState(false);
  const [shutdownDone, setShutdownDone] = useState(false);

  const syncTimerRef = useRef<number | undefined>(undefined);
  const clientIdRef = useRef<string>(`app3_client_${Math.random().toString(36).slice(2, 10)}`);

  useEffect(() => {
    return () => {
      if (syncTimerRef.current !== undefined) {
        window.clearTimeout(syncTimerRef.current);
      }
    };
  }, []);

  // Auto-Start & Auto-Close Server Lifecycle Heartbeat + navigator.sendBeacon('/api/lifecycle/client-closed')
  useEffect(() => {
    if (shutdownDone) return;
    let cancelled = false;

    const sendHeartbeat = () => {
      if (cancelled) return;
      void fetch("/api/lifecycle/heartbeat", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          client_id: clientIdRef.current,
          active_view: location.pathname,
          job_running: isJobRunning,
        }),
      }).catch(() => {
        // ignore transient network errors
      });
    };

    sendHeartbeat();
    const hbInterval = window.setInterval(sendHeartbeat, 5000);

    const handlePageHide = () => {
      try {
        const payload = JSON.stringify({
          client_id: clientIdRef.current,
          reason: "pagehide",
        });
        if (typeof navigator !== "undefined" && typeof navigator.sendBeacon === "function") {
          const blob = new Blob([payload], { type: "application/json" });
          navigator.sendBeacon("/api/lifecycle/client-closed", blob);
        } else {
          void fetch("/api/lifecycle/client-closed", {
            method: "POST",
            credentials: "same-origin",
            headers: { "Content-Type": "application/json" },
            body: payload,
            keepalive: true,
          });
        }
      } catch {
        // ignore unload errors
      }
    };

    window.addEventListener("pagehide", handlePageHide);
    window.addEventListener("beforeunload", handlePageHide);
    return () => {
      cancelled = true;
      window.clearInterval(hbInterval);
      window.removeEventListener("pagehide", handlePageHide);
      window.removeEventListener("beforeunload", handlePageHide);
    };
  }, [shutdownDone, location.pathname, isJobRunning]);

  useEffect(() => {
    if (!showShutdownModal) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape" && !shuttingDown) {
        setShowShutdownModal(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [showShutdownModal, shuttingDown]);

  useEffect(() => {
    if (shutdownDone) return;
    let cancelled = false;
    let timerId: number | undefined;
    let nextDelay = 8000;

    const poll = async () => {
      try {
        const res = await fetchHealth();
        if (!cancelled) {
          setHealth(res);
          setOffline(false);
          setUnauthorized(false);
          nextDelay = 8000;
        }
      } catch (err) {
        if (!cancelled) {
          if (err instanceof ApiError && err.status === 401) {
            setUnauthorized(true);
            setOffline(false);
            nextDelay = 8000;
          } else {
            setOffline(true);
            nextDelay = 3000;
          }
        }
      } finally {
        if (!cancelled) {
          timerId = window.setTimeout(poll, nextDelay);
        }
      }
    };

    void poll();
    return () => {
      cancelled = true;
      if (timerId) window.clearTimeout(timerId);
    };
  }, [shutdownDone, settingsVersion]);

  const handleSync = async () => {
    if (syncing) return;
    if (syncTimerRef.current !== undefined) {
      window.clearTimeout(syncTimerRef.current);
      syncTimerRef.current = undefined;
    }
    setSyncing(true);
    setSyncNotice(null);
    try {
      const res = await syncObsidian();
      setSyncNotice(
        res.predictions_resolved > 0
          ? `Synced (${res.predictions_resolved} resolved)`
          : "Obsidian Synced",
      );
      syncTimerRef.current = window.setTimeout(() => {
        setSyncNotice(null);
        syncTimerRef.current = undefined;
      }, 4000);
    } catch (err) {
      setSyncNotice(err instanceof Error ? err.message : "Sync failed");
    } finally {
      setSyncing(false);
    }
  };

  const handleConfirmShutdown = async () => {
    setShuttingDown(true);
    try {
      await shutdownStudio();
      setShutdownDone(true);
      setShowShutdownModal(false);
      setOffline(true);
    } catch (err) {
      setShowShutdownModal(false);
      setSyncNotice(err instanceof Error ? err.message : "Shutdown failed");
    } finally {
      setShuttingDown(false);
    }
  };

  const settingsDotColor =
    offline || unauthorized || health?.nim_circuit === "open"
      ? "bg-rose-400"
      : (health?.lancedb_books_rows ?? 0) > 0
        ? "bg-emerald-400"
        : "bg-[#E5B84B]";

  return (
    <>
      <div className="mx-auto w-full max-w-[1440px] px-4 pt-3.5 sm:px-6 print:hidden">
        <header className="apple-cupertino-bar relative z-30 flex min-h-[64px] flex-wrap items-center justify-between gap-3 rounded-3xl px-4 py-2.5 sm:px-5 print:hidden">
          {/* Left: Apple-Editorial Brand Crest */}
          <Link to="/" className="flex items-center gap-3 group shrink-0">
            <div className="relative">
              <img
                src="/assets/Krishna.png"
                alt="Nalanda Knowledge Pack & Quant Math Lab"
                className="h-10 w-10 shrink-0 rounded-2xl object-cover border border-white/20 shadow-[0_4px_16px_rgba(0,0,0,0.45)]"
              />
              <span
                aria-hidden="true"
                className="absolute -bottom-0.5 -right-0.5 h-2.5 w-2.5 rounded-full border border-[#090A0F] bg-[#34d399]"
              />
            </div>
            <div className="leading-tight">
              <div className="flex items-center gap-2">
                <h1 className="text-[15px] font-semibold tracking-tight text-[#F5F5F7] group-hover:text-[#E5B84B] transition-colors">
                  Nalanda Knowledge Pack &amp; Quant Math Lab
                </h1>
                <span className="hidden sm:inline-flex pill pill-amber text-[10.5px]">
                  App 3 · Port 8783
                </span>
              </div>
              <p className="text-[11px] tracking-[0.06em] text-[#F5F5F7]/60 font-medium">
                70/30 Canonical Theory &amp; Delta-RAG · Apple-Editorial Reading Room · 3-Tier SymPy Lab
              </p>
            </div>
          </Link>

          {/* Center: Clean Liquid Glass Segmented Pill Switcher for App 3 */}
          <nav
            aria-label="Knowledge Pack & Quantitative Math Lab Navigation"
            className="lg-segmented flex flex-wrap items-center gap-1"
          >
            <Link
              to="/"
              data-active={isHome && homeMode === "all" ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium transition-all whitespace-nowrap ${
                isHome && homeMode === "all"
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
              }`}
            >
              <Layers className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>All Modules</span>
            </Link>
            <Link
              to="/?mode=knowledge_packs"
              data-active={isHome && homeMode === "knowledge_packs" ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium transition-all whitespace-nowrap ${
                (isHome && homeMode === "knowledge_packs")
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
              }`}
            >
              <BookOpen className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Track 1A · Reading Room Packs</span>
            </Link>
            <Link
              to="/?mode=quant_math"
              data-active={(isHome && homeMode === "quant_math") || isSessionTab ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium transition-all whitespace-nowrap ${
                (isHome && homeMode === "quant_math") || isSessionTab
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
              }`}
            >
              <Calculator className="h-3.5 w-3.5 text-[#38bdf8]" />
              <span>Track 1B · Quant Math Lab</span>
            </Link>
            <Link
              to="/analytics"
              data-active={isAnalyticsTab ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium transition-all whitespace-nowrap ${
                isAnalyticsTab
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
              }`}
            >
              <BarChart3 className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Analytics</span>
            </Link>
            <Link
              to="/telemetry"
              data-active={isTelemetryTab ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium transition-all whitespace-nowrap ${
                isTelemetryTab
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
              }`}
            >
              <Activity className="h-3.5 w-3.5 text-[#34d399]" />
              <span>Telemetry</span>
            </Link>
          </nav>

          {/* Right Controls: 8-Model NIM Status, Settings, Vault Sync & Power */}
          <div className="flex items-center gap-2">
            {syncNotice && (
              <span className="hidden xl:inline-flex pill pill-amber">{syncNotice}</span>
            )}

            <Link
              to="/telemetry"
              className={`pill ${
                offline
                  ? "pill-rose"
                  : unauthorized
                    ? "pill-amber"
                    : "pill-emerald"
              } transition hover:brightness-110`}
              title={
                health
                  ? `8-Model NIM Control Plane Ready | Circuit: ${health.nim_circuit} | RPM: ${health.nim_rpm_ceiling} | Books: ${health.lancedb_books_rows}`
                  : "8-Model NVIDIA NIM Control Plane"
              }
            >
              {offline ? (
                <>
                  <AlertTriangle className="h-3.5 w-3.5" />
                  <span>NIM Offline</span>
                </>
              ) : unauthorized ? (
                <>
                  <AlertTriangle className="h-3.5 w-3.5" />
                  <span>NIM Auth</span>
                </>
              ) : (
                <>
                  <Cpu className="h-3.5 w-3.5 text-[#34d399]" />
                  <span>NIM Control Plane</span>
                  <CheckCircle2 className="h-3 w-3 text-[#34d399]" />
                </>
              )}
            </Link>

            {onOpenSettings && (
              <button
                type="button"
                onClick={onOpenSettings}
                aria-label="Studio Settings"
                title="Studio Settings & Multi-Key Pool (Ctrl/⌘ + ,)"
                className="btn-ghost relative flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-xs cursor-pointer"
              >
                <Settings className="h-3.5 w-3.5 text-[#E5B84B]" />
                <span className="hidden 2xl:inline">Settings</span>
                <span
                  aria-hidden="true"
                  className={`h-1.5 w-1.5 rounded-full ${settingsDotColor}`}
                />
              </button>
            )}

            <button
              type="button"
              onClick={() => void handleSync()}
              disabled={syncing || offline || unauthorized}
              title="Sync Obsidian Vault"
              className="btn-ghost flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-xs disabled:opacity-40 cursor-pointer"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${syncing ? "animate-spin text-[#E5B84B]" : ""}`} />
              <span className="hidden 2xl:inline">Vault</span>
            </button>

            <button
              type="button"
              onClick={() => setShowShutdownModal(true)}
              disabled={shutdownDone}
              title="Stop App 3 Server"
              className="btn-ghost flex items-center gap-1 rounded-xl px-2.5 py-1.5 text-xs text-rose-300 hover:border-rose-400/40 hover:bg-rose-500/10 disabled:opacity-40 cursor-pointer"
            >
              <Power className="h-3.5 w-3.5" />
            </button>
          </div>
        </header>
      </div>

      {/* Shutdown Confirmation Modal */}
      {showShutdownModal && (
        <div
          className="fixed inset-0 z-50 grid place-items-center bg-black/75 p-4 backdrop-blur-md"
          role="dialog"
          aria-modal="true"
          aria-labelledby="shutdown-dialog-title"
        >
          <div className="glass-strong w-full max-w-md rounded-2xl p-6 space-y-4">
            <h2 id="shutdown-dialog-title" className="text-base font-semibold text-[#E5B84B]">
              Shut down Nalanda Knowledge Pack &amp; Quant Math Lab?
            </h2>
            {isJobRunning && (
              <div className="rounded-xl border border-amber-400/35 bg-amber-400/10 p-3 text-xs text-[#E5B84B]">
                A background Knowledge Pack synthesis job is currently running. Shutting down now will interrupt it.
              </div>
            )}
            <p className="text-xs leading-relaxed text-[#F5F5F7]/75">
              This will cleanly close the local FastAPI backend on port 8783 and SQLite/LanceDB connections.
            </p>
            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowShutdownModal(false)}
                disabled={shuttingDown}
                className="btn-ghost rounded-xl px-4 py-2 text-xs cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => void handleConfirmShutdown()}
                disabled={shuttingDown}
                className="rounded-xl bg-rose-500/85 px-4 py-2 text-xs font-semibold text-white hover:bg-rose-500 cursor-pointer"
              >
                {shuttingDown ? "Stopping…" : "Shut Down"}
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
