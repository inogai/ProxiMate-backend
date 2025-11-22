"""Activity endpoints for the API v1."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session

from app.database import get_session
from app.models.activity import Activity, ActivityCreate, ActivityRead
from app.services.activity_service import ActivityService

router = APIRouter()


def get_activity_service(session: Session = Depends(get_session)) -> ActivityService:
    """Get activity service instance."""
    return ActivityService(session)


@router.post("/", response_model=ActivityRead)
def create_activity(
    *,
    session: Session = Depends(get_session),
    activity_in: ActivityCreate,
    activity_service: ActivityService = Depends(get_activity_service),
):
    """Create a new activity."""
    try:
        activity = activity_service.create_activity(obj_in=activity_in)
        return activity
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{activity_id}", response_model=ActivityRead)
def get_activity(
    activity_id: str, activity_service: ActivityService = Depends(get_activity_service)
):
    """Get activity by ID."""
    activity = activity_service.get_activity_by_id(activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return activity


@router.get("/", response_model=List[ActivityRead])
def get_activities(
    skip: int = Query(0, ge=0, description="Number of activities to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of activities"),
    activity_service: ActivityService = Depends(get_activity_service),
):
    """Get all activities with pagination."""
    activities = activity_service.get_all_activities(skip=skip, limit=limit)
    return activities


@router.put("/{activity_id}", response_model=ActivityRead)
def update_activity(
    activity_id: str,
    activity_update: dict,
    activity_service: ActivityService = Depends(get_activity_service),
):
    """Update an existing activity."""
    try:
        activity = activity_service.update_activity(
            activity_id=activity_id, obj_in=activity_update
        )
        if not activity:
            raise HTTPException(status_code=404, detail="Activity not found")
        return activity
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{activity_id}")
def delete_activity(
    activity_id: str, activity_service: ActivityService = Depends(get_activity_service)
):
    """Delete an activity by ID."""
    activity = activity_service.delete_activity(activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return {"message": "Activity deleted successfully"}


@router.get("/name/{name}", response_model=ActivityRead)
def get_activity_by_name(
    name: str, activity_service: ActivityService = Depends(get_activity_service)
):
    """Get activity by name."""
    activity = activity_service.get_activity_by_name(name)
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return activity


@router.get("/search/", response_model=List[ActivityRead])
def search_activities(
    q: str = Query(..., min_length=1, description="Search query for activity names"),
    skip: int = Query(0, ge=0, description="Number of activities to skip"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    activity_service: ActivityService = Depends(get_activity_service),
):
    """Search activities by name."""
    activities = activity_service.search_activities(q, skip=skip, limit=limit)
    return activities
