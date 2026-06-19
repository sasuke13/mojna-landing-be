from starlette_admin import TagsField

from src.admin.views.base import BaseAdminView


class CasesView(BaseAdminView):
    label = "Portfolio Cases"
    icon = "fa fa-image"
    searchable_fields = ["title", "description"]
    sortable_fields = ["title", "created_at", "updated_at"]
    fields = [
        "id",
        "title",
        "description",
        TagsField("images", label="Image URLs"),
        "created_at",
        "updated_at",
    ]
