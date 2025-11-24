"""Connection-related models."""

from datetime import datetime
from typing import Annotated, TypedDict
import uuid

from pydantic import field_validator
from sqlmodel import Field

from .base import BaseModel, get_utc_now, ensure_utc


class ConnectionBase(BaseModel):
    """Base connection model with common fields."""

    user1_id: int
    user2_id: int
    invitation_id: str  # Reference to the invitation that created this connection
    status: str = "accepted"  # pending, accepted, declined


class Connection(ConnectionBase, table=True):
    """Connection database model."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]


class ConnectionCreate(ConnectionBase):
    """Schema for creating a new connection."""

    pass


class ConnectionRead(ConnectionBase):
    """Schema for reading connection data."""

    id: str
    created_at: str

    @field_validator("created_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v


class TwoHopConnection(TypedDict):
    """TypedDict for 2-hop connection results."""
    two_hop_user_id: int
    one_hop_user_id: int