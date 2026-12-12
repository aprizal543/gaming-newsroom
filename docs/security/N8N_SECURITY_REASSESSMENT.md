# n8n Security and Compatibility Reassessment

Assessment date: 2026-12-12. This is a static reassessment; no n8n server or package installation was performed.

## Decision

**`N8N_SECURITY_GATE_BLOCKED`**. The exact project-local npm lock graph reports unresolved Critical/High package findings. The policy does not permit treating uncertain reachability as non-applicable. Installation and execution remain disabled. No owner risk acceptance was requested or recorded.

## Version, runtime, and lifecycle

- `npm view n8n version dist-tags engines --json` returned latest/release-v2 `2.50.9`, stable `2.49.9`, and Node engine `>=24.0.0` on this assessment date.
- The project-local runtime is Node `v24.24.0` with npm `11.21.3`; engine compatibility with candidate 2.50.9 is satisfied.
- Official npm installation documentation states the npm distribution remains on the latest 2.x line and n8n 3.x is not published to npm. The official current 3.x one-line installation requires Docker and Docker Compose, prohibited by project policy. Thus there is no currently considered npm 3.x candidate.
- Official npm documentation lists Node 20.19 through 24.x and includes Windows troubleshooting. That is not proof that this exact n8n release and all native addons execute correctly on this Windows host; no runtime test occurred.
- PostgreSQL is a documented n8n backend (`DB_TYPE=postgresdb`), but the reviewed docs do not state a PostgreSQL 17 support matrix. PG17 compatibility remains unverified.

Sources: [npm installation](https://docs.n8n.io/hosting/installation/npm/), [official one-line setup](https://docs.n8n.io/deploy/host-n8n/install-options/one-line-setup.md), [database environment variables](https://docs.n8n.io/hosting/configuration/environment-variables/database/), [releases](https://github.com/n8n-io/n8n/releases).

## Exact dependency audit

Audit input is the existing exact `infrastructure/n8n/package.json` and committed lockfile, resolved without installing packages or running lifecycle scripts. The lock is retained unchanged.

| Evidence | Result |
|---|---:|
| Resolved package entries | 2,358 |
| Vulnerable package findings | 162: 32 Critical, 75 High, 53 Moderate, 2 Low |
| npm advisory source IDs | 138 total; 112 associated with Critical/High findings |
| High/Critical affected package entries | 107 |
| Suggested automated remediation | `n8n@1.123.107`, a semver-major downgrade; rejected |

The historical M0.3/R1 audit reported 163 affected package entries. The current exact graph reports 162; this is a one-entry difference in package findings, not a comparison of unique vulnerability counts or evidence that a prior vulnerability was fixed. Counts above are audit entries and source IDs, not unique CVEs or proof every entry is independently exploitable. Full sanitized paths, installed versions, advisory metadata and caveats are in [the audit export](N8N_AUDIT_FINDINGS_2026-12-12.json). Current evidence does not establish non-reachability for every High/Critical path. Therefore applicable/unknown Critical/High findings block under policy. No `npm audit fix --force`, overrides, or suppression was used.

Two relevant upstream examples illustrate why paths require individual analysis: [GHSA-crff-57pm-j5ph](https://github.com/n8n-io/n8n/security/advisories/GHSA-crff-57pm-j5ph) describes stored XSS in credential field expressions, patched in 2.50.9; [GHSA-w6f8-8qh4-h3j4](https://github.com/n8n-io/n8n/security/advisories/GHSA-w6f8-8qh4-h3j4) describes expression sandbox escape/code execution, patched before 2.50.9. Those two candidate-level fixes do not clear transitive findings in the complete graph.

The configured gate records candidate version, counts and explicit install/run denial in [`security-gate.json`](../../infrastructure/n8n/security-gate.json). The raw npm response is ignored under `.runtime/temp`; it was not copied to a tracked artifact.

## Runtime and resources

- Candidate executable is absent at `infrastructure/n8n/node_modules/n8n/bin/n8n`.
- No listener was observed on 127.0.0.1:5678.
- No n8n DB, imported workflow, execution, or initialized owner account exists from this assessment.
- C free: 3.80 GiB; D free: 12.60 GiB; available RAM approximately 1.83 GiB. No download/install was attempted.
- No PostgreSQL credentials, database, role, server configuration, or unrelated project data were read or changed.

## Hardening and licensing requirements if reassessed

Official environment documentation supports controls including loopback binding, credential encryption, blocking environment access from Code nodes, restricting file access, settings-file permissions, execution timeout/concurrency, and execution pruning. `NODES_EXCLUDE` replaces the default list, so a future value must preserve default exclusions and include at least `executeCommand`, `localFileTrigger`, and `readWriteFile` as applicable. Localhost is not a sandbox. An actual `n8n audit`, listener check, authentication check, and credential-storage validation are required after secure configuration; none can be run before installation.

Sources: [security audit](https://docs.n8n.io/hosting/securing/security-audit/), [blocking nodes](https://docs.n8n.io/hosting/securing/blocking-nodes/), [security environment variables](https://docs.n8n.io/hosting/configuration/environment-variables/security/), [execution environment variables](https://docs.n8n.io/hosting/configuration/environment-variables/executions/).

The Sustainable Use License permits internal organization workflows and some client work where clients only receive output; customer-facing workflow editing/configuration, hosted access, white-labeling, or licensed features may require a commercial agreement. Any external/client-facing plan needs a fresh licensing review. See [n8n license FAQ](https://support.n8n.io/article/can-i-use-your-license-for-my-use-case).

## Gate and next evidence

`N8N_SECURITY_GATE_BLOCKED`; installation and execution are false. Reassess only when an exact compatible npm graph has no unresolved applicable Critical/High items, or when upstream provides a suitable supported native distribution. Any proposed residual-risk acceptance requires an explicit owner decision; it cannot be inferred from permission to reassess.
