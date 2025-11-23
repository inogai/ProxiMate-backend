"""User repository implementation."""

from typing import Optional

from sqlmodel import Session, select

from app.models.user import User, UserCreate, UserUpdate
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User, UserCreate, UserUpdate]):
    """Repository for user operations."""

    def __init__(self, session: Session):
        super().__init__(User, session)

    def get_by_displayname(self, displayname: str) -> Optional[User]:
        """Get a user by displayname."""
        statement = select(User).where(User.displayname == displayname)
        result = self.session.exec(statement).first()
        return result

    def get_by_displayname_or_create(self, *, obj_in: UserCreate) -> User:
        """Get user by displayname or create if doesn't exist."""
        user = self.get_by_displayname(obj_in.displayname)
        if not user:
            user = self.create(obj_in=obj_in)
        return user

    def exists_by_displayname(self, displayname: str) -> bool:
        """Check if a user exists by displayname."""
        statement = select(User).where(User.displayname == displayname)
        result = self.session.exec(statement).first()
        return result is not None

    # Keep old methods for backward compatibility during transition
    def get_by_username(self, username: str) -> Optional[User]:
        """Get a user by username (deprecated - use get_by_displayname)."""
        return self.get_by_displayname(username)

    def get_by_username_or_create(self, *, obj_in: UserCreate) -> User:
        """Get user by username or create (deprecated - use get_by_displayname_or_create)."""
        return self.get_by_displayname_or_create(obj_in=obj_in)

    def exists_by_username(self, username: str) -> bool:
        """Check if a user exists by username (deprecated - use exists_by_displayname)."""
        return self.exists_by_displayname(username)
