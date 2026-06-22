import datetime
from unittest.mock import AsyncMock

import pytest

from src.schemas.submissions import SubmissionCreate
from tests.factories import SubmissionFactory
from tests.support.service_builder import ServiceTestBuilder


class TestSubmissionService:
    @pytest.mark.asyncio
    async def test_create_submission_persists_and_notifies(self) -> None:
        submission = SubmissionFactory.build()
        builder = ServiceTestBuilder()
        builder.submission_repository.save = AsyncMock(return_value=submission)
        builder.notification_service.notify_form_submission = AsyncMock(
            return_value=True
        )
        service = builder.build_submission_service()

        data = SubmissionCreate(
            email="jane@example.com",
            short_name="Jane Doe",
            desired_meet_dates=[datetime.date(2026, 6, 25)],
            description="Need a discovery call",
        )

        saved, notified = await service.create_submission(data)

        builder.submission_repository.save.assert_awaited_once()
        builder.notification_service.notify_form_submission.assert_awaited_once_with(
            submission
        )
        assert saved is submission
        assert notified is True
