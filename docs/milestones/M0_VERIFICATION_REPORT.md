# M0 Verification Report

**Report date:** 2026-12-11

**Milestone status:** `M0_NATIVE_FOUNDATION_PARTIAL_WITH_VERIFIED_BLOCKERS`
**Reason:** The Windows-native repository, Node runtime, backend, tests, workflow draft, and tooling are in place. n8n execution is blocked by its audited dependency graph, while PostgreSQL provisioning is blocked by the absence of an authorized project admin credential.

## Environment rebaseline

| Item | Observed value |
|---|---|
| Workspace / Git root | `D:\gaming-newsroom` |
| Branch / history / remotes | `main`; no prior commit; no remote |
| OS / architecture | Windows 11 Pro 10.0.26300; AMD64 |
| CPU | Intel Core i3-1115G4; 2 cores |
| Python / uv | Python 3.12.7; uv 0.11.19 |
| Locked backend core | FastAPI 0.167.0; Uvicorn 0.56.0; SQLAlchemy 2.1.10; Alembic 1.20.1; Psycopg 3.3.10; Pydantic 2.14.4; Pydantic Settings 2.16.4; HTTPX 0.29.0 |
| Git | 2.45.2.windows.1 |
| Global Node.js / npm / pnpm | 22.22.2 / 10.9.7 / 10.26.2 |
| Project Node.js / npm | 24.24.0 / 11.21.3 |
| Free RAM at closing check | 3.88 GiB of 15.79 GiB |
| Free disk at closing check | C: 3.49 GiB; D: 13.75 GiB |
| Ports 5678 / 8000 / 5173 | Free after test cleanup |
| Port 5432 | Existing PostgreSQL listeners; service is running |
| PostgreSQL | Service `postgresql-x64-17`; version 17.12; loopback `pg_isready` PASS |
| PostgreSQL CLI | `D:\Program Files\PostgreSQL\17\bin\psql.exe`, `pg_isready.exe` |
| Global n8n | No command found |
| Network | Targeted HTTP HEAD to `nodejs.org`, `registry.npmjs.org`, and `pypi.org`: 200 |

PostgreSQL was observed listening on `0.0.0.0` and `::` before this project work. The service belongs to the existing machine configuration and was not changed or restarted. Project clients and services use loopback.

## Architecture and implementation

- FastAPI owns API behavior, database identity checks, configuration, logging, and future business modules. n8n is only an orchestration layer and remains independently deployable.
- Project-local Node.js 24.24.0 was downloaded as the official Windows x64 ZIP. Its SHA256 was checked against the official checksum file before extraction: `97cde0e6f2bfc44422cdb37ea507ca06f257b8bd70852ee532d44684e46561fc`.
- `scripts/activate-runtime.ps1` is idempotent and changes PATH, npm/uv cache, and temp variables only in the current process. A separate shell still resolved global Node.js 22.22.2.
- Backend foundation includes settings, safe structured logs, request IDs, versioned health/system routes, SQLAlchemy connection configuration, Alembic environment, and one minimal schema migration.
- `infrastructure/n8n/package.json` pins `n8n@2.50.9` exactly and its lockfile is present. The package was not installed and no n8n process was started.
- WF-00 is a manual-trigger workflow draft with separate liveness and readiness HTTP checks, 5-second timeouts, at most two attempts, HTTP and response-body validation, and PASS/FAIL outputs. JSON syntax and connection references were checked locally. Import and execution through n8n were not possible while its security gate is blocked.
- PostgreSQL provisioning is prepared in `scripts/provision-db.sql` and `docs/milestones/M0_DATABASE_SETUP.md`. It creates a `NOLOGIN` database owner role and a separate application role scoped to the project schema. No database, role, or migration was applied.
- Local PowerShell tooling is in `scripts/`. Backend start/health/stop was exercised; process ownership tracks the Windows Python launcher and its actual listening worker so stop only terminates the recorded project process tree.

## Runtime and test evidence

