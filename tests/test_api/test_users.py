"""Tests for user API endpoints."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine

from app.main import app
from app.database import get_session

# Test database URL
TEST_DATABASE_URL = "sqlite:///./test_api.db"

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


class TestUserAPI:
    """Test cases for user API endpoints."""

    def test_create_user(self, client: TestClient):
        """Test creating a new user via API."""
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming, AI",
            "bio": "Test user bio",
        }

        response = client.post("/api/v1/users/", json=user_data)
        assert response.status_code == 201

        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["school"] == user_data["school"]
        assert data["major"] == user_data["major"]
        assert data["interests"] == user_data["interests"]
        assert data["bio"] == user_data["bio"]
        assert "id" in data
        assert "created_at" in data

    def test_create_duplicate_username(self, client: TestClient):
        """Test creating user with duplicate username."""
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }

        # Create first user
        response1 = client.post("/api/v1/users/", json=user_data)
        assert response1.status_code == 201

        # Try to create duplicate
        response2 = client.post("/api/v1/users/", json=user_data)
        assert response2.status_code == 400
        assert "already exists" in response2.json()["detail"]

    def test_get_user_by_id(self, client: TestClient):
        """Test getting user by ID."""
        # Create user first
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        create_response = client.post("/api/v1/users/", json=user_data)
        user_id = create_response.json()["id"]

        # Get user by ID
        response = client.get(f"/api/v1/users/{user_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == user_id
        assert data["username"] == user_data["username"]

    def test_get_nonexistent_user(self, client: TestClient):
        """Test getting non-existent user."""
        response = client.get("/api/v1/users/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_get_user_by_username(self, client: TestClient):
        """Test getting user by username."""
        # Create user first
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        client.post("/api/v1/users/", json=user_data)

        # Get user by username
        response = client.get("/api/v1/users/username/testuser")
        assert response.status_code == 200

        data = response.json()
        assert data["username"] == user_data["username"]

    def test_get_users(self, client: TestClient):
        """Test getting multiple users."""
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
            response = client.post("/api/v1/users/", json=user_data)
            users.append(response.json())

        # Get all users
        response = client.get("/api/v1/users/")
        assert response.status_code == 200

        data = response.json()
        assert len(data) >= 3

        # Test pagination
        response = client.get("/api/v1/users/?skip=1&limit=2")
        data = response.json()
        assert len(data) == 2

    def test_update_user(self, client: TestClient):
        """Test updating a user."""
        # Create user first
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        create_response = client.post("/api/v1/users/", json=user_data)
        user_id = create_response.json()["id"]

        # Update user
        update_data = {"school": "Updated School", "major": "Updated Major"}
        response = client.put(f"/api/v1/users/{user_id}", json=update_data)
        assert response.status_code == 200

        data = response.json()
        assert data["school"] == "Updated School"
        assert data["major"] == "Updated Major"
        assert data["username"] == user_data["username"]  # Unchanged

    def test_update_nonexistent_user(self, client: TestClient):
        """Test updating non-existent user."""
        update_data = {"school": "Updated School"}
        response = client.put("/api/v1/users/999", json=update_data)
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_delete_user(self, client: TestClient):
        """Test deleting a user."""
        # Create user first
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }
        create_response = client.post("/api/v1/users/", json=user_data)
        user_id = create_response.json()["id"]

        # Delete user
        response = client.delete(f"/api/v1/users/{user_id}")
        assert response.status_code == 204

        # Verify user is deleted
        response = client.get(f"/api/v1/users/{user_id}")
        assert response.status_code == 404

    def test_delete_nonexistent_user(self, client: TestClient):
        """Test deleting non-existent user."""
        response = client.delete("/api/v1/users/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_get_or_create_user_new(self, client: TestClient):
        """Test get-or-create user with new user."""
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }

        response = client.post("/api/v1/users/get-or-create", json=user_data)
        assert response.status_code == 201

        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["school"] == user_data["school"]

    def test_get_or_create_user_existing(self, client: TestClient):
        """Test get-or-create user with existing user."""
        user_data = {
            "username": "testuser",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": "Test user bio",
        }

        # Create user first
        response1 = client.post("/api/v1/users/get-or-create", json=user_data)
        user_id_1 = response1.json()["id"]

        # Get existing user
        response2 = client.post("/api/v1/users/get-or-create", json=user_data)
        assert response2.status_code == 201

        data = response2.json()
        assert data["id"] == user_id_1
        assert data["username"] == user_data["username"]

    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert "ProxiMate Backend API is running" in response.json()["message"]

    def test_health_check(self, client: TestClient):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
