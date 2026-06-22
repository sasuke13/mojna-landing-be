from unittest.mock import AsyncMock

import pytest

from src.schemas.cal_com import CalComWebhook
from tests.support.service_builder import ServiceTestBuilder


class TestCalComWebhookService:
    @pytest.mark.asyncio
    async def test_handle_webhook_saves_event_and_notifies(
        self,
        sample_raw_event,
    ) -> None:
        builder = ServiceTestBuilder()
        builder.raw_event_repository.save = AsyncMock(return_value=sample_raw_event)
        builder.notification_service.notify_cal_com_webhook = AsyncMock(
            return_value=True
        )
        service = builder.build_cal_com_webhook_service()

        response = await service.handle_webhook(
            CalComWebhook(
                triggerEvent="BOOKING_CREATED",
                payload={
                    "uid": "booking_abc123",
                    "title": "30 Minute Meeting",
                },
            )
        )

        builder.raw_event_repository.save.assert_awaited_once()
        save_kwargs = builder.raw_event_repository.save.await_args.kwargs
        assert save_kwargs["referral_id"] is None
        assert save_kwargs["event_data"]["trigger_event"] == "BOOKING_CREATED"
        assert save_kwargs["event_data"]["payload"]["uid"] == "booking_abc123"

        builder.notification_service.notify_cal_com_webhook.assert_awaited_once_with(
            "BOOKING_CREATED",
            {
                "uid": "booking_abc123",
                "title": "30 Minute Meeting",
            },
        )
        assert response.event_id == sample_raw_event.id
        assert response.trigger_event == "BOOKING_CREATED"
        assert response.notified is True
