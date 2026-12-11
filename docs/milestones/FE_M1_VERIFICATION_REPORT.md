# FE-M1 Interactive Prototype Verification

## M0.3 live automation pass (2026-12-11)

The `/workflows` LIVE page now reads automation status, registered workflows and recent runs from FastAPI/PostgreSQL. It renders scheduler/worker state from fresh DB heartbeats, distinguishes empty/error/loading states, exposes refresh, displays Jakarta time, and keeps Run disabled because the mutation API is unauthenticated. DEMO fixtures remain isolated. Live Chromium E2E passed (1/1) against the running local API; the screen capture inspected is [live-automation-desktop.png](../design/screenshots/live-automation-desktop.png). Baseline Chromium E2E remained 5/5.

Typecheck, Vitest 3/3, and production build passed after the integration. Formal Lighthouse, axe, Firefox/WebKit, screen-reader, and complete WCAG review remain NOT RUN/BLOCKED; see [M0.3 report](M0_3_VERIFICATION_REPORT.md). No performance or accessibility score is claimed.

## M0.2 re-verification (2026-12-11)

Current worktree re-run: typecheck PASS, Vitest 3/3 PASS, production build PASS, pnpm audit 239 packages with 0 high/critical, Playwright Chromium 5/5 standard tests PASS (one live-only test conditionally skipped in the standalone suite). Separate live run with project backend/dashboard and database: 6/6 PASS, including workflow registry data and disabled write action. Lighthouse/axe and screen-reader/alternate-engine checks remain NOT RUN. See [M0.2 report](M0_2_VERIFICATION_REPORT.md).

## Result

`FE_M1_INTERACTIVE_PROTOTYPE_READY_FOR_DESIGN_SIGNOFF` — this is a local prototype, not a production frontend.

## Implemented

- React 19 + TypeScript + Vite + Tailwind project under `apps/dashboard`, pinned with `pnpm-lock.yaml`.
- Overview, news discovery, article list/detail, visual studio preview, editorial review, and AI workflows have interactive deterministic DEMO behavior.
- Requested route map is present: `/dashboard`, `/discovery`, `/topics`, `/articles`, `/articles/:id`, `/visuals`, `/editorial`, `/calendar`, `/workflows`, `/sources`, `/analytics`, `/usage`, `/logs`, `/settings`, `/login`.
- Remaining routes are bounded explanatory placeholders. No incomplete route is presented as a production feature.
- Explicit DEMO fixtures and read-only LIVE health adapter; a failed API request never falls back to fixtures. Write actions, scraping, generated imagery, and CMS publishing remain disabled/unimplemented.
- Loopback-only dev/preview servers and backend CORS allowlist are configured for local health reads.

## Verification evidence

- TypeScript check: PASS.
- Vitest: 3 passed.
- Playwright Chromium: 5 passed, 0 failed (responsive widths/table, mobile drawer, demo filtering + live failure, all routes, keyboard focus/Escape).
- Production build: PASS. Main JavaScript 348.18 kB (109.15 kB gzip); lazy chart 411.76 kB (116.77 kB gzip); CSS 37.97 kB (9.67 kB gzip).
- `pnpm audit`: 239 resolved dependencies; 0 high and 0 critical findings (also no moderate/low findings in the final JSON result).
- Screenshots captured and inspected in `docs/design/screenshots/`; screenshots are full-page captures at 1440×1423, 768×1792, and 390×2093.
- Responsive browser check covered 360, 375, 390, 768, 1024, 1280, 1440, 1920 px without page/table overflow.
- Additional LIVE browser pass used `PLAYWRIGHT_BASE_URL=http://127.0.0.1:5173` with the actual backend/database-ready service; the health pill reached `API ready`, unsupported discovery remained unavailable, and the test passed.
- Live automation registry E2E also ran with `PLAYWRIGHT_LIVE_API=1`: WF-00 was read from the project database and `Run disabled` remained disabled; all six browser tests passed in that service-backed run.
- Brand, visual references, design tokens, information architecture, components, and UX law mapping are documented under `docs/design/`.

## Limits

- Lighthouse performance/accessibility scores and automated axe/WCAG scan were not run; no target score is fabricated.
- Other browser engines, formal screen-reader review, and production API integration were not tested.
- Current live API integration only covers health endpoints. No operational dashboard writes are available.

See [UI/UX audit](../design/UIUX_AUDIT_REPORT.md), [accessibility report](../design/ACCESSIBILITY_REPORT.md), and [M0.2 blocker register](M0_2_BLOCKER_REGISTER.md).

