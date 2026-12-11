# System Architecture

## Current state

M0.3 adds a native PostgreSQL polling scheduler, a single-concurrency allowlisted worker, durable run/attempt/task/event/heartbeat records, read-only automation APIs and a live dashboard adapter. The scheduler is a separate process from FastAPI. APScheduler remains a security-blocked inactive candidate; its gate and findings are unchanged. Mutation APIs remain disabled until authentication and authorization exist. This milestone is a local prototype, not production readiness.

## System context

```mermaid
flowchart LR
  Editor[Local operator] --> UI[React dashboard]
  UI -->|Read-only LIVE| API[FastAPI loopback]
  API --> DB[(PostgreSQL gaming_newsroom)]
  S[Native fixed-interval scheduler] -->|transaction + row lock| DB
  DB -->|SKIP LOCKED + fencing| W[One native worker]
  W -->|allowlisted WF-00| API
  W --> DB
  UI -. isolated fixtures .-> DEMO[DEMO mode]
```

## Responsibilities and state

- **FastAPI** validates and serves contracts, health and read-only automation status/history. No scheduler is in its lifespan.
- **PostgreSQL** is authoritative for workflow definitions/schedules, due times, run idempotency, attempts, task results, events, lease/fence state and runtime heartbeats, all under `gaming_newsroom`.
- **Scheduler** polls fixed intervals at five seconds by default, bounds each batch to 100 schedules, and uses PostgreSQL time and row locks. It coalesces missed ticks into one oldest-due occurrence, advances to the first future slot in the same transaction, and relies on a unique schedule occurrence key across processes.
- **Worker** claims one item with `FOR UPDATE SKIP LOCKED`, commits before handler execution, tracks attempts/lease/fence, and only calls allowlisted trusted handlers. Current WF-00 checks local FastAPI liveness and readiness and persists task durations/results and sanitized failures.
- **Dashboard** separates deterministic DEMO fixtures from LIVE API data; LIVE failures render an error and never fall back to fixtures. Writes are disabled.

Revision `20261211_0002` added workflow tables; `20261211_0003` added schedule occurrence identity, `available_at`, fence/cancel fields, attempt history, heartbeat metadata and claim indexes. Revision `20261211_0004` bounds intervals and retries. Migrations run as the app role using the administrator-provisioned schema; the app has no database-level CREATE. Persist timestamps in UTC and format user-facing values as Asia/Jakarta.

## Execution semantics

Execution is at-least-once, not exactly-once. PostgreSQL transaction locks prevent duplicate schedule dispatch and concurrent claims. A 90-second lease is fenced on reclaim; stale attempts cannot update current run state. The current health handler has a per-request 3-second network timeout and no external write effects. There is no lease renewal or safe forced cancellation for long-running handlers; do not register such work yet. Only explicitly classified transient failures retry, with at most the run's configured attempt limit and bounded exponential delay/jitter. Permanent readiness/contract failures fail the run.

## Security and limits

Read routes are available. Manual run, cancel and schedule mutation routes return 403 until authentication/authorization and audit behavior are implemented. Process scripts bind web services to loopback, record ownership identity, and request graceful worker/scheduler shutdown. Dashboard inputs cannot supply code, SQL or shell expressions. Runtime logs contain error categories/types, not URLs, credentials or tracebacks.

Intervals only; no cron, DST scheduler, durable external-effect reconciliation, cursor pagination, active-handler cancellation, or multi-worker tuning is complete. Scheduler stop/restart and a scheduled WF-00 were live-exercised on Windows. Linux portability is described but not runtime-verified. n8n and Prefect remain inactive historical candidates.

See [ADR-007](../decisions/ADR-007-NATIVE-WORKFLOW-ENGINE.md), [engine detail](NATIVE_WORKFLOW_ENGINE.md), and [M0.3 evidence](../milestones/M0_3_VERIFICATION_REPORT.md).
