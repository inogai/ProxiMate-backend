"""ChatRoom API endpoints."""

from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session

from app.database import get_session
from app.models.chatroom import ChatRoomCreate, ChatRoomRead
from app.services.chatroom_service import ChatRoomService
from pydantic import BaseModel


class ChatRoomCreateRequest(BaseModel):
    """Request model for creating chat room with optional invitation."""

    user1_id: int
    user2_id: int
    restaurant: str
    invitation_data: Optional[Dict[str, Any]] = None


router = APIRouter(prefix="/chatrooms", tags=["chatrooms"])


def get_chatroom_service(session: Session = Depends(get_session)) -> ChatRoomService:
    """Dependency to get chat room service."""
    return ChatRoomService(session)


@router.post("/", response_model=ChatRoomRead, status_code=201)
def create_chatroom_with_invitation(
    request: ChatRoomCreateRequest,
    chatroom_service: ChatRoomService = Depends(get_chatroom_service),
):
    """Create a new chat room with optional initial invitation message."""
    try:
        chat_room_create = ChatRoomCreate(
            user1_id=request.user1_id,
            user2_id=request.user2_id,
            restaurant=request.restaurant,
        )
        chat_room = chatroom_service.create_chatroom_with_invitation(
            obj_in=chat_room_create, invitation_data=request.invitation_data
        )
        return ChatRoomRead.model_validate(chat_room)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[ChatRoomRead])
def get_chat_rooms(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    chatroom_service: ChatRoomService = Depends(get_chatroom_service),
):
    """Get multiple chat rooms with pagination."""
    chat_rooms = chatroom_service.get_all_chat_rooms(skip=skip, limit=limit)
    return [ChatRoomRead.model_validate(chat_room) for chat_room in chat_rooms]


@router.get("/{chat_room_id}", response_model=ChatRoomRead)
def get_chat_room(
    chat_room_id: str,
    chatroom_service: ChatRoomService = Depends(get_chatroom_service),
):
    """Get a chat room by ID."""
    chat_room = chatroom_service.get_chat_room_by_id(chat_room_id)
    if not chat_room:
        raise HTTPException(status_code=404, detail="Chat room not found")
    return ChatRoomRead.model_validate(chat_room)


@router.put("/{chat_room_id}", response_model=ChatRoomRead)
def update_chat_room(
    chat_room_id: str,
    chat_room_update: dict,
    chatroom_service: ChatRoomService = Depends(get_chatroom_service),
):
    """Update a chat room."""
    chat_room = chatroom_service.update_chat_room(
        chat_room_id=chat_room_id, obj_in=chat_room_update
    )
    if not chat_room:
        raise HTTPException(status_code=404, detail="Chat room not found")
    return ChatRoomRead.model_validate(chat_room)


@router.delete("/{chat_room_id}", status_code=204)
def delete_chat_room(
    chat_room_id: str,
    chatroom_service: ChatRoomService = Depends(get_chatroom_service),
):
    """Delete a chat room."""
    chat_room = chatroom_service.delete_chat_room(chat_room_id)
    if not chat_room:
        raise HTTPException(status_code=404, detail="Chat room not found")


@router.get("/users/{user_id}", response_model=List[ChatRoomRead])
def get_user_chat_rooms(
    user_id: int,
    chatroom_service: ChatRoomService = Depends(get_chatroom_service),
):
    """Get all chat rooms for a user."""
    chat_rooms = chatroom_service.get_user_chat_rooms(user_id)
    return [ChatRoomRead.model_validate(chat_room) for chat_room in chat_rooms]


@router.get("/restaurant/{restaurant}", response_model=List[ChatRoomRead])
def get_chat_rooms_by_restaurant(
    restaurant: str,
    chatroom_service: ChatRoomService = Depends(get_chatroom_service),
):
    """Get all chat rooms for a specific restaurant."""
    chat_rooms = chatroom_service.get_chat_rooms_by_restaurant(restaurant)
    return [ChatRoomRead.model_validate(chat_room) for chat_room in chat_rooms]


@router.post("/get-or-create", response_model=ChatRoomRead, status_code=201)
def get_or_create_chat_room(
    user1_id: int,
    user2_id: int,
    restaurant: str,
    chatroom_service: ChatRoomService = Depends(get_chatroom_service),
):
    """Get existing chat room between users or create a new one."""
    chat_room = chatroom_service.get_or_create_chat_room(
        user1_id=user1_id, user2_id=user2_id, restaurant=restaurant
    )
    return ChatRoomRead.model_validate(chat_room)
