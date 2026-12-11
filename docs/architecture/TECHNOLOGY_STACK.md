# Technology Stack

## M0 — active

| Area | Technology | Use |
|---|---|---|
| OS/runtime | Windows 11 native | Local development without containers or WSL |
| Workflow orchestration | n8n 2.50.9 exact npm pin | Candidate only; NOT installed because the lock graph fails the security gate |
| JavaScript runtime | Node.js 24 LTS portable | Project-local under `.runtime/node` |
| API | Python 3.12 + FastAPI + Uvicorn | Local business API bound to loopback |
| Configuration | Pydantic Settings | Environment-backed settings; no secret echo |
| Persistence | SQLAlchemy + Psycopg + PostgreSQL 17 | Provisioning prepared; no project DB/role created without authorized admin credentials |
| Migrations | Alembic | Versioned schema changes |
| HTTP client | HTTPX | Internal integration and future outbound requests |
| Python tooling | uv, pytest, Ruff | Locking, tests, lint |

## Future milestones — intentionally not installed in M0

Trafilatura, BeautifulSoup, Gemini APIs, image generation, React/TypeScript, Cloudflare R2, and CMS integrations are deferred until their milestone scopes are approved and designed.

## Runtime policy

Exact versions are recorded in lockfiles and verification evidence. Update candidates require compatibility and security review. Current n8n documentation says 3.x is not published to npm and the npm package remains on 2.x, so native n8n is a development choice, not a production lifecycle commitment.

## Official documentation checked

- [Node.js v24.24.0 release](https://nodejs.org/en/blog/release/v24.24.0/) and [official archive](https://nodejs.org/en/download/archive/v24.24.0/).
- [n8n npm installation guidance](https://docs.n8n.io/deploy/host-n8n/install-options/install-with-npm/) and [official releases](https://github.com/n8n-io/n8n/releases).
- [n8n HTTP Request node](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/) and [Edit Fields node](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.set/).
- [n8n security advisories](https://github.com/n8n-io/n8n/security/advisories).
- [FastAPI](https://fastapi.tiangolo.com/), [uv](https://docs.astral.sh/uv/), [SQLAlchemy](https://docs.sqlalchemy.org/), and [PostgreSQL 17](https://www.postgresql.org/docs/17/).
