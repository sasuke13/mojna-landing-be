import datetime
from unittest.mock import AsyncMock

import pytest

from src.api.deps import (
    get_notification_service,
    get_submission_service,
    get_tracking_service,
)
from src.main import create_app
from src.schemas.submissions import SubmissionRead
from src.services.submissions import SubmissionService
from src.services.tracking import TrackingService
from tests.factories import SettingsFactory


class TestAppFactory:
    def test_create_app_uses_custom_settings(self, test_settings) -> None:
        app = create_app(test_settings)

        assert app.state.settings is test_settings
        assert app.title == "Mojna Landing API"

    def test_registers_api_routes(self) -> None:
        app = create_app(SettingsFactory.build())
        paths = app.openapi()["paths"]

        assert "/api/submissions" in paths
        assert "/api/tracking/calendly-click" in paths


class TestApiDependencies:
    @pytest.mark.asyncio
    async def test_get_notification_service(self, test_settings) -> None:
        service = get_notification_service(test_settings)

        assert service.is_configured is False

    @pytest.mark.asyncio
    async def test_get_submission_service(
        self, mock_session: AsyncMock, test_settings
    ) -> None:
        notification_service = get_notification_service(test_settings)

        service = get_submission_service(mock_session, notification_service)

        assert isinstance(service, SubmissionService)

    @pytest.mark.asyncio
    async def test_get_tracking_service(
        self, mock_session: AsyncMock, test_settings
    ) -> None:
        notification_service = get_notification_service(test_settings)

        service = get_tracking_service(mock_session, notification_service)

        assert isinstance(service, TrackingService)


class TestSubmissionSchema:
    def test_read_maps_model_fields(self, sample_submission) -> None:
        read_model = SubmissionRead.model_validate(sample_submission)

        assert read_model.short_name == "Jane Doe"
        assert read_model.description == "Need a discovery call"
        assert read_model.email == "jane@example.com"
        assert read_model.desired_meet_dates == [
            datetime.date(2026, 6, 25),
            datetime.date(2026, 6, 26),
        ]

    def test_read_accepts_mapped_dict(self) -> None:
        read_model = SubmissionRead.model_validate(
            {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "jane@example.com",
                "short_name": "Jane",
                "description": "Hello",
                "desired_meet_dates": [datetime.date(2026, 6, 25)],
                "created_at": datetime.datetime(2026, 6, 19, 12, 0),
                "updated_at": datetime.datetime(2026, 6, 19, 12, 0),
            }
        )

        assert read_model.short_name == "Jane"
        assert read_model.desired_meet_dates == [datetime.date(2026, 6, 25)]
