# M0.2 Blocker Register

Reviewed 2026-12-11. See [verification report](M0_2_VERIFICATION_REPORT.md) for live evidence. Historical reports remain unchanged.

| ID | Status | Finding | Next action |
|---|---|---|---|
| B-01 | CLOSED | Local owner provisioning verified. App identity, schema ownership/grants, Alembic head, database objects, transaction rollback and API readiness verified. | None for M0.2 database foundation. |
| B-02 | BLOCKED | APScheduler 3.11.3 candidate has unresolved HIGH GHSA-2r6w-vc63-g3hx; gate remains closed. It was not installed or executed. | Reassess after patched upstream release and clean exact dependency audit. |
| B-03 | PARTIAL | Durable PostgreSQL worker, task outcomes, bounded retries, read-only automation APIs and forced-expiry fencing are verified. Write actions return 403. Scheduler/cron execution and actual process-kill/restart recovery remain unverified. | Add protected API control plane and prove restart recovery before enabling business schedules. |
| B-04 | NOT RUN | Lighthouse and automated axe/WCAG audit not collected. | Run using approved local tooling while preserving disk guardrails. |
| B-05 | PARTIAL | Native worker PID ownership was checked; stop file led to graceful worker exit. Backend and dashboard shutdown still use their existing bounded process lifecycle; no worker kill/recovery test was performed. | Verify graceful shutdown or bounded owner-checked termination for each service and test lease recovery after an interrupted run. |
| B-06 | NOT VERIFIED | Runtime-role catalog flags and database/schema grants were verified. The app role cannot inspect stored password verifier format; SCRAM-SHA-256 was not independently confirmed. | An authorized owner may verify locally without sharing verifier or credentials. |

No PostgreSQL service/configuration changes or unrelated database access occurred. The test runner confirmed secret scan and ignore coverage; no credentials were printed.
