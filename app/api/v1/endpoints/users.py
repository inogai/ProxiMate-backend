"""User API endpoints."""

import os
from typing import List
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, Request, UploadFile, File
from sqlmodel import Session

from app.database import get_session
from app.models.user import UserCreate, UserUpdate, UserRead
from app.services.user_service import UserService
from app.config import settings

router = APIRouter(prefix="/users", tags=["users"])


def get_user_service(session: Session = Depends(get_session)) -> UserService:
    """Dependency to get user service."""
    return UserService(session)


def make_avatar_full_url(request: Request, avatar_url: str | None) -> str | None:
    """Convert relative avatar URLs to full URLs with host."""
    if not avatar_url or not avatar_url.startswith('/'):
        return avatar_url
    base_url = f"{request.url.scheme}://{request.url.hostname}"
    if request.url.port:
        base_url += f":{request.url.port}"
    return base_url + avatar_url


@router.post("/", response_model=UserRead, status_code=201)
def create_user(
    request: Request,
    user_create: UserCreate, user_service: UserService = Depends(get_user_service)
):
    """Create a new user."""
    try:
        user = user_service.create_user(user_create)
        user.avatar_url = make_avatar_full_url(request, user.avatar_url)
        return UserRead.model_validate(user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[UserRead])
def get_users(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    user_service: UserService = Depends(get_user_service),
):
    """Get multiple users with pagination."""
    users = user_service.get_users(skip=skip, limit=limit)
    for user in users:
        user.avatar_url = make_avatar_full_url(request, user.avatar_url)
    return [UserRead.model_validate(user) for user in users]


@router.get("/username/{username}", response_model=UserRead)
def get_user_by_username(
    request: Request,
    username: str, user_service: UserService = Depends(get_user_service)
):
    """Get a user by username."""
    user = user_service.get_user_by_username(username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.avatar_url = make_avatar_full_url(request, user.avatar_url)
    return UserRead.model_validate(user)


@router.get("/{user_id}", response_model=UserRead)
def get_user(
    request: Request,
    user_id: int, user_service: UserService = Depends(get_user_service)
):
    """Get a user by ID."""
    user = user_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.avatar_url = make_avatar_full_url(request, user.avatar_url)
    return UserRead.model_validate(user)


@router.put("/{user_id}", response_model=UserRead)
def update_user(
    request: Request,
    user_id: int,
    user_update: UserUpdate,
    user_service: UserService = Depends(get_user_service),
):
    """Update a user."""
    try:
        user = user_service.update_user(user_id, user_update)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        user.avatar_url = make_avatar_full_url(request, user.avatar_url)
        return UserRead.model_validate(user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int, user_service: UserService = Depends(get_user_service)):
    """Delete a user."""
    success = user_service.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")


@router.post("/{user_id}/avatar", response_model=UserRead)
def upload_avatar(
    request: Request,
    user_id: int,
    file: UploadFile = File(...),
    user_service: UserService = Depends(get_user_service),
):
    """Upload avatar for a user."""
    # Check if user exists
    user = user_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Validate file type (basic check for images)
    allowed_content_types = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_content_types:
        raise HTTPException(status_code=400, detail="Invalid file type. Only image files are allowed.")

    # Check file size
    file_size = len(file.file.read())
    if file_size > settings.max_file_size:
        raise HTTPException(status_code=413, detail="File too large")
    file.file.seek(0)  # Reset file pointer

    # Create avatar directory if it doesn't exist
    avatar_dir = Path(settings.upload_dir) / "avatars"
    avatar_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique filename
    filename = file.filename or "avatar.png"
    avatar_filename = f"{user_id}_{filename}"
    avatar_path = avatar_dir / avatar_filename

    # Save file
    try:
        with open(avatar_path, "wb") as buffer:
            buffer.write(file.file.read())
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to save avatar file")

    # Update user's avatar URL
    avatar_url = f"/uploads/avatars/{avatar_filename}"
    user_update = UserUpdate(avatar_url=avatar_url)
    try:
        updated_user = user_service.update_user(user_id, user_update)
        updated_user.avatar_url = make_avatar_full_url(request, updated_user.avatar_url)
        return UserRead.model_validate(updated_user)
    except Exception as e:
        # If update fails, try to clean up the file
        if avatar_path.exists():
            os.remove(avatar_path)
        raise HTTPException(status_code=500, detail="Failed to update user avatar")


@router.delete("/{user_id}/avatar", response_model=UserRead)
def remove_avatar(
    request: Request,
    user_id: int,
    user_service: UserService = Depends(get_user_service),
):
    """Remove avatar for a user."""
    # Check if user exists
    user = user_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # If user has an avatar, delete the file
    if user.avatar_url:
        try:
            # Relative path like /uploads/avatars/filename
            avatar_path = Path(settings.upload_dir) / user.avatar_url.lstrip("/")
            if avatar_path.exists():
                os.remove(avatar_path)
        except Exception as e:
            # Log error but continue with removing from DB
            pass

    # Update user's avatar URL to None
    user_update = UserUpdate(avatar_url=None)
    try:
        updated_user = user_service.update_user(user_id, user_update)
        return UserRead.model_validate(updated_user)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to remove user avatar")


@router.post("/get-or-create", response_model=UserRead, status_code=201)
def get_or_create_user(
    user_create: UserCreate, user_service: UserService = Depends(get_user_service)
):
    """Get existing user or create new one."""
    user = user_service.get_or_create_user(user_create)
    return UserRead.model_validate(user)
