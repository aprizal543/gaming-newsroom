# M0.3 Blocker Register

Reviewed 2026-12-11. Status details and actual evidence: [M0.3 verification report](M0_3_VERIFICATION_REPORT.md).

| ID | Status | Evidence / impact | Exit condition |
|---|---|---|---|
| A-01 | BLOCKED | Manual-run, cancel and schedule mutation APIs return HTTP 403; no authentication/authorization/audit boundary exists. Dashboard write controls remain disabled. | Implement approved identity, role checks, CSRF where applicable and auditable mutations. |
| A-02 | PARTIAL | Native polling scheduler and one worker dispatch/complete test WF-00; schedule de-dupe and concurrent `SKIP LOCKED` claims pass PostgreSQL tests. | Add lease renewal for long work, cancellation semantics, process crash/restart recovery proof, and real API-created manual schedules/runs. |
| A-03 | BLOCKED | No kill-and-recover worker process experiment or persistent history check across a supervised restart. Lease expiry/fencing are integration-tested at DB level. | Execute scoped synthetic run, restart processes, verify retained events/attempts and stale fence under supervised runtime. |
| A-04 | BLOCKED | APScheduler 3.11.3 remains blocked by HIGH GHSA-2r6w-vc63-g3hx. Its old evidence remains unchanged; it is not installed or used. | Reassess only after patched release and clean exact graph. Native engine is separate. |
| A-05 | BLOCKED | Linux runtime has not been executed. Windows PowerShell scripts cover project-owned start/stop. | Verify under a native Linux environment before claiming portability. |
| F-01 | BLOCKED | Lighthouse and axe were not available in the existing locked toolchain; C: headroom was only 3.35 GiB, so no heavy tooling was added. | Run approved local production audit when resource guardrails permit. |
| F-02 | BLOCKED | Existing Chromium only; Firefox/WebKit binaries absent and not installed. | Use already-approved browser runtimes when available. |
| F-03 | NOT RUN | Screen-reader/manual WCAG review not performed. | Perform with a compatible assistive technology and document scope. |

No unrelated database objects or PostgreSQL service configuration were changed. No APScheduler finding is treated as resolved.
