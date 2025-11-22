from typing import Annotated
from fastapi import Depends
from sqlmodel import Session
from .database import get_session
from .models.user import User


# Database session dependency
DatabaseSession = Annotated[Session, Depends(get_session)]


def get_current_user(
    session: DatabaseSession,
    user_id: int
) -> User:
    """Get current user from session"""
    # This will be implemented when we add authentication
    # For now, raise an exception to indicate this is not implemented
    raise NotImplementedError("Authentication not implemented yet")
