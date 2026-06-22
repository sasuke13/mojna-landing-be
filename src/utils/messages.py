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


CAL_COM_EVENT_LABELS: dict[str, str] = {
    "BOOKING_CREATED": "New Cal.com booking",
    "BOOKING_RESCHEDULED": "Cal.com booking rescheduled",
    "BOOKING_CANCELLED": "Cal.com booking cancelled",
    "BOOKING_REQUESTED": "Cal.com booking requested",
    "BOOKING_REJECTED": "Cal.com booking rejected",
    "BOOKING_PAID": "Cal.com booking paid",
    "BOOKING_CONFIRMED": "Cal.com booking confirmed",
    "BOOKING_PAYMENT_INITIATED": "Cal.com booking payment started",
    "MEETING_STARTED": "Cal.com meeting started",
    "MEETING_ENDED": "Cal.com meeting ended",
}


def _format_person(person: object) -> str | None:
    if not isinstance(person, dict):
        return None

    name = person.get("name")
    email = person.get("email")
    if name and email:
        return f"{name} <{email}>"
    if name:
        return str(name)
    if email:
        return str(email)
    return None


def _format_attendees(attendees: object) -> str:
    if not isinstance(attendees, list) or not attendees:
        return "No attendees listed."

    formatted = [_format_person(attendee) for attendee in attendees]
    names = [item for item in formatted if item]
    return ", ".join(names) if names else "No attendees listed."


def build_cal_com_webhook_message(trigger_event: str, payload: dict[str, Any]) -> str:
    title = (
        payload.get("title")
        or payload.get("eventTitle")
        or payload.get("type")
        or "Cal.com event"
    )
    label = CAL_COM_EVENT_LABELS.get(trigger_event, f"Cal.com event: {trigger_event}")
    organizer = _format_person(payload.get("organizer")) or "Unknown"
    attendees = _format_attendees(payload.get("attendees"))
    start_time = payload.get("startTime") or "unknown"
    end_time = payload.get("endTime") or "unknown"
    location = payload.get("location") or "not specified"
    status = payload.get("status") or "unknown"
    booking_uid = payload.get("uid") or "unknown"

    lines = [
        label,
        "",
        f"Event: {title}",
        f"Booking UID: {booking_uid}",
        f"Status: {status}",
        f"Start: {start_time}",
        f"End: {end_time}",
        f"Organizer: {organizer}",
        f"Attendees: {attendees}",
        f"Location: {location}",
    ]

    cancellation_reason = payload.get("cancellationReason")
    if cancellation_reason:
        lines.extend(["", f"Cancellation reason: {cancellation_reason}"])

    rejection_reason = payload.get("rejectionReason")
    if rejection_reason:
        lines.extend(["", f"Rejection reason: {rejection_reason}"])

    return "\n".join(lines)
