"""ChatMessage API endpoints."""

import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlmodel import Session

from app.database import get_session
from app.models.chatroom import ChatMessageCreate, ChatMessageRead
from app.models.invitation_message import InvitationMessageCreate, InvitationMessage
from app.services.chatmessage_service import ChatMessageService
from app.services.connection_service import ConnectionService
from app.services.chatroom_service import ChatRoomService
from app.services.invitation_message_service import InvitationMessageService

class InvitationRespondRequest(BaseModel):
    action: str  # "accept" or "decline"
    responder_id: int


router = APIRouter(prefix="/messages", tags=["messages"])


def get_chatmessage_service(
    session: Session = Depends(get_session),
) -> ChatMessageService:
    """Dependency to get chat message service."""
    return ChatMessageService(session)


def get_connection_service(
    session: Session = Depends(get_session),
) -> ConnectionService:
    """Dependency to get connection service."""
    return ConnectionService(session)


def get_chatroom_service(
    session: Session = Depends(get_session),
) -> ChatRoomService:
    """Dependency to get chatroom service."""
    return ChatRoomService(session)


def get_invitation_service(
    session: Session = Depends(get_session),
) -> InvitationMessageService:
    """Dependency to get invitation message service."""
    return InvitationMessageService(session)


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
    invitation_id: str | None = None,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
):
    """Send a message in a chat room."""
    message = chatmessage_service.send_message(
        chat_room_id=chat_room_id,
        sender_id=sender_id,
        text=text,
        invitation_id=invitation_id,
    )
    return ChatMessageRead.model_validate(message)



@router.put("/{message_id}/collect-card")
def collect_name_card_from_message(
    message_id: str,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
    connection_service: ConnectionService = Depends(get_connection_service),
):
    """Collect name card from accepted invitation and create connection."""
    message = chatmessage_service.get_message_by_id(message_id)
    if not message or message.message_type != "invitation":
        raise HTTPException(status_code=404, detail="Invitation message not found")

    # Update invitation data
    invitation_data = json.loads(message.invitation_data or "{}")
    invitation_data["name_card_collected"] = True

    update_data = {"invitation_data": json.dumps(invitation_data)}
    chatmessage_service.update_message(message_id=message_id, obj_in=update_data)

    # Create connection between users
    try:
        # Get the other user from chat room (simplified - in real app you'd get from chat room)
        # For demo, we'll assume the current user is the receiver and sender is the other user
        invitation_id = invitation_data.get("invitation_id")
        if invitation_id:
            # This is simplified - you'd need to get both user IDs properly
            # For now, we'll create a placeholder connection
            connection = connection_service.create_connection(
                user1_id=message.sender_id,  # Sender
                user2_id=1,  # Current user (simplified - should come from auth)
                invitation_id=invitation_id,
            )
            return {
                "status": "success",
                "collected": True,
                "connection_created": True,
                "connection_id": connection.id,
            }
    except Exception as e:
        # Connection creation failed but name card was collected
        return {
            "status": "success",
            "collected": True,
            "connection_created": False,
            "error": str(e),
        }

    return {"status": "success", "collected": True}


@router.post("/invitation", response_model=ChatMessageRead, status_code=201)
def create_invitation_message(
    chat_room_id: str,
    sender_id: int,
    invitation_id: str,
    activity_id: str,
    restaurant: str,
    ice_breakers: List[str] = [],
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
    session: Session = Depends(get_session),
):
    """Create a new invitation message."""
    # Create invitation data structure
    invitation_json = {
        "invitation_id": invitation_id,
        "activity_id": activity_id,
        "restaurant": restaurant,
        "ice_breakers": ice_breakers,
        "status": "pending",
        "name_card_collected": False,
    }

    message = chatmessage_service.send_message(
        chat_room_id=chat_room_id,
        sender_id=sender_id,
        text=f"Invitation to {restaurant}",
        invitation_id=invitation_id,
        message_type="invitation",
    )

    # Update with invitation data
    update_data = {"invitation_data": json.dumps(invitation_json)}
    updated_message = chatmessage_service.update_message(
        message_id=message.id, obj_in=update_data
    )

    # Also create InvitationMessage record for consistency
    invitation_message_data = InvitationMessageCreate(
        invitation_id=invitation_id,
        activity_id=activity_id,
        restaurant=restaurant,
        ice_breakers=json.dumps(ice_breakers),
        status="pending",
        name_card_collected=False,
    )
    invitation_message = InvitationMessage.model_validate(invitation_message_data)
    session.add(invitation_message)
    session.commit()
    session.refresh(invitation_message)

    return ChatMessageRead.model_validate(updated_message)


