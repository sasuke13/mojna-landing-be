from unittest.mock import AsyncMock

from src.repositories.submissions import SubmissionRepository
from src.repositories.tracking import RawEventRepository, ReferralLinkRepository
from src.services.cal_com import CalComWebhookService
from src.services.notifications import TelegramNotificationService
from src.services.submissions import SubmissionService
from src.services.tracking import TrackingService


class ServiceTestBuilder:
    def __init__(self) -> None:
        self.referral_repository = AsyncMock(spec=ReferralLinkRepository)
        self.raw_event_repository = AsyncMock(spec=RawEventRepository)
        self.notification_service = AsyncMock(spec=TelegramNotificationService)
        self.submission_repository = AsyncMock(spec=SubmissionRepository)

    def build_tracking_service(self) -> TrackingService:
        return TrackingService(
            referral_repository=self.referral_repository,
            raw_event_repository=self.raw_event_repository,
            notification_service=self.notification_service,
        )

    def build_submission_service(self) -> SubmissionService:
        return SubmissionService(
            submission_repository=self.submission_repository,
            notification_service=self.notification_service,
        )

    def build_cal_com_webhook_service(self) -> CalComWebhookService:
        return CalComWebhookService(
            raw_event_repository=self.raw_event_repository,
            notification_service=self.notification_service,
        )
