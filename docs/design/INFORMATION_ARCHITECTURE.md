# Information Architecture

| Area | Route | Prototype status |
|---|---|---|
| Overview | `/dashboard` | Interactive demo; live health reads existing FastAPI liveness/readiness only |
| Discovery | `/discovery` | Search, game/category filters and sorting in demo; live unavailable |
| Topics | `/topics` | Bounded placeholder |
| Articles | `/articles`, `/articles/:id` | Search/status/game filters, sample detail; live unavailable |
| Visuals | `/visuals` | Local layout/template/aspect-ratio preview; no image generation |
| Editorial | `/editorial` | Local sample review actions; not persisted |
| Calendar | `/calendar` | Bounded placeholder |
| Workflows | `/workflows` | Registry and local demo-only run interaction; no execution |
| Sources | `/sources` | Bounded placeholder |
| Analytics | `/analytics` | Bounded placeholder |
| Usage | `/usage` | Bounded placeholder |
| Logs | `/logs` | Bounded placeholder |
| Settings | `/settings` | Read-only notice; no write controls |
| Login | `/login` | Authentication not implemented; collects no credentials |

Primary navigation groups: Workspace, Production and System. Mobile uses a modal drawer. DEMO is the default. LIVE retains only live API connection state and does not substitute fixtures after request errors.
