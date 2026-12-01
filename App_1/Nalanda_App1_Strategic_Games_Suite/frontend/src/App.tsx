import { Component, type ErrorInfo, type ReactNode, useEffect, useState } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import type { UnitTrack } from "./api/types";
import { SettingsModal } from "./components/SettingsModal";
import { TopBar } from "./components/TopBar";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { StrategyGamePage } from "./pages/StrategyGamePage";
import { StrategyTutorialPage } from "./pages/StrategyTutorialPage";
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
    console.error("Nalanda Strategic Crucible ErrorBoundary caught:", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="mx-auto mt-16 max-w-lg apple-glass-panel rounded-2xl border border-rose-500/35 p-6 text-[#F5F5F7]">
          <h2 className="text-base font-semibold text-rose-300">Something went wrong</h2>
          <p className="mt-1.5 text-xs leading-relaxed text-[#F5F5F7]/75">{this.state.message}</p>
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="apple-btn-gold mt-4 rounded-xl px-4 py-2 text-xs font-semibold cursor-pointer"
          >
            Reload Strategic Crucible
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
  const [activeJob, setActiveJob] = useState<GlobalActiveJob | null>(null);
  const [showSettings, setShowSettings] = useState(false);
  const [settingsVersion, setSettingsVersion] = useState(0);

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

  return (
    <div className="min-h-screen text-[#F5F5F7] pb-24">
      <TopBar
        activeJobRunning={Boolean(activeJob)}
        onOpenSettings={() => setShowSettings(true)}
        settingsVersion={settingsVersion}
      />
      <Routes>
        <Route path="/" element={<StrategyGamePage />} />
        <Route path="/strategy" element={<StrategyGamePage />} />
        <Route path="/strategy/:campaignId" element={<StrategyGamePage />} />
        <Route path="/tutorials" element={<StrategyTutorialPage />} />
        <Route path="/tutorials/:gameId" element={<StrategyTutorialPage />} />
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
        <Route path="*" element={<Navigate to="/strategy" replace />} />
      </Routes>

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
