# Skill Usage Register

| Skill | Instructions read | Applied evidence |
|---|---|---|
| `frontend-design` | `.agents/skills/frontend-design/SKILL.md` | Distinct editorial hierarchy, compact data density, and product-specific UI rather than generic AI cards. |
| `anti-ui-slop` | Skill plus `reference/new-work.md`, `operate.md`, `craft.md` | Grounded visual direction in the client reference and five public design references; prototype is rendered and visually inspected before completion. |
| `web-design-guidelines` | Skill and current upstream `command.md` | Semantic controls, skip link, labels, keyboard/focus states, reduced motion, responsive overflow, explicit image dimensions, dark color scheme. |
| `adversarial-ux-test` | `.agents/skills/adversarial-ux-test/SKILL.md` | Review critical workflow from a time-pressured editor perspective and document friction. |
| `playwright-cli` | `.agents/skills/playwright-cli/SKILL.md` | Use a project-local browser test dependency/runtime if available; no global installation. |
| `fastapi` | `.codex/skills/fastapi/SKILL.md` | Preserve API responsibility and health semantics; test API behavior before extending. |
| `postgresql-table-design` | `.codex/skills/postgresql-table-design/SKILL.md` | Keep durable model narrow, use timezone-aware timestamps, constraints and explicit ownership. |
| `python-testing-patterns` | `.codex/skills/python-testing-patterns/SKILL.md` | Focused tests for state, retry and API contracts before implementation. |
| `security-best-practices` | `.codex/skills/security-best-practices/SKILL.md` | Secure defaults, explicit live/demo isolation, no unauthenticated write actions, dependency review. |
| `openapi-spec-generation` | `.codex/skills/openapi-spec-generation/SKILL.md` | Keep implemented and planned API contracts distinct; export only verified contracts. |
| `code-wiki` | `.agents/skills/code-wiki/SKILL.md` | Inspected as an option; no generated graph used because the initial repository is small and the active work is new foundation code. |

The web guideline source was fetched from the skill's named upstream URL on 2026-12-11. No Context7, code-graph MCP, or additional coding agent was used. No skill or MCP package was installed.

## M0.3 actual use

| Skill | Instructions inspected | Applied evidence / limits |
|---|---|---|
| `fastapi` | Local FastAPI skill quick reference and dependency/error-handling guidance | Added read-only typed-by-contract routes; reused lifespan engine; mutation routes return safe 403; live endpoint tests and OpenAPI export. |
| `postgresql-table-design` | Core rules, time/data types, indexes and constraints sections | Additive migration, `TIMESTAMPTZ`, FKs, unique schedule occurrence, bounded claim index and explicit schema. |
| `supabase-postgres-best-practices` | Rule categories and concurrency/locking guidance | PostgreSQL tests use `FOR UPDATE SKIP LOCKED`, unique constraints and short transactions; no Supabase dependency or features were added. |
| `python-testing-patterns` | pytest integration, fixture, concurrency and isolation guidance | Added a red/green fixed interval test and scoped live PostgreSQL scheduler/worker/retry/fence tests with cleanup. |
| `security-best-practices` | Python security report guidance | No unauthenticated API mutation; handlers are allowlisted; errors/logs are sanitized; secrets are not returned. This is a focused implementation review, not a full independent security audit. |
| `openapi-spec-generation` | OpenAPI 3.1 structure and security guidance | Exported the implemented GET/403 contracts; no write security scheme is declared because mutations remain disabled. |
| `orchestration` | Skill entry and CLI/version-matching requirements | No Orca orchestration command or agent delegation used; the project task explicitly requires a native runtime and one coding agent. |
| `swe-devops-standards` | Environment, test, reproducibility and script safety sections | Kept one worker, project-local runtimes, identity-checked process lifecycle, no dependency additions; geospatial-specific guidance was not applicable. |
| `frontend-design` | Distinctive direction, quality floor, critique and copy sections | Preserved the established Blue Gaming Editorial Command Center; inspected the actual live screen and increased automation label/copy sizes after spotting undersized text. |
| `anti-ui-slop` | Design contract and hard finish-gate overview | Kept existing product design and clear real-vs-demo state; reviewed a live browser screenshot rather than rebuilding. |
| `vercel-react-best-practices` | Data-fetching and rendering guidance | Concurrent read-only requests use `Promise.all`; effect uses `AbortController` to prevent stale updates. |
| `vercel-composition-patterns` | Component composition guidance | Inspected; no component API or boolean-prop proliferation justified a composition refactor in this focused workflow page. |
| `web-design-guidelines` | Semantic/focus/interaction review guidance | Live loading, alert, empty and disabled states are labeled; keyboard E2E and responsive suite rerun. Formal axe/Lighthouse remain unrun. |
| `adversarial-ux-test` | Hostile-user testing approach | Checked stale/unknown worker state, failed LIVE fetch, disabled action explanation and absence of silent demo fallback. |
| `playwright-cli` | Local browser test workflows | Existing locked `@playwright/test` runner/browser was reused; no global CLI install. Chromium run covered baseline and live API integration. |
| `agent-browser` | Loaded the installed `agent-browser skills get core` workflow before browser use | Opened the local `/workflows` page, used the accessibility snapshot to switch to LIVE, inspected real heartbeat-derived state, captured and visually inspected `screenshots/live-automation-agent-browser.png`, and closed the browser. |

No Lighthouse, axe, Firefox/WebKit or screen-reader package was installed because the existing project browser setup is Chromium-only and C: free space was close to the minimum guardrail. No screenshots or test evidence were fabricated.
