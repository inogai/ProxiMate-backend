"""Test location API endpoints."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine

from app.main import app
from app.database import get_session

# Test database URL
TEST_DATABASE_URL = "sqlite:///./test_locations_api.db"

# Create test engine
test_engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)


@pytest.fixture(scope="function")
def client():
    """Create a test client with isolated database."""
    from sqlmodel import SQLModel

    # Drop and recreate database for each test
    SQLModel.metadata.drop_all(bind=test_engine)
    SQLModel.metadata.create_all(bind=test_engine)

    # Override the database dependency
    def override_get_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as test_client:
        yield test_client

    # Clean up
    app.dependency_overrides.clear()


@pytest.fixture
def sample_user(client: TestClient):
    """Create a sample user for testing."""
    user_data = {
        "username": "testuser",
        "school": "Test University",
        "major": "Computer Science",
        "interests": "coding,reading",
        "bio": "Test user bio",
    }
    response = client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201
    return response.json()


class TestLocationAPI:
    """Test location API endpoints."""

    def test_create_location_success(self, client: TestClient, sample_user: dict):
        """Test successful location creation."""
        location_data = {
            "user_id": sample_user["id"],
            "latitude": 40.7128,
            "longitude": -74.0060,
        }

        response = client.post("/api/v1/locations/", json=location_data)

        assert response.status_code == 201
        data = response.json()
        assert data["user_id"] == sample_user["id"]
        assert data["latitude"] == 40.7128
        assert data["longitude"] == -74.0060
        assert "id" in data
        assert "timestamp" in data

    def test_create_location_user_not_found(self, client: TestClient):
        """Test creating location for non-existent user."""
        location_data = {"user_id": 999, "latitude": 40.7128, "longitude": -74.0060}

        response = client.post("/api/v1/locations/", json=location_data)

        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]

    def test_create_location_invalid_latitude(
        self, client: TestClient, sample_user: dict
    ):
        """Test creating location with invalid latitude."""
        location_data = {
            "user_id": sample_user["id"],
            "latitude": 91.0,  # Invalid latitude
            "longitude": -74.0060,
        }

        response = client.post("/api/v1/locations/", json=location_data)

        assert response.status_code == 422  # Validation error

    def test_create_location_invalid_longitude(
        self, client: TestClient, sample_user: dict
    ):
        """Test creating location with invalid longitude."""
        location_data = {
            "user_id": sample_user["id"],
            "latitude": 40.7128,
            "longitude": 181.0,  # Invalid longitude
        }

        response = client.post("/api/v1/locations/", json=location_data)

        assert response.status_code == 422  # Validation error

    def test_get_location_success(self, client: TestClient, sample_user: dict):
        """Test getting a location by ID."""
        # Create a location first
        location_data = {
            "user_id": sample_user["id"],
            "latitude": 40.7128,
            "longitude": -74.0060,
        }
        create_response = client.post("/api/v1/locations/", json=location_data)
        location_id = create_response.json()["id"]

        # Get the location
        response = client.get(f"/api/v1/locations/{location_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == location_id
        assert data["user_id"] == sample_user["id"]

    def test_get_location_not_found(self, client: TestClient):
        """Test getting a non-existent location."""
        response = client.get("/api/v1/locations/999")

        assert response.status_code == 404
        assert "Location not found" in response.json()["detail"]

    def test_get_user_latest_location(self, client: TestClient, sample_user: dict):
        """Test getting user's latest location."""
        # Create a location first
        location_data = {
            "user_id": sample_user["id"],
            "latitude": 40.7128,
            "longitude": -74.0060,
        }
        client.post("/api/v1/locations/", json=location_data)

        # Get latest location
        response = client.get(f"/api/v1/locations/users/{sample_user['id']}/latest")

        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == sample_user["id"]
        assert data["latitude"] == 40.7128

    def test_get_user_latest_location_no_locations(
        self, client: TestClient, sample_user: dict
    ):
        """Test getting latest location when user has no locations."""
        response = client.get(f"/api/v1/locations/users/{sample_user['id']}/latest")

        assert response.status_code == 404
        assert "No location found for user" in response.json()["detail"]

    def test_get_user_location_history(self, client: TestClient, sample_user: dict):
        """Test getting user's location history."""
        # Create multiple locations
        loc1 = {
            "user_id": sample_user["id"],
            "latitude": 40.7128,
            "longitude": -74.0060,
        }
        loc2 = {"user_id": sample_user["id"], "latitude": 51.5074, "longitude": -0.1278}

        client.post("/api/v1/locations/", json=loc1)
        client.post("/api/v1/locations/", json=loc2)

        # Get location history
        response = client.get(f"/api/v1/locations/users/{sample_user['id']}")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        # Should be ordered by timestamp (newest first)
        assert data[0]["latitude"] == 51.5074
        assert data[1]["latitude"] == 40.7128

    def test_get_user_location_history_with_limit(
        self, client: TestClient, sample_user: dict
    ):
        """Test getting user's location history with limit."""
        # Create multiple locations
        for i in range(5):
            location_data = {
                "user_id": sample_user["id"],
                "latitude": 40.7128 + (i * 0.01),
                "longitude": -74.0060 + (i * 0.01),
            }
            client.post("/api/v1/locations/", json=location_data)

        # Get location history with limit
        response = client.get(f"/api/v1/locations/users/{sample_user['id']}?limit=3")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    def test_find_nearby_users_success(self, client: TestClient, sample_user: dict):
        """Test finding nearby users successfully."""
        # Create a location for the sample user
        location_data = {
            "user_id": sample_user["id"],
            "latitude": 40.7128,
            "longitude": -74.0060,  # New York
        }
        client.post("/api/v1/locations/", json=location_data)

        # Search for users near New York
        response = client.get(
            "/api/v1/locations/nearby/users?latitude=40.7589&longitude=-73.9851&radius_km=10.0"
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["id"] == sample_user["id"]
        assert "distance_km" in data[0]
        assert data[0]["distance_km"] > 0

    def test_find_nearby_users_no_results(self, client: TestClient, sample_user: dict):
        """Test finding nearby users with no results."""
        # Create a location for the sample user
        location_data = {
            "user_id": sample_user["id"],
            "latitude": 40.7128,
            "longitude": -74.0060,  # New York
        }
        client.post("/api/v1/locations/", json=location_data)

        # Search for users in London (should find no one)
        response = client.get(
            "/api/v1/locations/nearby/users?latitude=51.5074&longitude=-0.1278&radius_km=1.0"
        )

        assert response.status_code == 404
        assert "No users found within" in response.json()["detail"]

    def test_find_nearby_users_missing_coordinates(self, client: TestClient):
        """Test finding nearby users without coordinates."""
        response = client.get("/api/v1/locations/nearby/users")

        assert (
            response.status_code == 422
        )  # Validation error for missing required fields

    def test_update_location_success(self, client: TestClient, sample_user: dict):
        """Test successful location update."""
        # Create a location first
        location_data = {
            "user_id": sample_user["id"],
            "latitude": 40.7128,
            "longitude": -74.0060,
        }
        create_response = client.post("/api/v1/locations/", json=location_data)
        location_id = create_response.json()["id"]

        # Update the location
        update_data = {
            "latitude": 51.5074,
            "longitude": -0.1278,
        }
        response = client.put(f"/api/v1/locations/{location_id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["latitude"] == 51.5074
        assert data["longitude"] == -0.1278

    def test_update_location_not_found(self, client: TestClient):
        """Test updating non-existent location."""
        update_data = {"latitude": 51.5074, "longitude": -0.1278}
        response = client.put("/api/v1/locations/999", json=update_data)

        assert response.status_code == 404
        assert "Location not found" in response.json()["detail"]

    def test_delete_location_success(self, client: TestClient, sample_user: dict):
        """Test successful location deletion."""
        # Create a location first
        location_data = {
            "user_id": sample_user["id"],
            "latitude": 40.7128,
            "longitude": -74.0060,
        }
        create_response = client.post("/api/v1/locations/", json=location_data)
        location_id = create_response.json()["id"]

        # Delete the location
        response = client.delete(f"/api/v1/locations/{location_id}")

        assert response.status_code == 204

        # Verify location is deleted
        get_response = client.get(f"/api/v1/locations/{location_id}")
        assert get_response.status_code == 404

    def test_delete_location_not_found(self, client: TestClient):
        """Test deleting non-existent location."""
        response = client.delete("/api/v1/locations/999")

        assert response.status_code == 404
        assert "Location not found" in response.json()["detail"]

    def test_get_batch_locations_success(self, client: TestClient, sample_user: dict):
        """Test getting batch locations for multiple users."""
        # Create another user
        user2_data = {
            "username": "testuser2",
            "school": "Test University 2",
            "major": "Computer Science 2",
            "interests": "coding2,reading2",
            "bio": "Test user bio 2",
        }
        user2_response = client.post("/api/v1/users/", json=user2_data)
        user2_id = user2_response.json()["id"]

        # Create locations for both users
        loc1 = {
            "user_id": sample_user["id"],
            "latitude": 40.7128,
            "longitude": -74.0060,
        }
        loc2 = {"user_id": user2_id, "latitude": 51.5074, "longitude": -0.1278}

        client.post("/api/v1/locations/", json=loc1)
        client.post("/api/v1/locations/", json=loc2)

        # Get batch locations
        user_ids = f"{sample_user['id']},{user2_id}"
        response = client.get(f"/api/v1/locations/batch?user_ids={user_ids}")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        returned_user_ids = [loc["user_id"] for loc in data]
        assert sample_user["id"] in returned_user_ids
        assert user2_id in returned_user_ids

    def test_get_batch_locations_invalid_format(self, client: TestClient):
        """Test getting batch locations with invalid user ID format."""
        response = client.get("/api/v1/locations/batch?user_ids=invalid,123")

        assert response.status_code == 400
        assert "Invalid user IDs format" in response.json()["detail"]

    def test_get_batch_locations_empty(self, client: TestClient):
        """Test getting batch locations with empty user IDs."""
        response = client.get("/api/v1/locations/batch?user_ids=")

        assert response.status_code == 400
        assert "At least one user ID is required" in response.json()["detail"]
