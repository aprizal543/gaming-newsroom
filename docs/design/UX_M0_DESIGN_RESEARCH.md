# UX-M0 Design Research

## Research question

How can an internal newsroom help an editor move from source discovery to review without confusing gaming activity with editorial progress?

## Findings

The client reference is a consumer article discovery page with search, category browse and commerce conversion. This dashboard serves editors and operators, so it needs operational status, queues and review actions. The public references reinforce a useful combination: dark gaming atmosphere, concise newsroom metrics, and a legible editorial lifecycle.

## Design decisions

1. Persistent left navigation for the many workflow destinations; collapse to a mobile drawer.
2. One active page heading with contextual controls, avoiding several competing hero cards.
3. Separate operational health (scheduler, worker, database) from editorial output (articles, review queue).
4. Display an explicit DEMO badge whenever fixture data is active.
5. LIVE mode only calls verified read-only health endpoints. Unsupported live data must show unavailable/error state and never fall back to fixtures.
6. No fabricated production metrics, image generation, scraping, workflow mutation or publication actions.
7. Keep long-form article review quieter than discovery and operational monitoring.

## Evidence limitations

The Pinterest pages were inaccessible. The five alternative reference pages and characteristics are recorded in `UX_M0_MOODBOARD.md`. Design references are visual concepts, not evidence that their UI is accessible or validated. The actual prototype is subject to separate visual and accessibility audit.
