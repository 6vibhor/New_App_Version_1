import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigate, useSearchParams } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BookOpen,
  CheckCircle2,
  Cpu,
  Dices,
  Power,
  Settings,
} from "lucide-react";
import {
  ApiError,
  fetchHealth,
  sendLifecycleHeartbeat,
  shutdownStudio,
  updateLifecycleConfig,
} from "../api/client";
import type { HealthResponse } from "../api/types";
import {
  STRATEGY_GAME_LIST,
  TutorialDeckModal,
  normalizeStrategyGameId,
  type StrategyGameId,
} from "./TutorialDeckModal";

export interface TopBarProps {
  activeJobRunning?: boolean;
  jobRunning?: boolean;
  onOpenSettings?: () => void;
  settingsVersion?: number;
}

const CLIENT_TAB_ID = `app1_tab_${Math.random().toString(36).slice(2, 10)}`;

export function TopBar({
  activeJobRunning = false,
  jobRunning = false,
  onOpenSettings,
  settingsVersion = 0,
}: TopBarProps) {
  const isJobRunning = activeJobRunning || jobRunning;
  const location = useLocation();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  const isStrategyTab =
    location.pathname === "/" || location.pathname.startsWith("/strategy");
  const isTutorialPage = location.pathname.startsWith("/tutorials");
  const isAnalyticsTab = location.pathname.startsWith("/analytics");
  const isTelemetryTab = location.pathname.startsWith("/telemetry");

  const activeGameParam = searchParams.get("game");
  const [selectedGameId, setSelectedGameId] = useState<StrategyGameId>(() =>
    normalizeStrategyGameId(activeGameParam),
  );

  useEffect(() => {
    if (activeGameParam) {
      setSelectedGameId(normalizeStrategyGameId(activeGameParam));
    }
  }, [activeGameParam]);

  useEffect(() => {
    const onExternalSelectGame = (e: Event) => {
      const detail = (e as CustomEvent<{ gameId?: string }>).detail;
      if (detail?.gameId) {
        setSelectedGameId(normalizeStrategyGameId(detail.gameId));
      }
    };
    const onExternalOpenTutorial = (e: Event) => {
      const detail = (e as CustomEvent<{ gameId?: string; cardIndex?: number }>).detail;
      if (detail?.gameId) {
        setSelectedGameId(normalizeStrategyGameId(detail.gameId));
      }
      setTutorialOpen(true);
    };
    window.addEventListener("cortex:select-game", onExternalSelectGame);
    window.addEventListener("cortex:open-tutorial", onExternalOpenTutorial);
    return () => {
      window.removeEventListener("cortex:select-game", onExternalSelectGame);
      window.removeEventListener("cortex:open-tutorial", onExternalOpenTutorial);
    };
  }, []);

  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [offline, setOffline] = useState(false);
  const [unauthorized, setUnauthorized] = useState(false);
  const [autoCloseOn, setAutoCloseOn] = useState(true);
  const [showShutdownModal, setShowShutdownModal] = useState(false);
  const [shuttingDown, setShuttingDown] = useState(false);
  const [shutdownDone, setShutdownDone] = useState(false);
  const [tutorialOpen, setTutorialOpen] = useState(false);

  // Browser Auto-Start / Auto-Close Lifecycle Heartbeat & Beacon
  useEffect(() => {
    if (shutdownDone) return;
    let cancelled = false;

    const beat = async () => {
      try {
        const res = await sendLifecycleHeartbeat({
          client_id: CLIENT_TAB_ID,
          route: window.location.pathname,
          visibility: document.visibilityState,
        });
        if (!cancelled && typeof res.auto_shutdown_on_close === "boolean") {
          setAutoCloseOn(res.auto_shutdown_on_close);
        }
      } catch {
        // ignore transient network glitch
      }
    };

    void beat();
    const intervalId = window.setInterval(beat, 7000);

    const handlePageHide = () => {
      try {
        const payload = JSON.stringify({
          client_id: CLIENT_TAB_ID,
          reason: "pagehide",
        });
        if (navigator.sendBeacon) {
          const blob = new Blob([payload], { type: "application/json" });
          navigator.sendBeacon("/api/lifecycle/client-closed", blob);
        }
      } catch {
        // ignore beacon failure
      }
    };

    window.addEventListener("pagehide", handlePageHide);
    window.addEventListener("beforeunload", handlePageHide);
    return () => {
      cancelled = true;
      window.clearInterval(intervalId);
      window.removeEventListener("pagehide", handlePageHide);
      window.removeEventListener("beforeunload", handlePageHide);
    };
  }, [shutdownDone]);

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

  const handleSelectGame = useCallback(
    (gameId: StrategyGameId) => {
      setSelectedGameId(gameId);
      if (location.pathname.startsWith("/tutorials")) {
        navigate(`/tutorials/${encodeURIComponent(gameId)}`);
      } else {
        navigate(`/strategy?game=${encodeURIComponent(gameId)}`);
      }
      window.dispatchEvent(
        new CustomEvent("cortex:select-game", { detail: { gameId } }),
      );
    },
    [navigate, location.pathname],
  );

  const handleToggleAutoClose = async () => {
    const nextVal = !autoCloseOn;
    setAutoCloseOn(nextVal);
    try {
      const res = await updateLifecycleConfig(nextVal);
      setAutoCloseOn(res.auto_shutdown_on_close);
    } catch {
      // revert on error
      setAutoCloseOn(!nextVal);
    }
  };

  const handleConfirmShutdown = async () => {
    setShuttingDown(true);
    try {
      await shutdownStudio();
      setShutdownDone(true);
      setShowShutdownModal(false);
      setOffline(true);
    } catch {
      setShowShutdownModal(false);
    } finally {
      setShuttingDown(false);
    }
  };

  const settingsDotColor =
    offline || unauthorized || health?.nim_circuit === "open"
      ? "bg-rose-400"
      : "bg-[#30D158]";

  return (
    <>
      <div className="mx-auto w-full max-w-[1440px] px-4 pt-3.5 sm:px-6 print:hidden">
        <header className="lg-panel relative z-30 flex min-h-[68px] flex-wrap items-center justify-between gap-3 rounded-3xl px-4 py-2.5 sm:px-5 print:hidden">
          {/* Left: App 1 Brand Crest */}
          <Link
            to={`/strategy?game=${encodeURIComponent(selectedGameId)}`}
            className="flex items-center gap-3 group shrink-0"
          >
            <div className="relative">
              <img
                src="/assets/Krishna.png"
                alt="Nalanda Strategic Crucible"
                className="h-10 w-10 shrink-0 rounded-2xl object-cover border border-white/20 shadow-[0_4px_16px_rgba(0,0,0,0.45)]"
              />
              <span
                aria-hidden="true"
                className="absolute -bottom-0.5 -right-0.5 h-2.5 w-2.5 rounded-full border border-[#0B0C10] bg-[#30D158]"
              />
            </div>
            <div className="leading-tight">
              <div className="flex items-center gap-2">
                <h1 className="text-base font-extrabold tracking-tight text-[#F5F5F7] group-hover:text-[#E5B84B] transition-colors">
                  NALANDA STRATEGIC CRUCIBLE
                </h1>
                <span className="hidden sm:inline-flex rounded-full border border-[#E5B84B]/35 bg-[#E5B84B]/12 px-2.5 py-0.5 font-mono text-[11px] font-semibold text-[#E5B84B]">
                  App 1 · :8781
                </span>
              </div>
              <p className="text-[11px] uppercase tracking-[0.12em] text-[#F5F5F7]/60 font-semibold">
                4-GAME NON-ERGODIC STRATEGY SUITE &amp; 30M PROGRESSIVE RAMP
              </p>
            </div>
          </Link>

          {/* Center: Clean 4-Game Liquid Glass Segmented Control */}
          <nav
            aria-label="4-Game Strategy Switcher"
            className="lg-segmented flex flex-wrap items-center gap-1"
          >
            {STRATEGY_GAME_LIST.map((game) => {
              const isSelected =
                (isStrategyTab || isTutorialPage) && selectedGameId === game.game_id;
              return (
                <button
                  key={game.game_id}
                  type="button"
                  onClick={() => handleSelectGame(game.game_id)}
                  aria-pressed={isSelected}
                  data-active={isSelected ? "true" : "false"}
                  title={`${game.full_title} (${game.nim_model_id})`}
                  className={`lg-segmented-item flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-semibold whitespace-nowrap cursor-pointer ${
                    isSelected
                      ? "text-[#F5F5F7]"
                      : "text-[#F5F5F7]/70 hover:bg-white/8 hover:text-[#F5F5F7]"
                  }`}
                >
                  <Dices
                    className="h-3.5 w-3.5 shrink-0"
                    style={{ color: isSelected ? "#F5F5F7" : game.accent_hex }}
                  />
                  <span>{game.short_title}</span>
                </button>
              );
            })}
          </nav>

          {/* Right: Dedicated App 1 Navigation Controls */}
          <div className="flex flex-wrap items-center gap-2">
            {/* Prominent Full-Page [Tutorial Academy] Link (/tutorials) */}
            <Link
              to={`/tutorials/${encodeURIComponent(selectedGameId)}`}
              className={`inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-xs font-bold transition cursor-pointer ${
                isTutorialPage
                  ? "apple-btn-gold"
                  : "border border-[#E5B84B]/40 bg-[#E5B84B]/12 text-[#E5B84B] hover:bg-[#E5B84B]/22"
              }`}
              title="Open Dedicated Full-Page 6-Chapter Tutorial Academy & 30-Minute Progressive Ramp"
            >
              <BookOpen className="h-3.5 w-3.5" />
              <span>Tutorial Academy</span>
            </Link>

            {/* [Telemetry & 4-Key NIM] */}
            <Link
              to="/telemetry"
              className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-semibold transition ${
                isTelemetryTab
                  ? "border-white/25 bg-white/18 text-[#F5F5F7]"
                  : offline
                    ? "border-rose-500/40 bg-rose-500/15 text-rose-200"
                    : "border-white/14 bg-white/6 text-[#F5F5F7]/85 hover:bg-white/12"
              }`}
              title="4-Key Parallel NVIDIA NIM Council & Telemetry"
            >
              {offline ? (
                <>
                  <AlertTriangle className="h-3.5 w-3.5 text-rose-400" />
                  <span>Telemetry &amp; 4-Key NIM</span>
                </>
              ) : (
                <>
                  <Cpu className="h-3.5 w-3.5 text-[#30D158]" />
                  <span>Telemetry &amp; 4-Key NIM</span>
                  <CheckCircle2 className="h-3 w-3 text-[#30D158]" />
                </>
              )}
            </Link>

            {/* [Analytics] */}
            <Link
              to="/analytics"
              className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-semibold transition ${
                isAnalyticsTab
                  ? "border-white/25 bg-white/18 text-[#F5F5F7]"
                  : "border-white/14 bg-white/6 text-[#F5F5F7]/85 hover:bg-white/12"
              }`}
              title="15-Skill Cognitive Radar & Brier Analytics"
            >
              <BarChart3 className="h-3.5 w-3.5 text-[#E5B84B]" />
              <span>Analytics</span>
            </Link>

            {/* [Auto-Close: ON/OFF] Indicator & Toggle */}
            <button
              type="button"
              onClick={() => void handleToggleAutoClose()}
              title="When ON, closing the browser window automatically shuts down the FastAPI server after a 12s refresh grace period."
              className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1.5 font-mono text-[11px] font-semibold transition cursor-pointer ${
                autoCloseOn
                  ? "border-[#30D158]/35 bg-[#30D158]/12 text-[#30D158]"
                  : "border-white/14 bg-white/6 text-[#F5F5F7]/60"
              }`}
            >
              <Activity className="h-3 w-3" />
              <span>Auto-Close: {autoCloseOn ? "ON" : "OFF"}</span>
            </button>

            {/* [Settings] */}
            {onOpenSettings && (
              <button
                type="button"
                onClick={onOpenSettings}
                aria-label="Studio Settings"
                title="4-Key NVIDIA NIM Pool & Studio Settings (Ctrl/⌘ + ,)"
                className="lg-pill-btn relative flex items-center gap-1.5 px-3 py-1.5 text-xs cursor-pointer"
              >
                <Settings className="h-3.5 w-3.5 text-[#E5B84B]" />
                <span className="hidden xl:inline">Settings</span>
                <span
                  aria-hidden="true"
                  className={`h-1.5 w-1.5 rounded-full ${settingsDotColor}`}
                />
              </button>
            )}

            <button
              type="button"
              onClick={() => setShowShutdownModal(true)}
              disabled={shutdownDone}
              title="Stop Server Now"
              className="lg-pill-btn flex items-center gap-1 px-2.5 py-1.5 text-xs text-rose-300 hover:border-rose-400/40 hover:bg-rose-500/10 disabled:opacity-40 cursor-pointer"
            >
              <Power className="h-3.5 w-3.5" />
            </button>
          </div>
        </header>
      </div>

      {/* Quick 6-Card Modal Overlay fallback when triggered via custom event */}
      <TutorialDeckModal
        open={tutorialOpen}
        initialGameId={selectedGameId}
        onClose={() => setTutorialOpen(false)}
        onLaunchGame={(gid) => {
          handleSelectGame(gid);
        }}
      />

      {showShutdownModal && (
        <div
          className="fixed inset-0 z-50 grid place-items-center bg-black/75 p-4 backdrop-blur-md"
          role="dialog"
          aria-modal="true"
          aria-labelledby="shutdown-dialog-title"
        >
          <div className="apple-glass-panel w-full max-w-md rounded-2xl p-6 space-y-4">
            <h2 id="shutdown-dialog-title" className="text-base font-semibold text-[#E5B84B]">
              Shut down Nalanda Strategic Crucible (:8781)?
            </h2>
            {isJobRunning && (
              <div className="rounded-xl border border-amber-400/35 bg-amber-400/10 p-3 text-xs text-[#E5B84B]">
                A background job is currently running. Shutting down now will interrupt it.
              </div>
            )}
            <p className="text-xs leading-relaxed text-[#F5F5F7]/75">
              This will cleanly close the local FastAPI backend on port 8781 and SQLite campaign ledger connections.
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
