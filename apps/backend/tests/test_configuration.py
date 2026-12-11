from pydantic import SecretStr

from app.core.config import Settings


def test_settings_default_to_development_without_database() -> None:
    settings = Settings(_env_file=None)

    assert settings.app_env == "development"
    assert settings.database_url is None


def test_database_url_is_masked_in_settings_representation() -> None:
    settings = Settings(
        _env_file=None,
        database_url=SecretStr(
            "postgresql+psycopg://private-user:private-password@127.0.0.1:5432/gaming_newsroom_db"
        ),
    )

    assert "private-password" not in repr(settings)
    assert str(settings.database_url) == "**********"
