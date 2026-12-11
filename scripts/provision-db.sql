\set ON_ERROR_STOP on
\pset pager off

SELECT rolsuper OR (rolcreatedb AND rolcreaterole) AS can_provision
FROM pg_roles
WHERE rolname = CURRENT_USER \gset
\if :can_provision
\else
    \echo 'This session needs PostgreSQL superuser or both CREATEDB and CREATEROLE privileges.'
    \quit 3
\endif
SELECT quote_ident(CURRENT_USER) AS admin_role_identifier \gset

SELECT EXISTS (
    SELECT 1 FROM pg_roles
    WHERE rolname IN ('gaming_newsroom_owner', 'gaming_newsroom_app')
) AS target_role_exists \gset
\if :target_role_exists
    \echo 'A target project role already exists; refusing to modify it.'
    \quit 3
\endif

SELECT EXISTS (
    SELECT 1 FROM pg_database WHERE datname = 'gaming_newsroom_db'
) AS target_database_exists \gset
\if :target_database_exists
    \echo 'gaming_newsroom_db already exists; refusing to modify it.'
    \quit 3
\endif

\prompt -s 'New password for gaming_newsroom_app (minimum 32 characters): ' app_password
SELECT length(:'app_password') >= 32 AS app_password_valid \gset
\if :app_password_valid
\else
    \echo 'Password must contain at least 32 characters; no project objects were created.'
    \unset app_password
    \quit 3
\endif

CREATE ROLE gaming_newsroom_owner
    NOLOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOINHERIT;

CREATE ROLE gaming_newsroom_app
    WITH LOGIN
    PASSWORD :'app_password'
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOINHERIT;
\unset app_password

-- PostgreSQL 17 requires SET ROLE membership when a non-superuser creates
-- a database or schema owned by a role other than itself. The provisioner
-- grants itself temporary SET access and revokes it before leaving this script.
GRANT gaming_newsroom_owner TO CURRENT_USER WITH INHERIT FALSE, SET TRUE;
SET ROLE gaming_newsroom_owner;
CREATE DATABASE gaming_newsroom_db
    WITH OWNER = gaming_newsroom_owner
    ENCODING = 'UTF8'
    TEMPLATE = template0;
REVOKE ALL ON DATABASE gaming_newsroom_db FROM PUBLIC;
GRANT CONNECT ON DATABASE gaming_newsroom_db TO gaming_newsroom_app;
GRANT CONNECT ON DATABASE gaming_newsroom_db TO :admin_role_identifier;
RESET ROLE;

\connect gaming_newsroom_db

SET ROLE gaming_newsroom_owner;
REVOKE CONNECT, TEMPORARY ON DATABASE gaming_newsroom_db FROM PUBLIC;
REVOKE CONNECT ON DATABASE gaming_newsroom_db FROM :admin_role_identifier;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
RESET ROLE;

GRANT gaming_newsroom_app TO CURRENT_USER WITH INHERIT FALSE, SET TRUE;
SET ROLE gaming_newsroom_app;
CREATE SCHEMA gaming_newsroom AUTHORIZATION CURRENT_USER;
RESET ROLE;
REVOKE gaming_newsroom_app FROM CURRENT_USER;

ALTER ROLE gaming_newsroom_app
    IN DATABASE gaming_newsroom_db
    SET search_path TO gaming_newsroom, public;

REVOKE gaming_newsroom_owner FROM CURRENT_USER;
\echo 'Project database and roles created. No password was printed.'
