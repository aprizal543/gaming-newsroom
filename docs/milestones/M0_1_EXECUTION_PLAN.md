# M0.1 Execution Plan

## Scope and preservation

Keep commit `0211743`, the complete historical M0 reports, the existing FastAPI implementation, PostgreSQL provisioning artifacts, the n8n workflow JSON, and the n8n security gate. Do not install or run n8n. Only change active orchestration configuration after Prefect passes compatibility, dependency security, and resource gates.

## Sequence

1. **Baseline audit:** confirm Git identity/status, inspect active architecture and scripts, run the existing test suite, and record runtime, PostgreSQL, ports, RAM, and disk.
2. **Research and decision:** verify current Prefect stable version, Python 3.12 and native Windows support, SQLite/server/process/scheduling and security behavior from official sources. Compare Prefect, APScheduler, native n8n, and n8n Cloud. Record uncertainty and lifecycle trade-offs.
3. **Resolve and audit:** create an isolated Prefect project/lockfile, resolve exact dependencies without installing, run the supported OSV audit on the full lock, review all moderate/low findings, and conservatively estimate disk/runtime resource use. Stop here if high/critical findings, incompatible constraints, or resource limits remain.
4. **Foundation implementation:** if the gate passes, install into an isolated project-local environment; implement the health flow, unit tests, local server/serve strategy, and ownership-aware start/stop scripts without changing the backend environment.
5. **Live verification:** test server/UI/API loopback binding, health flow failure/retry and ready scenarios, scheduled execution, persistence after restart, script lifecycle and port collision. Verify PostgreSQL only through the authorized project credentials; do not guess credentials or touch other databases.
6. **Regression and documentation:** run backend and orchestration tests, Ruff, full dependency/secret/gitignore checks, script parse/lifecycle checks, and resource checks. Update active docs and ADR-005 while leaving original M0 evidence intact. Complete the AC-R01–AC-R28 matrix and blocker register.
7. **Closeout:** review diff/status, preserve all work, and make a descriptive local commit only if all applicable checks and evidence have been recorded. Do not push or start M1.

## Acceptance evidence

Use the M0.1 acceptance matrix as the source of truth. Distinguish static/unit evidence from live server, scheduled run, PostgreSQL, and restart evidence. A missing database credential remains BLOCKED; it cannot be substituted with mocks.

## Risks and review focus

- Prefect brings a materially larger Python dependency graph than APScheduler; audit and resource review precede installation.
- SQLite is development-only orchestration metadata; application data remains PostgreSQL-owned.
- Local loopback binding is required. Do not add firewall rules, services, admin setup, Cloud credentials, or public endpoints.
- Process and schedule owners must be verified before stopping anything.
- A current security advisory page with no published advisories is not proof that the entire transitive dependency graph is safe; audit the resolved lock and retain residual-risk notes.
