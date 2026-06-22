from src.models.form_submissions import Submission
from src.repositories.submissions import SubmissionRepository
from src.schemas.submissions import SubmissionCreate
from src.services.notifications import TelegramNotificationService
from src.utils.datetime import dates_to_datetimes


class SubmissionService:
    def __init__(
        self,
        submission_repository: SubmissionRepository,
        notification_service: TelegramNotificationService,
    ) -> None:
        self._submission_repository = submission_repository
        self._notification_service = notification_service

    async def create_submission(
        self, data: SubmissionCreate
    ) -> tuple[Submission, bool]:
        submission = Submission(
            name=data.short_name,
            email=data.email,
            message=data.description,
            desired_dates=dates_to_datetimes(data.desired_meet_dates),
        )
        saved = await self._submission_repository.save(submission)
        notified = await self._notification_service.notify_form_submission(saved)
        return saved, notified
