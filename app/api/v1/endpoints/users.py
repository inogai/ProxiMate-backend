"""User API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session

from app.database import get_session
from app.models.user import UserCreate, UserUpdate, UserRead
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


def get_user_service(session: Session = Depends(get_session)) -> UserService:
    """Dependency to get user service."""
    return UserService(session)


@router.post("/", response_model=UserRead, status_code=201)
def create_user(
    user_create: UserCreate, user_service: UserService = Depends(get_user_service)
):
    """Create a new user."""
    try:
        user = user_service.create_user(user_create)
        return UserRead.model_validate(user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[UserRead])
def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    user_service: UserService = Depends(get_user_service),
):
    """Get multiple users with pagination."""
    users = user_service.get_users(skip=skip, limit=limit)
    return [UserRead.model_validate(user) for user in users]


@router.get("/username/{username}", response_model=UserRead)
def get_user_by_username(
    username: str, user_service: UserService = Depends(get_user_service)
):
    """Get a user by username."""
    user = user_service.get_user_by_username(username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserRead.model_validate(user)


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, user_service: UserService = Depends(get_user_service)):
    """Get a user by ID."""
    user = user_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserRead.model_validate(user)


@router.put("/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    user_service: UserService = Depends(get_user_service),
):
    """Update a user."""
    try:
        user = user_service.update_user(user_id, user_update)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return UserRead.model_validate(user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int, user_service: UserService = Depends(get_user_service)):
    """Delete a user."""
    success = user_service.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")


@router.post("/get-or-create", response_model=UserRead, status_code=201)
def get_or_create_user(
    user_create: UserCreate, user_service: UserService = Depends(get_user_service)
):
    """Get existing user or create new one."""
    user = user_service.get_or_create_user(user_create)
    return UserRead.model_validate(user)
