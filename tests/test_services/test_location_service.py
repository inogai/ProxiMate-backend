"""Test location service operations."""

import pytest
from fastapi import HTTPException
from sqlmodel import Session

from app.models.location import LocationCreate, LocationUpdate
from app.models.user import User, UserCreate
from app.services.location_service import LocationService
from app.repositories.user_repository import UserRepository


@pytest.fixture
def location_service(db_session: Session):
    """Create location service instance."""
    return LocationService(db_session)


@pytest.fixture
def sample_user(db_session: Session):
    """Create a sample user for testing."""
    user_create = UserCreate(
        username="testuser",
        school="Test University",
        major="Computer Science",
        interests="coding,reading",
        bio="Test user bio",
    )
    user_repo = UserRepository(db_session)
    user = user_repo.create(obj_in=user_create)
    assert user.id is not None
    return user


class TestLocationService:
    """Test location service methods."""

    def test_create_location_success(
        self, location_service: LocationService, sample_user: User
    ):
        """Test successful location creation."""
        assert sample_user.id is not None
        location_create = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )

        location = location_service.create_location(location_create)

        assert location.id is not None
        assert location.user_id == sample_user.id
        assert location.latitude == 40.7128
        assert location.longitude == -74.0060

    def test_create_location_user_not_found(self, location_service: LocationService):
        """Test creating location for non-existent user."""
        location_create = LocationCreate(
            user_id=999, latitude=40.7128, longitude=-74.0060
        )

        with pytest.raises(HTTPException) as exc_info:
            location_service.create_location(location_create)

        assert exc_info.value.status_code == 404
        assert "User not found" in str(exc_info.value.detail)

    def test_get_user_latest_location(
        self, location_service: LocationService, sample_user: User
    ):
        """Test getting latest location for a user."""
        assert sample_user.id is not None
        # Create a location first
        location_create = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )
        location_service.create_location(location_create)

        latest_location = location_service.get_user_latest_location(sample_user.id)

        assert latest_location is not None
        assert latest_location.user_id == sample_user.id
        assert latest_location.latitude == 40.7128

    def test_get_user_latest_location_no_locations(
        self, location_service: LocationService, sample_user: User
    ):
        """Test getting latest location when user has no locations."""
        assert sample_user.id is not None
        latest_location = location_service.get_user_latest_location(sample_user.id)
        assert latest_location is None

    def test_get_user_location_history(
        self, location_service: LocationService, sample_user: User
    ):
        """Test getting location history for a user."""
        assert sample_user.id is not None
        # Create multiple locations
        loc1 = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )
        loc2 = LocationCreate(
            user_id=sample_user.id, latitude=51.5074, longitude=-0.1278
        )

        location_service.create_location(loc1)
        location_service.create_location(loc2)

        history = location_service.get_user_location_history(sample_user.id, limit=10)

        assert len(history) == 2
        # Should be ordered by timestamp (newest first)
        assert history[0].latitude == 51.5074
        assert history[1].latitude == 40.7128

    def test_find_nearby_users_success(
        self, location_service: LocationService, sample_user: User
    ):
        """Test finding nearby users successfully."""
        assert sample_user.id is not None
        # Create a location for sample user
        location_create = LocationCreate(
            user_id=sample_user.id,
            latitude=40.7128,
            longitude=-74.0060,  # New York
        )
        location_service.create_location(location_create)

        # Search for users near New York
        nearby_users = location_service.find_nearby_users(
            latitude=40.7589,
            longitude=-73.9851,
            radius_km=10.0,  # Times Square
        )

        assert len(nearby_users) == 1
        assert nearby_users[0].id == sample_user.id
        assert nearby_users[0].distance_km is not None
        assert nearby_users[0].distance_km > 0

    def test_find_nearby_users_no_results(
        self, location_service: LocationService, sample_user: User
    ):
        """Test finding nearby users with no results."""
        assert sample_user.id is not None
        # Create a location for sample user
        location_create = LocationCreate(
            user_id=sample_user.id,
            latitude=40.7128,
            longitude=-74.0060,  # New York
        )
        location_service.create_location(location_create)

        # Search for users in London (should find no one)
        with pytest.raises(HTTPException) as exc_info:
            location_service.find_nearby_users(
                latitude=51.5074,
                longitude=-0.1278,
                radius_km=1.0,  # London
            )

        assert exc_info.value.status_code == 404
        assert "No users found within" in str(exc_info.value.detail)

    def test_update_location_success(
        self, location_service: LocationService, sample_user: User
    ):
        """Test successful location update."""
        assert sample_user.id is not None
        # Create a location first
        location_create = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )
        location = location_service.create_location(location_create)
        assert location.id is not None

        # Update location
        location_update = LocationUpdate(latitude=51.5074, longitude=-0.1278)

        updated_location = location_service.update_location(
            location.id, location_update
        )

        assert updated_location is not None
        assert updated_location.latitude == 51.5074
        assert updated_location.longitude == -0.1278

    def test_update_location_not_found(self, location_service: LocationService):
        """Test updating non-existent location."""
        location_update = LocationUpdate(latitude=51.5074, longitude=-0.1278)

        with pytest.raises(HTTPException) as exc_info:
            location_service.update_location(999, location_update)

        assert exc_info.value.status_code == 404
        assert "not found" in str(exc_info.value.detail)

    def test_delete_location_success(
        self, location_service: LocationService, sample_user: User
    ):
        """Test successful location deletion."""
        assert sample_user.id is not None
        # Create a location first
        location_create = LocationCreate(
            user_id=sample_user.id, latitude=40.7128, longitude=-74.0060
        )
        location = location_service.create_location(location_create)
        assert location.id is not None

        # Delete location
        success = location_service.delete_location(location.id)
        assert success is True

    def test_delete_location_not_found(self, location_service: LocationService):
        """Test deleting non-existent location."""
        with pytest.raises(HTTPException) as exc_info:
            location_service.delete_location(999)

        assert exc_info.value.status_code == 404
        assert "not found" in str(exc_info.value.detail)
