"""Location API endpoints."""

from typing import List, Annotated

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session

from app.database import get_session
from app.models.location import LocationCreate, LocationRead, LocationUpdate
from app.models.combined import UserReadWithDistance
from app.services.location_service import LocationService
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/locations", tags=["locations"])


def get_location_service(session: Session = Depends(get_session)) -> LocationService:
    """Dependency to get location service."""
    return LocationService(session)


@router.post("/", response_model=LocationRead, status_code=201)
def create_location(
    location_create: LocationCreate,
    location_service: LocationService = Depends(get_location_service),
):
    """Create a new location for a user."""
    try:
        db_location = location_service.create_location(location_create)
        logger.info(
            f"Location created: id={db_location.id}, user_id={db_location.user_id}"
        )
        return LocationRead.model_validate(db_location)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating location: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/batch", response_model=List[LocationRead])
def get_batch_locations(
    user_ids: Annotated[str, Query(description="Comma-separated list of user IDs")],
    location_service: LocationService = Depends(get_location_service),
):
    """Get latest locations for multiple users."""
    try:
        # Parse comma-separated user IDs
        try:
            user_id_list = [int(id.strip()) for id in user_ids.split(",") if id.strip()]
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid user IDs format")

        if not user_id_list:
            raise HTTPException(
                status_code=400, detail="At least one user ID is required"
            )

        locations = location_service.get_locations_for_users(
            user_id_list, latest_only=True
        )
        return [LocationRead.model_validate(loc) for loc in locations]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting batch locations: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{location_id}", response_model=LocationRead)
def get_location(
    location_id: int,
    location_service: LocationService = Depends(get_location_service),
):
    """Get a specific location by ID."""
    try:
        location = location_service.get_location_by_id(location_id)
        return LocationRead.model_validate(location)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting location: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/users/{user_id}/latest", response_model=LocationRead)
def get_user_latest_location(
    user_id: int,
    location_service: LocationService = Depends(get_location_service),
):
    """Get latest location for a user."""
    try:
        location = location_service.get_user_latest_location(user_id)
        if not location:
            raise HTTPException(status_code=404, detail="No location found for user")
        return LocationRead.model_validate(location)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting latest location: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/users/{user_id}", response_model=List[LocationRead])
def get_user_location_history(
    user_id: int,
    limit: Annotated[
        int, Query(description="Maximum number of locations", ge=1, le=100)
    ] = 10,
    location_service: LocationService = Depends(get_location_service),
):
    """Get location history for a user."""
    try:
        locations = location_service.get_user_location_history(user_id, limit=limit)
        return [LocationRead.model_validate(loc) for loc in locations]
    except Exception as e:
        logger.error(f"Unexpected error getting user locations: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/nearby/users", response_model=List[UserReadWithDistance])
def find_nearby_users(
    latitude: Annotated[
        float, Query(..., ge=-90, le=90, description="Current latitude")
    ],
    longitude: Annotated[
        float, Query(..., ge=-180, le=180, description="Current longitude")
    ],
    radius_km: Annotated[
        float,
        Query(ge=0.1, le=1000, description="Search radius in kilometers"),
    ] = 5.0,
    limit: Annotated[int, Query(ge=1, le=100, description="Maximum results")] = 20,
    location_service: LocationService = Depends(get_location_service),
):
    """Find users within a specified radius."""
    try:
        return location_service.find_nearby_users(latitude, longitude, radius_km, limit)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error finding nearby users: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/{location_id}", response_model=LocationRead)
def update_location(
    location_id: int,
    location_update: LocationUpdate,  # Using LocationCreate for simplicity
    location_service: LocationService = Depends(get_location_service),
):
    """Update an existing location."""
    try:
        location = location_service.update_location(location_id, location_update)
        logger.info(f"Location updated: id={location.id}")
        return LocationRead.model_validate(location)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error updating location: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/{location_id}", status_code=204)
def delete_location(
    location_id: int,
    location_service: LocationService = Depends(get_location_service),
):
    """Delete a location."""
    try:
        location_service.delete_location(location_id)
        logger.info(f"Location deleted: id={location_id}")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error deleting location: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
