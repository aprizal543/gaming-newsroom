# M0.2 Verification Report

Date: 2026-12-11. Evidence is from the local Windows workspace and PostgreSQL 17.12. Historical M0/M0.1 reports are preserved.

## Resource impact

At initial preflight, C had 3.43 GiB free and D had 13.72 GiB. Final measurement: C 3.32 GiB, D 12.99 GiB, available RAM 3.61 GiB. The measured disk decrease is 0.11 GiB on C and 0.73 GiB on D; both guardrails remain satisfied. Project runtime/cache artifacts are ignored under `.runtime` on D.

## Result

Backend status: `M0_2_NATIVE_AUTOMATION_PARTIAL_WITH_VERIFIED_BLOCKERS`.
Frontend status: `FE_M1_INTERACTIVE_PROTOTYPE_READY_FOR_DESIGN_SIGNOFF` (prototype only).

Database blocker B-01 is **CLOSED**. Backend foundation and read-only dashboard prototype are verified locally. The native PostgreSQL worker can claim and execute allowlisted WF-00 runs, and read-only automation APIs are available. Write APIs return 403; recurring scheduling remains blocked by the APScheduler security gate. M0.2 remains **PARTIAL** and is not production readiness.

## Evidence

- `.env` exists, `git check-ignore .env` returns `.env`, and it is absent from Git index. No URL or password was printed.
- Backend-configured connection returned `SELECT 1 = 1` and reported `gaming_newsroom_app`, `gaming_newsroom_db`, and `gaming_newsroom, public`; database CONNECT=true/CREATE=false. `gaming_newsroom` is owned by `gaming_newsroom_owner`; app USAGE/CREATE=true.
- Role catalog: app LOGIN=true; owner LOGIN=false; both have SUPERUSER, CREATEDB, CREATEROLE, INHERIT=false. Stored password verifier cannot be verified as this least-privilege role; SCRAM-SHA-256 was not independently confirmed. No admin credential was used.
- `uv run --frozen alembic upgrade head`: PASS. The initial revision now relies on the pre-provisioned schema, avoiding database-level CREATE. The additive native-runtime migration was applied; `alembic current` and `alembic heads`: `20261211_0003 (head)`.
- Live migration created `workflow_definitions`, `workflow_schedules`, `workflow_runs`, `task_runs`, `execution_events`, Alembic version table, expected indexes, PK/FK/check/unique constraints and WF-00 seed. Only the configured project database was targeted.
- Backend rollback check inserted a uniquely keyed workflow run inside a transaction, rolled back, and confirmed count 0.
- Native backend + dashboard started on loopback. `/api/v1/health/live`, `/api/v1/health/ready`, and dashboard returned HTTP 200. `/api/v1/system/info` returned only name/version/environment.
- Browser LIVE mode was also exercised against the running dashboard at `127.0.0.1:5173` and database-ready FastAPI; it observed `API ready`, while unsupported discovery data stayed unavailable with no fixture fallback. CORS allows only the local dev/preview origins, GET and no credentials.
- Final `scripts/test-all.ps1` from `C:\Windows`: backend pytest 32 passed; Ruff passed; Python audit 37 packages, 0 vulnerabilities/adverse statuses; dashboard typecheck passed, 3 Vitest tests passed, production build passed, pnpm audit 239 packages with no findings, Playwright 6/6 passed in LIVE mode. Secret scan and Git ignore checks passed. APScheduler remains blocked and was neither installed nor executed.
- Playwright covered responsive layout/no horizontal overflow, navigation keyboard/Escape, demo/live failure separation, and all required routes. Existing screenshots remain in `docs/design/screenshots/`.
- APScheduler gate is BLOCKED by GHSA-2r6w-vc63-g3hx; it was neither installed nor executed. Historical n8n JSON parsed but was not run.
- Direct WF-00 run with backend live/database unready: `78752c9a-9fe2-43ca-8b5b-6ac86dd00af9`; liveness PASS/200, readiness FAIL/503, overall FAIL.
- Direct WF-00 with the database ready: `917af5fc-56a7-468e-bfb7-0a6690ce2a90`; liveness/readiness PASS/200, overall PASS. This direct call is not a persisted/scheduled run.
- Direct WF-00 with backend unavailable: `0a274ff1-fa10-472f-9154-9046b58df367`; each check stopped after three bounded timeout attempts, overall FAIL.
- App-role transaction rollback check: inserted a uniquely keyed WF-00 run inside a transaction, rolled back, then verified the row count was zero.
- Durable worker live execution: run `8ebc9cec-cd22-46d4-acbc-bd388a34d2d7` completed `SUCCEEDED`, `attempt_count=1`, one `WorkflowAttempt`, two successful `TaskRun` rows (`health/live`, `health/ready`), two execution events, and a worker heartbeat. Worker called the real loopback FastAPI endpoints using its allowlisted handler.
- Durable permanent-failure path: run `caf42a06-5fe9-4e7a-bee5-9aaef9951a93` ended `FAILED` after one attempt with sanitized `readiness_not_ready`; handler was locally substituted for this isolated classification check, so this is not live HTTP readiness-failure evidence.
- Durable retry integration test uses a temporary PostgreSQL row and a monkeypatched transient WF-00 handler: first attempt persisted `RETRY_WAIT`, then second attempt persisted terminal `FAILED` at the configured two-attempt bound; test cleaned its rows. Focused PostgreSQL tests 2/2 passed.
- Workflow task-outcome persistence test uses a temporary PostgreSQL row with a controlled result: liveness task `SUCCEEDED`, readiness task `FAILED`/503, overall workflow `FAILED`; test cleaned its rows. Live PostgreSQL expired-lease test also advances a lease past expiry, allows a new fence-token claim and proves the stale worker cannot complete it.
- Native worker lifecycle: `start-worker.ps1` recorded project PID 19376 and `stop-automation.ps1` requested a local stop file; process exited gracefully and the ownership record was removed. No scheduler process was started.
- Runtime APIs after additive migration: liveness 200, readiness 200; `alembic current` and `heads` both `20261211_0003 (head)`.
- Automation API smoke: after starting project-owned FastAPI PID 12924, `GET /api/v1/automation/status` and `/api/v1/workflows` returned 200 against PostgreSQL; `POST /api/v1/workflows/WF-00/runs` returned 403 with mutations disabled. `stop-dev.ps1` stopped only the recorded backend process.
- Live dashboard integration: with `start-dev.ps1`, Playwright `PLAYWRIGHT_BASE_URL=http://127.0.0.1:5173` and `PLAYWRIGHT_LIVE_API=1` (plus project-local browser path) ran all six browser tests successfully; live workflow registry showed WF-00 and disabled Run control. `stop-dev.ps1` stopped owned backend/dashboard processes.

