"""Location-related models."""
from datetime import datetime
from typing import Annotated, Optional, TYPE_CHECKING

from sqlmodel import Field

from .base import BaseModel, get_utc_now

if TYPE_CHECKING:
    pass


class LocationBase(BaseModel):
    """Base location model with common fields."""
    latitude: float
    longitude: float


class Location(LocationBase, table=True):
    """Location database model."""
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: Annotated[int, Field(foreign_key="user.id")]
    timestamp: Annotated[datetime, Field(default_factory=get_utc_now)]


class LocationCreate(LocationBase):
    """Schema for creating a new location."""
    user_id: int


class LocationRead(LocationBase):
    """Schema for reading location data."""
    id: int
    user_id: int
    timestamp: datetime
