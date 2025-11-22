"""ChatMessage API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session

from app.database import get_session
from app.models.chatroom import ChatMessageCreate, ChatMessageRead
from app.services.chatmessage_service import ChatMessageService

router = APIRouter(prefix="/messages", tags=["messages"])


def get_chatmessage_service(
    session: Session = Depends(get_session),
) -> ChatMessageService:
    """Dependency to get chat message service."""
    return ChatMessageService(session)


@router.post("/", response_model=ChatMessageRead, status_code=201)
def create_message(
    message_create: ChatMessageCreate,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Create a new chat message."""
    message = chatmessage_service.create_message(obj_in=message_create)
    return ChatMessageRead.model_validate(message)


@router.get("/", response_model=List[ChatMessageRead])
def get_messages(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Get multiple messages with pagination."""
    messages = chatmessage_service.get_all_messages(skip=skip, limit=limit)
    return [ChatMessageRead.model_validate(message) for message in messages]


@router.get("/{message_id}", response_model=ChatMessageRead)
def get_message(
    message_id: str,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Get a message by ID."""
    message = chatmessage_service.get_message_by_id(message_id)
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    return ChatMessageRead.model_validate(message)


@router.put("/{message_id}", response_model=ChatMessageRead)
def update_message(
    message_id: str,
    message_update: dict,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Update a message."""
    message = chatmessage_service.update_message(
        message_id=message_id, obj_in=message_update
    )
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    return ChatMessageRead.model_validate(message)


@router.delete("/{message_id}", status_code=204)
def delete_message(
    message_id: str,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Delete a message."""
    message = chatmessage_service.delete_message(message_id)
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")


@router.get("/chatrooms/{chat_room_id}", response_model=List[ChatMessageRead])
def get_chat_room_messages(
    chat_room_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Get all messages in a chat room."""
    messages = chatmessage_service.get_chat_room_messages(
        chat_room_id=chat_room_id, skip=skip, limit=limit
    )
    return [ChatMessageRead.model_validate(message) for message in messages]


@router.get("/users/{sender_id}", response_model=List[ChatMessageRead])
def get_user_messages(
    sender_id: int,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Get all messages sent by a user."""
    messages = chatmessage_service.get_user_messages(sender_id)
    return [ChatMessageRead.model_validate(message) for message in messages]


@router.get("/invitations/{invitation_id}", response_model=List[ChatMessageRead])
def get_invitation_messages(
    invitation_id: str,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Get all messages related to an invitation."""
    messages = chatmessage_service.get_invitation_messages(invitation_id)
    return [ChatMessageRead.model_validate(message) for message in messages]


@router.get("/chatrooms/{chat_room_id}/latest", response_model=ChatMessageRead)
def get_latest_message(
    chat_room_id: str,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Get the latest message in a chat room."""
    message = chatmessage_service.get_latest_message(chat_room_id)
    if not message:
        raise HTTPException(status_code=404, detail="No messages found in chat room")
    return ChatMessageRead.model_validate(message)


@router.post("/send", response_model=ChatMessageRead, status_code=201)
def send_message(
    chat_room_id: str,
    sender_id: int,
    text: str,
    is_mine: bool = False,
    invitation_id: str | None = None,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Send a message in a chat room."""
    message = chatmessage_service.send_message(
        chat_room_id=chat_room_id,
        sender_id=sender_id,
        text=text,
        is_mine=is_mine,
        invitation_id=invitation_id,
    )
    return ChatMessageRead.model_validate(message)


@router.put("/{message_id}/respond")
def respond_to_invitation_message(
    message_id: str,
    action: str,  # "accept" or "decline"
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Accept or decline invitation message."""
    message = chatmessage_service.get_message_by_id(message_id)
    if not message or message.message_type != "invitation":
        raise HTTPException(status_code=404, detail="Invitation message not found")

    # Update invitation data
    import json

    invitation_data = json.loads(message.invitation_data or "{}")
    invitation_data["status"] = action

    # Create system response message
    response_text = (
        f"Invitation {action}ed! Let's meet at {invitation_data['restaurant']}"
    )
    response_message = ChatMessageCreate(
        chat_room_id=message.chat_room_id,
        sender_id=message.sender_id,  # This should be the current user, but for now use sender
        text=response_text,
        is_mine=False,
        message_type="system",
    )
    chatmessage_service.create_message(obj_in=response_message)

    # Update original message
    update_data = {"invitation_data": json.dumps(invitation_data)}
    chatmessage_service.update_message(message_id=message_id, obj_in=update_data)

    return {"status": "success", "action": action}


@router.put("/{message_id}/collect-card")
def collect_name_card_from_message(
    message_id: str,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Collect name card from accepted invitation."""
    message = chatmessage_service.get_message_by_id(message_id)
    if not message or message.message_type != "invitation":
        raise HTTPException(status_code=404, detail="Invitation message not found")

    # Update invitation data
    import json

    invitation_data = json.loads(message.invitation_data or "{}")
    invitation_data["name_card_collected"] = True

    update_data = {"invitation_data": json.dumps(invitation_data)}
    chatmessage_service.update_message(message_id=message_id, obj_in=update_data)

    return {"status": "success", "collected": True}
