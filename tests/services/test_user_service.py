"""Tests for user service."""

import pytest
from sqlmodel import Session

from app.models.user import User, UserCreate, UserUpdate
from app.services.user_service import UserService


class TestUserService:
    """Test cases for UserService."""

    def test_get_user(self, db_session: Session, sample_user: User):
        """Test getting a user by ID."""
        service = UserService(db_session)

        assert sample_user.id is not None
        user = service.get_user(sample_user.id)

        assert user is not None
        assert user.id == sample_user.id
        assert user.username == sample_user.username

    def test_get_user_not_found(self, db_session: Session):
        """Test getting a user that doesn't exist."""
        service = UserService(db_session)

        user = service.get_user(9999)

        assert user is None

    def test_get_user_by_username(self, db_session: Session, sample_user: User):
        """Test getting a user by username."""
        service = UserService(db_session)

        user = service.get_user_by_username(sample_user.username)

        assert user is not None
        assert user.id == sample_user.id
        assert user.username == sample_user.username

    def test_get_user_by_username_not_found(self, db_session: Session):
        """Test getting a user by username when it doesn't exist."""
        service = UserService(db_session)

        user = service.get_user_by_username("nonexistent")

        assert user is None

    def test_get_users(self, db_session: Session, sample_users: list[User]):
        """Test getting multiple users."""
        service = UserService(db_session)

        users = service.get_users(skip=0, limit=10)

        assert len(users) == len(sample_users)

    def test_get_users_with_pagination(self, db_session: Session, sample_users: list[User]):
        """Test getting users with pagination."""
        service = UserService(db_session)

        users = service.get_users(skip=1, limit=2)

        assert len(users) == 2

    def test_create_user(self, db_session: Session):
        """Test creating a new user."""
        service = UserService(db_session)
        user_create = UserCreate(
            username="newuser",
            school="New University",
            major="New Major",
            interests="New interests",
            bio="New bio"
        )

        user = service.create_user(user_create)

        assert user.id is not None
        assert user.username == "newuser"
        assert user.school == "New University"
        assert user.major == "New Major"
        assert user.interests == "New interests"
        assert user.bio == "New bio"

    def test_create_user_username_exists(self, db_session: Session, sample_user: User):
        """Test creating a user with existing username raises error."""
        service = UserService(db_session)
        user_create = UserCreate(
            username=sample_user.username,  # Existing username
            school="Different School",
            major="Different Major"
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_user(user_create)

        assert f"Username '{sample_user.username}' already exists" in str(exc_info.value)

    def test_get_or_create_user_existing(self, db_session: Session, sample_user: User):
        """Test get_or_create with existing user."""
        service = UserService(db_session)
        user_create = UserCreate(
            username=sample_user.username,  # Existing username
            school="Different School",
            major="Different Major"
        )

        user = service.get_or_create_user(user_create)

        assert user.id == sample_user.id
        assert user.username == sample_user.username
        assert user.school == sample_user.school  # Original values should be preserved

    def test_get_or_create_user_new(self, db_session: Session):
        """Test get_or_create with new user."""
        service = UserService(db_session)
        user_create = UserCreate(
            username="brandnewuser",
            school="Brand New University",
            major="Brand New Major"
        )

        user = service.get_or_create_user(user_create)

        assert user.id is not None
        assert user.username == "brandnewuser"
        assert user.school == "Brand New University"
        assert user.major == "Brand New Major"

    def test_update_user(self, db_session: Session, sample_user: User):
        """Test updating a user."""
        service = UserService(db_session)
        assert sample_user.id is not None
        user_update = UserUpdate(
            interests="Updated interests",
            bio="Updated biography",
            major="Updated major"
        )

        updated_user = service.update_user(sample_user.id, user_update)

        assert updated_user is not None
        assert updated_user.id == sample_user.id
        assert updated_user.username == sample_user.username  # Unchanged
        assert updated_user.interests == "Updated interests"
        assert updated_user.bio == "Updated biography"
        assert updated_user.major == "Updated major"

    def test_update_user_username_conflict(self, db_session: Session, sample_user: User, sample_users: list[User]):
        """Test updating username to one that already exists raises error."""
        service = UserService(db_session)
        another_user = sample_users[1]
        assert sample_user.id is not None

        user_update = UserUpdate(username=another_user.username)

        with pytest.raises(ValueError) as exc_info:
            service.update_user(sample_user.id, user_update)

        assert f"Username '{another_user.username}' already exists" in str(exc_info.value)

    def test_update_user_not_found(self, db_session: Session):
        """Test updating a user that doesn't exist."""
        service = UserService(db_session)
        user_update = UserUpdate(interests="New interests")

        updated_user = service.update_user(9999, user_update)

        assert updated_user is None

    def test_delete_user(self, db_session: Session, sample_user: User):
        """Test deleting a user."""
        service = UserService(db_session)
        assert sample_user.id is not None

        success = service.delete_user(sample_user.id)

        assert success is True

        # Verify user is gone
        user = service.get_user(sample_user.id)
        assert user is None

    def test_delete_user_not_found(self, db_session: Session):
        """Test deleting a user that doesn't exist."""
        service = UserService(db_session)

        success = service.delete_user(9999)

        assert success is False

    def test_user_exists(self, db_session: Session, sample_user: User):
        """Test checking if user exists."""
        service = UserService(db_session)
        assert sample_user.id is not None

        exists = service.user_exists(sample_user.id)

        assert exists is True

    def test_user_exists_false(self, db_session: Session):
        """Test checking if user exists when it doesn't."""
        service = UserService(db_session)

        exists = service.user_exists(9999)

        assert exists is False

    def test_username_exists(self, db_session: Session, sample_user: User):
        """Test checking if username exists."""
        service = UserService(db_session)

        exists = service.username_exists(sample_user.username)

        assert exists is True

    def test_username_exists_false(self, db_session: Session):
        """Test checking if username exists when it doesn't."""
        service = UserService(db_session)

        exists = service.username_exists("nonexistentuser")

        assert exists is False
