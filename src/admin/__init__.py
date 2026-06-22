import src.patches  # isort: skip  # noqa: F401

from starlette.middleware import Middleware
from starlette.middleware.sessions import SessionMiddleware
from starlette_admin.contrib.sqla import Admin
from starlette_admin.views import DropDown

from src.admin.auth import AdminAuthProvider
from src.admin.dashboard import TEMPLATES_DIR, DashboardIndexView
from src.admin.views import (
    AdminUserView,
    CasesView,
    HeroStatisticsView,
    RawEventView,
    ReferralLinkView,
    SubmissionView,
    WhyChooseUsStatisticsView,
)
from src.config import settings
from src.models.admin_user import AdminUser
from src.models.cases import Cases
from src.models.external_statistics import HeroStatistics, WhyChooseUsStatistics
from src.models.form_submissions import Submission
from src.models.internal_statistics import RawEvent, ReferralLink
from src.utils.db import sync_engine

admin = Admin(
    sync_engine,
    title="Mojna Admin",
    templates_dir=TEMPLATES_DIR,
    index_view=DashboardIndexView(),
    auth_provider=AdminAuthProvider(),
    middlewares=[
        Middleware(SessionMiddleware, secret_key=settings.admin_session_secret),
    ],
)

admin.add_view(
    DropDown(
        "Content",
        icon="fa fa-folder",
        views=[
            CasesView(Cases),
        ],
    )
)
admin.add_view(
    DropDown(
        "Public Statistics",
        icon="fa fa-chart-line",
        views=[
            HeroStatisticsView(HeroStatistics),
            WhyChooseUsStatisticsView(WhyChooseUsStatistics),
        ],
    )
)
admin.add_view(SubmissionView(Submission))
admin.add_view(
    DropDown(
        "Marketing",
        icon="fa fa-bullhorn",
        views=[
            ReferralLinkView(ReferralLink),
            RawEventView(RawEvent),
        ],
    )
)
admin.add_view(AdminUserView(AdminUser))
