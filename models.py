import math
import uuid
from datetime import datetime, timezone
from typing import Annotated, Optional
from datetime import datetime

from sqlmodel import Field, Session, SQLModel, create_engine
from pydantic import field_validator


class UserBase(SQLModel):
    username: Annotated[str, Field(index=True, unique=True)]
    school: Annotated[str, Field(default="")]
    major: Annotated[str, Field(default="")]
    interests: Annotated[str, Field(default="")]
    bio: Annotated[str, Field(default="")]
    avatar_url: Annotated[Optional[str], Field(default=None)] = None


def get_utc_now() -> datetime:
    """Get current UTC timestamp"""
    return datetime.now(timezone.utc)


def ensure_utc(dt: datetime) -> datetime:
    """Ensure datetime is in UTC"""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]

    @property
    def created_at_utc(self) -> datetime:
        """Get created_at as UTC datetime with timezone info"""
        return ensure_utc(self.created_at)


class UserCreate(UserBase):
    pass


class UserUpdate(SQLModel):
    username: Optional[str] = None
    school: Optional[str] = None
    major: Optional[str] = None
    interests: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None


class UserRead(UserBase):
    id: int
    created_at: str

    @field_validator("created_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v


class LocationBase(SQLModel):
    latitude: float
    longitude: float


class Location(LocationBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: Annotated[int, Field(foreign_key="user.id")]
    timestamp: Annotated[datetime, Field(default_factory=get_utc_now)]


class LocationCreate(LocationBase):
    user_id: int


class LocationRead(LocationBase):
    id: int
    user_id: int
    timestamp: datetime


class UserReadWithDistance(UserRead):
    distance_km: Optional[float] = None


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points
    on the earth (specified in decimal degrees)
    """
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.asin(math.sqrt(a))

    # Radius of earth in kilometers
    r = 6371
    return c * r


# Database setup
DATABASE_URL = "sqlite:///proximate.db"
engine = create_engine(DATABASE_URL)


def create_db_and_tables(engine=None):
    """Create database tables on the given engine or the default engine.
    If engine is None, use the module-level engine created from DATABASE_URL.
    """
    db_engine = engine if engine is not None else globals().get("engine")
    SQLModel.metadata.create_all(db_engine)


# New models for social dining features


class ActivityBase(SQLModel):
    name: str
    description: str


class Activity(ActivityBase, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]

    @property
    def created_at_utc(self) -> datetime:
        """Get created_at as UTC datetime with timezone info"""
        return ensure_utc(self.created_at)


class ActivityCreate(ActivityBase):
    pass


class ActivityRead(ActivityBase):
    id: str
    created_at: str

    @field_validator("created_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v


class InvitationBase(SQLModel):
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
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]

    @property
    def created_at_utc(self) -> datetime:
        """Get created_at as UTC datetime with timezone info"""
        return ensure_utc(self.created_at)


class InvitationCreate(InvitationBase):
    pass


class InvitationRead(InvitationBase):
    id: str
    created_at: str

    @field_validator("created_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v


class ChatRoomBase(SQLModel):
    user1_id: int
    user2_id: int
    restaurant: str


class ChatRoom(ChatRoomBase, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]

    @property
    def created_at_utc(self) -> datetime:
        """Get created_at as UTC datetime with timezone info"""
        return ensure_utc(self.created_at)


class ChatRoomRead(ChatRoomBase):
    id: str
    created_at: str

    @field_validator("created_at", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v


class ChatMessageBase(SQLModel):
    chat_room_id: str
    sender_id: int
    text: str
    is_mine: Annotated[bool, Field(default=False)]
    invitation_id: Optional[str] = None


class ChatMessage(ChatMessageBase, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    timestamp: Annotated[datetime, Field(default_factory=get_utc_now)]

    @property
    def timestamp_utc(self) -> datetime:
        """Get timestamp as UTC datetime with timezone info"""
        return ensure_utc(self.timestamp)


class ChatMessageCreate(ChatMessageBase):
    pass


class ChatMessageRead(ChatMessageBase):
    id: str
    timestamp: str

    @field_validator("timestamp", mode="before")
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return ensure_utc(v).isoformat()
        return v


def get_session():
    with Session(engine) as session:
        yield session
