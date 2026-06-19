from starlette.requests import Request

from src.admin.views.base import BaseAdminView


class ReferralLinkView(BaseAdminView):
    label = "Referral Links"
    icon = "fa fa-link"
    searchable_fields = ["link_id", "target_url"]
    sortable_fields = [
        "link_id",
        "target_url",
        "click_count",
        "conversion_count",
        "created_at",
        "updated_at",
    ]
    exclude_fields_from_create = [
        "id",
        "click_count",
        "conversion_count",
        "events",
        "created_at",
        "updated_at",
    ]
    exclude_fields_from_edit = [
        "id",
        "link_id",
        "click_count",
        "conversion_count",
        "events",
        "created_at",
        "updated_at",
    ]
    fields = [
        "id",
        "link_id",
        "target_url",
        "click_count",
        "conversion_count",
        "created_at",
        "updated_at",
    ]


class RawEventView(BaseAdminView):
    label = "Referral Events"
    icon = "fa fa-list"
    searchable_fields = ["referral_id"]
    sortable_fields = ["referral_id", "created_at", "updated_at"]
    exclude_fields_from_list = ["event_data"]
    fields = [
        "id",
        "referral_link",
        "referral_id",
        "event_data",
        "created_at",
        "updated_at",
    ]

    def can_create(self, request: Request) -> bool:
        return False

    def can_edit(self, request: Request) -> bool:
        return False
