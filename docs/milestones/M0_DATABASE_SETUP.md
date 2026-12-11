# Local PostgreSQL Provisioning

This guide provisions only `gaming_newsroom_owner`, `gaming_newsroom_app`, and `gaming_newsroom_db`. It does not alter PostgreSQL configuration or any other project. The script intentionally requires an explicitly authorized PostgreSQL superuser: it creates the database with the NOLOGIN owner and creates the schema as that owner. A non-superuser route is not enabled because this workflow does not establish its role-membership safety.

## Provision locally

From the repository root, use an interactive PowerShell session. The administrator role name and password are entered locally; do not share credentials in chat. `\password` prompts for the app password using psql's password handling and does not interpolate plaintext into a SQL statement. It does not enforce a 32-character minimum; choose a strong unique password. The role flags are least privilege: owner is `NOLOGIN`, and both roles have `NOSUPERUSER NOCREATEDB NOCREATEROLE`.

```powershell
$psql = 'D:\Program Files\PostgreSQL\17\bin\psql.exe'
$adminRole = Read-Host 'Authorized PostgreSQL superuser role'
& $psql --no-psqlrc --host=127.0.0.1 --port=5432 --username=$adminRole --dbname=postgres --password --set=ON_ERROR_STOP=1 --file=scripts/provision-db.sql
```

Preflight refuses to proceed if either target role exists or the target database exists. Provisioning is not transactional: if interrupted, do not blindly rerun. Inspect only these three project objects using the authorized administrator. If any partial target exists, stop and have the administrator review its ownership/dependencies; remove or repair only confirmed project-owned partial objects before rerunning. Never drop or alter unrelated objects. No temporary memberships are granted, so successful execution leaves none behind.

## Verify schema and migration compatibility

The schema is owned by `gaming_newsroom_owner`; `gaming_newsroom_app` gets only database `CONNECT` and schema `USAGE, CREATE`, with no database-level `CREATE`. Provision the schema before Alembic. The first revision is a no-op because a runtime role without database CREATE cannot execute `CREATE SCHEMA IF NOT EXISTS`, even when the schema already exists. Alembic then creates the version table and application tables under the app role's configured search path. The migration downgrade's `DROP SCHEMA` requires schema ownership and therefore must be run by the owner/admin; routine app-role upgrades do not require global administrative privileges.

After provisioning, configure the ignored local `.env` `DATABASE_URL` with the app role and URL-encoded password:

```text
postgresql+psycopg://gaming_newsroom_app:<URL-ENCODED-PASSWORD>@127.0.0.1:5432/gaming_newsroom_db
```

From `apps/backend`, run `uv run alembic upgrade head`, then `uv run alembic current`. Verify as the app role that `current_database()` is `gaming_newsroom_db`, `current_user` is `gaming_newsroom_app`, and `SELECT 1` succeeds. Finally start the API by the project's local procedure and confirm readiness returns HTTP 200. Do not include credentials in Git or logs.
