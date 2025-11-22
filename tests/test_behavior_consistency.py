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
