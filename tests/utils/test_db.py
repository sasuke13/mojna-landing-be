from unittest.mock import AsyncMock, patch

import pytest

from src.utils.db import get_session


class TestDatabaseUtils:
    @pytest.mark.asyncio
    async def test_get_session_yields_async_session(self) -> None:
        mock_session = AsyncMock()
        session_context = AsyncMock()
        session_context.__aenter__ = AsyncMock(return_value=mock_session)
        session_context.__aexit__ = AsyncMock(return_value=False)

        with patch("src.utils.db.AsyncSessionLocal", return_value=session_context):
            generator = get_session()
            session = await generator.__anext__()

        assert session is mock_session
        await generator.aclose()
