"""Activity service implementation."""

from typing import List, Optional
from sqlmodel import Session

from app.models.activity import Activity, ActivityCreate
from app.repositories.activity_repository import ActivityRepository


class ActivityService:
    """Service for Activity business logic."""

    def __init__(self, session: Session):
        self.session = session
        self.repository = ActivityRepository(session)

    def create_activity(self, *, obj_in: ActivityCreate) -> Activity:
        """Create a new activity."""
        # Check if activity with same name already exists
        existing = self.repository.get_by_name(self.session, obj_in.name)
        if existing:
            raise ValueError(f"Activity with name '{obj_in.name}' already exists")

        return self.repository.create_with_session(self.session, obj_in=obj_in)

    def get_activity_by_id(self, activity_id: str) -> Optional[Activity]:
        """Get activity by ID."""
        return self.repository.get(activity_id)

    def get_all_activities(self, skip: int = 0, limit: int = 100) -> List[Activity]:
        """Get all activities with pagination."""
        return self.repository.get_multi(skip=skip, limit=limit)

    def update_activity(self, *, activity_id: str, obj_in: dict) -> Optional[Activity]:
        """Update an existing activity."""
        activity = self.repository.get(activity_id)
        if not activity:
            return None

        # Check if name is being changed and if new name already exists
        if "name" in obj_in and obj_in["name"] != activity.name:
            existing = self.repository.get_by_name(self.session, obj_in["name"])
            if existing:
                raise ValueError(
                    f"Activity with name '{obj_in['name']}' already exists"
                )

        return self.repository.update(db_obj=activity, obj_in=obj_in)

    def delete_activity(self, activity_id: str) -> Optional[Activity]:
        """Delete an activity by ID."""
        return self.repository.delete(id=activity_id)

    def get_activity_by_name(self, name: str) -> Optional[Activity]:
        """Get activity by name."""
        return self.repository.get_by_name(self.session, name)

    def search_activities(
        self, name_query: str, skip: int = 0, limit: int = 100
    ) -> List[Activity]:
        """Search activities by name."""
        return self.repository.search_by_name(self.session, name_query, skip, limit)
