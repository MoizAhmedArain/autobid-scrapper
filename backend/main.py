"""FastAPI application entrypoint, middleware, and exception handlers."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.config import (
    APP_DESCRIPTION,
    APP_TITLE,
    APP_VERSION,
    load_api_settings,
)
from backend.dependencies import close_mongo_state, init_mongo_state
from backend.routes import router as api_router
from backend.schemas import ErrorResponse
from db.exceptions import DatabaseConfigError, DatabaseConnectionError, DatabaseError

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage MongoDB connection lifecycle on application startup and shutdown."""
    try:
        init_mongo_state(app.state)
    except (DatabaseConfigError, DatabaseConnectionError) as exc:
        # Log without secrets; allow app to boot so /api/health or lazy init can report status.
        logger.error("MongoDB initialization during startup failed: %s", exc)
    yield
    close_mongo_state(app.state)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = load_api_settings()

    app = FastAPI(
        title=APP_TITLE,
        description=APP_DESCRIPTION,
        version=APP_VERSION,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "OPTIONS"],
        allow_headers=["Content-Type", "Accept"],
    )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        _request: Request, exc: HTTPException
    ) -> JSONResponse:
        payload = ErrorResponse(
            success=False,
            error="http_error",
            detail=str(exc.detail),
        )
        return JSONResponse(status_code=exc.status_code, content=payload.model_dump())

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        first_err = exc.errors()[0] if exc.errors() else {}
        loc = ".".join(str(part) for part in first_err.get("loc", []))
        msg = first_err.get("msg", "Invalid request parameters")
        detail = f"{loc}: {msg}" if loc else msg
        payload = ErrorResponse(
            success=False,
            error="validation_error",
            detail=detail,
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=payload.model_dump(),
        )

    @app.exception_handler(DatabaseError)
    async def database_exception_handler(
        _request: Request, exc: DatabaseError
    ) -> JSONResponse:
        logger.error("Database error handled: %s", type(exc).__name__)
        payload = ErrorResponse(
            success=False,
            error="database_error",
            detail="A database error occurred while processing the request.",
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=payload.model_dump(),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        _request: Request, exc: Exception
    ) -> JSONResponse:
        logger.error("Unhandled API error: %s", type(exc).__name__)
        payload = ErrorResponse(
            success=False,
            error="internal_server_error",
            detail="An unexpected error occurred.",
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=payload.model_dump(),
        )

    app.include_router(api_router)
    return app


app = create_app()
