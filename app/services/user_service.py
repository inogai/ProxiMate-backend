"""User service layer for business logic."""

from typing import List, Optional

from sqlmodel import Session

from app.models.user import User, UserCreate, UserUpdate
from app.repositories.user_repository import UserRepository


class UserService:
    """Service for user-related business logic."""

    def __init__(self, session: Session):
        self.session = session
        self.repository = UserRepository(session)

    def get_user(self, user_id: int) -> Optional[User]:
        """Get a user by ID."""
        return self.repository.get(user_id)

    def get_user_by_displayname(self, displayname: str) -> Optional[User]:
        """Get a user by displayname."""
        return self.repository.get_by_displayname(displayname)

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get a user by username (deprecated - use get_user_by_displayname)."""
        return self.get_user_by_displayname(username)

    def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get multiple users with pagination."""
        return self.repository.get_multi(skip=skip, limit=limit, order_by="-created_at")

    def create_user(self, user_create: UserCreate) -> User:
        """Create a new user."""
        # No uniqueness check for displayname - it can be duplicated
        return self.repository.create(obj_in=user_create)

    def get_or_create_user(self, user_create: UserCreate) -> User:
        """Get existing user or create new one."""
        return self.repository.get_by_displayname_or_create(obj_in=user_create)

    def update_user(self, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """Update a user."""
        user = self.repository.get(user_id)
        if not user:
            return None

        # No uniqueness check for displayname - it can be duplicated
        return self.repository.update(db_obj=user, obj_in=user_update)

    def delete_user(self, user_id: int) -> bool:
        """Delete a user."""
        user = self.repository.delete(id=user_id)
        return user is not None

    def user_exists(self, user_id: int) -> bool:
        """Check if a user exists."""
        return self.repository.exists(id=user_id)

    def displayname_exists(self, displayname: str) -> bool:
        """Check if a displayname exists."""
        return self.repository.exists_by_displayname(displayname)

    def username_exists(self, username: str) -> bool:
        """Check if a username exists (deprecated - use displayname_exists)."""
        return self.displayname_exists(username)
