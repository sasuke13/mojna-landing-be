from unittest.mock import AsyncMock

import pytest

from src.api.deps import get_submission_service, get_tracking_service
from src.schemas.tracking import CalendlyClickResponse
from src.services.exceptions import ReferralLinkNotFoundError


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
