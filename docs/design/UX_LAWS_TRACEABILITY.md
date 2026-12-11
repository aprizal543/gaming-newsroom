# UX Laws Traceability

| Principle | Applied | Evidence |
|---|---|---|
| Hick–Hyman | Group the long route list into three nav sections | `components/shell.tsx` |
| Miller’s Law | Show four primary pulse metrics before detailed queues | Overview metric row |
| Jakob’s Law | Use familiar search, filters, status labels and navigation patterns | Discovery/article routes |
| Fitts’s Law | Main actions have 34–36px targets; responsive drawer uses full links | `.button`, mobile nav |
| Doherty Threshold | Local filter/actions update immediately; no false server wait | DEMO interactions |
| Aesthetic–usability effect | Consistent dark palette, spacing and icon language | Design tokens and screenshots |
| Zeigarnik effect | Editorial queue and workflow states make unfinished work visible | Overview and review |
| Peak–end rule | Clear local-only confirmation and honest unavailable messages | Review/workflow notices |

These are design lenses, not guarantees of usability. Verify through operator feedback before production adoption.
