from fastapi import APIRouter, Request, status

from src.api.deps import SubmissionServiceDep
from src.schemas.submissions import SubmissionCreate, SubmissionRead
from src.utils.http import get_client_ip
from src.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post(
    "/submissions",
    status_code=status.HTTP_201_CREATED,
)
async def create_submission(
    request: Request,
    body: SubmissionCreate,
    submission_service: SubmissionServiceDep,
) -> SubmissionRead:
    submission, notified = await submission_service.create_submission(body)
    logger.info(
        "submission_request_accepted",
        submission_id=str(submission.id),
        client_ip=get_client_ip(request),
        notified=notified,
    )
    return SubmissionRead.model_validate(submission)
