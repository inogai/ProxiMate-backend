"""Tests to ensure new implementation behaves the same as original."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine

from app.main import app
from app.database import get_session

# Test database URL
TEST_DATABASE_URL = "sqlite:///./comparison_test.db"

# Create test engine
test_engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)


@pytest.fixture(scope="function")
def comparison_client():
    """Create a test client for comparison."""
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


class TestBehaviorConsistency:
    """Test that new implementation behaves consistently with original."""

    def test_user_creation_consistency(self, comparison_client: TestClient):
        """Test that user creation behaves the same way."""
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming, AI",
            "bio": "Test user bio",
        }

        # Create user via new API
        response = comparison_client.post("/api/v1/users/", json=user_data)
        assert response.status_code == 201

        new_user = response.json()

        # Verify all expected fields are present
        assert new_user["username"] == user_data["username"]
        assert new_user["school"] == user_data["school"]
        assert new_user["major"] == user_data["major"]
        assert new_user["interests"] == user_data["interests"]
        assert new_user["bio"] == user_data["bio"]
        assert "id" in new_user
        assert "created_at" in new_user
        assert new_user["avatar_url"] is None

    def test_user_validation_consistency(self, comparison_client: TestClient):
        """Test that validation behaves consistently."""
        # Test duplicate username
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }

        # Create first user
        response1 = comparison_client.post("/api/v1/users/", json=user_data)
        assert response1.status_code == 201

        # Try to create duplicate
        response2 = comparison_client.post("/api/v1/users/", json=user_data)
        assert response2.status_code == 400
        assert "already exists" in response2.json()["detail"]

    def test_user_retrieval_consistency(self, comparison_client: TestClient):
        """Test that user retrieval behaves consistently."""
        # Create user
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        create_response = comparison_client.post("/api/v1/users/", json=user_data)
        user_id = create_response.json()["id"]

        # Get user by ID
        response = comparison_client.get(f"/api/v1/users/{user_id}")
        assert response.status_code == 200

        user = response.json()
        assert user["id"] == user_id
        assert user["username"] == user_data["username"]

        # Get user by username
        response = comparison_client.get(
            f"/api/v1/users/username/{user_data['username']}"
        )
        assert response.status_code == 200

        user_by_username = response.json()
        assert user_by_username["id"] == user_id
        assert user_by_username["username"] == user_data["username"]

    def test_user_update_consistency(self, comparison_client: TestClient):
        """Test that user updates behave consistently."""
        # Create user
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        create_response = comparison_client.post("/api/v1/users/", json=user_data)
        user_id = create_response.json()["id"]

        # Update user
        update_data = {
            "school": "Updated School",
            "major": "Updated Major",
            "bio": "Updated bio",
        }
        response = comparison_client.put(f"/api/v1/users/{user_id}", json=update_data)
        assert response.status_code == 200

        updated_user = response.json()
        assert updated_user["school"] == "Updated School"
        assert updated_user["major"] == "Updated Major"
        assert updated_user["bio"] == "Updated bio"
        assert updated_user["username"] == user_data["username"]  # Unchanged
        assert updated_user["interests"] == user_data["interests"]  # Unchanged

    def test_user_deletion_consistency(self, comparison_client: TestClient):
        """Test that user deletion behaves consistently."""
        # Create user
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        create_response = comparison_client.post("/api/v1/users/", json=user_data)
        user_id = create_response.json()["id"]

        # Delete user
        response = comparison_client.delete(f"/api/v1/users/{user_id}")
        assert response.status_code == 204

        # Verify user is deleted
        response = comparison_client.get(f"/api/v1/users/{user_id}")
        assert response.status_code == 404

    def test_pagination_consistency(self, comparison_client: TestClient):
        """Test that pagination behaves consistently."""
        # Create multiple users
        users = []
        for i in range(5):
            user_data = {
                "username": f"user{i}",
                "school": f"School {i}",
                "major": f"Major {i}",
                "interests": f"Interests {i}",
                "bio": f"Bio {i}",
            }
            response = comparison_client.post("/api/v1/users/", json=user_data)
            users.append(response.json())

        # Test pagination
        response = comparison_client.get("/api/v1/users/?skip=2&limit=2")
        assert response.status_code == 200

        paginated_users = response.json()
        assert len(paginated_users) == 2

        # Test default limit
        response = comparison_client.get("/api/v1/users/")
        all_users = response.json()
        assert len(all_users) >= 5

    def test_location_creation_consistency(self, comparison_client: TestClient):
        """Test that location creation behaves the same way."""
        # Create a user first
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        user_response = comparison_client.post("/api/v1/users/", json=user_data)
        user_id = user_response.json()["id"]

        # Create location
        location_data = {
            "user_id": user_id,
            "latitude": 40.7128,
            "longitude": -74.0060,
        }

        response = comparison_client.post("/api/v1/locations/", json=location_data)
        assert response.status_code == 201

        new_location = response.json()

        # Verify all expected fields are present
        assert new_location["user_id"] == location_data["user_id"]
        assert new_location["latitude"] == location_data["latitude"]
        assert new_location["longitude"] == location_data["longitude"]
        assert "id" in new_location
        assert "timestamp" in new_location

    def test_location_batch_retrieval_consistency(self, comparison_client: TestClient):
        """Test that batch location retrieval behaves consistently."""
        # Create multiple users
        users = []
        for i in range(3):
            user_data = {
                "username": f"user{i}",
                "school": f"School {i}",
                "major": f"Major {i}",
                "interests": f"Interests {i}",
                "bio": f"Bio {i}",
            }
            user_response = comparison_client.post("/api/v1/users/", json=user_data)
            users.append(user_response.json())

        # Create locations for each user
        for user in users:
            location_data = {
                "user_id": user["id"],
                "latitude": 40.7128 + (user["id"] * 0.01),
                "longitude": -74.0060 + (user["id"] * 0.01),
            }
            comparison_client.post("/api/v1/locations/", json=location_data)

        # Test batch retrieval
        user_ids = ",".join([str(user["id"]) for user in users])
        response = comparison_client.get(f"/api/v1/locations/batch?user_ids={user_ids}")
        assert response.status_code == 200

        batch_locations = response.json()
        assert len(batch_locations) == 3

        # Verify all users are represented
        returned_user_ids = [loc["user_id"] for loc in batch_locations]
        for user in users:
            assert user["id"] in returned_user_ids

    def test_location_user_validation_consistency(self, comparison_client: TestClient):
        """Test that location validation behaves consistently."""
        location_data = {
            "user_id": 999,  # Non-existent user
            "latitude": 40.7128,
            "longitude": -74.0060,
        }

        response = comparison_client.post("/api/v1/locations/", json=location_data)
        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]

    def test_location_history_consistency(self, comparison_client: TestClient):
        """Test that location history retrieval behaves consistently."""
        # Create a user first
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        user_response = comparison_client.post("/api/v1/users/", json=user_data)
        user_id = user_response.json()["id"]

        # Create multiple locations
        locations = [
            {"user_id": user_id, "latitude": 40.7128, "longitude": -74.0060},
            {"user_id": user_id, "latitude": 51.5074, "longitude": -0.1278},
            {"user_id": user_id, "latitude": 35.6762, "longitude": 139.6503},
        ]

        for loc in locations:
            comparison_client.post("/api/v1/locations/", json=loc)

        # Get location history
        response = comparison_client.get(f"/api/v1/locations/users/{user_id}")
        assert response.status_code == 200

        history = response.json()
        assert len(history) == 3

        # Should be ordered by timestamp (newest first)
        assert history[0]["latitude"] == 35.6762
        assert history[1]["latitude"] == 51.5074
        assert history[2]["latitude"] == 40.7128

    def test_location_latest_consistency(self, comparison_client: TestClient):
        """Test that latest location retrieval behaves consistently."""
        # Create a user first
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        user_response = comparison_client.post("/api/v1/users/", json=user_data)
        user_id = user_response.json()["id"]

        # Create multiple locations
        locations = [
            {"user_id": user_id, "latitude": 40.7128, "longitude": -74.0060},
            {"user_id": user_id, "latitude": 51.5074, "longitude": -0.1278},
        ]

        for loc in locations:
            comparison_client.post("/api/v1/locations/", json=loc)

        # Get latest location
        response = comparison_client.get(f"/api/v1/locations/users/{user_id}/latest")
        assert response.status_code == 200

        latest = response.json()
        # Should be the most recent one
        assert latest["latitude"] == 51.5074
        assert latest["longitude"] == -0.1278

    def test_location_validation_coordinates_consistency(
        self, comparison_client: TestClient
    ):
        """Test that coordinate validation behaves consistently."""
        # Create a user first
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        user_response = comparison_client.post("/api/v1/users/", json=user_data)
        user_id = user_response.json()["id"]

        # Test invalid latitude
        invalid_lat_data = {
            "user_id": user_id,
            "latitude": 91.0,  # Invalid (> 90)
            "longitude": -74.0060,
        }
        response = comparison_client.post("/api/v1/locations/", json=invalid_lat_data)
        assert response.status_code == 422

        # Test invalid longitude
        invalid_lon_data = {
            "user_id": user_id,
            "latitude": 40.7128,
            "longitude": 181.0,  # Invalid (> 180)
        }
        response = comparison_client.post("/api/v1/locations/", json=invalid_lon_data)
        assert response.status_code == 422
