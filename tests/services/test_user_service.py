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
        assert user.displayname == sample_user.displayname

    def test_get_user_not_found(self, db_session: Session):
        """Test getting a user that doesn't exist."""
        service = UserService(db_session)

        user = service.get_user(9999)

        assert user is None

    def test_get_user_by_username(self, db_session: Session, sample_user: User):
        """Test getting a user by username."""
        service = UserService(db_session)

        user = service.get_user_by_username(sample_user.displayname)

        assert user is not None
        assert user.id == sample_user.id
        assert user.displayname == sample_user.displayname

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
            displayname="newuser",
            school="New University",
            major="New Major",
            interests="New interests",
            bio="New bio"
        )

        user = service.create_user(user_create)

        assert user.id is not None
        assert user.displayname == "newuser"
        assert user.school == "New University"
        assert user.major == "New Major"
        assert user.interests == "New interests"
        assert user.bio == "New bio"

    def test_create_user_duplicate_displayname(self, db_session: Session, sample_user: User):
        """Test creating a user with duplicate displayname (should work since uniqueness removed)."""
        service = UserService(db_session)
        user_create = UserCreate(
            displayname=sample_user.displayname,  # Duplicate displayname
            school="Different School",
            major="Different Major",
            interests="",
            bio=""
        )

        # Should not raise an error since uniqueness is removed
        user = service.create_user(user_create)
        assert user.id is not None
        assert user.displayname == sample_user.displayname
        assert user.school == "Different School"
        assert user.major == "Different Major"

    def test_get_or_create_user_existing(self, db_session: Session, sample_user: User):
        """Test get_or_create with existing user."""
        service = UserService(db_session)
        user_create = UserCreate(
            displayname=sample_user.displayname,  # Existing displayname
            school="Different School",
            major="Different Major",
            interests="",
            bio=""
        )

        user = service.get_or_create_user(user_create)

        assert user.id == sample_user.id
        assert user.displayname == sample_user.displayname
        assert user.school == sample_user.school  # Original values should be preserved

    def test_get_or_create_user_new(self, db_session: Session):
        """Test get_or_create with new user."""
        service = UserService(db_session)
        user_create = UserCreate(
            displayname="brandnewuser",
            school="Brand New University",
            major="Brand New Major",
            interests="",
            bio=""
        )

        user = service.get_or_create_user(user_create)

        assert user.id is not None
        assert user.displayname == "brandnewuser"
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
        assert updated_user.displayname == sample_user.displayname  # Unchanged
        assert updated_user.interests == "Updated interests"
        assert updated_user.bio == "Updated biography"
        assert updated_user.major == "Updated major"

    def test_update_user_displayname_no_conflict(self, db_session: Session, sample_user: User, sample_users: list[User]):
        """Test updating displayname to one that already exists (should work since uniqueness removed)."""
        service = UserService(db_session)
        another_user = sample_users[1]
        assert sample_user.id is not None

        user_update = UserUpdate(displayname=another_user.displayname)

        # Should not raise an error since uniqueness is removed
        updated_user = service.update_user(sample_user.id, user_update)
        assert updated_user is not None
        assert updated_user.displayname == another_user.displayname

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

        exists = service.username_exists(sample_user.displayname)

        assert exists is True

    def test_username_exists_false(self, db_session: Session):
        """Test checking if username exists when it doesn't."""
        service = UserService(db_session)

        exists = service.username_exists("nonexistentuser")

        assert exists is False