- Backend startup script: PASS; HTTP liveness `200`, bound address `127.0.0.1` only.
- `GET /api/v1/health/live`: live process returned `200` and `{"status":"alive"}`.
- `GET /api/v1/health/ready`: returned `503` and `not_configured` because the project database is not provisioned. It does not report false readiness.
- `GET /api/v1/system/info`: returned only `name`, `version`, and `environment`.
- Backend shutdown: PASS; recorded worker and launcher stopped, port 8000 returned to free.
- Negative backend path: PASS at the service-check level; after shutdown, health checks reported the backend unavailable and no listener remained. The n8n workflow negative execution itself remains blocked.
- `scripts/test-all.ps1` from `C:\`: PASS; 10 pytest tests, Ruff, workflow JSON/graph checks, Git ignore checks, and source/configuration secret-pattern scan.
- `uv audit --locked --output-format json`: 37 packages audited; 0 vulnerabilities; 0 adverse statuses. uv labels its audit command and JSON output experimental.
- Alembic offline SQL test: PASS; generated migration creates only the project schema. Live upgrade remains blocked.
- All PowerShell scripts parsed successfully. `start-dev.ps1` starts the backend and returns a partial status because n8n startup correctly fails closed at the security gate; cleanup was then verified.
- Backend start/stop and preflight were invoked from `C:\`; the test listener on occupied port 8000 remained untouched, and backend startup rejected the conflict. Start, health, stop, and stale-worker cleanup were then checked with no listener left behind.
- No Docker, Docker Compose, WSL, Kubernetes, public tunnel, paid API, remote Git push, or article publication was used.

## Security assessment

The n8n candidate was checked against npm metadata, its Node engine requirement, official release/advisory information, and its exact lockfile. Metadata at evaluation time reported `latest=2.50.9`, `release-v2=2.50.9`, and `stable=2.49.9`; its declared engine is Node `>=24.0.0`. Official n8n documentation says the npm distribution remains on 2.x and does not publish 3.x to npm, so native n8n 2.x is only a development candidate and is not a production lifecycle decision.

`npm audit --json` for the exact 2.50.9 graph reported **163 vulnerable package entries**: 32 critical, 76 high, 53 moderate, and 2 low. This is a count of package entries reported by npm audit, not a claim of 163 distinct advisories. `npm audit fix --dry-run --ignore-scripts --json` exited 1, returned the same counts, and proposed no dependency changes. Because the lock graph contains unresolved critical/high findings, installation and execution are blocked. No `npm audit fix --force`, overrides, or `node_modules` installation were used. See `infrastructure/n8n/security-gate.json` and blocker B-02.

Secrets scan found no matched credential patterns in source/configuration files. `.env`, runtime data, local keys, virtual environments, SQLite files, and logs are ignored by Git. No actual `.env` or n8n encryption key was created. PostgreSQL's existing machine-wide bind address is noted above; it was left untouched, and the project uses `127.0.0.1`.

## Storage impact

| Point in work | C: free | D: free | Notes |
|---|---:|---:|---|
| Initial M0-A sample | 3.58 GiB | 14.88 GiB | Above both project guardrails |
| After portable Node extraction | 3.54 GiB | 14.72 GiB | Includes local Node archive/runtime |
| Closing rebaseline | 3.49 GiB | 13.75 GiB | Includes Node, Python environment/cache, npm lockfile, and docs |

The closeout guardrails remain satisfied: C has at least 3 GiB free and D at least 8 GiB free. n8n's full dependency installation was not performed; therefore its post-install disk use is intentionally absent from this measurement.

## Acceptance criteria

| ID | Status | Evidence |
|---|---|---|
| AC-01 | PASS | Git root resolves to `D:\gaming-newsroom`; initial repository was empty on `main`. |
| AC-02 | PASS | Required modular directories, `.gitignore`, `.env.example`, `AGENTS.md`, and docs exist. |
| AC-03 | PASS | Node 24.24.0 x64 runs from `.runtime/node`; official SHA256 matched before extraction. |
| AC-04 | PASS | Global Node remains 22.22.2 in an independent shell. |
| AC-05 | BLOCKED | n8n 2.50.9 metadata and audit were verified, but the security gate found unresolved critical/high findings. |
| AC-06 | BLOCKED | n8n was not installed or started because B-02 is open. |
| AC-07 | BLOCKED | No live n8n bind can be verified; the fail-closed start script configures loopback if a later candidate passes. |
| AC-08 | PASS | `start-backend.ps1` started the API successfully and health returned HTTP 200. |
| AC-09 | PASS | Live liveness returned 200; readiness correctly returned 503 without DB configuration; system info was allow-listed. |
| AC-10 | BLOCKED | No project DB was created because no authorized PostgreSQL admin credential was available. |
| AC-11 | BLOCKED | No application-role login could be tested until provisioning. |
| AC-12 | BLOCKED | Offline migration SQL test passed; a live Alembic upgrade awaits the project DB. |
| AC-13 | BLOCKED | WF-00 JSON is present and statically validated; n8n import/execution awaits B-02. |
| AC-14 | BLOCKED | n8n–FastAPI integration cannot execute while n8n is blocked. |
| AC-15 | BLOCKED | Backend-unavailable checks passed, but WF-00's negative execution cannot run without n8n. |
| AC-16 | PASS | 10 pytest tests passed; Python dependency audit found 0 vulnerabilities and 0 adverse statuses. |
| AC-17 | PASS | Ruff reported “All checks passed!”. |
| AC-18 | PASS | Secret-pattern scan of source/configuration returned no matches; local secrets/runtime paths are Git-ignored. |
| AC-19 | PASS | No Docker, Docker Compose, WSL, or Kubernetes commands/processes were used to run the project. |
| AC-20 | PASS | Architecture, technology stack, four ADRs, execution plan, report, blockers, and M1 handoff are present. |
| AC-21 | PASS | `apps/backend/uv.lock` and `infrastructure/n8n/package-lock.json` are present and intended for Git. |
| AC-22 | BLOCKED | Backend start and stop are verified; full start-dev and n8n start/stop remain blocked by B-02. |
| AC-23 | PASS | Closing disk rebaseline: C 3.51 GiB, D 13.75 GiB free. |
| AC-24 | PASS | Worktree changes are within `D:\gaming-newsroom`; global Node and PostgreSQL configuration were not changed. |
| AC-25 | PASS | `docs/milestones/M1_HANDOFF.md` records the required gates and next-scope suggestion. |

## Blockers and user actions

1. **B-01 — PostgreSQL credential:** In a local interactive session, an authorized admin must run the provisioning script after confirming the project-specific target names do not already exist. Do not provide the password in chat. Then configure the local ignored `.env`, run `SELECT 1`/identity checks, `alembic upgrade head`, and readiness/live DB checks.
2. **B-02 — n8n npm audit:** Keep n8n uninstalled and stopped. Select a later npm-published candidate only after checking lifecycle, compatibility, advisories, exact lockfile, and a clean/reviewable dependency audit. Then repeat installation, loopback, owner setup, workflow import, and positive/negative executions.

No n8n owner account setup is required yet because n8n was not installed. No administrator elevation, external publication, push, or paid API call is required for the two listed local actions.

## Git state and next milestone

Branch is `main`, with no remote configured and no commit created. All source and documentation changes are local. Runtime binaries, environments, caches, logs, and state are ignored. M1 must not start until B-01 and B-02 are resolved and the blocked acceptance criteria have fresh evidence.
