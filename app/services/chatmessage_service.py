"""ChatMessage service implementation."""

from typing import List, Optional
from sqlmodel import Session

from app.models.chatroom import ChatMessage, ChatMessageCreate
from app.repositories.chatmessage_repository import ChatMessageRepository


class ChatMessageService:
    """Service for ChatMessage business logic."""

    def __init__(self, session: Session):
        self.session = session
        self.repository = ChatMessageRepository(session)

    def create_message(self, *, obj_in: ChatMessageCreate) -> ChatMessage:
        """Create a new chat message."""
        return self.repository.create_with_session(self.session, obj_in=obj_in)

    def get_message_by_id(self, message_id: str) -> Optional[ChatMessage]:
        """Get chat message by ID."""
        return self.repository.get(message_id)

    def get_all_messages(self, skip: int = 0, limit: int = 100) -> List[ChatMessage]:
        """Get all messages with pagination."""
        return self.repository.get_multi(skip=skip, limit=limit)

    def update_message(self, *, message_id: str, obj_in: dict) -> Optional[ChatMessage]:
        """Update an existing chat message."""
        message = self.repository.get(message_id)
        if not message:
            return None

        return self.repository.update(db_obj=message, obj_in=obj_in)

    def delete_message(self, message_id: str) -> Optional[ChatMessage]:
        """Delete a chat message by ID."""
        return self.repository.delete(id=message_id)

    def get_chat_room_messages(
        self, chat_room_id: str, skip: int = 0, limit: int = 100
    ) -> List[ChatMessage]:
        """Get all messages in a chat room."""
        return self.repository.get_by_chat_room(self.session, chat_room_id, skip, limit)

    def get_user_messages(self, sender_id: int) -> List[ChatMessage]:
        """Get all messages sent by a user."""
        return self.repository.get_by_sender(self.session, sender_id)

    def get_invitation_messages(self, invitation_id: str) -> List[ChatMessage]:
        """Get all messages related to an invitation."""
        return self.repository.get_by_invitation(self.session, invitation_id)

    def get_latest_message(self, chat_room_id: str) -> Optional[ChatMessage]:
        """Get the latest message in a chat room."""
        return self.repository.get_latest_message(self.session, chat_room_id)

    def send_message(
        self,
        chat_room_id: str,
        sender_id: int,
        text: str,
        is_mine: bool = False,
        invitation_id: Optional[str] = None,
        message_type: str = "text",
    ) -> ChatMessage:
        """Send a message in a chat room."""
        message_data = ChatMessageCreate(
            chat_room_id=chat_room_id,
            sender_id=sender_id,
            text=text,
            is_mine=is_mine,
            invitation_id=invitation_id,
            message_type=message_type,
        )
        return self.create_message(obj_in=message_data)
