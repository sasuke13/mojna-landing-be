from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi_pagination import add_pagination

from src.admin import admin
from src.api.router import api_router
from src.config import Settings, settings
from src.utils.db import async_engine, sync_engine


def create_app(app_settings: Settings | None = None) -> FastAPI:
    app_settings = app_settings or settings

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        await async_engine.dispose()
        sync_engine.dispose()

    app = FastAPI(
        title="Mojna Landing API",
        lifespan=lifespan,
    )

    app.state.settings = app_settings
    app.include_router(api_router)
    admin.mount_to(app)
    add_pagination(app)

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
