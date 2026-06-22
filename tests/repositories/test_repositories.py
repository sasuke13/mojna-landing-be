from unittest.mock import AsyncMock

import pytest

from src.models.form_submissions import Submission
from src.repositories.base import BaseRepository
from src.repositories.submissions import SubmissionRepository
from src.repositories.tracking import RawEventRepository, ReferralLinkRepository
from tests.factories import ReferralLinkFactory


class TestBaseRepository:
    @pytest.mark.asyncio
    async def test_commit_and_refresh(self, mock_session: AsyncMock) -> None:
        repository = BaseRepository(mock_session)
        instance = object()

        await repository.commit()
        await repository.refresh(instance)

        mock_session.commit.assert_awaited_once()
        mock_session.refresh.assert_awaited_once_with(instance)


class TestSubmissionRepository:
    @pytest.mark.asyncio
    async def test_save(self, mock_session: AsyncMock) -> None:
        repository = SubmissionRepository(mock_session)
        submission = Submission(name="Jane", email="jane@example.com")

        result = await repository.save(submission)

        mock_session.add.assert_called_once_with(submission)
        mock_session.commit.assert_awaited_once()
        mock_session.refresh.assert_awaited_once_with(submission)
        assert result is submission

    def test_add(self, mock_session: AsyncMock) -> None:
        repository = SubmissionRepository(mock_session)
        submission = Submission(name="Jane", email="jane@example.com")

        result = repository.add(submission)

        mock_session.add.assert_called_once_with(submission)
        assert result is submission


class TestReferralLinkRepository:
    @pytest.mark.asyncio
    async def test_get_by_link_id(self, mock_session: AsyncMock) -> None:
        referral = ReferralLinkFactory.build()
        mock_session.scalar = AsyncMock(return_value=referral)
        repository = ReferralLinkRepository(mock_session)

        result = await repository.get_by_link_id("referral-abc")

        mock_session.scalar.assert_awaited_once()
        assert result is referral

    def test_increment_conversion(self) -> None:
        referral = ReferralLinkFactory.build(conversion_count=0)
        repository = ReferralLinkRepository(AsyncMock())

        repository.increment_conversion(referral)

        assert referral.conversion_count == 1


class TestRawEventRepository:
    def test_add(self, mock_session: AsyncMock) -> None:
        referral = ReferralLinkFactory.build()
        repository = RawEventRepository(mock_session)

        event = repository.add(
            referral_id=referral.id,
            event_data={"event_type": "calendly_click"},
        )

        mock_session.add.assert_called_once()
        assert event.referral_id == referral.id
        assert event.event_data == {"event_type": "calendly_click"}

    @pytest.mark.asyncio
    async def test_save(self, mock_session: AsyncMock) -> None:
        referral = ReferralLinkFactory.build()
        repository = RawEventRepository(mock_session)

        event = await repository.save(
            referral_id=referral.id,
            event_data={"event_type": "calendly_click"},
        )

        mock_session.commit.assert_awaited_once()
        mock_session.refresh.assert_awaited_once()
        assert event.referral_id == referral.id
