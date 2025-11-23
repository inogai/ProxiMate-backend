"""API v1 router aggregation."""

from fastapi import APIRouter

from app.api.v1.endpoints.users import router as users_router
from app.api.v1.endpoints.locations import router as locations_router
from app.api.v1.endpoints.activities import router as activities_router
from app.api.v1.endpoints.invitations import router as invitations_router
from app.api.v1.endpoints.chatrooms import router as chatrooms_router
from app.api.v1.endpoints.messages import router as messages_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.visualization import router as visualization_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(users_router)
api_router.include_router(locations_router)
api_router.include_router(activities_router)
api_router.include_router(invitations_router)
api_router.include_router(chatrooms_router)
api_router.include_router(messages_router)
api_router.include_router(health_router)
api_router.include_router(visualization_router)
