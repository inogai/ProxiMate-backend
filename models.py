from sqlmodel import SQLModel, Field, Session, create_engine
from typing import Annotated
from datetime import datetime, timezone
import math


class UserBase(SQLModel):
    username: Annotated[str, Field(index=True, unique=True)]
    school: Annotated[str, Field(default="")]
    major: Annotated[str, Field(default="")]
    interests: Annotated[str, Field(default="")]
    bio: Annotated[str, Field(default="")]
    avatar_url: Annotated[str | None, Field(default=None)] = None


def get_utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(UserBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: Annotated[datetime, Field(default_factory=get_utc_now)]


class UserCreate(UserBase):
    pass


class UserUpdate(SQLModel):
    username: str | None = None
    school: str | None = None
    major: str | None = None
    interests: str | None = None
    bio: str | None = None
    avatar_url: str | None = None

    model_config = {"extra": "forbid"}


class UserRead(UserBase):
    id: int
    created_at: datetime


class LocationBase(SQLModel):
    latitude: float
    longitude: float


class Location(LocationBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: Annotated[int, Field(foreign_key="user.id")]
    timestamp: Annotated[datetime, Field(default_factory=get_utc_now)]


class LocationCreate(LocationBase):
    user_id: int


class LocationRead(LocationBase):
    id: int
    user_id: int
    timestamp: datetime


class UserReadWithDistance(UserRead):
    distance_km: float | None = None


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


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
