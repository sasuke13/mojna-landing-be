from typing import Any

import structlog
from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from src.config import Settings
from src.models.form_submissions import Submission
from src.utils.messages import (
    build_cal_com_webhook_message,
    build_calendly_click_message,
    build_form_submission_message,
)

logger = structlog.get_logger(__name__)

TELEGRAM_MESSAGE_LIMIT = 4096


class TelegramNotificationService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @property
    def is_configured(self) -> bool:
        return bool(
            self._settings.telegram_bot_token and self._settings.telegram_chat_id
        )

    async def notify_calendly_click(self, payload: dict[str, Any]) -> bool:
        if not self.is_configured:
            logger.warning(
                "telegram_not_configured",
                notification_type="calendly_click",
                link_id=payload.get("link_id"),
            )
            return False

        text = build_calendly_click_message(payload)
        return await self._send(text, notification_type="calendly_click")

    async def notify_form_submission(self, submission: Submission) -> bool:
        if not self.is_configured:
            logger.warning(
                "telegram_not_configured",
                notification_type="form_submission",
                submission_id=str(submission.id),
            )
            return False

        text = build_form_submission_message(submission)
        return await self._send(text, notification_type="form_submission")

    async def notify_cal_com_webhook(
        self,
        trigger_event: str,
        payload: dict[str, Any],
    ) -> bool:
        if not self.is_configured:
            logger.warning(
                "telegram_not_configured",
                notification_type="cal_com_webhook",
                trigger_event=trigger_event,
            )
            return False

        text = build_cal_com_webhook_message(trigger_event, payload)
        return await self._send(
            text,
            notification_type="cal_com_webhook",
        )

    async def _send(self, text: str, *, notification_type: str) -> bool:
        assert self._settings.telegram_bot_token is not None
        assert self._settings.telegram_chat_id is not None

        message = text[:TELEGRAM_MESSAGE_LIMIT]

        try:
            async with Bot(token=self._settings.telegram_bot_token) as bot:
                await bot.send_message(
                    chat_id=self._settings.telegram_chat_id,
                    text=message,
                )
        except TelegramAPIError as exc:
            logger.exception(
                "telegram_notification_failed",
                notification_type=notification_type,
                error=str(exc),
            )
            return False

        logger.info(
            "telegram_notification_sent",
            notification_type=notification_type,
        )
        return True
