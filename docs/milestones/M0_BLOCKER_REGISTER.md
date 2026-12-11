# M0 Blocker Register

| ID | Status | Impact | Evidence / required action |
|---|---|---|---|
| B-01 | BLOCKED — credential dependent | Project database/role provisioning, app-role login, live Alembic migration, and database readiness cannot be verified. | PostgreSQL 17 service and client tools are available, but no authorized project admin credential was supplied. An interactive, project-isolated provisioning script and setup guide are ready. Owner runs them locally; no password should be sent in chat. |
| B-02 | BLOCKED — security gate | n8n installation, startup, workflow import, and integration execution are stopped. | Exact `n8n@2.50.9` lock graph: npm audit reports 163 vulnerable package entries (32 critical, 76 high, 53 moderate, 2 low). `npm audit fix --dry-run --ignore-scripts` exits 1 and proposes no safe dependency changes. No `node_modules` or n8n process exists. Select a later npm-published version only after lifecycle, compatibility, and fresh audit gates pass; do not use `--force` or unreviewed overrides. |

Both blockers affect independent parts of M0. Backend and repository work that does not need the project database or n8n was completed and verified. Do not mark M0 READY or start M1 until both blockers are resolved and the blocked acceptance criteria are rerun.
