"""Combined models that avoid circular imports."""
from typing import Optional

from pydantic import field_validator
from sqlmodel import SQLModel

from .base import ensure_utc


class UserReadWithDistance(SQLModel):
    """Schema for reading user data with distance information."""
    id: int
    displayname: str
    school: str
    major: str
    interests: str
    bio: str
    avatar_url: Optional[str] = None
    created_at: str
    distance_km: Optional[float] = None

    @field_validator("created_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if hasattr(v, 'isoformat'):
            return ensure_utc(v).isoformat()
        return v
