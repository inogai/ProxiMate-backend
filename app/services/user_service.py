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

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get a user by username."""
        return self.repository.get_by_username(username)

    def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get multiple users with pagination."""
        return self.repository.get_multi(skip=skip, limit=limit, order_by="-created_at")

    def create_user(self, user_create: UserCreate) -> User:
        """Create a new user."""
        # Check if username already exists
        if self.repository.exists_by_username(user_create.username):
            raise ValueError(f"Username '{user_create.username}' already exists")

        return self.repository.create(obj_in=user_create)

    def get_or_create_user(self, user_create: UserCreate) -> User:
        """Get existing user or create new one."""
        return self.repository.get_by_username_or_create(obj_in=user_create)

    def update_user(self, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """Update a user."""
        user = self.repository.get(user_id)
        if not user:
            return None

        # If updating username, check if it's already taken
        if user_update.username and user_update.username != user.username:
            if self.repository.exists_by_username(user_update.username):
                raise ValueError(f"Username '{user_update.username}' already exists")

        return self.repository.update(db_obj=user, obj_in=user_update)

    def delete_user(self, user_id: int) -> bool:
        """Delete a user."""
        user = self.repository.delete(id=user_id)
        return user is not None

    def user_exists(self, user_id: int) -> bool:
        """Check if a user exists."""
        return self.repository.exists(id=user_id)

    def username_exists(self, username: str) -> bool:
        """Check if a username exists."""
        return self.repository.exists_by_username(username)
