from uuid import UUID

from sqlalchemy import select

from src.models.internal_statistics import RawEvent, ReferralLink
from src.repositories.base import BaseRepository


class ReferralLinkRepository(BaseRepository):
    async def get_by_link_id(self, link_id: str) -> ReferralLink | None:
        return await self._session.scalar(
            select(ReferralLink).where(ReferralLink.link_id == link_id)
        )

    def increment_conversion(self, referral: ReferralLink) -> None:
        referral.conversion_count += 1


class RawEventRepository(BaseRepository):
    def add(
        self,
        *,
        referral_id: UUID | None,
        event_data: dict,
    ) -> RawEvent:
        event = RawEvent(referral_id=referral_id, event_data=event_data)
        self._session.add(event)
        return event

    async def save(
        self,
        *,
        referral_id: UUID | None,
        event_data: dict,
    ) -> RawEvent:
        event = self.add(referral_id=referral_id, event_data=event_data)
        await self.commit()
        await self.refresh(event)
        return event
