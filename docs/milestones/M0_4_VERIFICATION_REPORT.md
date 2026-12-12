# M0.4 Verification Report

Date: 2026-12-12. Scope: owner-approved n8n reassessment, conditional architecture alignment, and safe static preparation. Historical M0/M0.1/M0.2/M0.3/R1 reports are preserved.

## Status

**`M0_4_N8N_SECURITY_BLOCKED`**

n8n installation and runtime were blocked by unresolved High/Critical findings in the exact 2.50.9 npm graph. No risk was accepted. The native fallback was preserved. Development readiness for n8n is blocked; native M0.3-R1 evidence remains as previously reported. Production readiness is **not established**.

## Baseline recovery

The R1 report/register were inspected against working tree and HEAD `be0ce8d`. R1 reports 20 PASS, 0 FAIL, 3 NOT RUN; full backend suite 42 PASS; Ruff, TypeScript, Vitest (3), frontend build and secret/Git-ignore checks passed. Separate focused tests are not added to the full suite count. This M0.4 turn did not rerun those suites.

Pre-existing owner changes were present in `AGENTS.md`, backend engine, ADR-007, native workflow docs, skill register, screenshots, and M1 handoff. They were preserved. The conditional n8n policy was aligned in `AGENTS.md`; unrelated existing edits were not staged or committed.

## Current M0.4 evidence

| Check | Result |
|---|---|
| npm candidate and engine query | `n8n@2.50.9`, Node `>=24.0.0`; local portable Node `v24.24.0`, npm `11.21.3` |
| Exact lock audit resolution | 2,358 package entries; no installation/lifecycle scripts run |
| Audit findings | 162 affected package entries: 32 Critical, 75 High, 53 Moderate, 2 Low; 138 npm advisory source IDs, 112 tied to Critical/High; 107 affected Critical/High package entries |
| Historical audit comparison | R1 reported 163 affected entries; current result is 162. Counts are package findings, not unique vulnerabilities; difference alone does not prove remediation. |
| Audit remediation offer | `n8n@1.123.107` semver-major downgrade; rejected |
| Installation/runtime | n8n executable absent; port 5678 not listening |
| PostgreSQL | No n8n DB/role provisioning or project DB change |
| OS scheduling | No Windows task registration; no Linux timer activation |
| Disk/RAM snapshot | C free 3.80 GiB, D free 12.60 GiB, available RAM about 1.83 GiB |
| Static artifacts | ADR-008, architecture/security docs, gate JSON, inactive WF-00 proposal, API boundary and README alignment |

Audit entries and source IDs are not unique CVE counts. See the [security assessment](../security/N8N_SECURITY_REASSESSMENT.md), [sanitized findings export](../security/N8N_AUDIT_FINDINGS_2026-12-12.json), and [gate](../../infrastructure/n8n/security-gate.json).

## Changes and verification

- Updated `AGENTS.md` only for the owner-approved conditional n8n reassessment; APScheduler/Prefect and all unrelated policy remain intact.
- Added ADR-008 and documented proposed n8n/FastAPI/PostgreSQL/native-worker responsibilities, one-provider scheduling ownership, and the worker lease-renewal limitation.
- Added a static, inactive, credentialless WF-00 proposal. It is not validated against a running n8n version; its service authentication and external execution reference are not implemented, so it cannot run successfully against the current API.
- `git diff --check`: PASS (exit code 0). PowerShell `ConvertFrom-Json` parsed the gate and static WF-00 proposal: PASS. These checks validate document/JSON syntax only, not n8n schema compatibility.
- No backend/frontend suite, migration, live API, browser, Lighthouse, axe, n8n audit, or end-to-end workflow test was run in this M0.4 turn.

## Acceptance tally

| Classification | Count | Evidence basis |
|---|---:|---|
| PASS | 5 | Current version/engine query; lock graph resolved and audited; gate correctly blocked; n8n absence/listener and resource snapshot checked; native fallback/policy preservation inspected |
| FAIL | 0 | No test failure was observed; the security block is classified BLOCKED |
| BLOCKED | 8 | Install; secure runtime initialization; isolated n8n DB; service auth integration; workflow import/manual run; scheduled run; dashboard live n8n status; long-running worker safety |
| NOT RUN | 9 | M0.4 backend/frontend regression reruns; n8n instance audit; PG17 migration compatibility; manual/scheduled end-to-end; listener auth/config; cross-provider duplicate test; browser quality audits; Linux runtime |

Counts describe M0.4 work only and do not add to R1 totals.
