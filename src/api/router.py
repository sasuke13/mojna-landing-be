from fastapi import APIRouter

from src.api.endpoints import cal_com, submissions, tracking

api_router = APIRouter(prefix="/api")

api_router.include_router(
    cal_com.router,
    prefix="/webhooks",
    tags=["webhooks"],
)
api_router.include_router(
    tracking.router,
    prefix="/tracking",
    tags=["tracking"],
)
api_router.include_router(
    submissions.router,
    tags=["submissions"],
)
