"""User repository implementation."""

from typing import Optional

from sqlmodel import Session, select

from app.models.user import User, UserCreate, UserUpdate
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User, UserCreate, UserUpdate]):
    """Repository for user operations."""

    def __init__(self, session: Session):
        super().__init__(User, session)

    def get_by_username(self, username: str) -> Optional[User]:
        """Get a user by username."""
        statement = select(User).where(User.username == username)
        result = self.session.exec(statement).first()
        return result

    def get_by_username_or_create(self, *, obj_in: UserCreate) -> User:
        """Get user by username or create if doesn't exist."""
        user = self.get_by_username(obj_in.username)
        if not user:
            user = self.create(obj_in=obj_in)
        return user

    def exists_by_username(self, username: str) -> bool:
        """Check if a user exists by username."""
        statement = select(User).where(User.username == username)
        result = self.session.exec(statement).first()
        return result is not None
