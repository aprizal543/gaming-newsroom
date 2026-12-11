# M0.2 Execution Plan

## Baseline

- Root: `D:\gaming-newsroom`; branch `main`; HEAD `0e7849f`.
- The three historical milestone commits are present and the worktree was clean at start.
- Existing backend: FastAPI 0.1.0, SQLAlchemy/Alembic, PostgreSQL health readiness, 10 pytest tests.
- Baseline command `scripts/test-all.ps1`: pytest 10 passed; Ruff passed; backend dependency audit reported 37 packages and 0 vulnerabilities; static legacy workflow/secret checks passed.
- Python 3.12.7, uv 0.11.19, global Node 22.22.2, project Node 24.24.0.
- PostgreSQL 17.12 service and loopback readiness pass. Project database remains unprovisioned.
- Ports 4200, 4173, 5173 and 8000 were free; PostgreSQL 5432 was listening on `0.0.0.0` and `::` (recorded environment observation, not modified).
- C and D available space was reported by the established preflight as 3.43 GiB and 13.72 GiB; free RAM was 3.55 GiB. Guardrails are 3 GiB, 8 GiB, and one worker.
- No `apps/dashboard` implementation exists at baseline.

## Current follow-up evidence

- Current live Alembic head is `20261211_0003`, after the database and initial automation schema were provisioned locally.
- The trusted native worker is implemented in the backend and has completed a persisted WF-00 run against actual loopback FastAPI liveness/readiness endpoints. The worker has bounded polling, lease/fence claiming and explicit failure classification.
- APScheduler remains uninstalled and gated. Consequently no recurring scheduler is running; `start-scheduler.ps1` must continue to reject startup. Interval schedule dispatch logic is callable and covered by PostgreSQL concurrency tests but is not driven by a scheduler process.
- Manual API controls, crash recovery under a killed worker, cron execution, formal axe/Lighthouse scans and design signoff remain unverified.

## Post-baseline local update

The database was provisioned later in this milestone through a local interactive action. At that point, verification confirmed `gaming_newsroom_db`, role `gaming_newsroom_app`, project schema grants, Alembic revision `20261211_0002`, rollback behavior, and readiness HTTP 200. Additive migration `20261211_0003` and follow-up runtime/API evidence are recorded in the current verification report. This does not change the initial baseline recorded above.

## Execution Sequence

1. Preserve history and run current backend regression checks.
2. Complete the APScheduler 3.x version, compatibility, lifecycle, license and security review before adding or installing it.
3. If the security gate passes, add the smallest durable automation model, allowlisted runner, scheduler process, health workflow and locked dependency. If blocked, preserve the environment and document the precise gate; continue independent dashboard work.
4. Re-review the isolated PostgreSQL provisioner. Provision only with explicitly authorized interactive local credentials; otherwise keep database-dependent scenarios blocked.
5. Build the Blue Gaming Editorial Command Center as a deterministic demo prototype and a strictly read-only live mode. Do not simulate unavailable backend features in live mode.
6. Run focused and regression tests, dependency and secret checks, responsive/browser/accessibility checks where supported, inspect actual screenshots, update docs and acceptance evidence.
7. Commit locally only after verification. Do not push or begin M1/business pipeline work.

## Security and Resource Gates

- No workflow dependency installation until the exact resolved graph is reviewed for high/critical advisories.
- Do not install a frontend browser binary without a separate size estimate and sufficient storage headroom.
- Project-local caches and temp directories only; no global tool changes.
- Stop installation if C falls below 3 GiB or D below 8 GiB.
- Any real database provisioning requires local interactive credentials and only project-named objects.

## Exit Evidence

The final report will distinguish backend automation readiness from frontend prototype readiness. Acceptance statuses will be evidence based. The original M0 and M0.1 reports are historical records and will not be rewritten.
