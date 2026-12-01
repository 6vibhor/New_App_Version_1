import { Component, type ErrorInfo, type ReactNode, useCallback, useEffect, useState } from "react";
import { BrowserRouter, Navigate, Route, Routes, useNavigate } from "react-router-dom";
import { fetchActiveRuns } from "./api/client";
import type { UnitTrack } from "./api/types";
import { RunProgressDrawer } from "./components/RunProgressDrawer";
import { SettingsModal } from "./components/SettingsModal";
import { TopBar } from "./components/TopBar";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { HomePage } from "./pages/HomePage";
import { MasterConundrumPage } from "./pages/MasterConundrumPage";
import { SessionPage } from "./pages/SessionPage";
import { TelemetryPage } from "./pages/TelemetryPage";

interface AppErrorBoundaryProps {
  children: ReactNode;
}

interface AppErrorBoundaryState {
  hasError: boolean;
  message: string;
}

class AppErrorBoundary extends Component<AppErrorBoundaryProps, AppErrorBoundaryState> {
  constructor(props: AppErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false, message: "" };
  }

  static getDerivedStateFromError(error: Error): AppErrorBoundaryState {
    return { hasError: true, message: error?.message || "Unexpected rendering error" };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("Studio ErrorBoundary caught:", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="mx-auto mt-16 max-w-lg glass-strong rounded-2xl border border-rose-500/35 p-6 text-[#F5F5F7]">
          <h2 className="text-base font-semibold text-rose-300">Something went wrong</h2>
          <p className="mt-1.5 text-xs leading-relaxed text-[#F5F5F7]/75">{this.state.message}</p>
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="btn-gold mt-4 rounded-xl px-4 py-2 text-xs font-semibold cursor-pointer"
          >
            Reload Studio
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

export interface GlobalActiveJob {
  jobId: string;
  sessionId: string;
  title: string;
  track?: UnitTrack;
}

function StudioShell() {
  const navigate = useNavigate();
  const [activeJob, setActiveJob] = useState<GlobalActiveJob | null>(null);
  const [sessionJobRunning, setSessionJobRunning] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [settingsVersion, setSettingsVersion] = useState(0);

  // Hydrate any active background job on initial load so refreshing or switching tabs never loses it
  useEffect(() => {
    let cancelled = false;
    void fetchActiveRuns()
      .then((res) => {
        if (cancelled) return;
        const first = (res.active_jobs || [])[0];
        if (first && first.job_id && first.session_id) {
          setActiveJob((prev) =>
            prev ?? {
              jobId: first.job_id,
              sessionId: first.session_id!,
              title: first.title || first.unit_id || "Dialectical Conundrum Pack Synthesis",
              track: "conundrum_spar",
            },
          );
        }
      })
      .catch(() => {
        // ignore offline startup
      });
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === ",") {
        e.preventDefault();
        setShowSettings((prev) => !prev);
      } else if (e.key === "Escape") {
        setShowSettings(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  const handleGlobalJobSucceeded = useCallback(
    (sid: string) => {
      setActiveJob(null);
      navigate(`/session/${encodeURIComponent(sid)}`);
    },
    [navigate],
  );

  const isAnyJobRunning = Boolean(activeJob) || sessionJobRunning;

  return (
    <div className="min-h-screen text-[#F5F5F7] pb-24">
      <div className="krishna-bg" />
      <TopBar
        activeJobRunning={isAnyJobRunning}
        onOpenSettings={() => setShowSettings(true)}
        settingsVersion={settingsVersion}
      />
      <Routes>
        <Route
          path="/"
          element={
            <HomePage
              activeJob={activeJob}
              onStartJob={setActiveJob}
              onJobRunningChange={setSessionJobRunning}
              onOpenSettings={() => setShowSettings(true)}
              settingsVersion={settingsVersion}
            />
          }
        />
        <Route
          path="/conundrum-spar"
          element={
            <HomePage
              initialView="spar"
              activeJob={activeJob}
              onStartJob={setActiveJob}
              onJobRunningChange={setSessionJobRunning}
              onOpenSettings={() => setShowSettings(true)}
              settingsVersion={settingsVersion}
            />
          }
        />
        <Route
          path="/session/:id"
          element={<SessionPage onJobRunningChange={setSessionJobRunning} />}
        />
        <Route path="/master-conundrum" element={<MasterConundrumPage />} />
        <Route path="/master-conundrum/:sessionId" element={<MasterConundrumPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
        <Route
          path="/telemetry"
          element={
            <TelemetryPage
              activeJob={activeJob}
              onStopActiveJob={() => setActiveJob(null)}
              onOpenSettings={() => setShowSettings(true)}
            />
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>

      {/* Global Persistent Background Generation Drawer */}
      {activeJob && (
        <RunProgressDrawer
          jobId={activeJob.jobId}
          sessionId={activeJob.sessionId}
          title={activeJob.title}
          track={activeJob.track}
          onClose={() => setActiveJob(null)}
          onSucceeded={handleGlobalJobSucceeded}
        />
      )}

      <SettingsModal
        open={showSettings}
        onClose={() => setShowSettings(false)}
        onSaved={() => setSettingsVersion((v) => v + 1)}
      />
    </div>
  );
}

export function App() {
  return (
    <BrowserRouter>
      <AppErrorBoundary>
        <StudioShell />
      </AppErrorBoundary>
    </BrowserRouter>
  );
}

export default App;
