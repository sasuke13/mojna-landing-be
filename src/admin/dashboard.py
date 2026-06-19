from pathlib import Path
from typing import Any, cast

from starlette.requests import Request
from starlette.responses import Response
from starlette.templating import Jinja2Templates
from starlette_admin.contrib.sqla import ModelView
from starlette_admin.views import BaseModelView, CustomView, DropDown

TEMPLATES_DIR = str(Path(__file__).parent / "templates")


class DashboardIndexView(CustomView):
    def __init__(self) -> None:
        super().__init__(
            label="Dashboard",
            icon="fa fa-home",
            path="/",
            template_path="dashboard.html",
            add_to_menu=False,
        )

    async def render(self, request: Request, templates: Jinja2Templates) -> Response:
        views = cast("list[Any]", templates.env.globals.get("views", []))
        app_groups = await self._build_groups(views, request)

        return templates.TemplateResponse(
            request=request,
            name=self.template_path,
            context={
                "title": self.title(request),
                "app_groups": app_groups,
            },
        )

    async def _build_groups(self, views: list, request: Request) -> list[dict]:
        groups: list[dict] = []

        for view in views:
            if isinstance(view, DropDown):
                models = await self._collect_models(view.views, request)
                if models:
                    groups.append(
                        {
                            "label": view.label,
                            "icon": view.icon,
                            "models": models,
                        }
                    )
            elif isinstance(view, BaseModelView) and view.is_accessible(request):
                models = await self._collect_models([view], request)
                if models:
                    groups.append(
                        {
                            "label": view.label,
                            "icon": view.icon,
                            "models": models,
                        }
                    )

        return groups

    async def _collect_models(self, views: list, request: Request) -> list[dict]:
        models: list[dict] = []

        for view in views:
            if not isinstance(view, ModelView) or not view.is_accessible(request):
                continue

            count = await view.count(request)
            models.append(
                {
                    "label": view.label,
                    "identity": view.identity,
                    "icon": view.icon,
                    "count": count,
                    "can_add": view.can_create(request),
                    "can_change": True,
                }
            )

        return models
