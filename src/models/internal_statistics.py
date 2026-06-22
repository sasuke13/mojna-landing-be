from uuid import UUID, uuid4

from sqlalchemy import JSON, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class ReferralLink(Base):
    """Custom referral links for tracking marketing success."""

    __tablename__ = "referral_links"

    link_id: Mapped[str] = mapped_column(
        String, unique=True, index=True, default=lambda: str(uuid4())
    )
    target_url: Mapped[str] = mapped_column(String, default="")
    click_count: Mapped[int] = mapped_column(Integer, default=0)
    conversion_count: Mapped[int] = mapped_column(Integer, default=0)

    events: Mapped[list["RawEvent"]] = relationship(
        back_populates="referral_link",
        cascade="all, delete-orphan",
    )


class RawEvent(Base):
    """Append-only log of raw, unprocessed referral interaction events."""

    __tablename__ = "raw_events"

    event_data: Mapped[dict] = mapped_column(JSON, default=dict)
    referral_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("referral_links.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    referral_link: Mapped["ReferralLink"] = relationship(back_populates="events")
