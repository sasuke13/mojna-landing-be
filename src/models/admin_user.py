from uuid import UUID

from sqlalchemy import Boolean, String, select
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class AdminUser(Base):
    __tablename__ = "admin_users"

    username: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)

    @classmethod
    def get_by_username(cls, session, username: str) -> "AdminUser | None":
        return session.scalar(select(cls).where(cls.username == username))

    @classmethod
    def get_by_id(cls, session, user_id: UUID | str) -> "AdminUser | None":
        return session.get(cls, user_id)
