# M0.3 Native Automation and Frontend Quality Verification

Date: 2026-12-11. Evidence is from the native Windows workspace. PostgreSQL 17.12 and the provisioned app role were used only for project-scoped migration/tests. No admin credential was used. Historical M0/M0.1/M0.2 reports remain preserved.

## Status

**M0_3_PARTIAL_WITH_VERIFIED_BLOCKERS**

Scheduler/worker foundations, durable PostgreSQL state, read-only automation APIs, and dashboard live views are implemented. A real native scheduler plus single worker dispatched and completed scheduled and manually queued WF-00 runs. Production-grade cancellation, lease renewal, authenticated mutation APIs, process-crash restart verification, and frontend formal accessibility/performance audits are incomplete; therefore automation and frontend are not READY.

## Commands and evidence

- `uv run --frozen alembic upgrade head`: PASS; current/heads both `20261211_0004`.
- Forward-only revision `20261211_0004` applied interval maximum 86,400 seconds and retry maximum five at database level; PostgreSQL integration test confirms both out-of-bounds inserts are rejected.
- `scripts/test-all.ps1`: final exit code **0**. It ran `uv run --frozen pytest -q` (**34 passed**), Ruff, Python audit, dashboard typecheck/Vitest/build, pnpm audit, Chromium E2E, WF JSON parse, APScheduler gate, git-ignore checks and secret scan. E2E: 5 passed, 1 intentionally skipped because this suite run does not set `PLAYWRIGHT_LIVE_API=1`; the live API E2E was run separately and passed 1/1.
- `uv run --frozen ruff check app tests migrations`: PASS.
- Python audit via `scripts/test-all.ps1`: 37 resolved packages; 0 reported vulnerabilities/adverse statuses. No dependencies added for the engine.
- Scheduler and worker started using project PowerShell scripts, each with a recorded PID/executable/start time. Manual synthetic WF-00 run and a fixed-interval scheduled WF-00 run reached `SUCCEEDED`, each with one attempt, two successful health steps, task result rows, and audit events. Test rows were removed afterward. The scheduler was stopped by the project stop script; worker stop was graceful. This verifies dispatch/handler behavior but not a full machine-crash restart.
- A database-unavailable test interval while the backend was stopped produced WF-00 `FAILED` with sanitized `readiness_not_ready`; live readiness is required for success. Later both WF-00 steps returned HTTP 200 and runs succeeded.
- PostgreSQL test suite: **6 passed** in the focused concurrent-dispatch/retry/task-outcome/fencing/singleton-lock/database-bound group. Synthetic records were scoped and cleaned in test `finally` blocks.
- Native API reads `/api/v1/automation/status`, `/workflows`, `/workflow-runs`, and `/schedules` returned HTTP 200; live manual-run route returned HTTP 403. `/api/v1/health/live` and `/ready` returned 200 when backend was running. API output contained no connection string or credential.
- Dashboard: typecheck PASS; Vitest **3/3**; build PASS; Playwright Chromium baseline **5/5**, plus live API Playwright test **1/1**. Live screenshot was captured at `docs/design/screenshots/live-automation-desktop.png` and inspected: registered WF-00, heartbeat-derived scheduler/worker status, read-only control, Asia/Jakarta timestamps and real persisted run outcomes.
- Installed `agent-browser` skill core was loaded before use. Its local browser navigated to `/workflows`, switched via the accessible LIVE checkbox, showed the live status and disabled run control, captured `live-automation-agent-browser.png`, and was closed cleanly.
- A later `test-all.ps1` attempt first hit a Vite command lock because the project-owned dashboard was still running. After `scripts/stop-dev.ps1` stopped only recorded project processes, final full script exited 0. Another earlier run exposed a Ruff line-length issue; it was formatted and the final run passed.
- Persistent history was verified after graceful stop of the full local stack: a synthetic completed WF-00 still had status `SUCCEEDED`, two events and two step records after the API/scheduler/worker processes were stopped. Only that test-owned run was deleted afterward.
- Git ignore and secret scan previously passed at M0.2; this run did not print/read `.env` values. No PostgreSQL service config/auth changes or unrelated DB access.

## Acceptance totals

For M0.3 automation/backend criteria: **PASS 15, FAIL 0, BLOCKED 6, NOT RUN 3**. Passes include additive migration, durable tables, allowlist, real fixed-interval scheduler dispatch, manual queued execution, worker claim concurrency, schedule dedupe, bounded DB retry/intervals, persisted retry exhaustion, stale fencing, worker singleton lock, WF-00 success/failure semantics, read API, denied mutations, stopped-process history persistence and backend regression. Blocked: authenticated run creation, cancel API/active cancellation, lease renewal for long work, full process-kill recovery proof, full API cursor pagination/filter contract, and Linux runtime. Not run: graceful shutdown during a long active handler, controlled external database outage/backoff, multi-process reboot recovery.

Frontend closeout: **PASS 7, FAIL 0, BLOCKED 3, NOT RUN 4**. Blocked: Lighthouse scores, axe scan, and Firefox/WebKit runtime (no existing browser binaries and no install under tight C: headroom). Not run: actual screen-reader review, 1920px screenshot-specific inspection, formal manual WCAG 2.2 AA and console audit on every route. Automated Chromium E2E covers 360–1920 responsive widths and keyboard interactions but does not establish full conformance.

Resource snapshot: C: 3.35 GiB free and D: 13.00 GiB free at baseline; final snapshot C: 3.31 GiB and D: 12.99 GiB free. Existing project-local Chromium was reused; no browser or audit dependencies were installed. Linux was unavailable. APScheduler remains BLOCKED by GHSA-2r6w-vc63-g3hx and was not installed or executed.
