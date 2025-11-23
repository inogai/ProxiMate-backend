"""Invitation message model for structured invitation-related messages."""

from datetime import datetime
from typing import Annotated, Optional
import uuid

from pydantic import field_validator
from sqlmodel import Field

from .base import BaseModel, get_utc_now, ensure_utc


class InvitationMessageBase(BaseModel):
    """Base invitation message model with structured invitation data."""

    invitation_id: str
    activity_id: str
    restaurant: str
    status: Annotated[str, Field(default="pending")]  # pending, accepted, declined
    ice_breakers: Annotated[str, Field(default="[]")]  # Store as JSON string
    name_card_collected: Annotated[bool, Field(default=False)]
    response_deadline: Optional[datetime] = None


class InvitationMessage(InvitationMessageBase, table=True):
    """InvitationMessage database model."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]
    updated_at: Annotated[datetime, Field(default_factory=get_utc_now)]


class InvitationMessageCreate(InvitationMessageBase):
    """Schema for creating a new invitation message."""

    pass


class InvitationMessageRead(InvitationMessageBase):
    """Schema for reading invitation message data."""

    id: str
    created_at: str
    updated_at: str

    @field_validator("created_at", "updated_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v


class InvitationMessageUpdate(BaseModel):
    """Schema for updating an invitation message."""

    status: Optional[str] = None
    name_card_collected: Optional[bool] = None
    response_deadline: Optional[datetime] = None
    ice_breakers: Optional[str] = None
