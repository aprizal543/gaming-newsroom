# ADR-006: Lightweight Native Automation

## M0.2 verification update (2026-12-11)

The application database is locally provisioned and Alembic revision `20261211_0004` is live. The runtime role has no database-level CREATE; therefore revision 0001 was corrected to rely on the administrator-provisioned `gaming_newsroom` schema. APScheduler remains uninstalled and blocked by the unresolved advisory. A PostgreSQL-backed native worker now executes allowlisted WF-00 runs; recurring scheduling and automation APIs remain disabled/unimplemented.

- Status: Accepted with scheduler gate blocked
- Date: 2026-12-11

## Context

The project needs a small scheduler for an MVP-scale editorial workflow while keeping application logic and durable state in FastAPI/PostgreSQL. n8n native 2.x was blocked by lifecycle/security concerns. Prefect's resolved graph and supported deployment boundary did not pass its prior gate. This milestone prohibits executing either engine.

## APScheduler assessment

APScheduler 3.11.3 is the latest stable 3.x release found in upstream release/PyPI metadata. The package declares Python >=3.8, includes Python 3.12 support, runs in-process on Windows/Linux, is MIT licensed, and provides interval/cron triggers, misfire grace, coalescing, per-job concurrency limits, and scheduler shutdown controls.

The upstream security advisory `GHSA-2r6w-vc63-g3hx`, published 2026-12-10, reports unsafe `pickle.loads()` handling in APScheduler 3.x persistent job stores. The reported affected range is 3.0.0 through 3.11.3 and no patched release is listed. The issue's described attack path requires a write-capable adversary against persisted job state. The proposed memory job store rebuilt from PostgreSQL schedules avoids loading persisted scheduler job objects. That is a meaningful deployment mitigation, but the milestone explicitly rejects an unresolved high/critical dependency finding; the package was not added, installed or executed. The exact gate is recorded in `infrastructure/automation/security-gate.json`.

The advisory applies to the Python package/runtime, not a Docker-only distribution. It does not claim that every APScheduler deployment is remotely exploitable; the risk depends on persistent jobstore use and who can modify it. This project still blocks the dependency until a patched release and locked-graph review pass.

## Candidate comparison

| Candidate | Native fit | Security/lifecycle | Effort and maintenance | Cost/vendor coupling | Decision |
|---|---|---|---|---|---|
| APScheduler 3.11.3 | Python process; Windows/Linux; simple interval/cron | High advisory on persistent job stores, no patch found | Low scheduling effort; project must still own durable state | MIT, no hosted dependency | Preferred shape, blocked by gate |
| Standard-library scheduling loop | Fully native Python | No third-party scheduler advisory; must secure and test the implementation | High ongoing cost for cron/DST/misfire/coalescing/restart semantics | No vendor fee | Evaluated and rejected as a silent fallback; it recreates a scheduler and lacks mature trigger behavior |
| n8n native 2.x | Node native, but project requires no Docker | Previous 2.50.9 dependency scan found many vulnerable package entries; npm distribution lifecycle is unsuitable as a long-term deployment decision | Visual builder reduces simple flow authoring; application business logic still needs API | Self-hosted but package lifecycle risk | Inactive historical candidate; never execute |
| n8n Cloud | Hosted service | Provider-managed lifecycle; requires external credentials/network and separate review | Lower local operations, higher integration boundary | Paid/vendor hosted dependency | Not in this milestone and conflicts with offline/local-first constraints |
| Prefect 3.x | Python native candidate | Prior exact dependency graph failed its security review | Rich workflow platform beyond MVP needs | OSS plus optional hosted/cloud service | Inactive and not executed |

## Decision

Keep FastAPI as the owner of business logic and persistence. The intended scheduler role remains scheduling only. PostgreSQL models describe definitions, schedules, runs, tasks, attempts, events, heartbeats and leases. The worker uses atomic single-run claims and allowlisted Python handlers; one live WF-00 success and one isolated permanent-failure path have been persisted. No APScheduler process or recurring schedule is active. Scheduler installation, schedule dispatch, API-triggered runs, cancellation endpoints, and end-to-end crash recovery remain blocked or unverified.

Do not replace APScheduler with an improvised loop in the same change. A standard-library fallback needs a separate decision, trigger semantics, restart/misfire tests and explicit acceptance.

## Trade-offs

This loses a visual workflow builder and central scheduling dashboard for now. In return, business behavior remains typed, reviewable Python; PostgreSQL remains the authoritative store; and the browser prototype does not pretend automation is active. The dashboard can monitor real contracts once API authentication and live persistence exist.

## Rollback and migration

No scheduler package was installed, so rollback is a documented gate removal, not an environment uninstall. The worker can remain idle when no queued runs exist. If a safe APScheduler release passes review, add it in a separate locked dependency environment, load only allowlisted in-memory dispatch jobs from PostgreSQL schedule records, retain single scheduler ownership, and test leases/recovery before enabling schedules. Keep n8n and Prefect reports and gates as immutable history. Production readiness requires separate security, operator, backup, authentication, deployment and recovery review.
