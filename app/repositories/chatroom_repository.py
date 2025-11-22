"""ChatRoom repository implementation."""

from typing import List, Optional
from sqlmodel import Session, select

from app.models.chatroom import ChatRoom, ChatRoomCreate
from app.repositories.base import BaseRepository


class ChatRoomRepository(BaseRepository[ChatRoom, ChatRoomCreate, ChatRoomCreate]):
    """Repository for ChatRoom model operations."""

    def __init__(self, session: Session):
        super().__init__(ChatRoom, session)

    def create_with_session(
        self, session: Session, *, obj_in: ChatRoomCreate
    ) -> ChatRoom:
        """Create a new chat room with explicit session."""
        db_obj = ChatRoom.model_validate(obj_in)
        session.add(db_obj)
        session.commit()
        session.refresh(db_obj)
        return db_obj

    def get_by_user(self, session: Session, user_id: int) -> List[ChatRoom]:
        """Get all chat rooms for a user (either as user1 or user2)."""
        statement = select(ChatRoom).where(
            (ChatRoom.user1_id == user_id) | (ChatRoom.user2_id == user_id)
        )
        result = list(session.exec(statement).all())
        return result

    def get_by_users(
        self, session: Session, user1_id: int, user2_id: int
    ) -> Optional[ChatRoom]:
        """Get chat room between two specific users."""
        statement = select(ChatRoom).where(
            ((ChatRoom.user1_id == user1_id) & (ChatRoom.user2_id == user2_id))
            | ((ChatRoom.user1_id == user2_id) & (ChatRoom.user2_id == user1_id))
        )
        result = session.exec(statement).first()
        return result

    def get_by_restaurant(self, session: Session, restaurant: str) -> List[ChatRoom]:
        """Get all chat rooms for a specific restaurant."""
        statement = select(ChatRoom).where(ChatRoom.restaurant == restaurant)
        result = list(session.exec(statement).all())
        return result
