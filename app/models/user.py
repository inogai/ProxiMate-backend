"""User-related models."""
from datetime import datetime
from typing import Annotated, Optional

from pydantic import field_validator
from sqlmodel import Field

from .base import BaseModel, get_utc_now, ensure_utc


class UserBase(BaseModel):
    """Base user model with common fields."""
    username: Annotated[str, Field(index=True, unique=True)]
    school: Annotated[str, Field(default="")]
    major: Annotated[str, Field(default="")]
    interests: Annotated[str, Field(default="")]
    bio: Annotated[str, Field(default="")]
    avatar_url: Annotated[Optional[str], Field(default=None)] = None


class User(UserBase, table=True):
    """User database model."""
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]


class UserCreate(UserBase):
    """Schema for creating a new user."""
    pass


class UserUpdate(BaseModel):
    """Schema for updating user information."""
    username: Optional[str] = None
    school: Optional[str] = None
    major: Optional[str] = None
    interests: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None


class UserRead(UserBase):
    """Schema for reading user data."""
    id: int
    created_at: str

    @field_validator("created_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v
