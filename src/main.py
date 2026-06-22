from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError

from src.admin import admin
from src.api.router import api_router
from src.config import Settings, settings
from src.utils.db import async_engine, sync_engine
from src.utils.http import get_client_ip
from src.utils.logging import configure_logging, get_logger

logger = get_logger(__name__)


def create_app(app_settings: Settings | None = None) -> FastAPI:
    app_settings = app_settings or settings

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        configure_logging()
        logger.info("application_started")
        yield
        logger.info("application_shutdown")
        await async_engine.dispose()
        sync_engine.dispose()

    app = FastAPI(
        title="Mojna Landing API",
        lifespan=lifespan,
    )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ):
        invalid_fields = [
            ".".join(str(part) for part in error.get("loc", ()))
            for error in exc.errors()
        ]
        logger.warning(
            "request_validation_failed",
            path=request.url.path,
            method=request.method,
            client_ip=get_client_ip(request),
            invalid_fields=invalid_fields,
        )
        return await request_validation_exception_handler(request, exc)

    app.state.settings = app_settings
    app.include_router(api_router)
    admin.mount_to(app)

    return app


app = create_app()


def main() -> None:
    uvicorn.run(
        "src.main:app",
        host=settings.uvicorn_host,
        port=settings.uvicorn_port,
        reload=settings.uvicorn_reload,
        workers=settings.uvicorn_workers if not settings.uvicorn_reload else 1,
        timeout_keep_alive=settings.uvicorn_timeout,
    )


if __name__ == "__main__":
    main()
