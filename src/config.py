from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    database_url: str
    uvicorn_port: int = 8000
    uvicorn_host: str = "0.0.0.0"
    uvicorn_reload: bool = False
    uvicorn_workers: int = 1
    uvicorn_timeout: int = 30
    admin_session_secret: str

    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    cal_com_webhook_secret: str | None = None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def database_url_async(self) -> str:
        """Async driver URL for the API."""
        url = self.database_url
        if "+asyncpg" in url:
            return url
        if "+psycopg2" in url:
            return url.replace("postgresql+psycopg2", "postgresql+asyncpg", 1)
        if url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+asyncpg://", 1)
        return url

    @computed_field  # type: ignore[prop-decorator]
    @property
    def database_url_sync(self) -> str:
        """Sync driver URL for Alembic and Starlette Admin."""
        url = self.database_url
        if "+asyncpg" in url:
            return url.replace("postgresql+asyncpg", "postgresql+psycopg2", 1)
        if url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+psycopg2://", 1)
        return url


settings = Settings()
