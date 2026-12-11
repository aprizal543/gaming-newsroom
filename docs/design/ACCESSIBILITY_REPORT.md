# Accessibility Report

## M0.3 live automation controls

Chromium live integration test verifies the LIVE mode toggle, workflow heading/registry, refresh control and disabled run button. Live loading uses a status message, failures use an alert, empty run/workflow lists have text, and status is labeled as text rather than color. Screenshot inspection caught automation labels below a readable size; the CSS was increased for this surface and recaptured. Keyboard coverage remains from the existing focus/Enter/Escape E2E.

## Checks completed

- Semantic headings, links, buttons, form labels, navigation landmarks, status labels, and a skip link are present on the inspected pages.
- Keyboard test verified a visible outline on the focused mobile navigation button, Enter opens the dialog, and Escape closes it.
- Reduced-motion preference disables animations/transitions.
- Browser tests rendered all routes and tested the responsive navigation and table at eight widths. The document/body/table do not overflow horizontally at the verified sizes.
- Live/unavailable, demo, and placeholder states have visible text; status is not communicated by color alone.

## Contrast spot checks

Ratios use WCAG relative luminance calculation for these sampled pairs. These are spot checks of tokens, not a full rendered-element audit.

| Foreground on background | Ratio | WCAG AA text result |
|---|---:|---|
| `#F1F5F9` on `#080F1F` | 17.45:1 | Pass |
| `#94A3B8` on `#111E35` | 6.50:1 | Pass |
| `#8796AA` on `#111E35` | 5.53:1 | Pass |
| `#38BDF8` on `#080F1F` | 8.92:1 | Pass |
| White on primary blue `#2563EB` | 5.17:1 | Pass |
| `#2563EB` used as text on `#080F1F` | 3.70:1 | Fail for normal-size text; use electric blue/cyan text tokens instead |

## Not verified

- No axe or Lighthouse accessibility scan was installed/run. No formal WCAG 2.2 AA conformance claim is made.
- Screen reader behavior, browser zoom/reflow at 200–400%, and real-device touch target measurements need a manual follow-up.
- Several secondary labels are 7–9 px. Keep essential content and actions at readable sizes and reassess them with the design reviewer.

