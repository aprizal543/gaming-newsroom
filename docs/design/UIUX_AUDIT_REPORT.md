# UI/UX Audit Report

## M0.3 automation live review (2026-12-11)

The workflow page now uses live PostgreSQL-backed workflow, heartbeat and run endpoints. DEMO fixtures remain separate; LIVE request failures render an explicit alert and do not fall back. Run stays disabled because POST mutations return HTTP 403. Refresh is disabled while loading. Scheduler/worker labels derive from heartbeat freshness, not API health alone, and timestamps render in WIB. The live Chromium capture is [available here](screenshots/live-automation-desktop.png); visual inspection confirmed real WF-00, heartbeat state and persisted outcomes.

The first live screenshot review showed undersized automation labels/body text. Automation typography and controls now use larger sizes and stronger secondary text color. The final full-page capture is [live-automation-desktop.png](screenshots/live-automation-desktop.png); the separately captured agent-browser viewport is [live-automation-agent-browser.png](screenshots/live-automation-agent-browser.png). Both were inspected after the adjustment. Mutation confirmation dialogs are NOT applicable while mutations stay disabled.

## Scope and evidence

The review covers the local dashboard prototype, not a production newsroom or API. Chromium screenshots were captured after the production chart rendered and manually inspected:

- [Desktop overview, 1440 × 1423](screenshots/overview-desktop.png)
- [Tablet overview, 768 × 1792](screenshots/overview-tablet.png)
- [Mobile overview, 390 × 2093](screenshots/overview-mobile.png)

Playwright checked viewport widths 360, 375, 390, 768, 1024, 1280, 1440, and 1920 px. At all widths, the document and body stayed within the viewport; the compact queue table also fit without internal horizontal scrolling at 360–390 px. Tests covered all 15 requested routes, mobile drawer open/close, demo filtering, the LIVE unavailable state, and keyboard-visible focus/Escape behavior.

## Findings and fixes

- Reworked the narrow-phone queue table to remove its action column and allocate space to readable game/status fields. A browser assertion now checks its actual scroll width.
- Added reduced-motion handling and a visible keyboard focus ring; the Radix mobile dialog closes with Escape and restores standard dialog semantics.
- Split the Recharts production chart into a lazy chunk. Animation is disabled for deterministic first render and screenshot review.
- LIVE mode remains visibly distinct and read-only. Backend health requests use the actual API; unavailable/unimplemented features show an unavailable state and never reuse demo fixtures.
- Empty/placeholder routes state their limitations. The visual page previews a local layout and does not claim to generate an image. Editorial choices are demo-local only.
- Responsive tables retain story, game, and status on small screens; secondary source/time columns are hidden.

## Remaining limitations

- No authentication, operational write controls, real news ingestion, image generation, article generation, or publishing is implemented.
- A few compact labels and metadata use 7–9 px type. This is suitable only for dense secondary metadata; it needs designer review and should not be extended to essential instructions.
- Axe/WCAG automation and Lighthouse were not run. Do not treat this audit as a formal WCAG conformance result.
- Visual verification used Chromium only. Other browser engines and real-device touch behavior remain unverified.

## Result

Prototype is ready for design signoff, not production approval. No unintended page-level horizontal overflow was observed at the tested widths. See [accessibility findings](ACCESSIBILITY_REPORT.md) for contrast and keyboard details.

