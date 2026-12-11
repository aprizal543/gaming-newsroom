# ADR-005: Workflow orchestrator reassessment

- **Status:** Open / adoption blocked
- **Date:** 2026-12-11
- **Supersedes:** No historical M0 decision or evidence; it updates the current candidate assessment only.

## Context

M0 evaluated native npm n8n 2.50.9 and stopped before installation because `npm audit` returned 163 vulnerable package entries (32 critical, 76 high, 53 moderate, 2 low). These counts are package findings in the dependency report, not 163 unique advisories or proof of 163 exploitable vulnerabilities. n8n's official npm install guidance states that v3 and later are not published to npm and the npm package remains on its last 2.x release, which is marked deprecated. The previous n8n JSON, lockfile, security gate and M0 report remain preserved and inactive.

The next proposal was Prefect 3.x because the primary application is Python and its self-hosted server/SQLite and local process execution model appears to fit native Windows without Docker. This proposal required an exact-version compatibility, resource and full dependency security gate before any installation.

## Evidence and decision

As of 2026-12-11, the latest stable release identified from official release/PyPI metadata was Prefect 3.9.7 (2026-12-10). Its metadata supports Python 3.12, declares Apache-2.0, and its current docs describe a Windows-native server, local UI/API, SQLite default for development, PostgreSQL support, process execution, schedules, states, retries, logs and human pause/suspend.

An isolated lock resolution for Python 3.12 / Windows x64 resolved 111 packages (110 audited). `uv audit --locked --output-format json` reported four records on transitive `orjson==3.13.0` and no fixed versions. The Trail of Bits/OpenAI disclosure published 2026-12-10 describes critical and practically exploitable memory-safety and JSON parsing issues; the OSV record for CVE-2026-120506 describes an out-of-bounds write. The Prefect repository's empty advisory page does not override transitive dependency findings. No CVSS score was present in the current audit response; conservative source severity and demonstrated impact are enough to block this candidate.

**Decision: do not install, execute, override, or claim adoption of Prefect 3.9.7.** Do not use an unverified downgrade or fork as a bypass. Keep the Prefect manifest/lock as assessment evidence and re-evaluate when a vendor-supported compatible dependency set resolves the issue and passes a fresh complete audit.

## Consequences and trade-offs

- The visual workflow builder from n8n is not available in the current active runtime. Python flow code would provide code review and reuse with FastAPI, but cannot be adopted until the gate passes.
- APScheduler has a smaller footprint and a permissive MIT license, but it supplies scheduling rather than a complete workflow control plane; this project would need to implement run/task history, retries, approval suspension and UI. Its 4.x line is a partial rewrite; any fallback requires a separate version/security review.
- n8n Cloud is hosted and paid and does not satisfy this milestone's no-paid-service constraints.
- PostgreSQL and FastAPI work can continue independently. No orchestration live checks are claimed.

## Boundaries if the decision is reopened

FastAPI remains the owner of business logic and application persistence. The orchestration database is separate from `gaming_newsroom_db`; local SQLite is only candidate development metadata. Any server must bind `127.0.0.1`, use project-local state, and run with one worker. Production status requires separate lifecycle, authentication, backup, upgrade, resource, and operations review.

## Rollback/migration

Do not delete historical n8n artifacts. Keep API contracts and workflow intent engine-neutral. If Prefect becomes safe, implement the health check in Python and preserve the previous n8n JSON only for traceability. If Prefect remains unsafe, compare a vetted APScheduler version or wait for a supported n8n distribution only after a fresh gate. No workflow engine is considered production-ready by this ADR.

## Sources

- [Prefect releases](https://github.com/PrefectHQ/prefect/releases), [PyPI metadata](https://pypi.org/project/prefect/), [local server docs](https://www.prefect.io/docs/v3/how-to-guides/self-hosted/server-cli), [Windows docs](https://github.com/PrefectHQ/prefect/blob/main/docs/v3/how-to-guides/self-hosted/server-windows.mdx).
- [Trail of Bits/OpenAI orjson disclosure](https://blog.trailofbits.com/2026/12/10/unpatched-critical-vulnerabilities-in-orjson/), [OSV CVE-2026-120506](https://osv.dev/vulnerability/CVE-2026-120506).
- [n8n npm install docs](https://github.com/n8n-io/n8n-docs/blob/main/docs/deploy/host-n8n/install-options/install-with-npm.md), [n8n npm package](https://www.npmjs.com/package/n8n).
- [APScheduler guide](https://apscheduler.readthedocs.io/en/master/userguide.html), [APScheduler migration notes](https://apscheduler.readthedocs.io/en/master/migration.html).
