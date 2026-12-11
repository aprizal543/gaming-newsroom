# M1 Handoff

## M0.3 handoff update (2026-12-11)

See [M0.3 verification](M0_3_VERIFICATION_REPORT.md). Native scheduler dispatch and single-worker WF-00 completed live scheduled and manually queued runs; API and dashboard expose read-only database state. Automation remains partial: write routes are HTTP 403 pending authentication, and lease renewal, cancellation API, process-kill/restart proof and Linux runtime are outstanding. APScheduler remains blocked by its original finding; native scheduler is a separate implementation. Frontend quality remains partial pending Lighthouse/axe and alternate-engine/screen-reader review. Do not enter news discovery, scraping, AI generation or publishing work.

## M0.2 database re-verification — 2026-12-11

B-01 is CLOSED. From `apps/backend`, `uv run --frozen alembic upgrade head`, `alembic current`, and `alembic heads` succeeded at `20261211_0004`; native FastAPI liveness/readiness both returned HTTP 200. M0.2 evidence is historical; see [M0.2 verification report](M0_2_VERIFICATION_REPORT.md). M0.3 separately verifies fixed-interval native dispatch. APScheduler remains blocked; do not claim production readiness.

M0.2 is **partial** for backend automation and **ready for design signoff** for the frontend prototype. Do not begin discovery scraping, AI generation, CMS publishing, or production deployment yet.

## Required backend actions

1. B-01 is closed. Do not reprovision the current database. Preserve verified Alembic head `20261211_0004` and app-role least privilege. The DB URL remains in ignored local configuration; never print or share it.
2. Reassess APScheduler only after upstream patches GHSA-2r6w-vc63-g3hx and the exact graph passes audit; the separate native scheduler does not install or execute APScheduler.
3. Durable PostgreSQL claims, allowlisted worker, attempts, retry and stale fencing are implemented. Process-kill/restart recovery, lease renewal and cancellation semantics still need verification.
4. Fixed-interval native dispatch is live-tested and coalesces missed ticks. Cron and calendar scheduling are not implemented.
5. Keep mutation APIs and dashboard actions disabled until authenticated writes, authorization and audit events are implemented.
6. Worker/scheduler graceful stop scripts were exercised. Repeat with synthetic history across process restart and verify no orphaned process.

## Frontend handoff

- Prototype screenshots and design docs are under `docs/design/`; request design signoff before polishing business-facing visuals.
- Continue using explicit DEMO and verified LIVE adapters. No silent fixture fallback.
- Current FE readiness does not imply production auth, real domain APIs, accessibility conformance, or performance targets. Run formal axe/Lighthouse and manual screen reader/zoom checks in the next frontend verification pass.
- Live workflow registry and execution history are connected. Keep workflow write actions disabled until authenticated API mutations exist.

## Verification commands

```powershell
.\scripts\test-all.ps1
.\scripts\start-dev.ps1
.\scripts\health-check.ps1
.\scripts\stop-dev.ps1
```

Backend and frontend status must remain separate. No M1 work was started by M0.2.
