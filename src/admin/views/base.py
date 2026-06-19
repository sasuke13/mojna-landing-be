from starlette_admin.contrib.sqla import ModelView


class BaseAdminView(ModelView):
    page_size = 25
    page_size_options = [10, 25, 50, 100]
    exclude_fields_from_create = ["id", "created_at", "updated_at"]
    exclude_fields_from_edit = ["id", "created_at", "updated_at"]
    sortable_fields = ["created_at", "updated_at"]
    fields_default_sort = [("created_at", True)]
