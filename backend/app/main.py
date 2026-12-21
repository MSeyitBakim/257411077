import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import crawl, search, sites, system, tags, urls
from app.core.config import Settings
from app.core.exceptions import AppError
from app.core.logging import configure_logging
from app.db.migrate import apply_migrations
from app.db.session import open_connection
from app.services.search.query import QueryAnalyzer

log = logging.getLogger("api")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if settings.auto_migrate:
            with open_connection(settings.database_path) as conn:
                apply_migrations(conn)
        yield

    configure_logging(settings.log_level)
    app = FastAPI(title="Search Engine API", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.analyzer = QueryAnalyzer(settings)

    app.add_middleware(
        CORSMiddleware, allow_origins=list(settings.cors_origins),
        allow_methods=["GET", "POST", "PATCH", "DELETE"], allow_headers=["Content-Type"],
    )

    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            {"error": {"code": exc.code, "message": exc.message}}, status_code=exc.status_code
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation(_: Request, exc: RequestValidationError) -> JSONResponse:
        details = [
            {"field": ".".join(str(p) for p in err["loc"] if p != "body"), "message": err["msg"]}
            for err in exc.errors()
        ]
        return JSONResponse(
            {"error": {"code": "validation_error", "message": "Invalid request", "details": details}},
            status_code=422,
        )

    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
        log.error("unhandled error", exc_info=exc, extra={"path": request.url.path})
        return JSONResponse(
            {"error": {"code": "internal_error", "message": "Internal server error"}}, status_code=500
        )

    for module in (system, search, sites, tags, urls, crawl):
        app.include_router(module.router, prefix="/api/v1")
    return app


app = create_app()