## M0.2 acceptance matrix

| Criterion | State | Evidence |
|---|---|---|
| Historical repository and commit history | PASS | Existing commits retained; historical M0/M0.1 reports preserved |
| Existing backend regressions | PASS | `test-all.ps1`: 30 passed; Ruff pass |
| APScheduler version, compatibility, license and lifecycle research | PASS | Official PyPI/release/docs checked; assessment recorded |
| Exact candidate version | PASS | APScheduler 3.11.3 current stable 3.x candidate recorded |
| APScheduler security gate | BLOCKED | Upstream HIGH GHSA has no patched release; package not installed |
| Scheduler runtime | BLOCKED | APScheduler gate remains closed; no scheduler process or recurring schedule execution |
| Native allowlisted worker | PASS | Project worker process start/stop verified; persisted WF-00 run completed successfully |
| Automation schema and offline migration | PASS | Five project-schema tables and constraints verified |
| State machine/retry/timeout domain tests | PASS | Explicit transitions, transient retry bounds and timeout tests |
| Durable transaction claim, lease recovery and worker service | PARTIAL | Live worker claim/execution and expired-lease fencing tested in PostgreSQL; actual process kill/restart during an in-flight run was not performed |
| Duplicate manual-trigger prevention | PARTIAL | Database uniqueness and schedule occurrence deduplication implemented; no authenticated enqueue endpoint or duplicate API request test |
| Direct WF-00 implementation | PASS | Allowlisted health flow validates schema, bounded transient retries, logs IDs |
| Backend unavailable behavior | PASS | Run `0a274ff1-fa10-472f-9154-9046b58df367`; bounded failure after three timeout attempts per check |
| Readiness HTTP 503 behavior | PASS | Run `78752c9a-9fe2-43ca-8b5b-6ac86dd00af9`; no misleading PASS |
| DB-ready WF-00 direct execution | PASS | Run `917af5fc-56a7-468e-bfb7-0a6690ce2a90`; both checks HTTP 200 |
| Scheduled/manual durable execution and schedule cleanup | BLOCKED | Scheduler gate remains closed; manual DB enqueue + worker was executed, but manual API and schedule runtime are absent |
| Run state persistence across service restart | PARTIAL | Durable run, attempt, tasks and events remain in PostgreSQL; no kill-mid-run crash/recovery experiment was performed |
| Isolated project PostgreSQL database/schema | PASS | `gaming_newsroom_db`, `gaming_newsroom` verified |
| Application role least privilege | PASS | App is not superuser/CREATEDB/CREATEROLE; database CREATE/TEMP false; schema USAGE/CREATE true |
| Live Alembic migration | PASS | `upgrade head`, `current`, `heads`; revision `20261211_0003` |
| FastAPI readiness HTTP 200 | PASS | Actual local endpoint returned `{"status":"ready","dependencies":{"database":"ready"}}` |
| Automation API contract | PARTIAL | Live read-only status/list/run/schedule routes exist; write routes return 403. Cursor pagination/time filters and API enqueue/cancel/schedule edits are not implemented |
| Frontend audit and production build | PASS | 239 packages, no audit findings; Vite build successful |
| Skills, client brand audit and design system | PASS | Usage register and UX/design docs complete |
| Interactive routes and demo/live separation | PASS | 15 routes; final E2E 6/6 passed against local services and database; LIVE never substitutes fixtures |
| Responsive layout and screenshots | PASS | Eight widths; inspected desktop/tablet/mobile screenshots |
| Keyboard/focus/reduced motion spot checks | PASS | Keyboard-visible focus, Escape dialog close and reduced-motion rules tested/reviewed |
| Formal axe/WCAG and Lighthouse scores | NOT RUN | No automated score or conformance claim |
| Screen reader/other browser engine review | NOT RUN | Requires follow-up manual/browser verification |
| Secret scan, lockfiles, and dependency audits | PASS | Secret/ignore scan pass; Python 37 and frontend 239 resolved packages audited |
| Loopback binding, start/stop ownership and collision check | PASS | Local lifecycle from external CWD; only project processes stopped; unrelated test listener retained |
| Graceful process shutdown | PARTIAL | Native worker uses an owner-checked stop file and exited gracefully; backend/dashboard lifecycle still uses the existing bounded process stop path |
| Resource guardrails | PASS | Final C 3.32 GiB, D 12.99 GiB, ~3.61 GiB available RAM |
| No Docker/WSL/global runtime change/remote push | PASS | No such execution; global Node remains 22.22.2 |
| Architecture, ADR, report and handoff | PASS | Current docs complete; backend/frontend statuses separate |

This matrix describes M0.2 only; the earlier M0 and M0.1 acceptance histories remain unchanged.

## Migration ownership note

The app role has schema CREATE but deliberately lacks database CREATE. PostgreSQL rejected revision 0001's `CREATE SCHEMA IF NOT EXISTS` even though the schema existed. The local revision 0001 migration was adjusted to a no-op against the administrator-provisioned schema; 0002 then upgraded successfully. This was a necessary deviation from the initial M0.2 preference not to edit historical migrations, and is recorded here. The existing downgrade that drops the schema remains owner/admin-only.
