"""Test location repository operations."""

import pytest
from datetime import datetime
from sqlmodel import Session

from app.models.location import Location, LocationCreate, LocationUpdate
from app.models.user import User, UserCreate
from app.repositories.location_repository import LocationRepository
from app.repositories.user_repository import UserRepository


@pytest.fixture
def location_repository(db_session: Session):
    """Create location repository instance."""
    return LocationRepository(db_session)


@pytest.fixture
def user_repository(db_session: Session):
    """Create user repository instance."""
    return UserRepository(db_session)


@pytest.fixture
def sample_user(db_session: Session, user_repository: UserRepository):
    """Create a sample user for testing."""
    user_create = UserCreate(
        username="testuser",
        school="Test University",
        major="Computer Science",
        interests="coding,reading",
        bio="Test user bio",
    )
    user = user_repository.create(obj_in=user_create)
    assert user.id is not None
    return user


class TestLocationRepository:
    """Test location repository methods."""

    def test_create_location(
        self,
        location_repository: LocationRepository,
        sample_user: User,
    ):
        """Test creating a new location."""
        assert sample_user.id is not None
        location_create = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )

        location = location_repository.create_with_timestamp(location_create)

        assert location.id is not None
        assert location.user_id == sample_user.id
        assert location.latitude == 40.7128
        assert location.longitude == -74.0060
        assert isinstance(location.timestamp, datetime)

    def test_get_location_by_id(
        self,
        location_repository: LocationRepository,
        sample_user: User,
    ):
        """Test retrieving location by ID."""
        assert sample_user.id is not None
        location_create = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )

        created_location = location_repository.create_with_timestamp(location_create)
        assert created_location.id is not None
        retrieved_location = location_repository.get(created_location.id)

        assert retrieved_location is not None
        assert retrieved_location.id == created_location.id
        assert retrieved_location.user_id == sample_user.id

    def test_get_latest_by_user(
        self,
        location_repository: LocationRepository,
        sample_user: User,
    ):
        """Test getting latest location for a user."""
        assert sample_user.id is not None
        # Create multiple locations
        location1 = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )
        location2 = LocationCreate(
            user_id=sample_user.id, latitude=51.5074, longitude=-0.1278
        )

        location_repository.create_with_timestamp(location1)
        latest_location = location_repository.create_with_timestamp(location2)

        retrieved_latest = location_repository.get_latest_by_user(sample_user.id)

        assert retrieved_latest is not None
        assert retrieved_latest.id == latest_location.id
        assert retrieved_latest.latitude == 51.5074

    def test_get_by_user(
        self,
        location_repository: LocationRepository,
        sample_user: User,
    ):
        """Test getting location history for a user."""
        assert sample_user.id is not None
        # Create multiple locations
        location1 = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )
        location2 = LocationCreate(
            user_id=sample_user.id, latitude=51.5074, longitude=-0.1278
        )
        location3 = LocationCreate(
            user_id=sample_user.id, latitude=35.6762, longitude=139.6503
        )

        location_repository.create_with_timestamp(location1)
        location_repository.create_with_timestamp(location2)
        location_repository.create_with_timestamp(location3)

        locations = location_repository.get_by_user(sample_user.id, limit=2)

        assert len(locations) == 2
        # Should be ordered by timestamp (newest first)
        assert locations[0].latitude == 35.6762
        assert locations[1].latitude == 51.5074

    def test_get_multi_by_user_ids(
        self,
        location_repository: LocationRepository,
        user_repository: UserRepository,
    ):
        """Test getting locations for multiple users."""
        # Create multiple users
        user1_create = UserCreate(
            username="user1",
            school="School 1",
            major="Major 1",
            interests="interests1",
            bio="bio1",
        )
        user2_create = UserCreate(
            username="user2",
            school="School 2",
            major="Major 2",
            interests="interests2",
            bio="bio2",
        )

        user1 = user_repository.create(obj_in=user1_create)
        user2 = user_repository.create(obj_in=user2_create)

        assert user1.id is not None
        assert user2.id is not None

        # Create locations for both users
        loc1 = LocationCreate(user_id=user1.id, latitude=40.7128, longitude=-74.0060)
        loc2 = LocationCreate(user_id=user2.id, latitude=51.5074, longitude=-0.1278)

        location_repository.create_with_timestamp(loc1)
        location_repository.create_with_timestamp(loc2)

        locations = location_repository.get_multi_by_user_ids([user1.id, user2.id])

        assert len(locations) == 2
        user_ids = [loc.user_id for loc in locations]
        assert user1.id in user_ids
        assert user2.id in user_ids

    def test_get_all_latest(
        self,
        location_repository: LocationRepository,
        user_repository: UserRepository,
    ):
        """Test getting latest locations for all users."""
        # Create multiple users
        user1_create = UserCreate(
            username="user1",
            school="School 1",
            major="Major 1",
            interests="interests1",
            bio="bio1",
        )
        user2_create = UserCreate(
            username="user2",
            school="School 2",
            major="Major 2",
            interests="interests2",
            bio="bio2",
        )

        user1 = user_repository.create(obj_in=user1_create)
        user2 = user_repository.create(obj_in=user2_create)

        assert user1.id is not None
        assert user2.id is not None

        # Create locations for both users
        loc1 = LocationCreate(user_id=user1.id, latitude=40.7128, longitude=-74.0060)
        loc2 = LocationCreate(user_id=user2.id, latitude=51.5074, longitude=-0.1278)
        loc3 = LocationCreate(
            user_id=user1.id, latitude=35.6762, longitude=139.6503
        )  # Latest for user1

        location_repository.create_with_timestamp(loc1)
        location_repository.create_with_timestamp(loc2)
        location_repository.create_with_timestamp(loc3)

        latest_locations = location_repository.get_all_latest()

        # Should have 2 locations (one per user)
        assert len(latest_locations) == 2
        user_ids = [loc.user_id for loc in latest_locations]
        assert user1.id in user_ids
        assert user2.id in user_ids

    def test_update_location(
        self,
        location_repository: LocationRepository,
        sample_user: User,
    ):
        """Test updating a location."""
        assert sample_user.id is not None
        location_create = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )

        location = location_repository.create_with_timestamp(location_create)
        location_update = LocationUpdate(latitude=51.5074, longitude=-0.1278)

        updated_location = location_repository.update(
            db_obj=location, obj_in=location_update
        )

        assert updated_location is not None
        assert updated_location.latitude == 51.5074
        assert updated_location.longitude == -0.1278

    def test_delete_location(
        self,
        location_repository: LocationRepository,
        sample_user: User,
    ):
        """Test deleting a location."""
        assert sample_user.id is not None
        location_create = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )

        location = location_repository.create_with_timestamp(location_create)
        assert location.id is not None
        location_id = location.id

        deleted_location = location_repository.delete(id=location_id)

        assert deleted_location is not None
        assert deleted_location.id == location_id

        # Verify location is deleted
        assert location_repository.get(location_id) is None

    def test_get_nonexistent_location(self, location_repository: LocationRepository):
        """Test retrieving a non-existent location."""
        location = location_repository.get(999)
        assert location is None

    def test_count_locations(
        self,
        location_repository: LocationRepository,
        sample_user: User,
    ):
        """Test counting locations."""
        # Initially should be 0
        assert location_repository.count() == 0

        # Create a location
        assert sample_user.id is not None
        location_create = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )
        location_repository.create_with_timestamp(location_create)

        # Should be 1 now
        assert location_repository.count() == 1

    def test_location_exists(
        self,
        location_repository: LocationRepository,
        sample_user: User,
    ):
        """Test checking if location exists."""
        # Create a location
        assert sample_user.id is not None
        location_create = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )
        location = location_repository.create_with_timestamp(location_create)
        assert location.id is not None

        # Test existence
        assert location_repository.exists(id=location.id) is True
        assert location_repository.exists(id=999) is False
