from typing import Any

from src.models.form_submissions import Submission
from src.utils.datetime import format_date_list


def format_context(context: dict[str, Any]) -> str:
    if not context:
        return "No additional context provided."

    return "\n".join(f"  {key}: {value}" for key, value in context.items())


def build_calendly_click_message(payload: dict[str, Any]) -> str:
    link_id = payload.get("link_id") or "none"
    context = payload.get("context")
    if not isinstance(context, dict):
        context = {}

    return (
        "Calendly click on Mojna landing page\n"
        "\n"
        f"Referral link: {link_id}\n"
        "\n"
        "Context:\n"
        f"{format_context(context)}"
    )


def build_form_submission_message(submission: Submission) -> str:
    dates = format_date_list(submission.desired_dates)

    return (
        "New form submission on Mojna landing page\n"
        "\n"
        f"Name: {submission.name}\n"
        f"Email: {submission.email}\n"
        f"Desired meet dates: {dates}\n"
        f"Description: {submission.message}"
    )
