from fastapi import APIRouter

from src.api.endpoints import submissions, tracking

api_router = APIRouter(prefix="/api")

api_router.include_router(
    tracking.router,
    prefix="/tracking",
    tags=["tracking"],
)
api_router.include_router(
    submissions.router,
    tags=["submissions"],
)
