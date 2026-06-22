from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import Settings
from src.repositories.submissions import SubmissionRepository
from src.repositories.tracking import RawEventRepository, ReferralLinkRepository
from src.services.cal_com import CalComWebhookService
from src.services.notifications import TelegramNotificationService
from src.services.submissions import SubmissionService
from src.services.tracking import TrackingService
from src.utils.db import get_session

DbSession = Annotated[AsyncSession, Depends(get_session)]


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_notification_service(settings: SettingsDep) -> TelegramNotificationService:
    return TelegramNotificationService(settings)


NotificationServiceDep = Annotated[
    TelegramNotificationService,
    Depends(get_notification_service),
]


def get_submission_service(
    session: DbSession,
    notification_service: NotificationServiceDep,
) -> SubmissionService:
    return SubmissionService(
        submission_repository=SubmissionRepository(session),
        notification_service=notification_service,
    )


SubmissionServiceDep = Annotated[SubmissionService, Depends(get_submission_service)]


def get_tracking_service(
    session: DbSession,
    notification_service: NotificationServiceDep,
) -> TrackingService:
    return TrackingService(
        referral_repository=ReferralLinkRepository(session),
        raw_event_repository=RawEventRepository(session),
        notification_service=notification_service,
    )


TrackingServiceDep = Annotated[TrackingService, Depends(get_tracking_service)]


def get_cal_com_webhook_service(
    session: DbSession,
    notification_service: NotificationServiceDep,
) -> CalComWebhookService:
    return CalComWebhookService(
        raw_event_repository=RawEventRepository(session),
        notification_service=notification_service,
    )


CalComWebhookServiceDep = Annotated[
    CalComWebhookService,
    Depends(get_cal_com_webhook_service),
]
