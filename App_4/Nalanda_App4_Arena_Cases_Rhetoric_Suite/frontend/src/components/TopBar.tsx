import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Briefcase,
  CheckCircle2,
  Cpu,
  LayoutGrid,
  MessageSquareText,
  Power,
  Puzzle,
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

  const isHome = location.pathname === "/";
  const isPuzzlesTab = location.pathname.startsWith("/puzzles");
  const isCasesTab = location.pathname.startsWith("/cases");
  const isWrittenCommTab = location.pathname.startsWith("/written-comm");
  const isAnalyticsTab = location.pathname.startsWith("/analytics");
  const isTelemetryTab = location.pathname.startsWith("/telemetry");

  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [offline, setOffline] = useState(false);
  const [unauthorized, setUnauthorized] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [syncNotice, setSyncNotice] = useState<string | null>(null);
  const [showShutdownModal, setShowShutdownModal] = useState(false);
  const [shuttingDown, setShuttingDown] = useState(false);
  const [shutdownDone, setShutdownDone] = useState(false);

  const syncTimerRef = useRef<number | undefined>(undefined);
  const clientIdRef = useRef<string>(
    `app4_tab_${Math.random().toString(36).slice(2, 10)}_${Date.now()}`,
  );

  // Browser-Bound Server Lifecycle: 4-second Heartbeat + navigator.sendBeacon('/api/lifecycle/client-closed') on tab close
  useEffect(() => {
    if (shutdownDone) return;
    const clientId = clientIdRef.current;

    const sendHeartbeat = () => {
      void fetch("/api/lifecycle/heartbeat", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          client_id: clientId,
          route: window.location.pathname,
          visibility: typeof document !== "undefined" ? document.visibilityState : "visible",
        }),
      }).catch(() => {
        // ignore transient offline
      });
    };

    sendHeartbeat();
    const hbInterval = window.setInterval(sendHeartbeat, 4000);

    const notifyClientClosed = () => {
      const payload = JSON.stringify({ client_id: clientId, reason: "pagehide" });
      if (typeof navigator !== "undefined" && typeof navigator.sendBeacon === "function") {
        const blob = new Blob([payload], { type: "application/json" });
        navigator.sendBeacon("/api/lifecycle/client-closed", blob);
      } else {
        void fetch("/api/lifecycle/client-closed", {
          method: "POST",
          credentials: "same-origin",
          keepalive: true,
          headers: { "Content-Type": "application/json" },
          body: payload,
        }).catch(() => {});
      }
    };

    window.addEventListener("pagehide", notifyClientClosed);
    window.addEventListener("beforeunload", notifyClientClosed);
    return () => {
      window.clearInterval(hbInterval);
      window.removeEventListener("pagehide", notifyClientClosed);
      window.removeEventListener("beforeunload", notifyClientClosed);
    };
  }, [shutdownDone]);

  useEffect(() => {
    return () => {
      if (syncTimerRef.current !== undefined) {
        window.clearTimeout(syncTimerRef.current);
      }
    };
  }, []);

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
        <header className="cupertino-glass relative z-30 flex min-h-[64px] flex-wrap items-center justify-between gap-3 rounded-3xl px-4 py-2.5 sm:px-5 print:hidden">
          {/* Left: Apple HIG Brand Crest for App 4 Nalanda Arena */}
          <Link to="/" className="flex items-center gap-3 group shrink-0">
            <div className="relative">
              <img
                src="/assets/Krishna.png"
                alt="Nalanda Arena"
                className="h-10 w-10 shrink-0 rounded-2xl object-cover border border-white/20 shadow-[0_4px_16px_rgba(0,0,0,0.45)]"
              />
              <span
                aria-hidden="true"
                className="absolute -bottom-0.5 -right-0.5 h-2.5 w-2.5 rounded-full border border-[#090A0F] bg-[#34D399]"
              />
            </div>
            <div className="leading-tight">
              <div className="flex items-center gap-2">
                <h1 className="text-base font-bold tracking-tight text-[#F5F5F7] group-hover:text-[#E5B84B] transition-colors">
                  NALANDA ARENA
                </h1>
                <span className="hidden sm:inline-flex pill pill-amber text-[11px]">
                  App 4 · Port 8784
                </span>
              </div>
              <p className="text-[11px] uppercase tracking-[0.12em] text-[#F5F5F7]/65 font-medium">
                PUZZLE ARMORY • COMMAND CASES • EXECUTIVE RHETORIC
              </p>
            </div>
          </Link>

          {/* Center: Clean Liquid Glass Segmented Pill Bar strictly for App 4 Pillars */}
          <nav
            aria-label="Nalanda Arena Navigation"
            className="lg-segmented flex flex-wrap items-center gap-1"
          >
            <Link
              to="/"
              data-active={isHome ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold transition-all whitespace-nowrap ${
                isHome
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
              }`}
            >
              <LayoutGrid className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Arena Hub</span>
            </Link>

            <Link
              to="/puzzles"
              data-active={isPuzzlesTab ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold transition-all whitespace-nowrap ${
                isPuzzlesTab
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
              }`}
            >
              <Puzzle className="h-3.5 w-3.5 text-[#34D399]" />
              <span>1,000-Puzzle Armory</span>
            </Link>

            <Link
              to="/cases"
              data-active={isCasesTab ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold transition-all whitespace-nowrap ${
                isCasesTab
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
              }`}
            >
              <Briefcase className="h-3.5 w-3.5 text-[#60A5FA]" />
              <span>Command Case Engine</span>
            </Link>

            <Link
              to="/written-comm"
              data-active={isWrittenCommTab ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold transition-all whitespace-nowrap ${
                isWrittenCommTab
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
              }`}
            >
              <MessageSquareText className="h-3.5 w-3.5 text-[#5EEAD4]" />
              <span>Executive Rhetoric Studio</span>
            </Link>

            <Link
              to="/analytics"
              data-active={isAnalyticsTab ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold transition-all whitespace-nowrap ${
                isAnalyticsTab
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/[0.06] hover:text-[#F5F5F7]"
              }`}
            >
              <BarChart3 className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Analytics</span>
            </Link>
          </nav>

          {/* Right Controls: Telemetry, Settings, Obsidian Sync, Power */}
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
                    : isTelemetryTab
                      ? "nav-active"
                      : "pill-emerald"
              } transition hover:brightness-110`}
              title={
                health
                  ? `NVIDIA NIM Ready | Circuit: ${health.nim_circuit} | RPM Ceiling: ${health.nim_rpm_ceiling}`
                  : "NVIDIA NIM & SQLite Telemetry"
              }
            >
              {offline ? (
                <>
                  <AlertTriangle className="h-3.5 w-3.5" />
                  <span>NIM · Offline</span>
                </>
              ) : unauthorized ? (
                <>
                  <AlertTriangle className="h-3.5 w-3.5" />
                  <span>NIM · Auth</span>
                </>
              ) : (
                <>
                  <Cpu className="h-3.5 w-3.5 text-[#34D399]" />
                  <span className="hidden sm:inline">NIM Council</span>
                  <Activity className="h-3 w-3 text-[#34D399]" />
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
              title="Stop Studio Server"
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
            <h2 id="shutdown-dialog-title" className="text-base font-semibold text-[#F3D78B]">
              Shut down Nalanda Arena (Port 8784)?
            </h2>
            {isJobRunning && (
              <div className="rounded-xl border border-amber-400/35 bg-amber-400/10 p-3 text-xs text-[#F3D78B]">
                A background evaluation is currently running. Shutting down now will interrupt it.
              </div>
            )}
            <p className="text-xs leading-relaxed text-[#F5F5F7]/75">
              This will cleanly close the local FastAPI backend and SQLite connections. Note: closing your browser tab also triggers automatic graceful shutdown after a 12-second grace period.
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
