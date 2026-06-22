from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import Settings
from src.main import create_app
from src.models.form_submissions import Submission
from src.models.internal_statistics import RawEvent, ReferralLink
from src.utils.db import get_session
from tests.factories import (
    RawEventFactory,
    ReferralLinkFactory,
    SettingsFactory,
    SubmissionFactory,
)
from tests.support.telegram import TelegramBotTestHelper


@pytest.fixture(autouse=True)
def mock_telegram_bot():
    """Never call the real Telegram API during tests."""
    with TelegramBotTestHelper().patch_bot():
        yield


@pytest.fixture
def test_settings() -> Settings:
    return SettingsFactory.build()


@pytest.fixture
def telegram_settings(test_settings: Settings) -> Settings:
    return SettingsFactory.with_telegram(
        database_url=test_settings.database_url,
        admin_session_secret=test_settings.admin_session_secret,
    )


@pytest.fixture
def mock_session() -> AsyncMock:
    session = AsyncMock(spec=AsyncSession)
    session.scalar = AsyncMock(return_value=None)
    return session


@pytest.fixture
def app(test_settings: Settings):
    return create_app(test_settings)


@pytest.fixture
async def client(app, mock_session) -> AsyncGenerator[AsyncClient]:
    async def override_get_session() -> AsyncGenerator[AsyncMock]:
        yield mock_session

    app.dependency_overrides[get_session] = override_get_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_submission() -> Submission:
    return SubmissionFactory.build()


@pytest.fixture
def sample_referral() -> ReferralLink:
    return ReferralLinkFactory.build()


@pytest.fixture
def sample_raw_event(sample_referral: ReferralLink) -> RawEvent:
    return RawEventFactory.build(referral_id=sample_referral.id)
