from fastapi import FastAPI, HTTPException, Depends, Query, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from typing import Annotated, Sequence, Optional
import os
import uuid
import sys
import json
from datetime import datetime, timezone
from PIL import Image
from loguru import logger

from models import (
    User,
    UserCreate,
    UserUpdate,
    UserRead,
    UserReadWithDistance,
    Location,
    LocationBase,
    LocationCreate,
    LocationRead,
    Activity,
    ActivityCreate,
    ActivityRead,
    Invitation,
    InvitationCreate,
    InvitationRead,
    ChatRoom,
    ChatRoomBase,
    ChatRoomRead,
    ChatMessage,
    ChatMessageCreate,
    ChatMessageRead,
    create_db_and_tables,
    get_session,
    haversine_distance,
    get_utc_now,
    ensure_utc,
)
from sqlmodel import Session, select, desc, Field, SQLModel
from urllib.parse import urlparse

# Configure loguru logging
logger.remove()  # Remove default handler
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO",
)
logger.add(
    "logs/proximate_backend.log",
    rotation="10 MB",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level="INFO",
)
logger.add(
    "logs/proximate_backend_errors.log",
    rotation="10 MB",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level="ERROR",
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Ensure the DB and tables are created when starting the app
    create_db_and_tables()
    yield


class UTCJSONEncoder(json.JSONEncoder):
    """Custom JSON encoder to ensure UTC timestamps"""

    def default(self, o):
        if isinstance(o, datetime):
            if o.tzinfo is None:
                # Assume naive datetime is UTC
                o = o.replace(tzinfo=timezone.utc)
            else:
                # Convert to UTC
                o = o.astimezone(timezone.utc)
            return o.isoformat()
        return super().default(o)


app = FastAPI(
    title="ProxiMate Backend",
    description="Backend API for ProxiMate application",
    version="1.0.0",
    lifespan=lifespan,
    default_response_class=JSONResponse,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


# Global exception handler for detailed error logging
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(
        f"Unhandled exception in {request.method} {request.url}: {str(exc)}"
    )
    logger.error(f"Request headers: {dict(request.headers)}")

    # Try to get request body if available
    try:
        if hasattr(request, "_body") and request._body:
            logger.error(
                f"Request body: {request._body.decode('utf-8', errors='replace')}"
            )
    except Exception:
        pass

    # Return a proper JSON response
    from fastapi.responses import JSONResponse

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


def add_host_to_url(url: Optional[str], base_url: str) -> Optional[str]:
    """Add host to URL if it doesn't have one"""
    if not url:
        return None

    parsed = urlparse(url)
    if parsed.scheme:  # URL already has scheme (http/https)
        return url

    # URL is relative, add host
    return f"{base_url}{url}"


def serialize_with_utc(obj):
    """Serialize object with UTC timestamps"""
    if hasattr(obj, "model_dump"):
        data = obj.model_dump()
    elif hasattr(obj, "__dict__"):
        data = obj.__dict__
    else:
        return obj

    # Convert datetime fields to UTC ISO strings
    for key, value in data.items():
        if isinstance(value, datetime):
            if value.tzinfo is None:
                # Assume naive datetime is UTC
                value = value.replace(tzinfo=timezone.utc)
            else:
                # Convert to UTC
                value = value.astimezone(timezone.utc)
            data[key] = value.isoformat()

    return data


@app.get("/")
async def root():
    return {"message": "ProxiMate Backend API is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/users/", response_model=UserRead)
async def create_user(
    user: UserCreate,
    session: Annotated[Session, Depends(get_session)],
):
    start_time = datetime.now()
    logger.info(
        f"Creating user: username={user.username}, school={user.school}, major={user.major}"
    )

    try:
        # Check if user already exists
        existing_user = session.exec(
            select(User).where(User.username == user.username)
        ).first()
        if existing_user:
            logger.error(f"User already exists: username={user.username}")
            raise HTTPException(status_code=400, detail="Username already exists")

        db_user = User.model_validate(user)
        session.add(db_user)
        session.commit()
        session.refresh(db_user)

        duration = (datetime.now() - start_time).total_seconds()
        logger.info(
            f"User created successfully: id={db_user.id}, username={db_user.username}, duration={duration:.3f}s"
        )

        return db_user

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating user: {str(e)}")
        logger.exception("Exception details:")
        logger.error(f"Request data: {user.model_dump()}")
        raise HTTPException(
            status_code=500, detail="Internal server error while creating user"
        )


@app.get("/users/nearby", response_model=list[UserReadWithDistance])
async def get_nearby_users(
    request: Request,
    session: Annotated[Session, Depends(get_session)],
    latitude: Annotated[float, Query(description="Current latitude", ge=-90, le=90)],
    longitude: Annotated[
        float, Query(description="Current longitude", ge=-180, le=180)
    ],
    radius_km: Annotated[
        float, Query(description="Search radius in kilometers", ge=0.1, le=1000)
    ] = 5.0,
    limit: Annotated[int, Query(description="Maximum results", ge=1, le=100)] = 20,
):
    # Get all users and their latest locations
    users = session.exec(select(User)).all()
    nearby_users = []

    base_url = f"{request.url.scheme}://{request.url.netloc}"

    for user in users:
        # Skip users without valid IDs
        if user.id is None:
            continue

        # Get latest location for this user
        location_statement = (
            select(Location)
            .where(Location.user_id == user.id)
            .order_by(desc(Location.timestamp))
            .limit(1)
        )
        latest_location = session.exec(location_statement).first()

        if latest_location:
            distance = haversine_distance(
                latitude, longitude, latest_location.latitude, latest_location.longitude
            )

            if distance <= radius_km:
                user_with_distance = UserReadWithDistance(
                    id=user.id,
                    username=user.username,
                    school=user.school,
                    major=user.major,
                    interests=user.interests,
                    bio=user.bio,
                    avatar_url=add_host_to_url(user.avatar_url, base_url),
                    created_at=user.created_at,
                    distance_km=round(distance, 2),
                )
                nearby_users.append(user_with_distance)

    # Sort by distance and limit results
    nearby_users.sort(key=lambda x: x.distance_km or float("inf"))

    if not nearby_users:
        raise HTTPException(
            status_code=404, detail=f"No users found within {radius_km}km radius"
        )

    return nearby_users[:limit]


@app.get("/users/", response_model=list[UserRead])
async def get_users(
    request: Request,
    session: Annotated[Session, Depends(get_session)],
    school: Annotated[Optional[str], Query(description="Filter by school name")] = None,
    major: Annotated[
        Optional[str], Query(description="Filter by major/field of study")
    ] = None,
    interests: Annotated[
        Optional[str], Query(description="Filter by interests (partial match)")
    ] = None,
    limit: Annotated[
        int, Query(description="Maximum number of results", ge=1, le=1000)
    ] = 50,
    offset: Annotated[int, Query(description="Pagination offset", ge=0)] = 0,
):
    # Get all users first and filter in memory for simplicity
    statement = select(User)
    all_users = session.exec(statement).all()

    base_url = f"{request.url.scheme}://{request.url.netloc}"
    filtered_users = []
    for user in all_users:
        if school and school.lower() not in user.school.lower():
            continue
        if major and major.lower() not in user.major.lower():
            continue
        if interests and interests.lower() not in user.interests.lower():
            continue

        # Add host to avatar URL if needed
        user.avatar_url = add_host_to_url(user.avatar_url, base_url)
        filtered_users.append(user)

    # Apply pagination
    start_idx = offset
    end_idx = start_idx + limit
    return filtered_users[start_idx:end_idx]


@app.get("/users/{user_id}", response_model=UserRead)
async def get_user(
    user_id: int,
    request: Request,
    session: Annotated[
        Session,
        Depends(get_session),
    ],
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Add host to avatar URL if needed
    base_url = f"{request.url.scheme}://{request.url.netloc}"
    user.avatar_url = add_host_to_url(user.avatar_url, base_url)

    return user


@app.put("/users/{user_id}", response_model=UserRead)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    session: Annotated[Session, Depends(get_session)],
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Get only the fields that were explicitly set in the request
    update_data = user_update.model_dump(exclude_unset=True)

    # Update only the fields that were provided
    for field, value in update_data.items():
        setattr(user, field, value)

    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@app.post("/users/{user_id}/avatar", response_model=dict)
async def upload_avatar(
    user_id: int,
    request: Request,
    session: Annotated[Session, Depends(get_session)],
    file: UploadFile = File(...),
):
    start_time = datetime.now()
    logger.info(
        f"Uploading avatar for user_id={user_id}: filename={file.filename}, content_type={file.content_type}, size={getattr(file, 'size', 'unknown')}"
    )

    try:
        user = session.get(User, user_id)
        if not user:
            logger.error(f"User not found for avatar upload: user_id={user_id}")
            raise HTTPException(status_code=404, detail="User not found")

        # Validate file type
        if not file.content_type or not file.content_type.startswith("image/"):
            logger.error(
                f"Invalid file type for avatar upload: content_type={file.content_type}"
            )
            raise HTTPException(status_code=400, detail="File must be an image")

        # Generate unique filename
        file_extension = file.filename.split(".")[-1] if file.filename else "jpg"
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = f"uploads/avatars/{unique_filename}"

        # Save file
        try:
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)

            logger.info(
                f"Avatar file saved: path={file_path}, size={len(content)} bytes"
            )

            # Optional: Resize and optimize image
            try:
                with Image.open(file_path) as img:
                    # Resize to max 500x500 while maintaining aspect ratio
                    img.thumbnail((500, 500), Image.Resampling.LANCZOS)
                    img.save(file_path, optimize=True, quality=85)
                logger.info(f"Avatar image optimized: path={file_path}")
            except Exception as img_e:
                logger.warning(
                    f"Image optimization failed, keeping original: {str(img_e)}"
                )
                # If image processing fails, keep original
                pass

            # Update user's avatar URL (store relative URL in database)
            avatar_url = f"/uploads/avatars/{unique_filename}"
            user.avatar_url = avatar_url
            session.add(user)
            session.commit()
            session.refresh(user)

            # Return full URL for the response
            base_url = f"{request.url.scheme}://{request.url.netloc}"
            full_avatar_url = f"{base_url}{avatar_url}"

            duration = (datetime.now() - start_time).total_seconds()
            logger.info(
                f"Avatar uploaded successfully: user_id={user_id}, url={avatar_url}, duration={duration:.3f}s"
            )

            return {
                "message": "Avatar uploaded successfully",
                "avatar_url": full_avatar_url,
            }

        except Exception as e:
            # Clean up file if upload failed
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up failed upload file: {file_path}")
            logger.error(f"Avatar upload failed: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Failed to upload avatar: {str(e)}"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during avatar upload: {str(e)}")
        logger.exception("Exception details:")
        raise HTTPException(
            status_code=500, detail="Internal server error during avatar upload"
        )


@app.delete("/users/{user_id}/avatar", response_model=dict)
async def delete_avatar(
    user_id: int,
    session: Annotated[Session, Depends(get_session)],
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.avatar_url:
        raise HTTPException(status_code=404, detail="No avatar found for this user")

    # Remove file if it exists
    if user.avatar_url.startswith("/uploads/"):
        file_path = user.avatar_url[1:]  # Remove leading slash
        if os.path.exists(file_path):
            os.remove(file_path)

    # Update user's avatar URL
    user.avatar_url = None
    session.add(user)
    session.commit()
    session.refresh(user)

    return {"message": "Avatar deleted successfully"}


@app.get("/locations/batch", response_model=list[LocationRead])
async def get_batch_locations(
    session: Annotated[Session, Depends(get_session)],
    user_ids: Annotated[str, Query(description="Comma-separated list of user IDs")],
):
    # Parse comma-separated user IDs
    try:
        user_id_list = [int(id.strip()) for id in user_ids.split(",") if id.strip()]
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user IDs format")

    if not user_id_list:
        raise HTTPException(status_code=400, detail="At least one user ID is required")

    # Get latest location for each user
    locations = []
    for user_id in user_id_list:
        statement = (
            select(Location)
            .where(Location.user_id == user_id)
            .order_by(desc(Location.timestamp))
            .limit(1)
        )
        location = session.exec(statement).first()
        if location:
            locations.append(location)

    return locations


@app.post("/users/{user_id}/location", response_model=LocationRead)
async def update_user_location(
    user_id: int,
    location: LocationBase,
    session: Annotated[Session, Depends(get_session)],
):
    start_time = datetime.now()
    logger.info(
        f"Updating location for user_id={user_id}: lat={location.latitude}, lng={location.longitude}"
    )

    try:
        # Verify user exists
        user = session.get(User, user_id)
        if not user:
            logger.error(f"User not found for location update: user_id={user_id}")
            raise HTTPException(status_code=404, detail="User not found")

        # Create new location for user
        db_location = Location.model_validate(
            {
                "user_id": user_id,
                "latitude": location.latitude,
                "longitude": location.longitude,
            }
        )
        session.add(db_location)
        session.commit()
        session.refresh(db_location)

        duration = (datetime.now() - start_time).total_seconds()
        logger.info(
            f"Location updated successfully: id={db_location.id}, user_id={user_id}, duration={duration:.3f}s"
        )
        return db_location

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error updating location: {str(e)}")
        logger.exception("Exception details:")
        logger.error(
            f"Request data: user_id={user_id}, location={location.model_dump()}"
        )
        raise HTTPException(
            status_code=500, detail="Internal server error while updating location"
        )


@app.post("/locations/", response_model=LocationRead)
async def create_location(
    location: LocationCreate, session: Annotated[Session, Depends(get_session)]
):
    db_location = Location.model_validate(location)
    session.add(db_location)
    session.commit()
    session.refresh(db_location)
    return db_location


@app.get("/locations/{user_id}", response_model=list[LocationRead])
async def get_user_locations(
    user_id: int,
    session: Annotated[
        Session,
        Depends(get_session),
    ],
):
    statement = (
        select(Location)
        .where(Location.user_id == user_id)
        .order_by(desc(Location.timestamp))
    )
    locations = session.exec(statement).all()
    return locations


# Activity endpoints
@app.get("/activities", response_model=list[ActivityRead])
async def get_activities(
    session: Annotated[Session, Depends(get_session)],
):
    activities = session.exec(select(Activity)).all()
    return activities


@app.post("/activities", response_model=ActivityRead)
async def create_activity(
    activity: ActivityCreate,
    session: Annotated[Session, Depends(get_session)],
):
    db_activity = Activity.model_validate(activity)
    session.add(db_activity)
    session.commit()
    session.refresh(db_activity)
    return db_activity


@app.delete("/activities/{activity_id}")
async def delete_activity(
    activity_id: str,
    session: Annotated[Session, Depends(get_session)],
):
    activity = session.get(Activity, activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    session.delete(activity)
    session.commit()
    return {"message": "Activity deleted successfully"}


# Invitation endpoints
@app.get("/invitations", response_model=list[InvitationRead])
async def get_invitations(
    session: Annotated[Session, Depends(get_session)],
    user_id: Annotated[int, Query(description="User ID to get invitations for")],
):
    # Get invitations where user is either sender or receiver
    statement = select(Invitation).where(
        (Invitation.sender_id == user_id) | (Invitation.receiver_id == user_id)
    )
    invitations = session.exec(statement).all()
    return invitations


@app.post("/invitations", response_model=InvitationRead)
async def create_invitation(
    invitation: InvitationCreate,
    session: Annotated[Session, Depends(get_session)],
):
    start_time = datetime.now()
    logger.info(
        f"Creating invitation: sender_id={invitation.sender_id}, receiver_id={invitation.receiver_id}, activity_id={invitation.activity_id}"
    )

    try:
        # Verify sender and receiver exist
        sender = session.get(User, invitation.sender_id)
        receiver = session.get(User, invitation.receiver_id)

        # Handle both UUID and numeric activity IDs
        activity = None
        activity_id = str(invitation.activity_id)

        # Try to find activity by UUID first
        activity = session.get(Activity, activity_id)

        if not sender:
            logger.error(f"Sender not found: sender_id={invitation.sender_id}")
            raise HTTPException(status_code=404, detail="Sender not found")
        if not receiver:
            logger.error(f"Receiver not found: receiver_id={invitation.receiver_id}")
            raise HTTPException(status_code=404, detail="Receiver not found")
        if not activity:
            logger.error(f"Activity not found: activity_id={invitation.activity_id}")
            raise HTTPException(status_code=404, detail="Activity not found")

        logger.info(
            f"Validation passed: sender={sender.username}, receiver={receiver.username}, activity={activity.name}"
        )

        # Check if chat room already exists between these two users
        existing_chatroom = None
        chatrooms = session.exec(select(ChatRoom)).all()
        for cr in chatrooms:
            if (
                cr.user1_id == invitation.sender_id
                and cr.user2_id == invitation.receiver_id
            ) or (
                cr.user1_id == invitation.receiver_id
                and cr.user2_id == invitation.sender_id
            ):
                existing_chatroom = cr
                break

        if not existing_chatroom:
            # Create new chat room for the pair
            chatroom = ChatRoom(
                user1_id=invitation.sender_id,
                user2_id=invitation.receiver_id,
                restaurant=invitation.restaurant,
                created_at=get_utc_now(),
            )
            session.add(chatroom)
            session.commit()
            session.refresh(chatroom)
        else:
            chatroom = existing_chatroom

        db_invitation = Invitation.model_validate(invitation)
        session.add(db_invitation)
        session.commit()
        session.refresh(db_invitation)

        # Create invitation message in the chat room
        invitation_message = ChatMessage(
            chat_room_id=chatroom.id,
            sender_id=invitation.sender_id,
            text=f"📋 Invitation sent! Activity: {activity.name}, Restaurant: {invitation.restaurant}",
            is_mine=False,
            timestamp=get_utc_now(),
            invitation_id=db_invitation.id,
        )
        session.add(invitation_message)
        session.commit()

        duration = (datetime.now() - start_time).total_seconds()
        logger.info(
            f"Invitation created successfully: id={db_invitation.id}, chatroom_id={chatroom.id}, duration={duration:.3f}s"
        )
        return db_invitation

    except HTTPException:
        # Re-raise HTTP exceptions without additional logging
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating invitation: {str(e)}")
        logger.exception("Exception details:")
        logger.error(f"Request data: {invitation.model_dump()}")
        raise HTTPException(
            status_code=500, detail="Internal server error while creating invitation"
        )


@app.put("/invitations/{invitation_id}/accept")
async def accept_invitation(
    invitation_id: str,
    session: Annotated[Session, Depends(get_session)],
):
    invitation = session.get(Invitation, invitation_id)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")

    # Find existing chat room between these two users
    chatroom = session.exec(
        select(ChatRoom).where(
            (
                (ChatRoom.user1_id == invitation.sender_id)
                & (ChatRoom.user2_id == invitation.receiver_id)
            )
            | (
                (ChatRoom.user1_id == invitation.receiver_id)
                & (ChatRoom.user2_id == invitation.sender_id)
            )
        )
    ).first()

    if not chatroom:
        raise HTTPException(
            status_code=404, detail="Chat room not found for this invitation"
        )

    # Create acceptance message in the existing chat room
    acceptance_message = ChatMessage(
        chat_room_id=chatroom.id,
        sender_id=invitation.receiver_id,
        text=f"🎉 Invitation accepted! Let's meet at {invitation.restaurant}",
        is_mine=False,
        timestamp=get_utc_now(),
        invitation_id=invitation.id,
    )
    session.add(acceptance_message)

    invitation.status = "accepted"
    session.add(invitation)
    session.commit()
    session.refresh(invitation)
    return {"status": "accepted", "id": invitation.id}


@app.put("/invitations/{invitation_id}/decline", response_model=InvitationRead)
async def decline_invitation(
    invitation_id: str,
    session: Annotated[Session, Depends(get_session)],
):
    invitation = session.get(Invitation, invitation_id)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")

    invitation.status = "declined"
    session.add(invitation)
    session.commit()
    session.refresh(invitation)
    return invitation


@app.put("/invitations/{invitation_id}/chat-opened", response_model=InvitationRead)
async def mark_chat_opened(
    invitation_id: str,
    session: Annotated[Session, Depends(get_session)],
):
    invitation = session.get(Invitation, invitation_id)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")

    invitation.chat_opened = True
    session.add(invitation)
    session.commit()
    session.refresh(invitation)
    return invitation


@app.put(
    "/invitations/{invitation_id}/collect-name-card", response_model=InvitationRead
)
async def collect_name_card(
    invitation_id: str,
    session: Annotated[Session, Depends(get_session)],
):
    invitation = session.get(Invitation, invitation_id)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")

    invitation.name_card_collected = True
    session.add(invitation)
    session.commit()
    session.refresh(invitation)
    return invitation


@app.put("/invitations/{invitation_id}/not-good-match", response_model=InvitationRead)
async def mark_not_good_match(
    invitation_id: str,
    session: Annotated[Session, Depends(get_session)],
):
    invitation = session.get(Invitation, invitation_id)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")

    invitation.status = "not_good_match"
    session.add(invitation)
    session.commit()
    session.refresh(invitation)
    return invitation


# ChatRoom endpoints
@app.post("/chatrooms", response_model=ChatRoomRead)
async def create_chatroom(
    chatroom: ChatRoomBase,
    session: Annotated[Session, Depends(get_session)],
):
    # Verify both users exist
    user1 = session.get(User, chatroom.user1_id)
    user2 = session.get(User, chatroom.user2_id)
    if not user1:
        raise HTTPException(status_code=404, detail="User1 not found")
    if not user2:
        raise HTTPException(status_code=404, detail="User2 not found")

    # Check if chat room already exists between these two users
    existing_chatroom = session.exec(
        select(ChatRoom).where(
            (
                (ChatRoom.user1_id == chatroom.user1_id)
                & (ChatRoom.user2_id == chatroom.user2_id)
            )
            | (
                (ChatRoom.user1_id == chatroom.user2_id)
                & (ChatRoom.user2_id == chatroom.user1_id)
            )
        )
    ).first()

    if existing_chatroom:
        raise HTTPException(
            status_code=400, detail="Chat room already exists between these users"
        )

    db_chatroom = ChatRoom.model_validate(chatroom)
    session.add(db_chatroom)
    session.commit()
    session.refresh(db_chatroom)
    return db_chatroom


@app.get("/chatrooms", response_model=list[ChatRoomRead])
async def get_chatrooms(
    session: Annotated[Session, Depends(get_session)],
    user_id: Annotated[int, Query(description="User ID to get chat rooms for")],
):
    # Get chat rooms where user is a participant
    statement = select(ChatRoom).where(
        (ChatRoom.user1_id == user_id) | (ChatRoom.user2_id == user_id)
    )
    chatrooms = session.exec(statement).all()
    return chatrooms


@app.get("/chatrooms/find")
async def find_chatroom_between_users(
    session: Annotated[Session, Depends(get_session)],
    user1_id: Annotated[int, Query(description="First user ID")],
    user2_id: Annotated[int, Query(description="Second user ID")],
):
    # Find chat room between two users (order doesn't matter)
    chatroom = session.exec(
        select(ChatRoom).where(
            ((ChatRoom.user1_id == user1_id) & (ChatRoom.user2_id == user2_id))
            | ((ChatRoom.user1_id == user2_id) & (ChatRoom.user2_id == user1_id))
        )
    ).first()

    if not chatroom:
        logger.error(
            f"Chatroom not found between user1_id={user1_id} and user2_id={user2_id}"
        )
        # Check all chatrooms for debugging
        all_chatrooms = session.exec(select(ChatRoom)).all()
        logger.error(f"Total chatrooms in DB: {len(all_chatrooms)}")
        for cr in all_chatrooms:
            logger.error(
                f"  ChatRoom: id={cr.id}, user1_id={cr.user1_id}, user2_id={cr.user2_id}"
            )
        raise HTTPException(status_code=404, detail="Chat room not found")

    # Convert to ChatRoomRead to handle UTC timestamp formatting
    from models import ChatRoomRead, ensure_utc

    # Create ChatRoomRead from the chatroom object
    chatroom_read = ChatRoomRead(
        id=chatroom.id,
        user1_id=chatroom.user1_id,
        user2_id=chatroom.user2_id,
        restaurant=chatroom.restaurant,
        created_at=ensure_utc(
            chatroom.created_at
        ).isoformat(),  # Convert to string explicitly
    )
    return chatroom_read


@app.get("/chatrooms/{chatroom_id}", response_model=ChatRoomRead)
async def get_chatroom(
    chatroom_id: str,
    session: Annotated[Session, Depends(get_session)],
):
    chatroom = session.get(ChatRoom, chatroom_id)
    if not chatroom:
        raise HTTPException(status_code=404, detail="Chat room not found")
    return chatroom


@app.get("/chatrooms/{chatroom_id}/messages", response_model=list[ChatMessageRead])
async def get_chat_messages(
    chatroom_id: str,
    session: Annotated[Session, Depends(get_session)],
):
    # Verify chat room exists
    chatroom = session.get(ChatRoom, chatroom_id)
    if not chatroom:
        raise HTTPException(status_code=404, detail="Chat room not found")

    # Get messages for this chat room
    statement = (
        select(ChatMessage)
        .where(ChatMessage.chat_room_id == chatroom_id)
        .order_by(desc(ChatMessage.timestamp))
    )
    messages = session.exec(statement).all()
    return messages


class ChatMessageCreateRequest(SQLModel):
    sender_id: int
    text: str
    is_mine: Annotated[bool, Field(default=False)]


@app.post("/chatrooms/{chatroom_id}/messages", response_model=ChatMessageRead)
async def send_chat_message(
    chatroom_id: str,
    message: ChatMessageCreateRequest,
    session: Annotated[Session, Depends(get_session)],
):
    start_time = datetime.now()
    logger.info(
        f"Sending message to chatroom_id={chatroom_id}: sender_id={message.sender_id}, text_length={len(message.text)}"
    )

    try:
        # Verify chat room exists
        chatroom = session.get(ChatRoom, chatroom_id)
        if not chatroom:
            logger.error(f"Chat room not found: chatroom_id={chatroom_id}")
            raise HTTPException(status_code=404, detail="Chat room not found")

        # Verify sender exists
        sender = session.get(User, message.sender_id)
        if not sender:
            logger.error(f"Sender not found: sender_id={message.sender_id}")
            raise HTTPException(status_code=404, detail="Sender not found")

        # Create message with chat room ID
        db_message = ChatMessage.model_validate(
            {
                "chat_room_id": chatroom_id,
                "sender_id": message.sender_id,
                "text": message.text,
                "is_mine": message.is_mine,
            }
        )
        session.add(db_message)
        session.commit()
        session.refresh(db_message)

        duration = (datetime.now() - start_time).total_seconds()
        logger.info(
            f"Message sent successfully: id={db_message.id}, chatroom_id={chatroom_id}, duration={duration:.3f}s"
        )
        return db_message

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error sending message: {str(e)}")
        logger.exception("Exception details:")
        logger.error(
            f"Request data: chatroom_id={chatroom_id}, message={message.model_dump()}"
        )
        raise HTTPException(
            status_code=500, detail="Internal server error while sending message"
        )


@app.get("/visualize", response_class=HTMLResponse)
async def visualize_db(session: Annotated[Session, Depends(get_session)]):
    # Get all data
    users = session.exec(select(User)).all()
    locations = session.exec(select(Location).order_by(desc(Location.timestamp))).all()
    activities = session.exec(select(Activity)).all()
    invitations = session.exec(
        select(Invitation).order_by(desc(Invitation.created_at))
    ).all()
    chatrooms = session.exec(select(ChatRoom)).all()
    chat_messages = session.exec(
        select(ChatMessage).order_by(desc(ChatMessage.timestamp))
    ).all()

    # Generate HTML
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>ProxiMate Database Visualization</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1, h2 {{ color: #333; }}
            table {{ border-collapse: collapse; width: 100%; margin-bottom: 30px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            tr:nth-child(even) {{ background-color: #f9f9f9; }}
            .stats {{ background-color: #e8f4fd; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
            .empty {{ color: #666; font-style: italic; }}
            .status-pending {{ background-color: #fff3cd; color: #856404; }}
            .status-accepted {{ background-color: #d4edda; color: #155724; }}
            .status-declined {{ background-color: #f8d7da; color: #721c24; }}
            .status-not_good_match {{ background-color: #e2e3e5; color: #383d41; }}
        </style>
    </head>
    <body>
        <h1>ProxiMate Database Visualization</h1>
        
        <div class="stats">
            <h3>Database Statistics</h3>
            <p><strong>Total Users:</strong> {len(users)}</p>
            <p><strong>Total Locations:</strong> {len(locations)}</p>
            <p><strong>Total Activities:</strong> {len(activities)}</p>
            <p><strong>Total Invitations:</strong> {len(invitations)}</p>
            <p><strong>Total Chat Rooms:</strong> {len(chatrooms)}</p>
            <p><strong>Total Chat Messages:</strong> {len(chat_messages)}</p>
        </div>
        
        <h2>Users ({len(users)})</h2>
        {generate_users_table(users) if users else '<p class="empty">No users found in database.</p>'}
        
        <h2>Activities ({len(activities)})</h2>
        {generate_activities_table(activities) if activities else '<p class="empty">No activities found in database.</p>'}
        
        <h2>Invitations ({len(invitations)})</h2>
        {generate_invitations_table(invitations) if invitations else '<p class="empty">No invitations found in database.</p>'}
        
        <h2>Chat Rooms ({len(chatrooms)})</h2>
        {generate_chatrooms_table(chatrooms) if chatrooms else '<p class="empty">No chat rooms found in database.</p>'}
        
        <h2>Chat Messages ({len(chat_messages)})</h2>
        {generate_chat_messages_table(chat_messages) if chat_messages else '<p class="empty">No chat messages found in database.</p>'}
        
        <h2>Locations ({len(locations)})</h2>
        {generate_locations_table(locations) if locations else '<p class="empty">No locations found in database.</p>'}
        
        <script>
            // Auto-refresh every 30 seconds
            setTimeout(() => location.reload(), 30000);
        </script>
    </body>
    </html>
    """

    return html_content


def generate_users_table(users: Sequence[User]) -> str:
    rows = ""
    for user in users:
        avatar_display = user.avatar_url if user.avatar_url else "None"
        rows += f"""
        <tr>
            <td>{user.id}</td>
            <td>{user.username}</td>
            <td>{user.school or ""}</td>
            <td>{user.major or ""}</td>
            <td>{user.interests or ""}</td>
            <td>{user.bio or ""}</td>
            <td>{avatar_display}</td>
            <td>{user.created_at}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Username</th>
                <th>School</th>
                <th>Major</th>
                <th>Interests</th>
                <th>Bio</th>
                <th>Avatar URL</th>
                <th>Created At</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


def generate_locations_table(locations: Sequence[Location]) -> str:
    rows = ""
    for location in locations:
        rows += f"""
        <tr>
            <td>{location.id}</td>
            <td>{location.user_id}</td>
            <td>{location.latitude}</td>
            <td>{location.longitude}</td>
            <td>{location.timestamp}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>User ID</th>
                <th>Latitude</th>
                <th>Longitude</th>
                <th>Timestamp</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


def generate_activities_table(activities: Sequence[Activity]) -> str:
    rows = ""
    for activity in activities:
        rows += f"""
        <tr>
            <td>{activity.id}</td>
            <td>{activity.name}</td>
            <td>{activity.description}</td>
            <td>{activity.created_at}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Description</th>
                <th>Created At</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


def generate_invitations_table(invitations: Sequence[Invitation]) -> str:
    rows = ""
    for invitation in invitations:
        status_class = f"status-{invitation.status}" if invitation.status else ""
        rows += f"""
        <tr class="{status_class}">
            <td>{invitation.id}</td>
            <td>{invitation.sender_id}</td>
            <td>{invitation.receiver_id}</td>
            <td>{invitation.activity_id}</td>
            <td>{invitation.restaurant}</td>
            <td>{invitation.status}</td>
            <td>{invitation.ice_breakers}</td>
            <td>{invitation.sent_by_me}</td>
            <td>{invitation.name_card_collected}</td>
            <td>{invitation.chat_opened}</td>
            <td>{invitation.created_at}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Sender ID</th>
                <th>Receiver ID</th>
                <th>Activity ID</th>
                <th>Restaurant</th>
                <th>Status</th>
                <th>Ice Breakers</th>
                <th>Sent by Me</th>
                <th>Name Card Collected</th>
                <th>Chat Opened</th>
                <th>Created At</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


def generate_chatrooms_table(chatrooms: Sequence[ChatRoom]) -> str:
    rows = ""
    for chatroom in chatrooms:
        rows += f"""
        <tr>
            <td>{chatroom.id}</td>
            <td>{chatroom.user1_id}</td>
            <td>{chatroom.user2_id}</td>
            <td>{chatroom.restaurant}</td>
            <td>{chatroom.created_at}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>User1 ID</th>
                <th>User2 ID</th>
                <th>Restaurant</th>
                <th>Created At</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


def generate_chat_messages_table(messages: Sequence[ChatMessage]) -> str:
    rows = ""
    for message in messages:
        rows += f"""
        <tr>
            <td>{message.id}</td>
            <td>{message.chat_room_id}</td>
            <td>{message.sender_id}</td>
            <td>{message.text}</td>
            <td>{message.is_mine}</td>
            <td>{message.timestamp}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Chat Room ID</th>
                <th>Sender ID</th>
                <th>Message</th>
                <th>Is Mine</th>
                <th>Timestamp</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
