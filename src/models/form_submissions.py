import datetime

from sqlalchemy import ARRAY, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class Submission(Base):
    __tablename__ = "form_submissions"

    name: Mapped[str] = mapped_column(String, default="")
    email: Mapped[str] = mapped_column(String, default="")
    message: Mapped[str] = mapped_column(String, default="")
    desired_dates: Mapped[list[datetime.date]] = mapped_column(
        ARRAY(DateTime), default=list
    )
