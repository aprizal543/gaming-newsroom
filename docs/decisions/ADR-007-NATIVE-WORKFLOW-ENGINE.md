# ADR-007: Native PostgreSQL Workflow Engine

- Status: Accepted for local M0.3 prototype; production remains blocked
- Date: 2026-12-11

## Decision

Use FastAPI for read-only management views, PostgreSQL as the durable source of workflow definitions, schedules, runs, attempts, events and runtime heartbeats, and two native Python processes for schedule polling and job execution. The engine uses only the Python standard library, existing SQLAlchemy/Psycopg and PostgreSQL. APScheduler remains an inactive candidate blocked by GHSA-2r6w-vc63-g3hx; its prior security evidence is unchanged.

The scheduler is not part of FastAPI lifespan. It polls at a validated default five seconds, locks due schedule rows using `FOR UPDATE SKIP LOCKED`, creates the run and advances the next timestamp in one transaction. Fixed intervals only are supported. Missed ticks are coalesced to one run for the earliest due occurrence, while `next_run_at` advances to the first future slot. Duplicate schedule occurrence is unique in PostgreSQL.

One worker process claims one run per transaction with `FOR UPDATE SKIP LOCKED`, commits the claim, and executes an allowlisted synchronous handler outside the transaction. Claims carry a 90-second lease and monotonic fencing token. Expired leases are recovered before the next claim; a stale completion is rejected by owner/token checks. A test-owned subprocess was terminated abruptly after claim, then a replacement worker recovered the expired lease and completed attempt two with durable attempt/event history. The current WF-00 calls loopback liveness/readiness with a 3-second per-request timeout and has no external write side effects. There is no lease renewal; long-running handlers must not be registered until renewal is implemented. Pending cancellation is immediate; active cancellation is cooperative after the handler returns or lease recovery runs, and never forcibly terminates Python. Retry is bounded by per-run `max_attempts` (seeded/default 3) and exponential delay with bounded jitter, and only classified transient errors retry. Execution is at-least-once; fencing protects database state, not external side effects.

## Security and limitations

Read API endpoints are available. Mutation endpoints require the out-of-band `AUTOMATION_API_TOKEN` bearer secret (minimum 32 characters), compared in constant time; missing/weak config fails closed and invalid credentials receive 401. PostgreSQL integration tests cover authenticated manual run, idempotency, and cancel, including persistent run events. Schedule updates have structured log audit but no durable schedule-specific event table. This shared secret is not individual identity or role-based access control. Local script starts are opt-in, loopback is used for backend checks, and process control uses project state records plus executable/command identity. A local OS user with database application-role access can still modify the database; this prototype is not a production multi-user boundary.

Fixed intervals, bounded schedule batches (100), one worker, process-level polling, no calendar/cron/DST semantics, no distributed leader, no worker cancellation of in-flight HTTP, and no Linux run evidence are accepted prototype limits. PostgreSQL row locks and unique constraints provide cross-process dispatch/claim coordination. Failure after an external effect but before database commit can repeat that effect; future handlers need idempotent providers and reconciliation.

## Alternatives and extension points

APScheduler remains blocked until a vendor-patched release and exact audited graph clear the existing gate; do not clear its original finding because this engine exists. Keep scheduler/worker behind the current allowlist and PostgreSQL contracts so a future scheduler can dispatch IDs without owning workflow state. Add renewal, per-user identity/roles, durable schedule audit records, handler deadlines, richer attempt transitions and cursor pagination before production use.
