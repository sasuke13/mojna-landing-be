from starlette.requests import Request

from src.admin.views.base import BaseAdminView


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
        return user is not None and user.is_superuser

    def can_create(self, request: Request) -> bool:
        return False
