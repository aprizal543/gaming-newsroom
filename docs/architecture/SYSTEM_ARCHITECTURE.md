# System Architecture

## Current state

M0.3-R1 provides a native PostgreSQL polling scheduler, one-shot dispatcher, single-concurrency allowlisted worker, durable run/attempt/task/event/heartbeat records, bearer-authenticated management mutations and a live dashboard adapter. The scheduler is a separate process from FastAPI. For M0.4, n8n reassessment is owner-approved, while installation and execution remain prohibited until the exact dependency security gate passes and secure configuration is verified. APScheduler remains blocked and Prefect remains inactive. The n8n security gate is currently blocked; n8n is not installed or running. This is a local development system, not production readiness.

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
  N[n8n proposed provider\nnot installed: gate blocked] -. only after gate .->|scoped authenticated enqueue| API
  UI -. isolated fixtures .-> DEMO[DEMO mode]
```

## Responsibilities and state

- **FastAPI** validates and serves contracts, health and automation status/history. Bearer-authenticated management mutations are implemented; no scheduler is in its lifespan. A narrow n8n service identity and enqueue-only interface are not implemented.
- **PostgreSQL** is authoritative for workflow definitions/schedules, due times, run idempotency, attempts, task results, events, lease/fence state and runtime heartbeats, all under `gaming_newsroom`.
- **Scheduler** polls fixed intervals at five seconds by default, bounds each batch to 100 schedules, and uses PostgreSQL time and row locks. It coalesces missed ticks into one oldest-due occurrence, advances to the first future slot in the same transaction, and relies on a unique schedule occurrence key across processes.
- **Worker** claims one item with `FOR UPDATE SKIP LOCKED`, commits before handler execution, tracks attempts/lease/fence, and only calls allowlisted trusted handlers. Current WF-00 checks local FastAPI liveness and readiness and persists task durations/results and sanitized failures.
- **Dashboard** separates deterministic DEMO fixtures from LIVE API data; LIVE failures render an error and never fall back to fixtures. Write controls remain disabled.
- **Scheduling ownership** is exclusive per workflow. Native scheduler/dispatcher are retained fallback providers. Do not activate n8n alongside native schedule dispatch for the same workflow.

Revision `20261211_0002` added workflow tables; `20261211_0003` added schedule occurrence identity, `available_at`, fence/cancel fields, attempt history, heartbeat metadata and claim indexes. Revision `20261211_0004` bounds intervals and retries. Migrations run as the app role using the administrator-provisioned schema; the app has no database-level CREATE. Persist timestamps in UTC and format user-facing values as Asia/Jakarta.

## Execution semantics

Execution is at-least-once, not exactly-once. PostgreSQL transaction locks prevent duplicate schedule dispatch and concurrent claims. A 90-second lease is fenced on reclaim; stale attempts cannot update current run state. The current health handler has a per-request 3-second network timeout and no external write effects. There is no lease renewal or safe forced cancellation for long-running handlers; do not register such work yet. Only explicitly classified transient failures retry, with at most the run's configured attempt limit and bounded exponential delay/jitter. Permanent readiness/contract failures fail the run.

## Security and limits

Read routes are available. Manual run, cancel and schedule mutation routes return 403 until authentication/authorization and audit behavior are implemented. Process scripts bind web services to loopback, record ownership identity, and request graceful worker/scheduler shutdown. Dashboard inputs cannot supply code, SQL or shell expressions. Runtime logs contain error categories/types, not URLs, credentials or tracebacks.

Intervals only; no cron, DST scheduler, durable external-effect reconciliation, cursor pagination, active-handler termination, or multi-worker tuning is complete. The worker lease is 90 seconds and is not renewed while handlers execute; long-running handlers must remain out of scope until renewal, cancellation, timeout and effect idempotency are verified. Scheduler stop/restart and scheduled WF-00 were live-exercised on Windows per R1 evidence. Linux portability is described but not runtime-verified. n8n reassessment is conditional and currently blocked; Prefect remains inactive.

See [ADR-007](../decisions/ADR-007-NATIVE-WORKFLOW-ENGINE.md), [ADR-008](../decisions/ADR-008-N8N-HYBRID-ORCHESTRATION.md), [engine detail](NATIVE_WORKFLOW_ENGINE.md), [n8n hybrid boundary](N8N_HYBRID_ARCHITECTURE.md), and [M0.3-R1 evidence](../milestones/M0_3_R1_VERIFICATION_REPORT.md).
