from src.models.cases import Cases
from src.models.external_statistics import HeroStatistics, WhyChooseUsStatistics
from src.models.internal_statistics import RawEvent, ReferralLink


class TestModels:
    def test_models_can_be_instantiated(self) -> None:
        case = Cases(title="Case", description="Description", images=["https://img"])
        hero = HeroStatistics(projects_delivered=10, client_success_rate=95.5)
        why = WhyChooseUsStatistics(trusted_partners=5, projects_count=20)
        referral = ReferralLink(target_url="https://example.com")
        event = RawEvent(event_data={"type": "click"})

        assert case.title == "Case"
        assert hero.projects_delivered == 10
        assert why.projects_count == 20
        assert referral.target_url == "https://example.com"
        assert event.event_data == {"type": "click"}
