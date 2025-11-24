"""Models package - imports all model classes for easy access."""

# Base utilities
from .base import BaseModel, get_utc_now, ensure_utc, haversine_distance

# User models
from .user import User, UserBase, UserCreate, UserRead, UserUpdate

# Location models
from .location import (
    Location,
    LocationBase,
    LocationCreate,
    LocationRead,
    LocationUpdate,
)

# Combined models
from .combined import UserReadWithDistance

# Connection models
from .connection import Connection, ConnectionBase, ConnectionCreate, ConnectionRead

# Chatroom models
from .chatroom import ChatRoom, ChatRoomBase, ChatRoomCreate, ChatRoomRead

# InvitationMessage models
from .invitation_message import InvitationMessage, InvitationMessageBase, InvitationMessageCreate

# Activity models
from .activity import Activity, ActivityBase, ActivityCreate, ActivityRead

# Invitation models
from .invitation_message import (
    InvitationMessage,
    InvitationMessageBase,
    InvitationMessageCreate,
    InvitationMessageRead,
)

# ChatRoom models
from .chatroom import (
    ChatRoom,
    ChatRoomBase,
    ChatRoomRead,
    ChatMessage,
    ChatMessageBase,
    ChatMessageCreate,
    ChatMessageRead,
)

# Export all models
__all__ = [
    # Base utilities
    "BaseModel",
    "get_utc_now",
    "ensure_utc",
    "haversine_distance",
    # User models
    "User",
    "UserBase",
    "UserCreate",
    "UserRead",
    "UserUpdate",
    # Location models
    "Location",
    "LocationBase",
    "LocationCreate",
    "LocationRead",
    "LocationUpdate",
    # Combined models
    "UserReadWithDistance",
    # Activity models
    "Activity",
    "ActivityBase",
    "ActivityCreate",
    "ActivityRead",
    # Invitation models
    "InvitationMessage",
    "InvitationMessageBase",
    "InvitationMessageCreate",
    "InvitationMessageRead",
    # ChatRoom models
    "ChatRoom",
    "ChatRoomBase",
    "ChatRoomRead",
    "ChatMessage",
    "ChatMessageBase",
    "ChatMessageCreate",
    "ChatMessageRead",
]
