from src.admin.views.base import BaseAdminView


class SubmissionView(BaseAdminView):
    label = "Form Submissions"
    icon = "fa fa-envelope"
    searchable_fields = ["name", "email", "message"]
    sortable_fields = ["name", "email", "created_at", "updated_at"]
    fields = [
        "id",
        "name",
        "email",
        "message",
        "desired_dates",
        "created_at",
        "updated_at",
    ]
