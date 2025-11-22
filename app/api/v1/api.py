"""API v1 router aggregation."""

from fastapi import APIRouter

from app.api.v1.endpoints.users import router as users_router
from app.api.v1.endpoints.locations import router as locations_router
from app.api.v1.endpoints.activities import router as activities_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(users_router)
api_router.include_router(locations_router)
api_router.include_router(activities_router, prefix="/activities", tags=["activities"])
