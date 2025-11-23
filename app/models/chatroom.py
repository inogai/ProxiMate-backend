"""ChatRoom and ChatMessage-related models."""

from datetime import datetime
from typing import Annotated, Optional
import uuid

from pydantic import field_validator
from sqlmodel import Field

from .base import BaseModel, get_utc_now, ensure_utc


class ChatRoomBase(BaseModel):
    """Base chat room model with common fields."""

    user1_id: int
    user2_id: int
    restaurant: str
    is_closed: Annotated[bool, Field(default=False)]


class ChatRoom(ChatRoomBase, table=True):
    """ChatRoom database model."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]


class ChatRoomCreate(ChatRoomBase):
    """Schema for creating a new chat room."""

    pass


class ChatRoomRead(ChatRoomBase):
    """Schema for reading chat room data."""

    id: str
    created_at: str

    @field_validator("created_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v


class ChatMessageBase(BaseModel):
    """Base chat message model with common fields."""

    chat_room_id: str
    sender_id: int
    text: str
    is_mine: Annotated[bool, Field(default=False)]
    message_type: Annotated[
        str, Field(default="text")
    ]  # "text", "invitation", "system", "invitation_response"
    invitation_id: Optional[str] = None  # Reference to invitation
    invitation_data: Optional[str] = (
        None  # JSON string for invitation card data (legacy)
    )


class ChatMessage(ChatMessageBase, table=True):
    """ChatMessage database model."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    timestamp: Annotated[datetime, Field(default_factory=get_utc_now)]

    @property
    def timestamp_utc(self) -> datetime:
        """Get timestamp as UTC datetime with timezone info."""
        return ensure_utc(self.timestamp)


class ChatMessageCreate(ChatMessageBase):
    """Schema for creating a new chat message."""

    pass


class ChatMessageRead(ChatMessageBase):
    """Schema for reading chat message data."""

    id: str
    timestamp: str

    @field_validator("timestamp", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v
