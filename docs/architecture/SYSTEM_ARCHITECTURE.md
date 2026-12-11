# System Architecture

## Current milestone boundary

This document reflects the M0.1 reassessment as of 2026-12-11. FastAPI remains the implemented application boundary. PostgreSQL application objects remain unprovisioned pending authorized administrator access. The previous native n8n runtime was not installed; its JSON, lock, security gate, and M0 evidence are retained as inactive historical artifacts. Prefect 3.9.7 was resolved and audited but is not installed or adopted because its lock contains unresolved critical `orjson` findings.

```mermaid
flowchart LR
    Operator[Local operator]
    Operator -->|Current M0: PowerShell| API[FastAPI business API\n127.0.0.1:8000]
    API -->|SQLAlchemy / Psycopg| DB[(gaming_newsroom_db\nnot yet provisioned)]
    subgraph inactive[Inactive historical candidate]
        N8N[n8n 2.x\nsecurity/lifecycle gate blocked]
        WF[WF-00 n8n JSON\nnot executed]
        N8N -.-> WF
    end
    subgraph evaluated[Evaluated, not installed]
        P[Prefect 3.9.7\nblocked by orjson audit]
        SQLite[(planned local metadata SQLite)]
        P -.-> SQLite
    end
    P -. proposed HTTP integration .-> API
```

## Responsibility boundaries

- **FastAPI:** API contract, validation, business rules, database access, and domain persistence. It must remain independently runnable and testable.
- **Workflow engine:** future schedule/flow execution, task state, retries, and operator observability. It must call FastAPI contracts instead of duplicating business logic.
- **PostgreSQL:** authoritative application records in the isolated project database, when provisioned. A workflow engine's internal database is not a replacement.
- **Orchestration metadata:** planned project-local SQLite for local Prefect development, only after a future clean security gate. The current Prefect candidate has no runtime metadata database because it has not been installed or run.

## Intended flow data path after a future gate passes

```mermaid
sequenceDiagram
    participant Op as Local operator or schedule
    participant W as Workflow engine (candidate only)
    participant A as FastAPI 127.0.0.1:8000
    participant P as PostgreSQL project DB
    Op->>W: Trigger WF-00
    W->>A: GET /api/v1/health/live
    A-->>W: 200 liveness
    W->>A: GET /api/v1/health/ready
    A->>P: SELECT 1 and identity check
    P-->>A: ready or unavailable
    A-->>W: 200 ready or 503 unavailable
    W-->>Op: success only when required checks pass
```

The proposed WF-00 flow is not implemented or executed while Prefect's security gate is blocked. Existing liveness/readiness semantics remain unchanged.

## Security boundaries

- Development services bind to loopback. No public tunnel, inbound firewall rule, or host listening configuration change is permitted.
- No orchestrator credentials, account, or API keys are configured. Real credentials and local databases remain ignored by Git.
- The existing PostgreSQL service listens on wildcard interfaces according to M0 environment evidence. This is a host-level observation; the project has not changed it.
- Logs and health responses must exclude credentials, environment dumps, and connection URLs.
- Runtime orchestration installation is prohibited while its lock has unresolved high/critical findings. No unverified package override or fork may bypass this gate.

## Native development strategy

Windows 11 native remains the development target; Node.js 24 is project-local for future dashboard work and is unrelated to the Python orchestration gate. The selected Prefect package graph is isolated in `infrastructure/prefect/` and has only been resolved/audited. No Prefect virtual environment, server, worker, or execution exists.

## Database isolation

Provision only `gaming_newsroom_db`, `gaming_newsroom_owner` (`NOLOGIN`), and `gaming_newsroom_app` after the owner runs the project setup interactively with authorized local PostgreSQL credentials. The existing script refuses to touch already existing project target objects. Do not read or change other databases. Alembic owns only this project's schema history.

## Future integrations

Future workflow lanes may call FastAPI contracts for discovery, research, content generation, visual assets, editorial review, and publishing. Scraping, paid AI providers, image generation, client CMS writes, and external credentials are outside M0/M0.1.

## Workflow engine lifecycle and migration strategy

The n8n npm candidate is inactive: the M0.2.50.9 lock audit reported 163 vulnerable package entries, and the official n8n npm guidance says v3+ is not published to npm and npm remains at the final 2.x package. Its JSON and audit evidence stay available for historical review but must not be run.

Prefect is the preferred candidate for a future Python-native reassessment because it provides local server/UI, run/task state, process execution, and schedules. It is **not adopted**: the selected 3.9.7 graph contains `orjson==3.13.0` and four unresolved OSV records. The workflow engine decision remains open until a supported exact dependency graph passes security and compatibility review. APScheduler remains a smaller fallback that would require application-owned run history, retry/approval workflows, and UI. See [ADR-005](../decisions/ADR-005-ORCHESTRATOR-REASSESSMENT.md).
