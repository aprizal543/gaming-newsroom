# M1 Handoff

M1 must not start yet. Original M0 remains `M0_NATIVE_FOUNDATION_PARTIAL_WITH_VERIFIED_BLOCKERS`; M0.1 ends as `M0_1_ORCHESTRATOR_REASSESSMENT_BLOCKED`. Historical M0 reports and the original n8n audit/WF-00 evidence are retained.

## Required actions before M1

1. **Close PostgreSQL blocker B-01 locally:** an authorized administrator runs the commands in [M0_DATABASE_SETUP.md](M0_DATABASE_SETUP.md) from the repo root, using hidden prompts. Do not send credentials through chat. Verify `gaming_newsroom_db`, `gaming_newsroom_app`, least privilege, application-role `SELECT 1`, Alembic upgrade, and FastAPI readiness 200. Do not modify existing databases or PostgreSQL service configuration.
2. **Reassess workflow engine B-03:** wait for a supported Prefect dependency resolution that removes the unresolved `orjson` security issue, then lock and audit the full Windows/Python 3.12 graph before installation. Do not use the current `infrastructure/prefect` project with `uv sync`; it is resolver/audit evidence only. Do not fall back to n8n automatically.
3. **Resume the M0.1 plan:** after a clean gate, install only to the project-local Prefect environment, implement WF-00, execute scenarios A–E, verify API/UI loopback-only binding and persistence, then rerun backend and script regression checks. No runtime result can be backdated to this blocked turn.
4. **Close M0/M0.1 acceptance evidence** before discussing M1. Keep database and orchestration readiness distinct. Only then define a business slice for Mobile Legends: Bang Bang, Free Fire, or PUBG Mobile.

## Suggested next work after blockers close

Begin M1 with discovery/source catalog contracts, editorial metadata, duplicate detection boundaries, provenance, and quality controls. Confirm writable target CMS fields against the product reference; search/category/publication date/featured/view fields seen in an index do not imply all are writable. Keep scraping, paid AI APIs, generated imagery, frontend, storage, and publishing out of M0.1.
