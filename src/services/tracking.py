import structlog

from src.repositories.tracking import RawEventRepository, ReferralLinkRepository
from src.schemas.tracking import CalendlyClickPayload, CalendlyClickResponse
from src.services.exceptions import ReferralLinkNotFoundError
from src.services.notifications import TelegramNotificationService

logger = structlog.get_logger(__name__)


class TrackingService:
    def __init__(
        self,
        referral_repository: ReferralLinkRepository,
        raw_event_repository: RawEventRepository,
        notification_service: TelegramNotificationService,
    ) -> None:
        self._referral_repository = referral_repository
        self._raw_event_repository = raw_event_repository
        self._notification_service = notification_service

    async def track_calendly_click(
        self,
        payload: CalendlyClickPayload,
    ) -> CalendlyClickResponse:
        referral = None

        if payload.link_id:
            referral = await self._referral_repository.get_by_link_id(payload.link_id)
            if referral is None:
                logger.warning("referral_link_not_found", link_id=payload.link_id)
                raise ReferralLinkNotFoundError(payload.link_id)
            self._referral_repository.increment_conversion(referral)

        event_data = {
            "event_type": "calendly_click",
            **payload.model_dump(mode="json"),
        }
        event = await self._raw_event_repository.save(
            referral_id=referral.id if referral else None,
            event_data=event_data,
        )

        notified = await self._notification_service.notify_calendly_click(event_data)

        logger.info(
            "calendly_click_tracked",
            event_id=str(event.id),
            link_id=payload.link_id,
            referral_id=str(referral.id) if referral else None,
            notified=notified,
        )

        return CalendlyClickResponse(event_id=event.id, notified=notified)
