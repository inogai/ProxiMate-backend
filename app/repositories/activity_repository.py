"""Activity repository implementation."""

from typing import List, Optional
from sqlmodel import Session, select, func

from app.models.activity import Activity, ActivityCreate
from app.repositories.base import BaseRepository


class ActivityRepository(BaseRepository[Activity, ActivityCreate, ActivityCreate]):
    """Repository for Activity model operations."""

    def __init__(self, session: Session):
        super().__init__(Activity, session)

    def create_with_session(
        self, session: Session, *, obj_in: ActivityCreate
    ) -> Activity:
        """Create a new activity with explicit session."""
        db_obj = Activity.model_validate(obj_in)
        session.add(db_obj)
        session.commit()
        session.refresh(db_obj)
        return db_obj

    def get_by_name(self, session: Session, name: str) -> Optional[Activity]:
        """Get activity by name."""
        statement = select(Activity).where(Activity.name == name)
        result = session.exec(statement).first()
        return result

    def search_by_name(
        self, session: Session, name_query: str, skip: int = 0, limit: int = 100
    ) -> List[Activity]:
        """Search activities by name (case-insensitive partial match)."""
        statement = (
            select(Activity)
            .where(func.lower(Activity.name).contains(name_query.lower()))
            .offset(skip)
            .limit(limit)
        )
        result = list(session.exec(statement).all())
        return result
