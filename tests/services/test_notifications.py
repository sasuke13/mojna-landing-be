from unittest.mock import AsyncMock

import pytest
from aiogram.exceptions import TelegramAPIError

from src.config import Settings
from src.services.exceptions import ReferralLinkNotFoundError
from src.services.notifications import (
    TELEGRAM_MESSAGE_LIMIT,
    TelegramNotificationService,
)
from tests.support.telegram import TelegramBotTestHelper


class TestReferralLinkNotFoundError:
    def test_contains_link_id(self) -> None:
        error = ReferralLinkNotFoundError("missing-link")

        assert error.link_id == "missing-link"
        assert "missing-link" in str(error)


class TestTelegramNotificationService:
    def test_is_configured(self, telegram_settings: Settings) -> None:
        service = TelegramNotificationService(telegram_settings)

        assert service.is_configured is True

    def test_is_not_configured(self, test_settings: Settings) -> None:
        service = TelegramNotificationService(test_settings)

        assert service.is_configured is False

    @pytest.mark.asyncio
    async def test_notify_calendly_click_without_configuration(
        self,
        test_settings: Settings,
    ) -> None:
        service = TelegramNotificationService(test_settings)

        notified = await service.notify_calendly_click({"link_id": "ref-1"})

        assert notified is False

    @pytest.mark.asyncio
    async def test_notify_form_submission_without_configuration(
        self,
        test_settings: Settings,
        sample_submission,
    ) -> None:
        service = TelegramNotificationService(test_settings)

        notified = await service.notify_form_submission(sample_submission)

        assert notified is False

    @pytest.mark.asyncio
    async def test_notify_calendly_click_sends_message(
        self,
        telegram_settings: Settings,
    ) -> None:
        service = TelegramNotificationService(telegram_settings)
        helper = TelegramBotTestHelper()

        with helper.patch_bot() as bot:
            notified = await service.notify_calendly_click(
                {"link_id": "ref-1", "context": {"page": "/"}}
            )

        assert notified is True
        bot.send_message.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_notify_form_submission_sends_message(
        self,
        telegram_settings: Settings,
        sample_submission,
    ) -> None:
        service = TelegramNotificationService(telegram_settings)
        helper = TelegramBotTestHelper()

        with helper.patch_bot() as bot:
            notified = await service.notify_form_submission(sample_submission)

        assert notified is True
        bot.send_message.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_send_returns_false_on_telegram_api_error(
        self,
        telegram_settings: Settings,
    ) -> None:
        service = TelegramNotificationService(telegram_settings)
        helper = TelegramBotTestHelper()
        helper.bot.send_message = AsyncMock(
            side_effect=TelegramAPIError(AsyncMock(), "send failed")
        )

        with helper.patch_bot():
            notified = await service.notify_calendly_click({"link_id": "ref-1"})

        assert notified is False

    @pytest.mark.asyncio
    async def test_send_truncates_long_messages(
        self,
        telegram_settings: Settings,
    ) -> None:
        service = TelegramNotificationService(telegram_settings)
        helper = TelegramBotTestHelper()

        with helper.patch_bot() as bot:
            await service.notify_calendly_click(
                {"link_id": "x" * TELEGRAM_MESSAGE_LIMIT, "context": {}}
            )

        sent_text = bot.send_message.await_args.kwargs["text"]
        assert len(sent_text) == TELEGRAM_MESSAGE_LIMIT
