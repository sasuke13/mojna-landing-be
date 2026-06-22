from src.utils.messages import (
    build_cal_com_webhook_message,
    build_calendly_click_message,
    build_form_submission_message,
    format_context,
)
from tests.factories import SubmissionFactory


class TestMessageUtils:
    def test_format_context_returns_placeholder_for_empty_dict(self) -> None:
        assert format_context({}) == "No additional context provided."

    def test_format_context_formats_key_value_pairs(self) -> None:
        result = format_context({"page": "/", "utm_source": "google"})

        assert "page: /" in result
        assert "utm_source: google" in result

    def test_build_calendly_click_message_uses_defaults(self) -> None:
        message = build_calendly_click_message({})

        assert "Calendly click on Mojna landing page" in message
        assert "Referral link: none" in message
        assert "No additional context provided." in message

    def test_build_calendly_click_message_with_payload(self) -> None:
        message = build_calendly_click_message(
            {
                "link_id": "ref-1",
                "context": {"page": "/pricing"},
            }
        )

        assert "Referral link: ref-1" in message
        assert "page: /pricing" in message

    def test_build_calendly_click_message_ignores_invalid_context(self) -> None:
        message = build_calendly_click_message({"context": "invalid"})

        assert "No additional context provided." in message

    def test_build_form_submission_message(self) -> None:
        submission = SubmissionFactory.build()
        message = build_form_submission_message(submission)

        assert "New form submission on Mojna landing page" in message
        assert "Name: Jane Doe" in message
        assert "Email: jane@example.com" in message
        assert "2026-06-25, 2026-06-26" in message
        assert "Need a discovery call" in message

    def test_build_cal_com_webhook_message_for_booking_created(self) -> None:
        message = build_cal_com_webhook_message(
            "BOOKING_CREATED",
            {
                "uid": "booking_abc123",
                "title": "30 Minute Meeting",
                "status": "ACCEPTED",
                "startTime": "2024-03-20T15:00:00Z",
                "endTime": "2024-03-20T15:30:00Z",
                "location": "https://meet.google.com/abc",
                "organizer": {
                    "name": "John Doe",
                    "email": "john@example.com",
                },
                "attendees": [
                    {
                        "name": "Jane Smith",
                        "email": "jane@example.com",
                    }
                ],
            },
        )

        assert "New Cal.com booking" in message
        assert "booking_abc123" in message
        assert "Jane Smith <jane@example.com>" in message
        assert "https://meet.google.com/abc" in message
