from fastapi import APIRouter, HTTPException, Request, status

from src.api.deps import CalComWebhookServiceDep, SettingsDep
from src.schemas.cal_com import CalComWebhook, CalComWebhookResponse
from src.utils.cal_com import verify_cal_com_signature
from src.utils.http import get_client_ip
from src.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post("/cal-com", status_code=status.HTTP_200_OK)
async def cal_com_webhook(
    request: Request,
    settings: SettingsDep,
    cal_com_service: CalComWebhookServiceDep,
) -> CalComWebhookResponse:
    body = await request.body()
    signature = request.headers.get("x-cal-signature-256")
    secret = settings.cal_com_webhook_secret

    if secret:
        if not verify_cal_com_signature(body, signature, secret):
            logger.warning(
                "cal_com_webhook_invalid_signature",
                client_ip=get_client_ip(request),
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid webhook signature",
            )
    else:
        logger.warning(
            "cal_com_webhook_secret_not_configured",
            client_ip=get_client_ip(request),
        )

    webhook = CalComWebhook.model_validate_json(body)
    return await cal_com_service.handle_webhook(webhook)
