import structlog

from src.repositories.tracking import RawEventRepository
from src.schemas.cal_com import CalComWebhook, CalComWebhookResponse
from src.services.notifications import TelegramNotificationService

logger = structlog.get_logger(__name__)


class CalComWebhookService:
    def __init__(
        self,
        raw_event_repository: RawEventRepository,
        notification_service: TelegramNotificationService,
    ) -> None:
        self._raw_event_repository = raw_event_repository
        self._notification_service = notification_service

    async def handle_webhook(self, webhook: CalComWebhook) -> CalComWebhookResponse:
        event_data = {
            "event_type": "cal_com_webhook",
            "trigger_event": webhook.triggerEvent,
            "created_at": (
                webhook.createdAt.isoformat() if webhook.createdAt is not None else None
            ),
            "payload": webhook.payload,
        }
        event = await self._raw_event_repository.save(
            referral_id=None,
            event_data=event_data,
        )

        notified = await self._notification_service.notify_cal_com_webhook(
            webhook.triggerEvent,
            webhook.payload,
        )

        logger.info(
            "cal_com_webhook_processed",
            event_id=str(event.id),
            trigger_event=webhook.triggerEvent,
            notified=notified,
        )

        return CalComWebhookResponse(
            event_id=event.id,
            trigger_event=webhook.triggerEvent,
            notified=notified,
        )
