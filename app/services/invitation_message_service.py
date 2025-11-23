"""InvitationMessage service implementation."""

import json
from datetime import datetime
from typing import List, Optional
from sqlmodel import Session

from app.models.chatroom import ChatMessage, ChatMessageCreate
from app.repositories.chatmessage_repository import ChatMessageRepository


class InvitationMessageService:
    """Service for InvitationMessage business logic."""

    def __init__(self, session: Session):
        self.session = session
        self.chat_repository = ChatMessageRepository(session)

    def create_invitation_message(
        self,
        *,
        chat_room_id: str,
        sender_id: int,
        invitation_id: str,
        activity_id: str,
        restaurant: str,
        ice_breakers: Optional[List[str]] = None,
        response_deadline: Optional[datetime] = None,
    ) -> ChatMessage:
        """Create a new invitation message."""

        # Create invitation data structure
        invitation_json = {
            "invitation_id": invitation_id,
            "activity_id": activity_id,
            "restaurant": restaurant,
            "ice_breakers": ice_breakers or [],
            "status": "pending",
            "name_card_collected": False,
            "response_deadline": response_deadline.isoformat()
            if response_deadline
            else None,
        }

        chat_message = ChatMessageCreate(
            chat_room_id=chat_room_id,
            sender_id=sender_id,
            text=f"Invitation to {restaurant}",
            is_mine=True,
            message_type="invitation",
            invitation_id=invitation_id,
            invitation_data=json.dumps(invitation_json),
        )

        message = self.chat_repository.create_with_session(
            self.session, obj_in=chat_message
        )
        return message

    def respond_to_invitation(
        self,
        *,
        message_id: str,
        action: str,  # "accept" or "decline"
        responder_id: int,
    ) -> Optional[ChatMessage]:
        """Respond to an invitation message."""

        message = self.chat_repository.get(message_id)
        if not message or message.message_type != "invitation":
            return None

        # Update invitation data
        invitation_data = json.loads(message.invitation_data or "{}")
        invitation_data["status"] = action

        # Create response message
        response_text = f"Invitation {action}ed!"
        if action == "accept":
            response_text += f" Let's meet at {invitation_data['restaurant']}"

        response_message = ChatMessageCreate(
            chat_room_id=message.chat_room_id,
            sender_id=responder_id,
            text=response_text,
            is_mine=False,
            message_type="invitation_response",
            invitation_id=message.invitation_id,
            invitation_data=json.dumps(invitation_data),
        )

        # Update original message
        update_data = {"invitation_data": json.dumps(invitation_data)}
        self.chat_repository.update(db_obj=message, obj_in=update_data)

        # Create response message
        response = self.chat_repository.create_with_session(
            self.session, obj_in=response_message
        )
        return response

    def collect_name_card(
        self,
        *,
        message_id: str,
    ) -> bool:
        """Collect name card from an accepted invitation."""

        message = self.chat_repository.get(message_id)
        if not message or message.message_type != "invitation":
            return False

        # Update invitation data
        invitation_data = json.loads(message.invitation_data or "{}")
        invitation_data["name_card_collected"] = True

        update_data = {"invitation_data": json.dumps(invitation_data)}
        self.chat_repository.update(db_obj=message, obj_in=update_data)

        return True

    def get_invitation_messages(self, invitation_id: str) -> List[ChatMessage]:
        """Get all messages related to an invitation."""
        return self.chat_repository.get_by_invitation(self.session, invitation_id)

    def get_pending_invitations(self, user_id: int) -> List[ChatMessage]:
        """Get pending invitation messages for a user."""
        # This would need to be implemented in the repository
        # For now, return empty list
        return []
