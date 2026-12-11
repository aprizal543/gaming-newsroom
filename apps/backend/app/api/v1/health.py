import logging

from fastapi import APIRouter, Request, Response
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.schemas import HealthResponse

router = APIRouter(tags=["health"])
logger = logging.getLogger(__name__)


@router.get("/health/live", response_model=HealthResponse, response_model_exclude_none=True)
def live_health() -> HealthResponse:
    return HealthResponse(status="alive")


@router.get("/health/ready", response_model=HealthResponse)
def ready_health(request: Request, response: Response) -> HealthResponse:
    engine = getattr(request.app.state, "database_engine", None)
    if engine is None:
        response.status_code = 503
        return HealthResponse(
            status="not_ready",
            dependencies={"database": "not_configured"},
        )

    try:
        with engine.connect() as connection:
            database_name, role_name, ping = connection.execute(
                text("SELECT current_database(), current_user, 1")
            ).one()
    except SQLAlchemyError as exc:
        logger.warning(
            "database_readiness_failed",
            extra={
                "request_id": getattr(request.state, "request_id", "unknown"),
                "error_type": type(exc).__name__,
            },
        )
        response.status_code = 503
        return HealthResponse(
            status="not_ready",
            dependencies={"database": "unavailable"},
        )

    if (
        ping != 1
        or database_name != "gaming_newsroom_db"
        or role_name != "gaming_newsroom_app"
    ):
        response.status_code = 503
        return HealthResponse(
            status="not_ready",
            dependencies={"database": "identity_mismatch"},
        )

    return HealthResponse(status="ready", dependencies={"database": "ready"})
