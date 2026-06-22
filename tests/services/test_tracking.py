from unittest.mock import AsyncMock

import pytest

from src.schemas.tracking import CalendlyClickPayload
from src.services.exceptions import ReferralLinkNotFoundError
from tests.support.service_builder import ServiceTestBuilder


class TestTrackingService:
    @pytest.mark.asyncio
    async def test_track_calendly_click_without_referral(
        self, sample_raw_event
    ) -> None:
        builder = ServiceTestBuilder()
        builder.raw_event_repository.save = AsyncMock(return_value=sample_raw_event)
        builder.notification_service.notify_calendly_click = AsyncMock(
            return_value=False
        )
        service = builder.build_tracking_service()

        response = await service.track_calendly_click(
            CalendlyClickPayload(context={"page": "/"})
        )

        builder.referral_repository.get_by_link_id.assert_not_awaited()
        builder.raw_event_repository.save.assert_awaited_once()
        assert response.event_id == sample_raw_event.id
        assert response.notified is False

    @pytest.mark.asyncio
    async def test_track_calendly_click_with_referral(
        self,
        sample_referral,
        sample_raw_event,
    ) -> None:
        builder = ServiceTestBuilder()
        builder.referral_repository.get_by_link_id = AsyncMock(
            return_value=sample_referral
        )
        builder.raw_event_repository.save = AsyncMock(return_value=sample_raw_event)
        builder.notification_service.notify_calendly_click = AsyncMock(
            return_value=True
        )
        service = builder.build_tracking_service()

        response = await service.track_calendly_click(
            CalendlyClickPayload(link_id="referral-abc", context={"page": "/pricing"})
        )

        builder.referral_repository.increment_conversion.assert_called_once_with(
            sample_referral
        )
        assert response.notified is True

    @pytest.mark.asyncio
    async def test_track_calendly_click_raises_for_missing_referral(self) -> None:
        builder = ServiceTestBuilder()
        builder.referral_repository.get_by_link_id = AsyncMock(return_value=None)
        service = builder.build_tracking_service()

        with pytest.raises(ReferralLinkNotFoundError):
            await service.track_calendly_click(
                CalendlyClickPayload(link_id="missing-link")
            )
