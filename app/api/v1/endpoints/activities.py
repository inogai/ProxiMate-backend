"""Activity API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session

from app.database import get_session
from app.models.activity import ActivityCreate, ActivityRead
from app.services.activity_service import ActivityService

router = APIRouter(prefix="/activities", tags=["activities"])


def get_activity_service(session: Session = Depends(get_session)) -> ActivityService:
    """Dependency to get activity service."""
    return ActivityService(session)


@router.post("/", response_model=ActivityRead, status_code=201)
def create_activity(
    activity_create: ActivityCreate,
    activity_service: ActivityService = Depends(get_activity_service),
):
    """Create a new activity."""
    try:
        activity = activity_service.create_activity(obj_in=activity_create)
        return ActivityRead.model_validate(activity)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[ActivityRead])
def get_activities(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    activity_service: ActivityService = Depends(get_activity_service),
):
    """Get multiple activities with pagination."""
    activities = activity_service.get_all_activities(skip=skip, limit=limit)
    return [ActivityRead.model_validate(activity) for activity in activities]


@router.get("/search", response_model=List[ActivityRead])
def search_activities(
    q: str = Query(..., min_length=1, description="Search query for activity names"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    activity_service: ActivityService = Depends(get_activity_service),
):
    """Search activities by name."""
    activities = activity_service.search_activities(
        name_query=q, skip=skip, limit=limit
    )
    return [ActivityRead.model_validate(activity) for activity in activities]


@router.get("/{activity_id}", response_model=ActivityRead)
def get_activity(
    activity_id: str,
    activity_service: ActivityService = Depends(get_activity_service),
):
    """Get an activity by ID."""
    activity = activity_service.get_activity_by_id(activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return ActivityRead.model_validate(activity)


@router.put("/{activity_id}", response_model=ActivityRead)
def update_activity(
    activity_id: str,
    activity_update: dict,
    activity_service: ActivityService = Depends(get_activity_service),
):
    """Update an activity."""
    try:
        activity = activity_service.update_activity(
            activity_id=activity_id, obj_in=activity_update
        )
        if not activity:
            raise HTTPException(status_code=404, detail="Activity not found")
        return ActivityRead.model_validate(activity)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{activity_id}", status_code=204)
def delete_activity(
    activity_id: str,
    activity_service: ActivityService = Depends(get_activity_service),
):
    """Delete an activity."""
    activity = activity_service.delete_activity(activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
