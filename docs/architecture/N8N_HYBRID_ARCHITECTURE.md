# n8n Hybrid Architecture (conditional proposal)

## Current state

This is a proposed integration, not a running system. On 2026-12-12 the exact npm graph security gate is `N8N_SECURITY_GATE_BLOCKED`. n8n is not installed, configured, listening, connected to PostgreSQL, or imported with workflows. Keep the native scheduler, one-shot dispatcher, PostgreSQL automation model, worker, API, and dashboard intact.

## Responsibility boundary after a future gate pass

```mermaid
flowchart LR
  N[n8n schedule and visual orchestration] -->|narrow service identity; idempotent enqueue| A[FastAPI authorization and business rules]
  A --> P[(PostgreSQL application state)]
  P --> W[Existing allowlisted native worker]
  W --> P
  D[React dashboard] -->|read-only live contracts| A
```

- n8n may own triggers and visual orchestration only for schedules explicitly assigned to it.
- FastAPI remains the authorization, validation, idempotency, and business-logic boundary.
- PostgreSQL remains the authoritative workflow/run/attempt/task/event store.
- The existing native worker owns trusted handler execution and retry/fencing semantics. n8n must not run a second copy of handlers or create another job queue.
- The existing operator bearer token is too broad for service use. A separate scoped enqueue-only identity and durable mapping of n8n execution ID to application run ID are required before integration.
- Stable schedule occurrence idempotency must survive n8n retries. Exactly-once external side effects are not promised.
- Each active workflow has one schedule owner. Disable its native `workflow_schedules` entry transactionally/operationally and verify that state before activating the corresponding n8n trigger. Switching back requires the inverse sequence.

## Runtime and fallback

Current n8n provider status is **not installed / security blocked**. Native code is preserved; R1 reported a successful one-shot PostgreSQL dispatch. No persistent Windows Task Scheduler task or Linux systemd timer is registered/activated. Do not describe either provider as currently online based on code presence or API health.

## Long-running handlers

The worker uses a 90-second lease and does not renew it while a handler is running. The short WF-00 network checks do not validate long-running safety. Before research, scraping, article generation, or visual generation, verify bounded lease renewal, heartbeat expiry, fencing, cooperative cancellation, actual timeout behavior, retry safety, and idempotency for external effects.

## Activation prerequisites

1. The exact supported distribution and lockfile pass the security policy with no unresolved applicable Critical/High findings.
2. Native Windows compatibility, Node runtime, PostgreSQL support, licensing, configuration and n8n instance audit are verified.
3. An isolated least-privilege n8n database and narrow FastAPI service identity are implemented and verified.
4. The static WF-00 proposal is validated against the installed version, imported inactive, and manually tested before any schedule activation.
5. Single-provider ownership, persistence, correlation, retry, unauthorized access, and restart behavior are exercised end to end.

See [ADR-008](../decisions/ADR-008-N8N-HYBRID-ORCHESTRATION.md), [security reassessment](../security/N8N_SECURITY_REASSESSMENT.md), and [M0.4 blocker register](../milestones/M0_4_BLOCKER_REGISTER.md).
