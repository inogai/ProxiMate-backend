"""Location service with business logic for location operations."""

from typing import List, Optional
from math import radians, cos, sin, asin, sqrt

from fastapi import HTTPException
from sqlmodel import Session

from app.models.location import Location, LocationCreate, LocationUpdate
from app.models.combined import UserReadWithDistance
from app.models.base import ensure_utc
from app.repositories.location_repository import LocationRepository
from app.repositories.user_repository import UserRepository
from app.core.logging import get_logger

logger = get_logger(__name__)


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points
    on the earth (specified in decimal degrees)
    """

    # convert decimal degrees to radians
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])

    # haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))
    r = 6371  # Radius of earth in kilometers
    return c * r


class LocationService:
    """Service for location operations."""

    def __init__(self, session: Session):
        self.session = session
        self.location_repository = LocationRepository(session)
        self.user_repository = UserRepository(session)

    def create_location(self, location_create: LocationCreate) -> Location:
        """Create a new location for a user."""
        logger.info(f"Creating location for user {location_create.user_id}")

        # Verify user exists
        user = self.user_repository.get(location_create.user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        location = self.location_repository.create_with_timestamp(location_create)
        logger.info(f"Location created with ID: {location.id}")
        return location

    def get_user_latest_location(self, user_id: int) -> Optional[Location]:
        """Get the latest location for a user."""
        return self.location_repository.get_latest_by_user(user_id)

    def get_user_location_history(
        self, user_id: int, limit: int = 10
    ) -> List[Location]:
        """Get location history for a user."""
        return self.location_repository.get_by_user(user_id, skip=0, limit=limit)

    def find_nearby_users(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 5.0,
        limit: int = 20,
    ) -> List[UserReadWithDistance]:
        """Find users within a specified radius."""
        logger.info(
            f"Finding nearby users within {radius_km}km of ({latitude}, {longitude})"
        )

        # Get all users and their latest locations
        users = self.user_repository.get_multi()
        nearby_users = []

        for user in users:
            if user.id is None:
                continue

            # Get latest location for this user
            latest_location = self.location_repository.get_latest_by_user(user.id)

            if latest_location:
                distance = haversine_distance(
                    latitude,
                    longitude,
                    latest_location.latitude,
                    latest_location.longitude,
                )

                if distance <= radius_km:
                    user_with_distance = UserReadWithDistance(
                        id=user.id,
                        displayname=user.displayname,
                        school=user.school,
                        major=user.major,
                        interests=user.interests,
                        bio=user.bio,
                        avatar_url=user.avatar_url,
                        created_at=ensure_utc(user.created_at).isoformat(),
                        distance_km=round(distance, 2),
                    )
                    nearby_users.append(user_with_distance)

        # Sort by distance and limit results
        nearby_users.sort(key=lambda x: x.distance_km or float("inf"))

        if not nearby_users:
            raise HTTPException(
                status_code=404, detail=f"No users found within {radius_km}km radius"
            )

        logger.info(f"Found {len(nearby_users[:limit])} nearby users")
        return nearby_users[:limit]

    def update_location(
        self, location_id: int, location_update: LocationUpdate
    ) -> Location:
        """Update an existing location."""
        location = self.location_repository.get(location_id)
        if not location:
            raise HTTPException(status_code=404, detail="Location not found")
        return self.location_repository.update(db_obj=location, obj_in=location_update)

    def delete_location(self, location_id: int) -> bool:
        """Delete a location."""
        location = self.location_repository.delete(id=location_id)
        if not location:
            raise HTTPException(status_code=404, detail="Location not found")
        return True

    def get_location_by_id(self, location_id: int) -> Location:
        """Get a location by ID."""
        location = self.location_repository.get(location_id)
        if not location:
            raise HTTPException(status_code=404, detail="Location not found")
        return location

    def get_locations_for_users(
        self, user_ids: List[int], latest_only: bool = True
    ) -> List[Location]:
        """Get locations for multiple users."""
        return self.location_repository.get_multi_by_user_ids(
            user_ids, latest_only=latest_only
        )
