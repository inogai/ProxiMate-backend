"""Tests for user repository."""

import pytest
from sqlmodel import Session

from app.models.user import User, UserCreate, UserUpdate
from app.repositories.user_repository import UserRepository


class TestUserRepository:
    """Test cases for UserRepository."""

    def test_create_user(self, db_session: Session):
        """Test creating a new user."""
        repo = UserRepository(db_session)
        user_create = UserCreate(
            displayname="testuser",
            school="Test University",
            major="Computer Science",
            interests="",
            bio=""
        )

        user = repo.create(obj_in=user_create)

        assert user.id is not None
        assert user.displayname == "testuser"
        assert user.school == "Test University"
        assert user.major == "Computer Science"
        assert user.interests == ""  # default value
        assert user.bio == ""  # default value

    def test_get_user_by_id(self, db_session: Session, sample_user: User):
        """Test getting a user by ID."""
        repo = UserRepository(db_session)

        assert sample_user.id is not None
        user = repo.get(sample_user.id)

        assert user is not None
        assert user.id == sample_user.id
        assert user.displayname == sample_user.displayname

    def test_get_user_by_username(self, db_session: Session, sample_user: User):
        """Test getting a user by username."""
        repo = UserRepository(db_session)

        user = repo.get_by_username(sample_user.displayname)

        assert user is not None
        assert user.id == sample_user.id
        assert user.displayname == sample_user.displayname

    def test_get_user_by_username_not_found(self, db_session: Session):
        """Test getting a user by username when it doesn't exist."""
        repo = UserRepository(db_session)

        user = repo.get_by_username("nonexistent")

        assert user is None

    def test_exists_by_username_true(self, db_session: Session, sample_user: User):
        """Test checking if username exists when it does."""
        repo = UserRepository(db_session)

        exists = repo.exists_by_username(sample_user.displayname)

        assert exists is True

    def test_exists_by_username_false(self, db_session: Session):
        """Test checking if username exists when it doesn't."""
        repo = UserRepository(db_session)

        exists = repo.exists_by_username("nonexistent")

        assert exists is False

    def test_get_by_username_or_create_existing(self, db_session: Session, sample_user: User):
        """Test get_or_create with existing user."""
        repo = UserRepository(db_session)
        user_create = UserCreate(
            displayname=sample_user.displayname,
            school="New School",
            major="New Major",
            interests="",
            bio=""
        )

        user = repo.get_by_username_or_create(obj_in=user_create)

        assert user.id == sample_user.id
        assert user.displayname == sample_user.displayname
        # Should return existing user, not create a new one

    def test_get_by_username_or_create_new(self, db_session: Session):
        """Test get_or_create with new user."""
        repo = UserRepository(db_session)
        user_create = UserCreate(
            displayname="newuser",
            school="New School",
            major="New Major",
            interests="",
            bio=""
        )

        user = repo.get_by_username_or_create(obj_in=user_create)

        assert user.id is not None
        assert user.displayname == "newuser"
        assert user.school == "New School"
        assert user.major == "New Major"

    def test_get_multi_users(self, db_session: Session, sample_users: list[User]):
        """Test getting multiple users with pagination."""
        repo = UserRepository(db_session)

        users = repo.get_multi(skip=0, limit=10)

        assert len(users) == len(sample_users)
        # Users should be ordered by created_at descending by default

    def test_get_multi_with_pagination(self, db_session: Session, sample_users: list[User]):
        """Test pagination for getting multiple users."""
        repo = UserRepository(db_session)

        users = repo.get_multi(skip=1, limit=2)

        assert len(users) == 2

    def test_update_user(self, db_session: Session, sample_user: User):
        """Test updating a user."""
        repo = UserRepository(db_session)
        update_data = UserUpdate(
            interests="Updated interests",
            bio="Updated bio"
        )

        updated_user = repo.update(db_obj=sample_user, obj_in=update_data)

        assert updated_user.id == sample_user.id
        assert updated_user.interests == "Updated interests"
        assert updated_user.bio == "Updated bio"
        # Other fields should remain unchanged
        assert updated_user.displayname == sample_user.displayname

    def test_delete_user(self, db_session: Session, sample_user: User):
        """Test deleting a user."""
        repo = UserRepository(db_session)

        deleted_user = repo.delete(id=sample_user.id)

        assert deleted_user is not None
        assert deleted_user.id == sample_user.id

        # Verify user is gone
        user = repo.get(sample_user.id)
        assert user is None

    def test_delete_user_not_found(self, db_session: Session):
        """Test deleting a user that doesn't exist."""
        repo = UserRepository(db_session)

        deleted_user = repo.delete(id=9999)

        assert deleted_user is None

    def test_count_users(self, db_session: Session, sample_users: list[User]):
        """Test counting users."""
        repo = UserRepository(db_session)

        count = repo.count()

        assert count == len(sample_users)

    def test_exists_user(self, db_session: Session, sample_user: User):
        """Test checking if user exists."""
        repo = UserRepository(db_session)

        exists = repo.exists(id=sample_user.id)

        assert exists is True

    def test_exists_user_false(self, db_session: Session):
        """Test checking if user exists when it doesn't."""
        repo = UserRepository(db_session)

        exists = repo.exists(id=9999)

        assert exists is False
