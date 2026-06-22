import json
from unittest.mock import AsyncMock

import pytest

from src.api.deps import (
    get_cal_com_webhook_service,
    get_submission_service,
    get_tracking_service,
)
from src.schemas.cal_com import CalComWebhookResponse
from src.schemas.tracking import CalendlyClickResponse
from src.services.exceptions import ReferralLinkNotFoundError
from src.utils.cal_com import compute_cal_com_signature
from tests.factories import SettingsFactory


class TestSubmissionsEndpoint:
    @pytest.mark.asyncio
    async def test_create_submission(self, client, app, sample_submission) -> None:
        service = AsyncMock()
        service.create_submission = AsyncMock(return_value=(sample_submission, True))
        app.dependency_overrides[get_submission_service] = lambda: service

        response = await client.post(
            "/api/submissions",
            json={
                "email": "jane@example.com",
                "short_name": "Jane Doe",
                "desired_meet_dates": ["2026-06-25", "2026-06-26"],
                "description": "Need a discovery call",
            },
        )

        assert response.status_code == 201
        body = response.json()
        assert body["email"] == "jane@example.com"
        assert body["short_name"] == "Jane Doe"
        assert body["description"] == "Need a discovery call"
        service.create_submission.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_validation_error(self, client) -> None:
        response = await client.post(
            "/api/submissions",
            json={
                "email": "not-an-email",
                "short_name": "",
                "desired_meet_dates": [],
                "description": "",
            },
        )

        assert response.status_code == 422


class TestTrackingEndpoint:
    @pytest.mark.asyncio
    async def test_track_calendly_click(self, client, app) -> None:
        service = AsyncMock()
        service.track_calendly_click = AsyncMock(
            return_value=CalendlyClickResponse(
                event_id="550e8400-e29b-41d4-a716-446655440000",
                notified=True,
            )
        )
        app.dependency_overrides[get_tracking_service] = lambda: service

        response = await client.post(
            "/api/tracking/calendly-click",
            json={"context": {"page": "/"}},
        )

        assert response.status_code == 200
        assert response.json()["notified"] is True
        service.track_calendly_click.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_returns_404_for_missing_referral(self, client, app) -> None:
        service = AsyncMock()
        service.track_calendly_click = AsyncMock(
            side_effect=ReferralLinkNotFoundError("missing-link")
        )
        app.dependency_overrides[get_tracking_service] = lambda: service

        response = await client.post(
            "/api/tracking/calendly-click",
            json={"link_id": "missing-link"},
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Referral link not found"


class TestCalComWebhookEndpoint:
    @pytest.fixture
    def booking_created_payload(self) -> dict:
        return {
            "triggerEvent": "BOOKING_CREATED",
            "createdAt": "2024-03-15T10:00:00Z",
            "payload": {
                "uid": "booking_abc123",
                "title": "30 Minute Meeting",
                "status": "ACCEPTED",
                "startTime": "2024-03-20T15:00:00Z",
                "endTime": "2024-03-20T15:30:00Z",
                "organizer": {
                    "name": "John Doe",
                    "email": "john@example.com",
                },
                "attendees": [
                    {
                        "name": "Jane Smith",
                        "email": "jane@example.com",
                    }
                ],
            },
        }

    @pytest.mark.asyncio
    async def test_accepts_signed_webhook(
        self,
        client,
        app,
        booking_created_payload,
    ) -> None:
        app.state.settings = SettingsFactory.build(
            cal_com_webhook_secret="test-webhook-secret",
        )
        service = AsyncMock()
        service.handle_webhook = AsyncMock(
            return_value=CalComWebhookResponse(
                event_id="550e8400-e29b-41d4-a716-446655440000",
                trigger_event="BOOKING_CREATED",
                notified=True,
            )
        )
        app.dependency_overrides[get_cal_com_webhook_service] = lambda: service

        body = json.dumps(booking_created_payload).encode("utf-8")
        signature = compute_cal_com_signature(body, "test-webhook-secret")

        response = await client.post(
            "/api/webhooks/cal-com",
            content=body,
            headers={
                "Content-Type": "application/json",
                "x-cal-signature-256": signature,
            },
        )

        assert response.status_code == 200
        assert response.json()["notified"] is True
        service.handle_webhook.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_rejects_invalid_signature(
        self,
        client,
        app,
        booking_created_payload,
    ) -> None:
        app.state.settings = SettingsFactory.build(
            cal_com_webhook_secret="test-webhook-secret",
        )

        response = await client.post(
            "/api/webhooks/cal-com",
            json=booking_created_payload,
            headers={"x-cal-signature-256": "invalid"},
        )

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid webhook signature"

    @pytest.mark.asyncio
    async def test_accepts_unsigned_webhook_when_secret_not_configured(
        self,
        client,
        app,
        booking_created_payload,
    ) -> None:
        service = AsyncMock()
        service.handle_webhook = AsyncMock(
            return_value=CalComWebhookResponse(
                event_id="550e8400-e29b-41d4-a716-446655440000",
                trigger_event="BOOKING_CREATED",
                notified=False,
            )
        )
        app.dependency_overrides[get_cal_com_webhook_service] = lambda: service

        response = await client.post(
            "/api/webhooks/cal-com",
            json=booking_created_payload,
        )

        assert response.status_code == 200
        service.handle_webhook.assert_awaited_once()
