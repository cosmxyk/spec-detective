"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException

from app.api.health import router as health_router
from app.core.config import get_cors_origins
from app.core.exception_handlers import (
    handle_http_exception,
    handle_unexpected_exception,
    handle_validation_error,
)


def create_app() -> FastAPI:
    app = FastAPI(title="Spec Detective API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_cors_origins(),
        allow_credentials=True,
        allow_methods=["GET"],
        allow_headers=["Content-Type"],
    )
    app.add_exception_handler(HTTPException, handle_http_exception)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(Exception, handle_unexpected_exception)
    app.include_router(health_router, prefix="/api/v1")
    return app


app = create_app()
