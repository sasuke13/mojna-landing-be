from src.config import Settings
from tests.factories import SettingsFactory


class TestSettings:
    def test_database_url_async_normalizes_postgresql_url(self) -> None:
        settings = SettingsFactory.build(
            database_url="postgresql://user:pass@localhost/db",
        )

        assert (
            settings.database_url_async == "postgresql+asyncpg://user:pass@localhost/db"
        )

    def test_database_url_async_keeps_asyncpg_url(self) -> None:
        settings = SettingsFactory.build(
            database_url="postgresql+asyncpg://user:pass@localhost/db",
        )

        assert (
            settings.database_url_async == "postgresql+asyncpg://user:pass@localhost/db"
        )

    def test_database_url_sync_normalizes_asyncpg_url(self) -> None:
        settings = SettingsFactory.build(
            database_url="postgresql+asyncpg://user:pass@localhost/db",
        )

        assert (
            settings.database_url_sync == "postgresql+psycopg2://user:pass@localhost/db"
        )

    def test_database_url_sync_normalizes_plain_postgresql_url(self) -> None:
        settings = SettingsFactory.build(
            database_url="postgresql://user:pass@localhost/db",
        )

        assert (
            settings.database_url_sync == "postgresql+psycopg2://user:pass@localhost/db"
        )

    def test_database_url_async_normalizes_psycopg2_url(self) -> None:
        settings = SettingsFactory.build(
            database_url="postgresql+psycopg2://user:pass@localhost/db",
        )

        assert (
            settings.database_url_async == "postgresql+asyncpg://user:pass@localhost/db"
        )

    def test_database_url_async_returns_unknown_driver_unchanged(self) -> None:
        settings = SettingsFactory.build(database_url="mysql://user:pass@localhost/db")

        assert settings.database_url_async == "mysql://user:pass@localhost/db"

    def test_database_url_sync_returns_unknown_driver_unchanged(self) -> None:
        settings = SettingsFactory.build(database_url="mysql://user:pass@localhost/db")

        assert settings.database_url_sync == "mysql://user:pass@localhost/db"

    def test_telegram_settings_default_to_none(self, test_settings: Settings) -> None:
        assert test_settings.telegram_bot_token is None
        assert test_settings.telegram_chat_id is None
        assert test_settings.cal_com_webhook_secret is None
