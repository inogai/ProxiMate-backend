"""ChatMessage repository implementation."""

from typing import List, Optional
from sqlmodel import Session, select

from app.models.chatroom import ChatMessage, ChatMessageCreate
from app.repositories.base import BaseRepository


class ChatMessageRepository(
    BaseRepository[ChatMessage, ChatMessageCreate, ChatMessageCreate]
):
    """Repository for ChatMessage model operations."""

    def __init__(self, session: Session):
        super().__init__(ChatMessage, session)

    def create_with_session(
        self, session: Session, *, obj_in: ChatMessageCreate
    ) -> ChatMessage:
        """Create a new chat message with explicit session."""
        db_obj = ChatMessage.model_validate(obj_in)
        session.add(db_obj)
        session.commit()
        session.refresh(db_obj)
        return db_obj

    def get_by_chat_room(
        self, session: Session, chat_room_id: str, skip: int = 0, limit: int = 100
    ) -> List[ChatMessage]:
        """Get all messages in a chat room with pagination."""
        statement = (
            select(ChatMessage)
            .where(ChatMessage.chat_room_id == chat_room_id)
            .offset(skip)
            .limit(limit)
        )
        result = list(session.exec(statement).all())
        return result

    def get_by_sender(self, session: Session, sender_id: int) -> List[ChatMessage]:
        """Get all messages sent by a user."""
        statement = select(ChatMessage).where(ChatMessage.sender_id == sender_id)
        result = list(session.exec(statement).all())
        return result

    def get_invitation_messages(
        self, session: Session, chat_room_id: str
    ) -> List[ChatMessage]:
        """Get all invitation messages in a chat room."""
        statement = select(ChatMessage).where(
            (ChatMessage.chat_room_id == chat_room_id)
            & (ChatMessage.message_type == "invitation")
        )
        result = list(session.exec(statement).all())
        return result

    def get_by_invitation(
        self, session: Session, invitation_id: str
    ) -> List[ChatMessage]:
        """Get all messages related to an invitation."""
        statement = select(ChatMessage).where(
            ChatMessage.invitation_id == invitation_id
        )
        result = list(session.exec(statement).all())
        return result

    def get_latest_message(
        self, session: Session, chat_room_id: str
    ) -> Optional[ChatMessage]:
        """Get the latest message in a chat room."""
        statement = (
            select(ChatMessage)
            .where(ChatMessage.chat_room_id == chat_room_id)
            .order_by(ChatMessage.timestamp.desc())
            .limit(1)
        )
        result = session.exec(statement).first()
        return result
