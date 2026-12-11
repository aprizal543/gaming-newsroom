# Local PostgreSQL Provisioning

The PostgreSQL 17 Windows service is already running. M0 does not change its configuration or reuse another project's database. The provisioner creates only the project-specific `gaming_newsroom_owner`, `gaming_newsroom_app`, and `gaming_newsroom_db` objects, and exits before mutation if a target role or database already exists.

## Owner action required

Run this from the repository root in an interactive PowerShell session with a PostgreSQL superuser or a role that has both `CREATEDB` and `CREATEROLE`. The script checks that capability before creating anything and temporarily uses `SET ROLE` to assign the isolated database/schema owners, then revokes those temporary memberships. Use the service's local loopback endpoint. The admin and app passwords are entered at hidden prompts and are not part of the command line or this repository.

The temporary owner switch follows PostgreSQL 17's requirement that a user must be able to `SET ROLE` to a different database owner. See the [PostgreSQL 17 CREATE DATABASE reference](https://www.postgresql.org/docs/17/sql-createdatabase.html) and [GRANT reference](https://www.postgresql.org/docs/17/sql-grant.html).

```powershell
$psql = 'D:\Program Files\PostgreSQL\17\bin\psql.exe'
$adminRole = Read-Host 'Authorized PostgreSQL administrator role'
& $psql --no-psqlrc --host=127.0.0.1 --port=5432 --username=$adminRole --dbname=postgres --password --set=ON_ERROR_STOP=1 --file=scripts/provision-db.sql
```

The script asks for a new `gaming_newsroom_app` password (minimum 32 characters) without echoing it. The database is owned by a `NOLOGIN` owner role; the application role receives `CONNECT` plus `USAGE` and `CREATE` on its isolated application schema, and cannot create databases or roles. Do not send either password through chat. If a target role or database already exists, the script exits without changing it; inspect only those project objects before deciding how to proceed. Since PostgreSQL cannot create a database inside a transaction, inspect the project objects if an interruption occurs after role creation.

## Configure the backend

If `.env` does not exist, copy the template without overwriting an existing local file:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `DATABASE_URL` locally to use the application role and database. Percent-encode reserved URL characters in the password, and keep `.env` out of Git.

```text
postgresql+psycopg://gaming_newsroom_app:<URL-ENCODED-PASSWORD>@127.0.0.1:5432/gaming_newsroom_db
```

After provisioning, run `pg_isready` against loopback, verify `SELECT 1`, `current_database()` and `current_user` with the application role, then run `uv run alembic upgrade head` from `apps/backend`. The API readiness endpoint only returns ready for that exact database and role identity.