@router.put("/{message_id}/invitation-respond")
def respond_to_invitation(
    message_id: str,
    request: InvitationRespondRequest,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
    chatroom_service: ChatRoomService = Depends(get_chatroom_service),
    session: Session = Depends(get_session),
):
    """Respond to an invitation message."""
    message = chatmessage_service.get_message_by_id(message_id)
    if not message or message.message_type != "invitation":
        raise HTTPException(status_code=404, detail="Invitation message not found")

    # Update invitation data
    invitation_data = json.loads(message.invitation_data or "{}")
    invitation_data["status"] = request.action

    # Update InvitationMessage record if it exists
    if message.invitation_id:
        # Find and update the InvitationMessage record
        from sqlmodel import select
        invitation_message = session.exec(
            select(InvitationMessage).where(InvitationMessage.invitation_id == message.invitation_id)
        ).first()
        if invitation_message:
            update_data_inv = {"status": request.action}
            for key, value in update_data_inv.items():
                setattr(invitation_message, key, value)
            session.add(invitation_message)
            session.commit()

    # Create response message
    response_text = f"Invitation {request.action}ed!"
    if request.action == "accept":
        response_text += f" Let's meet at {invitation_data['restaurant']}"
    elif request.action == "decline":
        response_text += " Chat room will be closed."

    response_message = chatmessage_service.send_message(
        chat_room_id=message.chat_room_id,
        sender_id=request.responder_id,
        text=response_text,
        invitation_id=message.invitation_id,
        message_type="invitation_response",
    )

    # Update original message
    update_data = {"invitation_data": json.dumps(invitation_data)}
    chatmessage_service.update_message(message_id=message_id, obj_in=update_data)

    # Close chatroom if invitation was declined
    if request.action == "decline":
        chatroom_service.close_chat_room(message.chat_room_id)

    return ChatMessageRead.model_validate(response_message)


class ConnectionRequestRequest(BaseModel):
    chat_room_id: str
    target_user_id: int
    sender_id: int


@router.post("/connection-request", response_model=ChatMessageRead, status_code=201)
def create_connection_request(
    request: ConnectionRequestRequest,
    invitation_id: str | None = None,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
    connection_service: ConnectionService = Depends(get_connection_service),
):
    """Create a new connection request message."""
    # Create a pending connection between users
    connection_id = f"conn_req_{request.sender_id}_{request.target_user_id}"
    connection = connection_service.create_connection(
        user1_id=request.sender_id,
        user2_id=request.target_user_id,
        invitation_id=connection_id,
        status="pending",
    )
    
    # Create connection request data
    request_data = {
        "target_user_id": request.target_user_id,
        "status": "pending",
        "connection_id": connection.id,
    }

    message = chatmessage_service.send_message(
        chat_room_id=request.chat_room_id,
        sender_id=request.sender_id,
        text="Connection Request",
        invitation_id=invitation_id,
        message_type="connection_request",
    )

    # Update with connection request data
    update_data = {"invitation_data": json.dumps(request_data)}
    _ = chatmessage_service.update_message(
        message_id=message.id, obj_in=update_data
    )

    return ChatMessageRead.model_validate(message)


class ConnectionRespondRequest(BaseModel):
    action: str  # "accept" or "decline"
    responder_id: int


@router.put("/{message_id}/connection-respond")
def respond_to_connection_request(
    message_id: str,
    request: ConnectionRespondRequest,
    chatmessage_service: ChatMessageService = Depends(get_chatmessage_service),
    connection_service: ConnectionService = Depends(get_connection_service),
):
    """Respond to a connection request message."""
    message = chatmessage_service.get_message_by_id(message_id)
    if not message or message.message_type != "connection_request":
        raise HTTPException(status_code=404, detail="Connection request message not found")

    # Update connection request data
    request_data = json.loads(message.invitation_data or "{}")
    request_data["status"] = request.action

    # Update connection if accepted
    connection_created = False
    connection_id = None
    
    if request.action == "accept":
        try:
            # Get connection ID from request data
            connection_id_from_request = request_data.get("connection_id")
            
            if connection_id_from_request:
                # Update existing connection status to accepted
                connection = connection_service.update_connection_status(
                    connection_id_from_request, "accepted"
                )
                
                if connection:
                    connection_created = True
                    connection_id = connection.id
        except Exception:
            # Connection update failed
            pass

    # Create response message
    response_text = f"Connection request {request.action}ed!"
    response_message = chatmessage_service.send_message(
        chat_room_id=message.chat_room_id,
        sender_id=request.responder_id,
        text=response_text,
        invitation_id=message.invitation_id,
        message_type="connection_response",
    )

    # Update original message
    update_data = {"invitation_data": json.dumps(request_data)}
    _ = chatmessage_service.update_message(message_id=message_id, obj_in=update_data)

    return {
        "status": "success",
        "action": request.action,
        "connection_created": connection_created,
        "connection_id": connection_id,
        "response_message": ChatMessageRead.model_validate(response_message),
    }
