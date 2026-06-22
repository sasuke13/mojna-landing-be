import structlog
from starlette.requests import Request

from src.admin.views.base import BaseAdminView

logger = structlog.get_logger(__name__)


class AdminUserView(BaseAdminView):
    label = "Admin Users"
    icon = "fa fa-user-shield"
    searchable_fields = ["username"]
    sortable_fields = [
        "username",
        "is_active",
        "is_superuser",
        "created_at",
        "updated_at",
    ]
    exclude_fields_from_list = ["password_hash"]
    exclude_fields_from_detail = ["password_hash"]
    exclude_fields_from_create = [
        "id",
        "password_hash",
        "created_at",
        "updated_at",
    ]
    exclude_fields_from_edit = [
        "id",
        "password_hash",
        "created_at",
        "updated_at",
    ]
    fields = [
        "id",
        "username",
        "is_active",
        "is_superuser",
        "created_at",
        "updated_at",
    ]

    def is_accessible(self, request: Request) -> bool:
        user = getattr(request.state, "admin_user", None)
        allowed = user is not None and user.is_superuser
        if not allowed:
            username = user.username if user is not None else None
            logger.warning(
                "admin_view_access_denied",
                view="AdminUserView",
                username=username,
            )
        return allowed

    def can_create(self, request: Request) -> bool:
        return False
