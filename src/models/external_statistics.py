from sqlalchemy import Float, Integer
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class HeroStatistics(Base):
    __tablename__ = "hero_statistics"

    projects_delivered: Mapped[int] = mapped_column(Integer, default=0)
    client_success_rate: Mapped[float] = mapped_column(Float, default=0.0)


class WhyChooseUsStatistics(Base):
    __tablename__ = "why_choose_us_statistics"

    trusted_partners: Mapped[int] = mapped_column(Integer, default=0)
    projects_count: Mapped[int] = mapped_column(Integer, default=0)
