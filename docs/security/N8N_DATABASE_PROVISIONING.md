# Future isolated n8n database provisioning (not executed)

No n8n database or role has been created. The security gate currently blocks installation, so database provisioning is not required or authorized by this document.

If a later gate passes, use a separately reviewed PostgreSQL 17 provisioning script for `gaming_newsroom_n8n_db` and `gaming_newsroom_n8n_app`. Keep the database and runtime identity separate from `gaming_newsroom_db` / `gaming_newsroom_app`. Runtime role must not have `SUPERUSER`, `CREATEDB`, or `CREATEROLE`; database ownership and schema permissions must match the exact n8n migration behavior verified for the selected version. Use an authorized local administrator and psql's interactive `\password` flow; do not put passwords in SQL, command arguments, chat, or logs. Store runtime credentials only in an ignored, access-restricted n8n configuration. Verify ownership, effective privileges, connection identity and schema migration behavior before starting n8n.

Do not modify `pg_hba.conf`, restart PostgreSQL, use administrator credentials in application runtime, or touch other project databases. The exact manual command and SQL should only be prepared after the security gate passes and n8n's target schema requirements are confirmed.
