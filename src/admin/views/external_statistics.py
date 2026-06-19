from src.admin.views.base import BaseAdminView


class HeroStatisticsView(BaseAdminView):
    label = "Hero Statistics"
    icon = "fa fa-chart-bar"
    sortable_fields = [
        "projects_delivered",
        "client_success_rate",
        "created_at",
        "updated_at",
    ]
    fields = [
        "id",
        "projects_delivered",
        "client_success_rate",
        "created_at",
        "updated_at",
    ]


class WhyChooseUsStatisticsView(BaseAdminView):
    label = "Why Choose Us Statistics"
    icon = "fa fa-chart-pie"
    sortable_fields = ["trusted_partners", "projects_count", "created_at", "updated_at"]
    fields = [
        "id",
        "trusted_partners",
        "projects_count",
        "created_at",
        "updated_at",
    ]
