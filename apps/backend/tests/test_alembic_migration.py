from io import StringIO
from pathlib import Path

from alembic import command
from alembic.config import Config


def test_migrations_keep_preprovisioned_schema_and_project_tables_only() -> None:
    config_path = Path(__file__).resolve().parents[1] / "alembic.ini"
    output = StringIO()
    config = Config(str(config_path), output_buffer=output)
    config.set_main_option(
        "sqlalchemy.url",
        "postgresql+psycopg://test:test@127.0.0.1:5432/gaming_newsroom_db",
    )

    command.upgrade(config, "head", sql=True)
    generated_sql = output.getvalue()

    assert "CREATE SCHEMA" not in generated_sql
    assert "CREATE TABLE articles" not in generated_sql
    assert "CREATE TABLE sources" not in generated_sql
    for table in (
        "workflow_definitions",
        "workflow_schedules",
        "workflow_runs",
        "task_runs",
        "execution_events",
        "workflow_attempts",
        "runtime_heartbeats",
    ):
        assert f"CREATE TABLE gaming_newsroom.{table}" in generated_sql
    assert "max_attempts <= 5" in generated_sql
    assert "interval_seconds BETWEEN 1 AND 86400" in generated_sql
