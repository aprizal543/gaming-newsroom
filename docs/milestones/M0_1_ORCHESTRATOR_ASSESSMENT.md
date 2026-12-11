# M0.1 Orchestrator Assessment

Assessment date: 2026-12-11. This is a current re-assessment; M0 reports remain historical and unchanged.

## Decision summary

**Prefect is not adopted or installed in M0.1.** The exact stable candidate is Prefect `3.9.7`, but its resolved Windows/Python 3.12 dependency graph includes `orjson==3.13.0` with four newly published, unresolved OSV findings. Trail of Bits and OpenAI describe the upstream issues as critical/severe, demonstrate practical exploitability, and report no patched upstream release as of 2026-12-10. The resolved package has no fixed version in the current audit response. No override, fork, downgrade, install, or execution was attempted. Security gate: **BLOCKED**.

The Prefect project manifest and lockfile are retained as resolver/audit evidence only. They do not enable runtime execution. Current orchestration remains unselected. The old n8n candidate remains inactive and blocked; do not run n8n or its legacy scripts.

## Research evidence

| Topic | Finding | Source |
|---|---|---|
| Stable release | Prefect `3.9.7`, released 2026-12-10; the newest item displayed separately as a dev build is not selected. | [Prefect releases](https://github.com/PrefectHQ/prefect/releases), [PyPI release](https://pypi.org/project/prefect/) |
| Release lifecycle | The release feed shows active stable releases and development builds; no LTS/support window was established from the official material reviewed. Recheck upgrade cadence and support commitments before production. | [Prefect releases](https://github.com/PrefectHQ/prefect/releases) |
| Customer examples | Prefect's official page lists 31 customer stories, including Ramp, WHOOP, SpareBank 1, and Seven.One Entertainment. These vendor-published examples do not independently validate this project's native deployment. | [Prefect customer stories](https://www.prefect.io/customers) |
| Python compatibility | PyPI requires Python `>=3.11,<3.16` and lists Python 3.12; the source package metadata declares Apache-2.0. | [Prefect PyPI metadata](https://pypi.org/project/prefect/) |
| Windows/native support | Current Prefect Windows guide documents PowerShell, Windows process execution, and local server operation. This repository would still require local smoke testing before adoption. | [Prefect Windows guide](https://github.com/PrefectHQ/prefect/blob/main/docs/v3/how-to-guides/self-hosted/server-windows.mdx) |
| Local server/database | Current docs describe `prefect server start`, UI at `127.0.0.1:4200`, SQLite by default, and PostgreSQL configuration. | [Run a local server](https://www.prefect.io/docs/v3/how-to-guides/self-hosted/server-cli) |
| Scheduling/execution | Current PyPI quickstart shows `.serve()` with a cron schedule; Prefect documents local process work pools and process workers. Either can execute locally. No execution was performed here. | [PyPI quickstart](https://pypi.org/project/prefect/), [Windows guide](https://github.com/PrefectHQ/prefect/blob/main/docs/v3/how-to-guides/self-hosted/server-windows.mdx) |
| Reliability/observability | Prefect provides flow/task states, retries, timeouts, logs, server UI, and user-input pause/suspend features. | [Retries](https://www.prefect.io/docs/v3/how-to-guides/workflows/retries), [interactive workflows](https://github.com/PrefectHQ/prefect/blob/main/docs/v3/advanced/interactive.mdx) |
| Self-host authentication | Prefect's self-hosted API exposes an authentication setting, but its exact configuration must be re-verified against the selected version before a future runtime is started. Official docs identify RBAC, audit logs, and SSO as Prefect Cloud features; this local candidate must remain loopback-bound and is not assumed to have equivalent controls. | [Current settings reference](https://github.com/PrefectHQ/prefect/blob/main/docs/v3/api-ref/settings-ref.mdx), [server implementation](https://github.com/PrefectHQ/prefect/blob/main/src/prefect/server/api/server.py), [self-hosted server concepts](https://github.com/PrefectHQ/prefect/blob/main/docs/v3/concepts/server.mdx) |
| License/commercial use | Prefect package is Apache-2.0 and permits commercial use subject to that license. Managed Prefect Cloud is a separate hosted service with plan terms and cost; no Cloud account or paid service is used in this milestone. | [PyPI metadata](https://pypi.org/project/prefect/), [Prefect Cloud pricing](https://www.prefect.io/pricing) |
| Security advisories | GitHub's Prefect repository showed no published repository advisories at research time. This is not a transitive dependency audit and does not cancel the `orjson` findings. | [Prefect advisories](https://github.com/PrefectHQ/prefect/security/advisories) |
| Dependency graph | `uv lock` resolved 111 packages (110 audited packages) for the isolated project; `uv audit --locked --output-format json` reported four vulnerability records, all on `orjson==3.13.0`; no fixed versions and no adverse statuses were returned. | `infrastructure/prefect/uv.lock`; command evidence in `M0_1_VERIFICATION_REPORT.md` |

Current Prefect repository docs are a moving target. Sources above were checked on 2026-12-11; versions and flags must be checked again if the gate is re-evaluated.

## Candidate comparison

| Candidate | Native compatibility | Security/lifecycle | Effort and maintainability | Cost/vendor dependence | M0.1 result |
|---|---|---|---|---|---|
| Prefect 3.x | Python-first; official current docs cover Windows and Linux, local server, SQLite for development, PostgreSQL, process workers, scheduled serve/deployments. | Rich run/task state, retries, logs and UI. The selected exact graph currently fails the security gate due to `orjson`; server authentication/configuration and backups would need explicit operational review. | Medium. Adds a substantial graph (111 resolved packages here) and a separate control-plane process, while keeping flows in Python and business logic in FastAPI. | OSS package Apache-2.0; managed Cloud is optional and has separate commercial terms. | **Blocked pending a supported, compatible, audited safe resolution.** |
| APScheduler | Python library suitable for embedding in a native service; current stable PyPI release shown as 3.11.3. Supports persistent stores and SQLAlchemy-backed storage. | Narrower scheduler primitive, not a workflow control plane. Persistence requires careful task serialization, schedule identity/conflict policy, and app-owned run history/retries/approval/observability. APScheduler 4 docs describe a partial rewrite, so avoid adopting a moving major line. | Low initial install and CPU footprint, but medium/high application engineering to add durable workflow state, retries, manual controls, UI, and operational history. | MIT package; no hosted service required. | Viable fallback only if we deliberately accept building the missing workflow platform. Not installed or benchmarked. |
| n8n native 2.x | Native npm candidate but requires project-local Node 24 and already has an existing exact lock graph. | Historical `n8n@2.50.9` audit had 163 vulnerable package entries (not 163 unique advisories). npm 2.x package is deprecated; n8n 3+ is not published to npm and npm stays on last 2.x release; the 2.x line is security-fixes-only. | Best visual authoring, but large Node dependency graph and limited lifecycle/update path in npm. | n8n Sustainable Use License; client/resale scenarios need license review. | **Rejected for runtime use in this milestone**; preserve historical evidence only. |
| n8n Cloud | No local engine compatibility burden, accessed as hosted SaaS. | Vendor operates service, but external data handling, account governance, and vendor security terms require review. | Lowest local operations, visual builder retained. | Paid subscription/vendor dependency; outside this milestone constraints. | Not used or evaluated for account setup. |

APScheduler details are based on [APScheduler's user guide](https://apscheduler.readthedocs.io/en/master/userguide.html), [persistent SQLAlchemy job store API](https://apscheduler.readthedocs.io/en/latest/modules/jobstores/sqlalchemy.html), [PyPI metadata](https://pypi.org/project/APScheduler/), and [4.x migration notes](https://apscheduler.readthedocs.io/en/master/migration.html). n8n lifecycle and licensing evidence: [npm notice](https://www.npmjs.com/package/n8n), [official npm install guide](https://github.com/n8n-io/n8n-docs/blob/main/docs/deploy/host-n8n/install-options/install-with-npm.md), [n8n license FAQ](https://support.n8n.io/article/can-i-use-your-license-for-my-use-case), and [n8n pricing](https://n8n.io/pricing/).

## Security gate details

`orjson==3.13.0` is a transitive Prefect dependency. Current OSV audit records:

| Record | Impact described by advisory source | Fixed version reported by audit |
|---|---|---|
| CVE-2026-111182 | JSON key substitution/hash collision affecting parsed object fields | None |
| CVE-2026-111186 | Heap buffer overflow while serializing mixed arrays; possible code execution | None |
| CVE-2026-111189 | Use-after-free when parsing a released memoryview | None |
| CVE-2026-120506 | Heap buffer overflow/out-of-bounds write in compact serializer | None |

Trail of Bits/OpenAI's December 10 disclosure calls these critical and demonstrates exploitable behavior; CERT/CC's OSV record for CVE-2026-120506 documents an out-of-bounds write. The CVE database records had no complete standardized severity scores in this initial audit, so the project applies the more conservative published assessment. This is sufficient to stop installation under the project security gate. Do not downgrade `orjson`, use `--force`, add an unverified fork/import shim, or claim that the Prefect graph is safe because the Prefect repository itself has no advisories.

Sources: [Trail of Bits/OpenAI disclosure](https://blog.trailofbits.com/2026/12/10/unpatched-critical-vulnerabilities-in-orjson/), [OSV CVE-2026-120506](https://osv.dev/vulnerability/CVE-2026-120506), [OSV CVE-2026-111189](https://osv.dev/vulnerability/PYSEC-2026-4405).

## Resource review

Pre-resolution disk snapshot: C `3.44 GiB` free; D `13.75 GiB` free. Existing guardrails were met. The 111-package resolution and audit created only a lockfile and small project/cache metadata; no wheels were downloaded into an environment, and no Prefect runtime/server was started. Installation headroom is not approved because the security gate failed. Available RAM was approximately `3.23 GiB`; a future one-worker runtime would need a measured memory baseline before scheduled operation.

## Future re-evaluation criteria

Re-evaluate only when the exact dependency lock resolves without high/critical findings and any moderate/low findings are reviewed, including a fix or vendor-supported compatibility evidence for `orjson`. Then verify Windows x64/Python 3.12 install size before install; use `.runtime/prefect`, one process execution strategy, SQLite only for orchestration metadata, API `http://127.0.0.1:4200/api`, UI bound to loopback, and no Cloud. Do not move the Prefect graph into the backend environment.
