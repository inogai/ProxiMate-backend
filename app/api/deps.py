"""API dependencies."""

from sqlmodel import Session

from app.database import get_session


def get_db_session():
    """Get database session dependency."""
    return get_session()
