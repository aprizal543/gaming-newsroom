# Native Workflow Engine

## Process model

FastAPI only serves health and read-only automation APIs. Start the independent scheduler and one worker with `scripts/start-automation.ps1`, or the full local stack with `scripts/start-dev.ps1 -IncludeAutomation`. Stop them through `scripts/stop-automation.ps1` or `scripts/stop-dev.ps1`. No APScheduler, n8n, Prefect, Docker or external broker is used.

```mermaid
flowchart LR
  S[Native scheduler] -->|row lock + unique occurrence| DB[(PostgreSQL gaming_newsroom)]
  DB -->|SKIP LOCKED claim + fence| W[Single native worker]
  W -->|allowlisted WF-00| API[FastAPI loopback health]
  W -->|attempts, tasks, events, heartbeat| DB
  UI[React LIVE dashboard] -->|GET only| API
```

## Persistence and policy

Revision `20261211_0003` adds schedule occurrence identity, `available_at`, lease fencing/cancel metadata, `workflow_attempts`, runtime heartbeats and the claim index. Revision `20261211_0004` enforces a 1–86,400 second interval bound and at most five attempts at the database boundary. Both are additive and use the existing administrator-provisioned schema; runtime migrations require schema `CREATE` but no database-level `CREATE`. Persisted timestamps are timezone-aware UTC. The dashboard formats times in Asia/Jakarta.

Only fixed intervals from 1 through 86,400 seconds are eligible. Database `now()` determines due state. Poll interval is 5 seconds by default (scheduler accepts 1–60 seconds); each poll considers at most 100 schedules. If multiple intervals were missed, the engine creates one run for the oldest due occurrence and advances `next_run_at` to the first future interval. A unique `(schedule_id, schedule_occurrence)` prevents duplicate runs.

The worker processes one task at a time and holds a project-specific PostgreSQL advisory lock to enforce one worker process across hosts. It atomically locks/claims pending or due retry work and writes an attempt/lease/fence in a short transaction. It runs only a registered handler after commit. Current WF-00 is read-only HTTP to loopback health endpoints, with a 3-second timeout per request and sanitized error categories. A failed readiness check fails the workflow. Retryable transport/selected server failures retry at most `max_attempts` (database constraint: 1–5), with bounded exponential delay and jitter. Fixed intervals are database-bounded to 1–86,400 seconds. Permanent readiness/contract errors do not retry. Expired attempts are recovered and fenced before reclaim. The worker heartbeat is refreshed while polling and records the last successful run.

Semantics are at-least-once. A stale worker cannot commit over a newer fence, but database fencing cannot undo or deduplicate external effects. Mutation APIs use an out-of-band bearer token (`AUTOMATION_API_TOKEN`, minimum 32 characters) with constant-time comparison and fail closed if missing/weak. Pending cancellation is immediate; running cancellation is cooperative and finalized after handler return or lease expiry. A controlled child-process crash test verified expired-lease recovery, fencing, retained attempt/event history, and successful replacement-worker execution. Lease renewal, cursor pagination, per-user identity/roles, and external side-effect reconciliation are not implemented. Cron/time-zone scheduling, arbitrary code, and user-defined handlers are intentionally unsupported.

## Native Linux

The Python entry point is `python -m app.modules.automation.runner scheduler` or `worker` from `apps/backend`, using the same pinned `uv.lock`, `DATABASE_URL` in a protected environment file, and project-owned PostgreSQL role. On Linux, use a local service supervisor with one worker and graceful SIGTERM; do not expose the API beyond loopback in development. Linux lifecycle, permissions and process cleanup have not been executed or verified in this milestone. Do not place connection strings on command lines or in logs.
