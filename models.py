from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class UserBase(BaseModel):
    username: str
    email: str


class UserCreate(UserBase):
    pass


class User(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class LocationBase(BaseModel):
    latitude: float
    longitude: float


class LocationCreate(LocationBase):
    user_id: int


class Location(LocationBase):
    id: int
    user_id: int
    timestamp: datetime

    class Config:
        from_attributes = True
