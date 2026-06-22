from src.main import create_app
from tests.factories import SettingsFactory


class TestApiRouter:
    def test_includes_tracking_and_submission_routes(self) -> None:
        app = create_app(SettingsFactory.build())
        paths = app.openapi()["paths"]

        assert "/api/submissions" in paths
        assert "/api/tracking/calendly-click" in paths
        assert "/api/webhooks/cal-com" in paths
