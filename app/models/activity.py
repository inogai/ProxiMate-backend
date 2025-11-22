"""Activity-related models."""
from datetime import datetime
from typing import Annotated
import uuid

from pydantic import field_validator
from sqlmodel import Field

from .base import BaseModel, get_utc_now, ensure_utc


class ActivityBase(BaseModel):
    """Base activity model with common fields."""
    name: str
    description: str


class Activity(ActivityBase, table=True):
    """Activity database model."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]


class ActivityCreate(ActivityBase):
    """Schema for creating a new activity."""
    pass


class ActivityRead(ActivityBase):
    """Schema for reading activity data."""
    id: str
    created_at: str

    @field_validator("created_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v
