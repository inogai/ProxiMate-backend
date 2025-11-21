from sqlmodel import SQLModel, Field, Session, create_engine
from typing import Annotated
from datetime import datetime, timezone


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
    username: Annotated[str | None, Field(default=None)] = None
    school: Annotated[str | None, Field(default=None)] = None
    major: Annotated[str | None, Field(default=None)] = None
    interests: Annotated[str | None, Field(default=None)] = None
    bio: Annotated[str | None, Field(default=None)] = None
    avatar_url: Annotated[str | None, Field(default=None)] = None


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


# Database setup
DATABASE_URL = "sqlite:///proximate.db"
engine = create_engine(DATABASE_URL)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
