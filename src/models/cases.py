from sqlalchemy import ARRAY, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class Cases(Base):
    __tablename__ = "cases"

    title: Mapped[str] = mapped_column(String, default="")
    description: Mapped[str] = mapped_column(String, default="")

    images: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
