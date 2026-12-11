from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging, get_logger
from app.core.request_id import RequestIdMiddleware
from app.db.session import create_database_engine

logger = get_logger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()
    configure_logging(app_settings.log_level)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        engine = create_database_engine(app_settings.database_url)
        application.state.database_engine = engine
        try:
            yield
        finally:
            if engine is not None:
                engine.dispose()

    docs_enabled = app_settings.app_env in {"development", "test"}
    app = FastAPI(
        title=app_settings.app_name,
        version=app_settings.app_version,
        debug=False,
        docs_url="/docs" if docs_enabled else None,
        redoc_url="/redoc" if docs_enabled else None,
        openapi_url="/openapi.json" if docs_enabled else None,
        lifespan=lifespan,
    )
    app.state.settings = app_settings
    if app_settings.app_env in {"development", "test"}:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=[
                "http://127.0.0.1:5173",
                "http://127.0.0.1:4173",
            ],
            allow_methods=["GET"],
            allow_headers=["Accept", "X-Request-ID"],
            allow_credentials=False,
        )
    app.add_middleware(RequestIdMiddleware)
    app.include_router(api_router, prefix="/api/v1")

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(
        request: Request, exception: StarletteHTTPException
    ) -> JSONResponse:
        code = "not_found" if exception.status_code == 404 else "http_error"
        message = exception.detail if isinstance(exception.detail, str) else "Request failed"
        return JSONResponse(
            status_code=exception.status_code,
            content={
                "error": {
                    "code": code,
                    "message": message,
                    "request_id": getattr(request.state, "request_id", "unknown"),
                }
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, _exception: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "validation_error",
                    "message": "Request validation failed",
                    "request_id": getattr(request.state, "request_id", "unknown"),
                }
            },
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(request: Request, exception: Exception) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(
            "unhandled_request_error",
            extra={"request_id": request_id, "error_type": type(exception).__name__},
        )
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "internal_error",
                    "message": "An unexpected error occurred",
                    "request_id": request_id,
                }
            },
        )

    return app


app = create_app()
