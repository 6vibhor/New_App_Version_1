import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  Compass,
  Cpu,
  Flame,
  LayoutGrid,
  Power,
  RefreshCw,
  Settings,
  Sparkles,
} from "lucide-react";
import {
  ApiError,
  fetchHealth,
  newUuid,
  sendLifecycleHeartbeat,
  shutdownStudio,
  syncObsidian,
} from "../api/client";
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

  const isMasterTrackTab = location.pathname.startsWith("/master-conundrum");
  const isSparTab =
    location.pathname.startsWith("/conundrum-spar") ||
    location.pathname.startsWith("/session/");
  const isAnalyticsTab = location.pathname.startsWith("/analytics");
  const isTelemetryTab = location.pathname.startsWith("/telemetry");
  const isHome = location.pathname === "/";

  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [offline, setOffline] = useState(false);
  const [unauthorized, setUnauthorized] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [syncNotice, setSyncNotice] = useState<string | null>(null);
  const [showShutdownModal, setShowShutdownModal] = useState(false);
  const [shuttingDown, setShuttingDown] = useState(false);
  const [shutdownDone, setShutdownDone] = useState(false);

  const clientIdRef = useRef<string>("");
  if (!clientIdRef.current) {
    clientIdRef.current = `app2_tab_${newUuid()}`;
  }
  const syncTimerRef = useRef<number | undefined>(undefined);

  useEffect(() => {
    return () => {
      if (syncTimerRef.current !== undefined) {
        window.clearTimeout(syncTimerRef.current);
      }
    };
  }, []);

  // Auto-Start & Auto-Close Lifecycle Heartbeat + navigator.sendBeacon('/api/lifecycle/client-closed')
  useEffect(() => {
    if (shutdownDone) return;
    const cid = clientIdRef.current;

    const pingHeartbeat = () => {
      void sendLifecycleHeartbeat({
        client_id: cid,
        page: window.location.pathname,
        active_job_running: isJobRunning,
      }).catch(() => {
        // ignore transient offline
      });
    };

    pingHeartbeat();
    const hbInterval = window.setInterval(pingHeartbeat, 4000);

    const handleTabClose = () => {
      try {
        if (typeof navigator !== "undefined" && typeof navigator.sendBeacon === "function") {
          const blob = new Blob(
            [JSON.stringify({ client_id: cid, reason: "pagehide" })],
            { type: "application/json" },
          );
          navigator.sendBeacon("/api/lifecycle/client-closed", blob);
        }
      } catch {
        // ignore beacon failure
      }
    };

    window.addEventListener("pagehide", handleTabClose);
    window.addEventListener("beforeunload", handleTabClose);
    return () => {
      window.clearInterval(hbInterval);
      window.removeEventListener("pagehide", handleTabClose);
      window.removeEventListener("beforeunload", handleTabClose);
    };
  }, [shutdownDone, isJobRunning]);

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
      <div className="mx-auto w-full max-w-[1480px] px-4 pt-3.5 sm:px-6 print:hidden">
        <header className="cupertino-glass relative z-30 flex min-h-[66px] flex-wrap items-center justify-between gap-3 rounded-3xl px-4 py-2.5 sm:px-5 print:hidden">
          {/* Left: Apple HIG Brand Identity — App 2: Nalanda Conundrum & Viva Voce Studio */}
          <Link to="/" className="flex items-center gap-3 group shrink-0">
            <div className="relative">
              <img
                src="/assets/Krishna.png"
                alt="Nalanda Conundrum & Viva Voce Studio"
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
                  Nalanda Conundrum &amp; Viva Voce Studio
                </h1>
                <span className="hidden sm:inline-flex pill pill-amber text-[11px]">
                  App 2 · Port 8782
                </span>
              </div>
              <p className="text-[11px] uppercase tracking-[0.14em] text-[#E5B84B] font-semibold">
                Socratic Maieutic · Nyaya Vitanda · 5-Round Quaestio Disputata
              </p>
            </div>
          </Link>

          {/* Center: Clean Liquid Glass Segmented Control for Track 6 Master Viva Studio & Track 2 Live RAG Sparring */}
          <nav
            aria-label="Conundrum & Viva Voce Navigation"
            className="lg-segmented flex flex-wrap items-center gap-1"
          >
            <Link
              to="/"
              data-active={isHome ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-semibold transition-all whitespace-nowrap ${
                isHome
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/8 hover:text-[#F5F5F7]"
              }`}
            >
              <LayoutGrid className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Sabha Hub</span>
            </Link>

            <Link
              to="/master-conundrum"
              data-active={isMasterTrackTab ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-semibold transition-all whitespace-nowrap ${
                isMasterTrackTab
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/8 hover:text-[#F5F5F7]"
              }`}
            >
              <Flame className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Track 6 · Master Conundrum &amp; Viva Voce</span>
            </Link>

            <Link
              to="/conundrum-spar"
              data-active={isSparTab ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-semibold transition-all whitespace-nowrap ${
                isSparTab
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/8 hover:text-[#F5F5F7]"
              }`}
            >
              <Sparkles className="h-3.5 w-3.5 text-[#5EEAD4]" />
              <span>Track 2 · Live RAG Conundrum Sparring</span>
            </Link>

            <Link
              to="/analytics"
              data-active={isAnalyticsTab ? "true" : "false"}
              className={`lg-segmented-item flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-semibold transition-all whitespace-nowrap ${
                isAnalyticsTab
                  ? "text-[#F5F5F7]"
                  : "text-[#F5F5F7]/70 hover:bg-white/8 hover:text-[#F5F5F7]"
              }`}
            >
              <BarChart3 className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span className="hidden md:inline">Dialectical Analytics</span>
            </Link>
          </nav>

          {/* Right Controls: 4-Key NIM Council, Telemetry, Vault Sync, Settings & Power */}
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
                  ? `4-Key NIM Council Ready | Circuit: ${health.nim_circuit} | RPM Ceiling: ${health.nim_rpm_ceiling} | Books: ${health.lancedb_books_rows}`
                  : "4-Key NVIDIA NIM Council Parallel Orchestration"
              }
            >
              {offline ? (
                <>
                  <AlertTriangle className="h-3.5 w-3.5" />
                  <span>NIM Council · Offline</span>
                </>
              ) : unauthorized ? (
                <>
                  <AlertTriangle className="h-3.5 w-3.5" />
                  <span>NIM Council · Auth</span>
                </>
              ) : (
                <>
                  <Cpu className="h-3.5 w-3.5 text-[#34D399]" />
                  <span className="hidden sm:inline">4-Key NIM Council</span>
                  <CheckCircle2 className="h-3 w-3 text-[#34D399]" />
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
            <h2 id="shutdown-dialog-title" className="text-base font-semibold text-[#E5B84B]">
              Shut down Nalanda Conundrum &amp; Viva Voce Studio?
            </h2>
            {isJobRunning && (
              <div className="rounded-xl border border-amber-400/35 bg-amber-400/10 p-3 text-xs text-[#F3D47C]">
                A background synthesis job is currently running. Shutting down now will interrupt it.
              </div>
            )}
            <p className="text-xs leading-relaxed text-[#F5F5F7]/75">
              This will cleanly close the local FastAPI backend on port 8782 and SQLite/LanceDB connections.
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
