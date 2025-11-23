"""Integration tests for user API endpoints."""

import pytest

from app.models.user import UserRead


class TestUserAPI:
    """Integration tests for user endpoints."""

    def test_create_user(self, client):
        """Test creating a user via API."""
        user_data = {
            "username": "apiuser",
            "school": "API University",
            "major": "API Science",
            "interests": "API development",
            "bio": "API test user"
        }

        response = client.post("/api/v1/users/", json=user_data)

        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "apiuser"
        assert data["school"] == "API University"
        assert data["major"] == "API Science"
        assert data["interests"] == "API development"
        assert data["bio"] == "API test user"
        assert "id" in data
        assert "created_at" in data

    def test_create_user_duplicate_username(self, client, sample_user):
        """Test creating a user with duplicate username."""
        user_data = {
            "username": sample_user.username,  # Duplicate
            "school": "Different School",
            "major": "Different Major"
        }

        response = client.post("/api/v1/users/", json=user_data)

        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]

    def test_create_user_invalid_data(self, client):
        """Test creating a user with invalid data."""
        # Missing required username
        user_data = {
            "school": "Some School"
        }

        response = client.post("/api/v1/users/", json=user_data)

        # Should fail validation
        assert response.status_code == 422

    def test_get_users(self, client, sample_users):
        """Test getting multiple users."""
        response = client.get("/api/v1/users/")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= len(sample_users)

        # Check each user has expected fields
        for user in data:
            assert "id" in user
            assert "username" in user
            assert "school" in user
            assert "created_at" in user

    def test_get_users_with_pagination(self, client, sample_users):
        """Test getting users with pagination."""
        response = client.get("/api/v1/users/?skip=0&limit=2")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 2

    def test_get_users_invalid_pagination(self, client):
        """Test getting users with invalid pagination."""
        response = client.get("/api/v1/users/?skip=-1&limit=0")

        assert response.status_code == 422  # Validation error

    def test_get_user_by_id(self, client, sample_user):
        """Test getting a user by ID."""
        response = client.get(f"/api/v1/users/{sample_user.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_user.id
        assert data["username"] == sample_user.username

    def test_get_user_by_id_not_found(self, client):
        """Test getting a user by ID when it doesn't exist."""
        response = client.get("/api/v1/users/9999")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_get_user_by_username(self, client, sample_user):
        """Test getting a user by username."""
        response = client.get(f"/api/v1/users/username/{sample_user.username}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_user.id
        assert data["username"] == sample_user.username

    def test_get_user_by_username_not_found(self, client):
        """Test getting a user by username when it doesn't exist."""
        response = client.get("/api/v1/users/username/nonexistent")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_update_user(self, client, sample_user):
        """Test updating a user."""
        update_data = {
            "interests": "Updated interests",
            "bio": "Updated biography"
        }

        response = client.put(f"/api/v1/users/{sample_user.id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_user.id
        assert data["username"] == sample_user.username
        assert data["interests"] == "Updated interests"
        assert data["bio"] == "Updated biography"

    def test_update_user_username_conflict(self, client, sample_user, sample_users):
        """Test updating a user with conflicting username."""
        another_user = sample_users[1]
        update_data = {
            "username": another_user.username  # Conflict
        }

        response = client.put(f"/api/v1/users/{sample_user.id}", json=update_data)

        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]

    def test_update_user_not_found(self, client):
        """Test updating a user that doesn't exist."""
        update_data = {
            "interests": "New interests"
        }

        response = client.put("/api/v1/users/9999", json=update_data)

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_delete_user(self, client, sample_user):
        """Test deleting a user."""
        response = client.delete(f"/api/v1/users/{sample_user.id}")

        assert response.status_code == 204

        # Verify user is gone
        response = client.get(f"/api/v1/users/{sample_user.id}")
        assert response.status_code == 404

    def test_delete_user_not_found(self, client):
        """Test deleting a user that doesn't exist."""
        response = client.delete("/api/v1/users/9999")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_get_or_create_user_existing(self, client, sample_user):
        """Test get_or_create with existing user."""
        user_data = {
            "username": sample_user.username,
            "school": "Different School",
            "major": "Different Major"
        }

        response = client.post("/api/v1/users/get-or-create", json=user_data)

        assert response.status_code == 201  # Or 200? Let me check implementation
        data = response.json()
        assert data["id"] == sample_user.id
        assert data["username"] == sample_user.username

    def test_get_or_create_user_new(self, client):
        """Test get_or_create with new user."""
        user_data = {
            "username": "getorcreateuser",
            "school": "Get Or Create University",
            "major": "Get Or Create Major"
        }

        response = client.post("/api/v1/users/get-or-create", json=user_data)

        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "getorcreateuser"
        assert data["school"] == "Get Or Create University"
        assert data["major"] == "Get Or Create Major"
        assert "id" in data
