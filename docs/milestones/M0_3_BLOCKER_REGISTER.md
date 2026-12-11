# M0.3 Blocker Register

Reviewed 2026-12-11. Status details and actual evidence: [M0.3 verification report](M0_3_VERIFICATION_REPORT.md).

| ID | Status | Evidence / impact | Exit condition |
|---|---|---|---|
| A-01 | PARTIAL | Bearer-authenticated mutation routes have constant-time token comparison, a 32-character minimum and fail-closed missing/weak config. PostgreSQL integration test verifies valid/invalid auth, idempotent manual run, cancellation, and durable events. No operator token is configured in the local runtime; the dashboard controls remain disabled. This is shared-secret operator auth, not per-user roles. | Configure the secret out of band for an explicitly local operator session; add individual identity/roles before multi-user/public use. |
| A-02 | PARTIAL | Native scheduler/worker, authenticated manual dispatch and schedule update, cancellation state transitions, schedule de-dupe and concurrent `SKIP LOCKED` claims pass PostgreSQL tests. | Add lease renewal for long work, durable schedule-specific audit records and full pagination/filter contract. |
| A-03 | CLOSED | Test-owned child worker process exited abruptly after claiming a synthetic run. After setting its lease expired, a replacement worker recovered it, completed attempt 2, retained attempt 1 failure plus `LEASE_EXPIRED`/success events, and persisted final history. | No remaining acceptance action for bounded lease-expiry recovery; multi-process reboot scenario remains NOT RUN. |
| A-04 | BLOCKED | APScheduler 3.11.3 remains blocked by HIGH GHSA-2r6w-vc63-g3hx. Its old evidence remains unchanged; it is not installed or used. | Reassess only after patched release and clean exact graph. Native engine is separate. |
| A-05 | BLOCKED | Linux runtime has not been executed. Windows PowerShell scripts cover project-owned start/stop. | Verify under a native Linux environment before claiming portability. |
| F-01 | BLOCKED | Lighthouse and axe were not available in the existing locked toolchain; C: headroom was only 3.35 GiB, so no heavy tooling was added. | Run approved local production audit when resource guardrails permit. |
| F-02 | BLOCKED | Existing Chromium only; Firefox/WebKit binaries absent and not installed. | Use already-approved browser runtimes when available. |
| F-03 | NOT RUN | Screen-reader/manual WCAG review not performed. | Perform with a compatible assistive technology and document scope. |

No unrelated database objects or PostgreSQL service configuration were changed. No APScheduler finding is treated as resolved.
