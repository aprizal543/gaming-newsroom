# ADR-008: Conditional n8n Hybrid Orchestration

- Status: Reassessment approved; adoption and runtime blocked by the M0.4 security gate
- Date: 2026-12-12

## Context

The owner approved evaluating n8n as the primary scheduler and visual orchestration layer. That approval does not waive dependency security, compatibility, licensing, or local runtime constraints. The M0.3-R1 native PostgreSQL scheduler, one-shot dispatcher, worker, database schema and API are preserved.

The current npm `latest` dist-tag resolves to n8n 2.50.9. The exact committed lockfile resolves 2,358 packages, of which 162 package entries are reported vulnerable: 32 Critical, 75 High, 53 Moderate, and 2 Low. These are package findings, not unique CVE counts. The npm audit response contains 138 distinct npm advisory source IDs (112 at High/Critical); affected paths and package versions are recorded in [the audit findings export](../security/N8N_AUDIT_FINDINGS_2026-12-12.json). High/Critical reachability has not been disproven for every path, so policy requires a block.

Official n8n installation documentation says n8n 3.x is not published to npm; npm remains on the last 2.x release. The official n8n 3.x one-line installation requires Docker and Docker Compose, both prohibited here. No suitable n8n distribution is currently both compatible with the approved native Windows constraints and clear of the unresolved Critical/High findings.

## Decision

Keep n8n as the **proposed** primary orchestration provider only after its current exact security gate passes. Do not install or execute n8n while the gate is blocked. Do not accept residual Critical/High risk by implication.

If a future gate passes:

1. n8n owns schedule triggers and visual orchestration for explicitly assigned workflows.
2. FastAPI remains the authorization, validation, and business-logic boundary.
3. PostgreSQL remains authoritative for application workflow/run/attempt/task/event state.
4. The existing native worker remains the allowlisted execution engine; handlers and retry/fencing logic are not copied into n8n.
5. Each workflow has one active scheduling owner. An n8n-owned schedule must have its corresponding native `workflow_schedules.is_enabled` set false before activation. n8n is inactive until this transition is verified.
6. Retries preserve a stable occurrence idempotency key. Backend run IDs and n8n execution IDs must be correlated durably.
7. n8n must use a narrow service credential. The existing `AUTOMATION_API_TOKEN` is a shared operator secret for broad mutation routes; it is not approved as an n8n service credential. A scoped enqueue identity and external execution reference are not implemented yet.

The native polling scheduler and R1 one-shot OS dispatcher remain alternative providers and operational fallbacks. Neither a Windows task nor a Linux timer is activated by this ADR. Switching providers requires an explicit per-workflow ownership transition to avoid overlapping dispatch.

## Long-running work boundary

The current worker claims a run with a 90-second lease, executes the allowlisted handler outside a transaction, and fences completion using a token. It has no lease renewal while a handler runs. WF-00 currently performs two sequential loopback requests with a three-second timeout per request; that does not prove long-running handler safety. Do not add AI research, scraping, article generation, or visual generation handlers until lease renewal, heartbeat validity, cancellation, actual timeout behavior, retry safety, and external-effect idempotency have been verified.

## Rejected alternatives

- **Install n8n 2.50.9 from npm now:** rejected by 32 Critical and 75 High findings in the exact graph, with unresolved reachability.
- **Install n8n 3.x using the official one-line script:** unavailable under the current constraints because the documented installer requires Docker Compose.
- **Use npm audit fix or dependency overrides to force an install:** rejected; npm suggests a semver-major downgrade to 1.123.107 and does not establish a safe supported current graph.
- **Remove the native scheduler or worker:** rejected; both are working project-owned fallbacks and remain authoritative until any future n8n switch is verified.
- **Keep both scheduling providers active for the same workflow:** rejected because it permits duplicate dispatch.

## Development and production feasibility

The native Python baseline remains development-ready at the M0.3-R1 level described by its report, with OS trigger integration still unverified. n8n development is security-blocked. n8n production adoption is not approved: it requires a patched compatible distribution, an isolated DB and scoped API identity, tested single-provider ownership, worker lease renewal for long jobs, and a license review for any external/client-facing workflow authoring or hosted-editor scenario.

## Reassessment conditions

Re-evaluate the exact npm-published release and lock graph when upstream distribution changes, or revisit supported platform constraints if the owner chooses to consider the official Docker-only 3.x distribution. Repeat version, OS, Node engine, license, database, dependency and instance security checks before any installation. Do not change APScheduler or Prefect gates as part of this decision.
