import type { HealthSnapshot } from "../types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export type LiveAutomation = {
  status: { database: string; scheduler: { id: string; online: boolean; last_seen_at: string; last_success_at: string | null }[]; workers: { id: string; online: boolean; last_seen_at: string; last_success_at: string | null; active_run_id: string | null }[]; observed_at: string; writes_enabled: boolean };
  workflows: { items: { workflow_id: string; name: string; description: string; is_enabled: boolean }[] };
  runs: { items: { id: string; workflow_id: string; status: string; attempt_count: number; max_attempts: number; created_at: string; started_at: string | null; finished_at: string | null; sanitized_error: string | null }[] };
};

async function getJson<T>(path: string, signal: AbortSignal): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, { headers: { Accept: "application/json" }, signal });
  if (!response.ok) throw new Error(`${path} returned HTTP ${response.status}`);
  return response.json() as Promise<T>;
}

export async function getLiveAutomation(signal: AbortSignal): Promise<LiveAutomation> {
  const [status, workflows, runs] = await Promise.all([
    getJson<LiveAutomation["status"]>("/api/v1/automation/status", signal),
    getJson<LiveAutomation["workflows"]>("/api/v1/workflows", signal),
    getJson<LiveAutomation["runs"]>("/api/v1/workflow-runs?limit=25", signal),
  ]);
  return { status, workflows, runs };
}

async function check(path: string, signal: AbortSignal) {
  const response = await fetch(`${API_BASE}${path}`, { method: "GET", headers: { Accept: "application/json" }, signal });
  const body: unknown = await response.json();
  if (!response.ok) throw new Error(`${path} returned HTTP ${response.status}`);
  const expectedStatus = path.endsWith("/live") ? "alive" : "ready";
  if (!body || typeof body !== "object" || !((body as Record<string, unknown>).status === expectedStatus)) {
    throw new Error(`${path} returned an unexpected health response`);
  }
  return response.status;
}

export async function getLiveHealth(): Promise<HealthSnapshot> {
  const controller = new AbortController();
  const timer = window.setTimeout(() => controller.abort(), 3500);
  try {
    await check("/api/v1/health/live", controller.signal);
    try {
      await check("/api/v1/health/ready", controller.signal);
      return { live: "connected", ready: "connected", message: "Backend is live and ready." };
    } catch (error) {
      const message = error instanceof Error ? error.message : "Readiness check failed.";
      return { live: "connected", ready: "error", message };
    }
  } catch (error) {
    const message = error instanceof Error ? error.message : "Backend connection failed.";
    return { live: "error", ready: "unknown", message };
  } finally {
    window.clearTimeout(timer);
  }
}

export function unavailableLiveFeature() {
  return "This feature has no verified live API yet. Switch to DEMO to explore the prototype.";
}
