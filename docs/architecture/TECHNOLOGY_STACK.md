# Technology Stack

## Current implemented foundation

| Area | Technology | State |
|---|---|---|
| OS/runtime | Windows 11 native | Active local target; no Docker/WSL/Kubernetes |
| API | Python 3.12 + FastAPI + Uvicorn | Implemented and regression-tested |
| Configuration | Pydantic Settings | Implemented |
| Persistence | SQLAlchemy + Psycopg + PostgreSQL 17 | Backend configured; project database remains unprovisioned |
| Migrations | Alembic | Present; live migration awaits project database |
| HTTP client | HTTPX | Backend dependency; future workflow use is not yet implemented |
| Python tooling | uv, pytest, Ruff | Backend lock and tests active |
| JavaScript runtime | Node.js 24 LTS portable | Project-local, retained for future dashboard work |

## Workflow orchestration decision

| Candidate | State | Notes |
|---|---|---|
| n8n 2.50.9 native npm | Inactive historical candidate; do not install or run | Exact lock audit recorded 163 vulnerable package entries. n8n 3+ is not published to npm, and the npm distribution is deprecated. Preserve its WF-00 JSON, package lock and `security-gate.json` only as history. |
| Prefect 3.9.7 | Resolved/audited only; adoption blocked | Python 3.12 and Windows-compatible candidate. Isolated lock resolves 111 packages; OSV audit found four unresolved records on `orjson==3.13.0`, a transitive dependency. No runtime installed or started. |
| APScheduler | Not installed; fallback under consideration | Smaller scheduler, but application would need to own durable run/task history, retries, approval, and observability. |
| n8n Cloud | Not used | Hosted and paid/vendor-dependent; outside this milestone's constraints. |

See [orchestrator assessment](../milestones/M0_1_ORCHESTRATOR_ASSESSMENT.md), [ADR-005](../decisions/ADR-005-ORCHESTRATOR-REASSESSMENT.md), and [M0.1 blockers](../milestones/M0_1_BLOCKER_REGISTER.md).

## Intentionally deferred

Trafilatura, BeautifulSoup, Gemini APIs, image generation, React/TypeScript, Cloudflare R2, and CMS integrations remain uninstalled until their milestone scopes are approved and designed.

## Official documentation and evidence

- [FastAPI](https://fastapi.tiangolo.com/), [uv](https://docs.astral.sh/uv/), [SQLAlchemy](https://docs.sqlalchemy.org/), [PostgreSQL 17](https://www.postgresql.org/docs/17/).
- [Prefect 3.9.7 on PyPI](https://pypi.org/project/prefect/), [release history](https://github.com/PrefectHQ/prefect/releases), [Windows guide](https://github.com/PrefectHQ/prefect/blob/main/docs/v3/how-to-guides/self-hosted/server-windows.mdx), [local server guide](https://www.prefect.io/docs/v3/how-to-guides/self-hosted/server-cli), and [advisories](https://github.com/PrefectHQ/prefect/security/advisories).
- [orjson critical vulnerability disclosure](https://blog.trailofbits.com/2026/12/10/unpatched-critical-vulnerabilities-in-orjson/) and [OSV record](https://osv.dev/vulnerability/CVE-2026-120506).
- [APScheduler user guide](https://apscheduler.readthedocs.io/en/master/userguide.html), [PyPI](https://pypi.org/project/APScheduler/), [migration notes](https://apscheduler.readthedocs.io/en/master/migration.html).
- [n8n npm deployment docs](https://github.com/n8n-io/n8n-docs/blob/main/docs/deploy/host-n8n/install-options/install-with-npm.md), [npm package notice](https://www.npmjs.com/package/n8n), [security advisories](https://github.com/n8n-io/n8n/security/advisories).

Versions and security findings are time-sensitive. Recheck before changing any runtime candidate.
