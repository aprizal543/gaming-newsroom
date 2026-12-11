from pydantic import SecretStr
from sqlalchemy import Engine, create_engine


def create_database_engine(database_url: SecretStr | None) -> Engine | None:
    if database_url is None:
        return None
    return create_engine(
        database_url.get_secret_value(),
        pool_pre_ping=True,
        connect_args={"connect_timeout": 2},
    )
