from fastapi import APIRouter, HTTPException, Request, status

from src.api.deps import TrackingServiceDep
from src.schemas.tracking import CalendlyClickPayload, CalendlyClickResponse
from src.services.exceptions import ReferralLinkNotFoundError
from src.utils.http import get_client_ip
from src.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post("/calendly-click")
async def track_calendly_click(
    request: Request,
    payload: CalendlyClickPayload,
    tracking_service: TrackingServiceDep,
) -> CalendlyClickResponse:
    try:
        return await tracking_service.track_calendly_click(payload)
    except ReferralLinkNotFoundError as exc:
        logger.warning(
            "calendly_click_rejected",
            link_id=exc.link_id,
            client_ip=get_client_ip(request),
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Referral link not found",
        ) from exc
