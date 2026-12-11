from io import StringIO
from pathlib import Path

from alembic import command
from alembic.config import Config


def test_initial_migration_creates_only_the_project_schema() -> None:
    config_path = Path(__file__).resolve().parents[1] / "alembic.ini"
    output = StringIO()
    config = Config(str(config_path), output_buffer=output)
    config.set_main_option(
        "sqlalchemy.url",
        "postgresql+psycopg://test:test@127.0.0.1:5432/gaming_newsroom_db",
    )

    command.upgrade(config, "head", sql=True)
    generated_sql = output.getvalue()

    assert "CREATE SCHEMA IF NOT EXISTS gaming_newsroom" in generated_sql
    assert "CREATE TABLE articles" not in generated_sql
    assert "CREATE TABLE sources" not in generated_sql
