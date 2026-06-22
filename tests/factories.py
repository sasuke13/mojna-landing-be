import datetime
from typing import Any
from uuid import UUID, uuid4

from src.config import Settings
from src.models.form_submissions import Submission
from src.models.internal_statistics import RawEvent, ReferralLink


class SettingsFactory:
    @classmethod
    def build(cls, **overrides: Any) -> Settings:
        defaults: dict[str, Any] = {
            "database_url": "postgresql+asyncpg://mojna:mojna@localhost:5432/mojna",
            "admin_session_secret": "test-admin-secret",
            "telegram_bot_token": None,
            "telegram_chat_id": None,
            "cal_com_webhook_secret": None,
        }
        defaults.update(overrides)
        return Settings(**defaults)

    @classmethod
    def with_telegram(cls, **overrides: Any) -> Settings:
        return cls.build(
            telegram_bot_token="123456789:TEST_TOKEN",
            telegram_chat_id="-1001234567890",
            **overrides,
        )


class SubmissionFactory:
    @classmethod
    def build(cls, **overrides: Any) -> Submission:
        now = datetime.datetime(2026, 6, 19, 12, 0)
        defaults: dict[str, Any] = {
            "id": uuid4(),
            "name": "Jane Doe",
            "email": "jane@example.com",
            "message": "Need a discovery call",
            "desired_dates": [
                datetime.datetime(2026, 6, 25, 0, 0),
                datetime.datetime(2026, 6, 26, 0, 0),
            ],
            "created_at": now,
            "updated_at": now,
        }
        defaults.update(overrides)
        return Submission(**defaults)


class ReferralLinkFactory:
    @classmethod
    def build(cls, **overrides: Any) -> ReferralLink:
        defaults: dict[str, Any] = {
            "id": uuid4(),
            "link_id": "referral-abc",
            "target_url": "https://example.com",
            "click_count": 1,
            "conversion_count": 0,
        }
        defaults.update(overrides)
        return ReferralLink(**defaults)


class RawEventFactory:
    @classmethod
    def build(
        cls,
        referral_id: UUID | None = None,
        **overrides: Any,
    ) -> RawEvent:
        defaults: dict[str, Any] = {
            "id": uuid4(),
            "referral_id": referral_id,
            "event_data": {"event_type": "calendly_click"},
        }
        defaults.update(overrides)
        return RawEvent(**defaults)
