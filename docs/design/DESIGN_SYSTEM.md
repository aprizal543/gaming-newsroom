# Design System

## Direction

Blue Gaming Editorial Command Center: a calm navy workspace for long editorial sessions, with electric blue for primary actions, restrained cyan for operational emphasis, and distinct editorial states.

## Foundations

- Base canvas: `#080F1F`; navigation: `#0C1528`; panel: `#111E35`; border: `#243654`.
- Primary action: `#2563EB`; electric emphasis: `#38BDF8`; cyan: `#22D3EE`.
- Main text: `#F1F5F9`; secondary text: `#94A3B8`.
- System font stack, tabular numerals for counts, 4/8px rhythm.
- Compact 8px radius for controls and 10–11px for panels.
- 720px content maximum on long-form/editor surfaces; responsive grid for dashboard data.

## Accessibility

Semantic links and buttons, visible focus rings, keyboard-operable Radix mobile drawer, reduced-motion handling, labelled search/filter controls, accessible status names, and localized date formatting. The detailed contrast, keyboard, responsive and visual audit is in `ACCESSIBILITY_REPORT.md`.

## Component families

Navigation, page heading, metric, panel, status tag, game label, filter/select, data table, alert/empty state, article review, workflow row and visual brief. Variants and composition rules are in `COMPONENT_GUIDELINES.md`.

This system is implemented in `apps/dashboard/src/styles.css` and the feature components. No commercial assets or game logos are included.
