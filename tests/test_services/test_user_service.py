"""Tests for user service."""

import pytest

from app.models.user import UserCreate, UserUpdate
from app.services.user_service import UserService


class TestUserService:
    """Test cases for UserService."""

    def test_create_user(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test creating a new user."""
        user = user_service.create_user(sample_user_create)

        assert user is not None
        assert user.id is not None
        assert user.username == sample_user_create.username
        assert user.school == sample_user_create.school

    def test_create_user_duplicate_username(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test creating a user with duplicate username should fail."""
        # Create first user
        user_service.create_user(sample_user_create)

        # Try to create user with same username
        with pytest.raises(ValueError, match="already exists"):
            user_service.create_user(sample_user_create)

    def test_get_user_by_id(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test getting a user by ID."""
        created_user = user_service.create_user(sample_user_create)
        retrieved_user = user_service.get_user(created_user.id)

        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.username == created_user.username

    def test_get_user_by_username(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test getting a user by username."""
        created_user = user_service.create_user(sample_user_create)
        retrieved_user = user_service.get_user_by_username(sample_user_create.username)

        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.username == sample_user_create.username

    def test_get_users(self, user_service: UserService, sample_user_create: UserCreate):
        """Test getting multiple users."""
        # Create multiple users
        users = []
        for i in range(3):
            user_data = UserCreate(
                username=f"user{i}",
                school=f"School {i}",
                major=f"Major {i}",
                interests=f"Interests {i}",
                bio=f"Bio {i}",
            )
            users.append(user_service.create_user(user_data))

        # Get all users
        all_users = user_service.get_users()
        assert len(all_users) >= 3

        # Test pagination
        paginated_users = user_service.get_users(skip=1, limit=2)
        assert len(paginated_users) == 2

    def test_update_user(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test updating a user."""
        created_user = user_service.create_user(sample_user_create)

        update_data = UserUpdate(
            school="Updated School", major="Updated Major", bio="Updated bio"
        )
        updated_user = user_service.update_user(created_user.id, update_data)

        assert updated_user is not None
        assert updated_user.school == "Updated School"
        assert updated_user.major == "Updated Major"
        assert updated_user.bio == "Updated bio"
        assert updated_user.username == sample_user_create.username  # Unchanged

    def test_update_nonexistent_user(self, user_service: UserService):
        """Test updating a non-existent user."""
        update_data = UserUpdate(school="Updated School")
        result = user_service.update_user(999, update_data)
        assert result is None

    def test_update_user_duplicate_username(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test updating user with duplicate username should fail."""
        # Create two users
        user_service.create_user(sample_user_create)
        user2_data = UserCreate(
            username="user2",
            school="School 2",
            major="Major 2",
            interests="Interests 2",
            bio="Bio 2",
        )
        user2 = user_service.create_user(user2_data)

        # Try to update user2 with user1's username
        update_data = UserUpdate(username=sample_user_create.username)
        with pytest.raises(ValueError, match="already exists"):
            user_service.update_user(user2.id, update_data)

    def test_get_or_create_user_new(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test get_or_create_user with new user."""
        user = user_service.get_or_create_user(sample_user_create)

        assert user is not None
        assert user.username == sample_user_create.username
        assert user.school == sample_user_create.school

    def test_get_or_create_user_existing(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test get_or_create_user with existing user."""
        # Create user first
        created_user = user_service.create_user(sample_user_create)

        # Get or create should return existing user
        user = user_service.get_or_create_user(sample_user_create)

        assert user.id == created_user.id
        assert user.username == created_user.username

    def test_delete_user(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test deleting a user."""
        created_user = user_service.create_user(sample_user_create)
        user_id = created_user.id

        result = user_service.delete_user(user_id)
        assert result is True

        # Verify user is deleted
        assert user_service.get_user(user_id) is None

    def test_delete_nonexistent_user(self, user_service: UserService):
        """Test deleting a non-existent user."""
        result = user_service.delete_user(999)
        assert result is False

    def test_user_exists(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test checking if user exists."""
        created_user = user_service.create_user(sample_user_create)

        assert user_service.user_exists(created_user.id) is True
        assert user_service.user_exists(999) is False

    def test_username_exists(
        self, user_service: UserService, sample_user_create: UserCreate
    ):
        """Test checking if username exists."""
        user_service.create_user(sample_user_create)

        assert user_service.username_exists(sample_user_create.username) is True
        assert user_service.username_exists("nonexistent") is False
