import { useCallback, useEffect, useState } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { DashboardShell } from "./components/shell";
import { ArticlesPage, DiscoveryPage, EditorialPage, ModulePage, OverviewPage, VisualsPage, WorkflowsPage } from "./pages";
import { getLiveHealth } from "./adapters/api";
import type { HealthSnapshot, Mode } from "./types";

export default function App() {
  const [mode, setMode] = useState<Mode>(() => (localStorage.getItem("gnr-mode") === "LIVE" ? "LIVE" : "DEMO"));
  const [health, setHealth] = useState<HealthSnapshot | null>(null);
  const [checking, setChecking] = useState(false);
  const location = useLocation();
  const refreshHealth = useCallback(async () => {
    setChecking(true);
    setHealth(await getLiveHealth());
    setChecking(false);
  }, []);

  useEffect(() => {
    localStorage.setItem("gnr-mode", mode);
    if (mode === "LIVE") void refreshHealth();
    else setHealth(null);
  }, [mode, refreshHealth]);

  return <DashboardShell mode={mode} onModeChange={setMode} health={health} checking={checking} onRefresh={refreshHealth} pathname={location.pathname}>
    <Routes>
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="/dashboard" element={<OverviewPage mode={mode} health={health} checking={checking} onRefresh={refreshHealth} />} />
      <Route path="/discovery" element={<DiscoveryPage mode={mode} />} />
      <Route path="/topics" element={<ModulePage title="Topic Intelligence" eyebrow="INTELLIGENCE" description="Group related signals into editorial opportunities, with evidence and confidence visible before a topic enters production." />} />
      <Route path="/articles" element={<ArticlesPage mode={mode} />} />
      <Route path="/articles/:id" element={<ArticlesPage mode={mode} detail />} />
      <Route path="/visuals" element={<VisualsPage mode={mode} />} />
      <Route path="/editorial" element={<EditorialPage mode={mode} />} />
      <Route path="/calendar" element={<ModulePage title="Editorial Calendar" eyebrow="PLANNING" description="Review proposed publishing slots and daily capacity. Publishing is not connected in this prototype." />} />
      <Route path="/workflows" element={<WorkflowsPage mode={mode} />} />
      <Route path="/sources" element={<ModulePage title="Source Registry" eyebrow="TRUST & SAFETY" description="Approved source registry prototype. Source crawling and credibility scoring are not active." />} />
      <Route path="/analytics" element={<ModulePage title="Editorial Analytics" eyebrow="REPORTING" description="Reporting contracts will be connected after the analytics API is designed. No live metrics are available." />} />
      <Route path="/usage" element={<ModulePage title="Usage & Cost" eyebrow="OPERATIONS" description="AI and infrastructure usage tracking is not enabled. This page contains no generated or billed usage data." />} />
      <Route path="/logs" element={<ModulePage title="Activity Log" eyebrow="AUDIT" description="Execution event history will come from the durable automation API. No live log feed is connected." />} />
      <Route path="/settings" element={<ModulePage title="Workspace Settings" eyebrow="CONFIGURATION" description="Settings are read-only in this prototype. Automation writes remain disabled until authenticated API controls exist." />} />
      <Route path="/login" element={<ModulePage title="Sign in" eyebrow="ACCOUNT" description="Authentication has not been implemented. No credentials are collected by this prototype." />} />
      <Route path="*" element={<ModulePage title="Page not found" eyebrow="404" description="Choose a destination from the workspace navigation." />} />
    </Routes>
  </DashboardShell>;
}
