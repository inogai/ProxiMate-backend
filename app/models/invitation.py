"""Invitation-related models."""
from datetime import datetime
from typing import Annotated
import uuid

from pydantic import field_validator
from sqlmodel import Field

from .base import BaseModel, get_utc_now, ensure_utc


class InvitationBase(BaseModel):
    """Base invitation model with common fields."""
    sender_id: int
    receiver_id: int
    activity_id: str
    restaurant: str
    status: Annotated[str, Field(default="pending")]  # pending, accepted, declined
    ice_breakers: Annotated[str, Field(default="[]")]  # Store as JSON string
    sent_by_me: Annotated[bool, Field(default=False)]
    name_card_collected: Annotated[bool, Field(default=False)]
    chat_opened: Annotated[bool, Field(default=False)]


class Invitation(InvitationBase, table=True):
    """Invitation database model."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]


class InvitationCreate(InvitationBase):
    """Schema for creating a new invitation."""
    pass


class InvitationRead(InvitationBase):
    """Schema for reading invitation data."""
    id: str
    created_at: str

    @field_validator("created_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v
