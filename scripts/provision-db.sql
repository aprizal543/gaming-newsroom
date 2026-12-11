\set ON_ERROR_STOP on
\pset pager off

-- PostgreSQL 17: deliberately restrict this script to an authorized superuser.
-- Non-superuser ownership/membership provisioning is not supported by this script.
SELECT rolsuper AS is_authorized_superuser
FROM pg_roles WHERE rolname = CURRENT_USER \gset
\if :is_authorized_superuser
\else
    \echo 'Use an explicitly authorized PostgreSQL superuser.'
    \quit 3
\endif

SELECT EXISTS (SELECT 1 FROM pg_roles
    WHERE rolname IN ('gaming_newsroom_owner', 'gaming_newsroom_app')) AS target_role_exists \gset
\if :target_role_exists
    \echo 'A target project role already exists; refusing to modify it.'
    \quit 3
\endif
SELECT EXISTS (SELECT 1 FROM pg_database WHERE datname = 'gaming_newsroom_db') AS target_database_exists \gset
\if :target_database_exists
    \echo 'gaming_newsroom_db already exists; refusing to modify it.'
    \quit 3
\endif

CREATE ROLE gaming_newsroom_owner NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
CREATE ROLE gaming_newsroom_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
\password gaming_newsroom_app

CREATE DATABASE gaming_newsroom_db
    WITH OWNER = gaming_newsroom_owner ENCODING = 'UTF8' TEMPLATE = template0;
REVOKE ALL ON DATABASE gaming_newsroom_db FROM PUBLIC;
GRANT CONNECT ON DATABASE gaming_newsroom_db TO gaming_newsroom_app;

\connect gaming_newsroom_db
REVOKE CONNECT, TEMPORARY ON DATABASE gaming_newsroom_db FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE SCHEMA gaming_newsroom AUTHORIZATION gaming_newsroom_owner;
GRANT USAGE, CREATE ON SCHEMA gaming_newsroom TO gaming_newsroom_app;
ALTER ROLE gaming_newsroom_app IN DATABASE gaming_newsroom_db
    SET search_path TO gaming_newsroom, public;

\echo 'Project database and roles created.'
