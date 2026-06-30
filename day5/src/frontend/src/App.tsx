import { useState } from "react";
import { JDHomePage } from "./pages/JDHomePage";
import { ArchiveEvaluationPage } from "./pages/ArchiveEvaluationPage";
import { InsightsPage } from "./pages/InsightsPage";
import { WorkbenchPage } from "./pages/WorkbenchPage";

type AppView = "home" | "ranking" | "archive" | "insights";

export function App() {
  const savedSession = Number(localStorage.getItem("resume-screening-session-id") || 0) || undefined;
  const [sessionId, setSessionId] = useState<number | undefined>(savedSession);
  const [view, setView] = useState<AppView>(savedSession ? "ranking" : "home");

  function openSession(id: number) {
    localStorage.setItem("resume-screening-session-id", String(id));
    setSessionId(id);
    setView("ranking");
  }

  function goHome() {
    localStorage.removeItem("resume-screening-session-id");
    setSessionId(undefined);
    setView("home");
  }

  if (view === "insights" && sessionId) {
    return <InsightsPage sessionId={sessionId} onBack={() => setView("ranking")} />;
  }

  if (view === "archive" && sessionId) {
    return <ArchiveEvaluationPage sessionId={sessionId} onBack={() => setView("ranking")} />;
  }

  if (view === "ranking" && sessionId) {
    return <WorkbenchPage sessionId={sessionId} onBack={goHome} onOpenArchive={() => setView("archive")} onOpenInsights={() => setView("insights")} />;
  }

  return <JDHomePage onOpenSession={openSession} />;
}
