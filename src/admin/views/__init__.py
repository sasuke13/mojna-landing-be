from src.admin.views.admin_users import AdminUserView
from src.admin.views.cases import CasesView
from src.admin.views.external_statistics import (
    HeroStatisticsView,
    WhyChooseUsStatisticsView,
)
from src.admin.views.form_submissions import SubmissionView
from src.admin.views.internal_statistics import RawEventView, ReferralLinkView

__all__ = [
    "AdminUserView",
    "CasesView",
    "HeroStatisticsView",
    "RawEventView",
    "ReferralLinkView",
    "SubmissionView",
    "WhyChooseUsStatisticsView",
]
