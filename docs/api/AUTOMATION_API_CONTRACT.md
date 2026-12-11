# Automation API Contract

## Implementation boundary

Read-only automation status, workflow definition, run history and schedule routes are implemented against PostgreSQL. Run creation, cancellation and schedule mutation routes return HTTP 403 by design. Workflow write controls stay disabled until authentication/authorization and request auditing exist. Dashboard LIVE mode reads health plus automation GET endpoints and never replaces failures with demo fixtures.

## Planned routes

| Method and route | Intended behavior | Status |
|---|---|---|
| `GET /api/v1/automation/status` | Scheduler/worker/database heartbeat status; no secrets | Implemented (live DB) |
| `GET /api/v1/workflows` | Allowlisted definitions | Implemented (live DB; currently unpaginated) |
| `GET /api/v1/workflows/{workflow_id}` | One allowlisted definition and safe schedule summary | Implemented (live DB) |
| `POST /api/v1/workflows/{workflow_id}/runs` | Queue a manual run using an idempotency key | Disabled |
| `GET /api/v1/workflow-runs` | Filter by workflow/status; bounded limit | Implemented (live DB; no cursor/time filter) |
| `GET /api/v1/workflow-runs/{run_id}` | Run, attempts and sanitized event detail | Implemented (live DB) |
| `POST /api/v1/workflow-runs/{run_id}/cancel` | Cancel queued work; active work cooperatively checks cancellation | Disabled |
| `GET /api/v1/schedules` | List schedules | Implemented (live DB) |
| `PATCH /api/v1/schedules/{schedule_id}` | Pause/resume or edit validated trigger | Disabled |

## Current behavior and remaining contract gaps

- Pagination target: cursor-based `limit` (default 25, max 100) and opaque `next_cursor`; stable order by `created_at DESC, id DESC`. Current run history uses a bounded `limit` only and does not yet return a cursor.
- Current filters: exact workflow ID and status. UTC date filters remain planned.
- Manual-run idempotency target: require `Idempotency-Key` (1–160 visible ASCII characters); uniqueness is `(workflow_id, idempotency_key)`. Return the existing run for a replay. The write route is disabled and does not enqueue.
- Concurrency: database transaction/row lock or atomic `UPDATE ... RETURNING` claims a pending run. A lease and owner heartbeat prevent simultaneous claims. Expired leases are reconciled before requeue; this does not guarantee exactly-once external effects.
- State transitions: `PENDING → RUNNING → RETRY_WAIT | WAITING_REVIEW | SUCCEEDED | FAILED`; queued states may cancel; active synchronous work cannot be forcibly cancelled. See the Python state machine.
- Retry: bounded attempts and exponential backoff; only classified transient failures retry.
- Errors: `{ "error": { "code", "message", "request_id", "details?" } }`; never return credentials, stack traces, raw provider payloads or connection strings.
- Authentication: all write endpoints require authenticated editor/operator role, CSRF protection for cookie sessions, and audit events. They remain disabled until those controls are implemented.
- External side effects: future provider/CMS adapters must send stable idempotency keys and reconcile ambiguous timeouts before retrying.
- Times: persist timezone-aware UTC; present `Asia/Jakarta` in the dashboard.

`GET /api/v1/health/live` and `GET /api/v1/health/ready` are implemented. Automation reads were live-checked against the project database: status and workflow list returned HTTP 200; manual run returned HTTP 403. Not every filter, pagination, and error boundary has full contract testing yet.

FastAPI OpenAPI is exported to [`openapi.json`](openapi.json). The current dashboard adapter defines the matching read-only automation types in `apps/dashboard/src/adapters/api.ts`; no code generator dependency was added.
