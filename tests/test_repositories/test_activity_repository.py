"""Tests for Activity repository."""

import pytest
from sqlmodel import Session

from app.models.activity import Activity, ActivityCreate
from app.repositories.activity_repository import ActivityRepository


class TestActivityRepository:
    """Test cases for ActivityRepository."""

    def test_create_activity(self, session: Session):
        """Test creating an activity."""
        repo = ActivityRepository(session)
        activity_data = ActivityCreate(
            name="Test Activity", description="Test Description"
        )

        activity = repo.create_with_session(session, obj_in=activity_data)

        assert activity.id is not None
        assert activity.name == "Test Activity"
        assert activity.description == "Test Description"
        assert activity.created_at is not None

    def test_get_by_id(self, session: Session):
        """Test getting activity by ID."""
        repo = ActivityRepository(session)
        activity_data = ActivityCreate(
            name="Test Activity", description="Test Description"
        )

        created = repo.create_with_session(session, obj_in=activity_data)
        retrieved = repo.get(created.id)

        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.name == "Test Activity"

    def test_get_by_id_not_found(self, session: Session):
        """Test getting non-existent activity by ID."""
        repo = ActivityRepository(session)
        result = repo.get("non-existent-id")
        assert result is None

    def test_get_multi(self, session: Session):
        """Test getting multiple activities with pagination."""
        repo = ActivityRepository(session)

        # Create multiple activities
        for i in range(5):
            activity_data = ActivityCreate(
                name=f"Activity {i}", description=f"Description {i}"
            )
            repo.create_with_session(session, obj_in=activity_data)

        # Test pagination
        all_activities = repo.get_multi(skip=0, limit=10)
        assert len(all_activities) == 5

        first_two = repo.get_multi(skip=0, limit=2)
        assert len(first_two) == 2

    def test_get_by_name(self, session: Session):
        """Test getting activity by name."""
        repo = ActivityRepository(session)
        activity_data = ActivityCreate(
            name="Unique Activity", description="Test Description"
        )

        created = repo.create_with_session(session, obj_in=activity_data)
        retrieved = repo.get_by_name(session, "Unique Activity")

        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.name == "Unique Activity"

    def test_get_by_name_not_found(self, session: Session):
        """Test getting non-existent activity by name."""
        repo = ActivityRepository(session)
        result = repo.get_by_name(session, "Non-existent Activity")
        assert result is None

    def test_search_by_name(self, session: Session):
        """Test searching activities by name."""
        repo = ActivityRepository(session)

        # Create activities with different names
        activities = [
            ActivityCreate(name="Running", description="Cardio exercise"),
            ActivityCreate(name="Swimming", description="Water exercise"),
            ActivityCreate(name="Running Club", description="Group running"),
            ActivityCreate(name="Cycling", description="Bike exercise"),
        ]

        for activity_data in activities:
            repo.create_with_session(session, obj_in=activity_data)

        # Search for activities containing "run"
        results = repo.search_by_name(session, "run")
        assert len(results) == 2  # "Running" and "Running Club"

        # Search for activities containing "swim"
        results = repo.search_by_name(session, "swim")
        assert len(results) == 1  # "Swimming"

    def test_update_activity(self, session: Session):
        """Test updating an activity."""
        repo = ActivityRepository(session)
        activity_data = ActivityCreate(
            name="Original Name", description="Original Description"
        )

        created = repo.create_with_session(session, obj_in=activity_data)
        updated = repo.update(db_obj=created, obj_in={"name": "Updated Name"})

        assert updated.id == created.id
        assert updated.name == "Updated Name"
        assert updated.description == "Original Description"

    def test_delete_activity(self, session: Session):
        """Test deleting an activity."""
        repo = ActivityRepository(session)
        activity_data = ActivityCreate(name="To Delete", description="Will be deleted")

        created = repo.create_with_session(session, obj_in=activity_data)
        deleted = repo.delete(id=created.id)

        assert deleted is not None
        assert deleted.id == created.id

        # Verify it's actually deleted
        result = repo.get(created.id)
        assert result is None

    def test_delete_nonexistent_activity(self, session: Session):
        """Test deleting a non-existent activity."""
        repo = ActivityRepository(session)
        result = repo.delete(id="non-existent-id")
        assert result is None

    def test_count_activities(self, session: Session):
        """Test counting activities."""
        repo = ActivityRepository(session)

        # Initially should be 0
        assert repo.count() == 0

        # Create some activities
        for i in range(3):
            activity_data = ActivityCreate(f"Activity {i}", f"Description {i}")
            repo.create_with_session(session, obj_in=activity_data)

        # Should now be 3
        assert repo.count() == 3

    def test_activity_exists(self, session: Session):
        """Test checking if activity exists."""
        repo = ActivityRepository(session)
        activity_data = ActivityCreate(
            name="Test Activity", description="Test Description"
        )

        # Should not exist initially
        assert not repo.exists(id="test-id")

        # Create activity
        created = repo.create_with_session(session, obj_in=activity_data)

        # Should exist now
        assert repo.exists(id=created.id)
