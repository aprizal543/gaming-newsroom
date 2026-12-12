# Automation API Contract

## Implementation boundary

Automation reads use PostgreSQL. Mutation routes require `Authorization: Bearer <token>` backed by `AUTOMATION_API_TOKEN` with at least 32 characters. Missing or weak server configuration fails closed with HTTP 503; missing or incorrect credentials return HTTP 401. The token is compared in constant time and is never returned or logged. Dashboard LIVE mode reads health and automation GET endpoints without falling back to demo fixtures; dashboard write controls remain disabled.

### Conditional n8n integration (not implemented)

The M0.4 security gate currently blocks n8n installation and execution. The existing operator bearer token is not approved for n8n because it authorizes broad management mutations. Before any provider switch, add a narrowly scoped service identity and enqueue-only operation, durable external execution reference, and correlation mapping. Preserve the existing idempotency contract and enforce one schedule owner per workflow. Do not put credentials in workflow JSON or expose them to the browser. This section describes a required future boundary; it is not an available API contract.

## Routes

| Method and route | Behavior | Status |
|---|---|---|
| `GET /api/v1/automation/status` | Scheduler, worker and database heartbeat status; no secrets | Implemented |
| `GET /api/v1/workflows` | Allowlisted definitions | Implemented; currently unpaginated |
| `GET /api/v1/workflows/{workflow_id}` | Definition and safe schedule summary | Implemented |
| `POST /api/v1/workflows/{workflow_id}/runs` | Queue a manual run with idempotency key | Bearer-authenticated; PostgreSQL integration verified |
| `GET /api/v1/workflow-runs` | Workflow/status filter and bounded limit | Implemented; no cursor or time filter |
| `GET /api/v1/workflow-runs/{run_id}` | Run, attempts and sanitized event detail | Implemented |
| `POST /api/v1/workflow-runs/{run_id}/cancel` | Cancel queued work or request cooperative active cancellation | Bearer-authenticated; PostgreSQL integration verified |
| `GET /api/v1/schedules` | List schedules | Implemented |
| `PATCH /api/v1/schedules/{schedule_id}` | Enable or disable an existing schedule | Bearer-authenticated; PostgreSQL integration verified |

## Semantics and limitations

- Manual-run idempotency requires `Idempotency-Key` (1 to 160 characters); PostgreSQL uniqueness is `(workflow_id, idempotency_key)`. Concurrent or replayed requests return the existing run.
- Runs use at-least-once semantics. Expired leases are recovered before a new claim; fencing prevents stale workers from overwriting newer database state, but cannot undo external effects.
- Pending and retry-wait cancellation is immediate. Active cancellation sets `cancel_requested` and resolves when the handler returns or its lease expires. A handler is never forcibly terminated.
- Retries are bounded with exponential backoff; only classified transient failures retry.
- Errors use the safe envelope `{ "error": { "code", "message", "request_id" } }`; credentials, stack traces, raw provider payloads and connection strings are excluded.
- The shared bearer secret proves possession of the project operator token; it does not provide individual identities or role separation. Run creation and cancellation persist run events. Schedule changes are logged after commit with request correlation and schedule ID; there is no durable schedule-specific audit table yet. Do not enable mutation routes on a public interface.
- Persisted timestamps are timezone-aware UTC; the dashboard displays Asia/Jakarta time.
- Run history has a bounded limit (default 25, max 100) with workflow and status filters, but no cursor or UTC date filters yet.

The health endpoints `GET /api/v1/health/live` and `/api/v1/health/ready` are implemented. PostgreSQL API tests verified invalid-token rejection, idempotent run creation, cancellation with durable run events, and an authenticated schedule update. No operator token is configured in the local runtime, so live server mutation was not enabled during this verification.

FastAPI OpenAPI is exported in [`openapi.json`](openapi.json). Dashboard API types are maintained in `apps/dashboard/src/adapters/api.ts` without a code-generation dependency.
