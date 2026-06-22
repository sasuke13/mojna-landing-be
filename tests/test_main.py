from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.main import create_app, main
from tests.factories import SettingsFactory


class TestMain:
    @pytest.mark.asyncio
    async def test_app_lifespan_disposes_engines(self) -> None:
        mock_async_engine = AsyncMock()
        mock_sync_engine = MagicMock()
        settings = SettingsFactory.build()

        with (
            patch("src.main.async_engine", mock_async_engine),
            patch("src.main.sync_engine", mock_sync_engine),
        ):
            app = create_app(settings)
            async with app.router.lifespan_context(app):
                pass

            mock_async_engine.dispose.assert_awaited_once()
            mock_sync_engine.dispose.assert_called_once()

    def test_main_runs_uvicorn(self, test_settings) -> None:
        with (
            patch("src.main.uvicorn.run") as uvicorn_run,
            patch("src.main.settings", test_settings),
        ):
            main()

        uvicorn_run.assert_called_once()
