# System Architecture

## System context

AI Gaming Newsroom automates the flow from discovery of gaming news sources through research, editorial approval, and eventual CMS publishing. The diagrams below show the target M0 boundary. The backend is implemented; n8n and PostgreSQL live integration are not active because their security/credential gates remain blocked.

```mermaid
flowchart LR
    Operator[Local operator] --> N8N[n8n orchestration]
    N8N -->|HTTP on loopback| API[FastAPI business API]
    API -->|SQLAlchemy / Psycopg| DB[(Project PostgreSQL database)]
    N8N -->|internal state| SQLite[(Project-local SQLite)]
    API -->|structured logs| Logs[Local process logs]
```

## Component responsibilities

- **n8n:** schedules and coordinates workflow steps, calls versioned API contracts, applies bounded retries, and exposes workflow execution outcomes. It does not own core business rules or long-term domain data.
- **FastAPI:** validates requests, owns business rules, performs persistence, and publishes stable health/system and future domain APIs.
- **PostgreSQL:** will store application data in `gaming_newsroom_db`, owned by a dedicated `NOLOGIN` role. Runtime connections use `gaming_newsroom_app`, not a PostgreSQL superuser. Provisioning is pending authorized local credentials.
- **n8n SQLite:** will store only n8n internal workflow, credential, and execution state under `.runtime/n8n` after a candidate passes security and lifecycle review. n8n is not installed in this partial M0 state.
- **Scripts:** prepare process-local runtime variables, enforce loopback defaults, record owned process IDs, and stop only those processes.

## M0 data flow

```mermaid
sequenceDiagram
    participant Op as Operator
    participant N as n8n WF-00
    participant A as FastAPI
    participant P as PostgreSQL
    Op->>N: Run manual health workflow (target flow)
    N->>A: GET /api/v1/health/live
    A-->>N: 200 alive
    N->>A: GET /api/v1/health/ready
    A->>P: SELECT 1
    P-->>A: readiness result
    A-->>N: 200 ready or 503 unavailable
    N-->>Op: PASS or FAIL per check
```

## Security boundaries

- All project web services bind to `127.0.0.1`; there is no public tunnel.
- n8n uses a unique persisted encryption key and local user folder. The key, SQLite database, credential exports, and real environment files are excluded from Git.
- PostgreSQL is accessed through loopback by the project. Existing service-wide bind configuration is outside M0 scope and will not be modified.
- Application output contains only allow-listed non-sensitive system information. Logs carry a request ID but never a connection string or secret.
- The backend stays independently runnable and testable when n8n is stopped.

## Native development strategy

Node.js 24 LTS is unpacked from the official Windows x64 ZIP to `.runtime/node`. PowerShell activation sets PATH and cache/temp variables only for the current process. Python packages, Node packages, n8n state, and temporary files remain on drive D where practical.

## Database isolation

Create `gaming_newsroom_db`, `gaming_newsroom_owner` (`NOLOGIN`), and `gaming_newsroom_app` only when project-authorized PostgreSQL admin credentials are available through a local interactive session. The owner role owns the isolated database; the app role receives access only to the project schema. No existing database or PostgreSQL configuration is changed. Alembic owns only this project's schema history.

## Future integrations

Future workflow lanes will call FastAPI contracts for discovery, research, content generation, visual assets, editorial review, and publishing. Secrets for paid APIs and CMS credentials are out of M0 scope.

## Product reference

The referenced [T4mpat Topup articles page](https://ttopup.id/articles) was reviewed on 2026-12-11. Its article index exposes title/description search, category filters (`Panduan`, `Event`, `Kode redeem`, `Promo`), publication dates, featured labels, and view counts. M0 does not implement that UI or content model; M1 should confirm which editorial and publication metadata the target CMS can accept before defining contracts.

## Workflow engine lifecycle and migration

Native npm installation remains on n8n 2.x because current official documentation says 3.x and later are not published to npm. Keep business rules and payload contracts in Python and versioned files so workflow orchestration can move to a supported deployment path later. Do not treat native n8n 2.x as production-ready until support, update, and security operations are reviewed for the deployment target.
