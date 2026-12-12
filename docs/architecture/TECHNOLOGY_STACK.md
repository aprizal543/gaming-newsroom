# Technology Stack

## Active foundation (M0.3-R1 baseline; M0.4 reassessment)

| Layer | Technology | State |
|---|---|---|
| OS | Windows 11 native | Active local environment |
| Backend API | Python 3.12, FastAPI, Uvicorn, Pydantic Settings | Active, existing regression tests retained |
| Domain persistence | SQLAlchemy, Psycopg, Alembic, PostgreSQL 17 | Project DB/role live-verified at Alembic head; durable run/attempt/task/event state and read APIs implemented |
| HTTP | HTTPX + stdlib urllib in the WF-00 runtime | Existing HTTPX backend dependency; health workflow uses explicit loopback urllib with timeout and schema checks |
| Scheduler | APScheduler 3.11.3 candidate | Security gate BLOCKED; not in Python lock/environment |
| Dashboard | React 19, TypeScript 7, Vite 8, Tailwind 4 | Project-local prototype, exact pnpm lock; live workflow reads, writes disabled |
| UI primitives | Radix Dialog, Lucide React, Recharts | Project-local exact dependencies; audited |
| Frontend test | Vitest, Testing Library, Playwright | Unit and browser tests present; Chromium under ignored `.runtime` |
| Tooling | uv, pytest, Ruff, pnpm 10.26.2 | Project-local process PATH/caches; no global changes |

## Historical orchestrator candidates

| Candidate | Status | Evidence |
|---|---|---|
| n8n native 2.50.9 | Reassessment permitted; security gate blocked; not installed/executed | Current exact graph audit recorded in M0.4 evidence; installation and execution remain prohibited until the gate passes. |
| Prefect 3.9.7 | Inactive, resolver/audit only | M0.1 found unresolved orjson findings; prior report preserved. |
| APScheduler 3.11.3 | Blocked, not added to dependencies | Upstream HIGH GHSA-2r6w-vc63-g3hx covers 3.x persistent job stores through 3.11.3; no patch found. |
| n8n Cloud | Not used | Hosted/vendor-dependent, outside local-first scope. |

See [ADR-006](../decisions/ADR-006-LIGHTWEIGHT-AUTOMATION.md) for assessment and trade-offs.

## Deferred

Trafilatura, BeautifulSoup, Gemini APIs, image generation, CMS publishing, Cloudflare R2, and production authentication are not installed or implemented in M0.2.

## References

- [FastAPI](https://fastapi.tiangolo.com/), [uv](https://docs.astral.sh/uv/), [SQLAlchemy](https://docs.sqlalchemy.org/), [PostgreSQL 17](https://www.postgresql.org/docs/17/).
- [APScheduler 3.x guide](https://apscheduler.readthedocs.io/en/3.x/userguide.html), [PyPI release metadata](https://pypi.org/project/APScheduler/), [upstream releases](https://github.com/agronholm/apscheduler/releases), [security advisories](https://github.com/agronholm/apscheduler/security/advisories).
- [React](https://react.dev/), [Vite](https://vite.dev/), [Tailwind](https://tailwindcss.com/), [Playwright](https://playwright.dev/).

Recheck exact versions and advisories before any runtime change.
