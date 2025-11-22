"""Location repository implementation."""

from typing import List, Optional
from sqlmodel import Session, select, func, desc

from app.models.location import Location, LocationCreate, LocationUpdate
from app.repositories.base import BaseRepository


class LocationRepository(BaseRepository[Location, LocationCreate, LocationUpdate]):
    """Repository for location operations."""

    def __init__(self, session: Session):
        super().__init__(Location, session)

    def create_with_timestamp(self, location_create: LocationCreate) -> Location:
        """Create a new location with automatic timestamp."""
        return self.create(obj_in=location_create)

    def create_for_user(
        self, *, user_id: int, location_create: LocationCreate
    ) -> Location:
        """Create a new location for a specific user."""
        location_data = location_create.model_dump()
        location_data["user_id"] = user_id
        db_obj = self.model(**location_data)
        self.session.add(db_obj)
        self.session.commit()
        self.session.refresh(db_obj)
        return db_obj

    def get_by_user(
        self, user_id: int, skip: int = 0, limit: int = 100
    ) -> List[Location]:
        """Get locations for a specific user."""
        statement = (
            select(self.model)
            .where(self.model.user_id == user_id)
            .order_by(desc(self.model.timestamp))
            .offset(skip)
            .limit(limit)
        )
        result = self.session.exec(statement)
        return list(result.all())

    def get_by_user_with_limit(self, user_id: int, limit: int = 10) -> List[Location]:
        """Get locations for a specific user with limit only."""
        return self.get_by_user(user_id, skip=0, limit=limit)

    def get_latest_by_user(self, user_id: int) -> Optional[Location]:
        """Get the most recent location for a user."""
        statement = (
            select(self.model)
            .where(self.model.user_id == user_id)
            .order_by(desc(self.model.timestamp))
            .limit(1)
        )
        result = self.session.exec(statement)
        return result.first()

    def get_latest_for_user(self, user_id: int) -> Optional[Location]:
        """Get the most recent location for a user (alias for get_latest_by_user)."""
        return self.get_latest_by_user(user_id)

    def count_by_user(self, user_id: int) -> int:
        """Count locations for a specific user."""
        statement = select(func.count()).where(self.model.user_id == user_id)
        result = self.session.exec(statement)
        return result.one()

    def get_all_latest(self) -> List[Location]:
        """Get the latest location for all users."""
        # This is a simplified approach - in production you might want a more efficient query
        users_with_locations = {}
        locations = self.session.exec(
            select(Location).order_by(desc(Location.timestamp))
        ).all()

        for location in locations:
            if location.user_id not in users_with_locations:
                users_with_locations[location.user_id] = location

        return list(users_with_locations.values())

    def get_multi_by_user_ids(
        self, user_ids: List[int], *, latest_only: bool = True
    ) -> List[Location]:
        """Get locations for multiple users."""
        if not user_ids:
            return []

        if latest_only:
            # Get latest location for each user
            locations = []
            for user_id in user_ids:
                latest = self.get_latest_for_user(user_id)
                if latest:
                    locations.append(latest)
            return locations
        else:
            # Get all locations for all users - use individual queries for compatibility
            locations = []
            for user_id in user_ids:
                user_locations = self.get_by_user(user_id, limit=1000)
                locations.extend(user_locations)
            return locations


def delete_old_locations(self, *, user_id: int, keep_count: int = 10) -> int:
    """Delete old locations for a user, keeping only the most recent ones."""
    # Get all locations for the user, ordered by timestamp
    all_locations = self.get_by_user(user_id, limit=1000)

    if len(all_locations) <= keep_count:
        return 0

    # Locations to delete (everything after the first keep_count)
    locations_to_delete = all_locations[keep_count:]
    deleted_count = len(locations_to_delete)

    for location in locations_to_delete:
        self.session.delete(location)

    self.session.commit()
    return deleted_count
