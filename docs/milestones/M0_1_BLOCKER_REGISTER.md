# M0.1 Blocker Register

Assessment date: 2026-12-11. Original [M0 blocker register](M0_BLOCKER_REGISTER.md) and [M0 verification report](M0_VERIFICATION_REPORT.md) remain unchanged historical evidence.

| ID | Status | Impact | Evidence / required action |
|---|---|---|---|
| B-01 | BLOCKED — credential dependent | Cannot verify isolated app database/role, live Alembic migration, readiness 200, or fully ready WF-00. | PostgreSQL 17 service and loopback readiness are available. No authorized admin credential is available to this session; none was guessed or read from another project. Owner runs the existing interactive guide and `scripts/provision-db.sql` locally, then reports completion without sharing passwords. |
| B-02 | BLOCKED / superseded historical candidate | n8n native install/start/import/execution remains unavailable. | M0.2.50.9 npm audit had 163 vulnerable package entries (not unique advisory count); npm 2.x lifecycle is deprecated and v3+ is not published via npm. Preserve `infrastructure/n8n/security-gate.json`, lock, and WF-00 JSON; do not run them. Reconsider only after a supported native distribution passes fresh compatibility/lifecycle/security gates under constraints. |
| B-03 | BLOCKED — Prefect dependency security gate | Prefect cannot be installed or run; therefore no Prefect server, UI, flow, schedule, persistence, or integration verification is claimed. | `uv lock` resolved Prefect 3.9.7 to 111 packages; `uv audit --locked --output-format json` audited 110 and returned four unresolved `orjson==3.13.0` records. The Dec 10 Trail of Bits/OpenAI disclosure classifies the issue set as critical/exploitable; no fixed version was reported. Reopen only with a vendor-supported compatible resolution and a fresh complete audit. See `infrastructure/prefect/security-gate.json`. |

No workaround, override, dependency downgrade, unverified fork, or installation was attempted. Independent documentation, preflight and backend regression work proceeded safely.
