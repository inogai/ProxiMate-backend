"""ChatRoom service implementation."""

from typing import List, Optional, Dict, Any
from sqlmodel import Session

from app.models.chatroom import ChatRoom, ChatRoomCreate, ChatMessageCreate
from app.repositories.chatroom_repository import ChatRoomRepository
from app.repositories.chatmessage_repository import ChatMessageRepository
import json


class ChatRoomService:
    """Service for ChatRoom business logic."""

    def __init__(self, session: Session):
        self.session = session
        self.repository = ChatRoomRepository(session)

    def create_chatroom_with_invitation(
        self,
        *,
        obj_in: ChatRoomCreate,
        invitation_data: Optional[Dict[str, Any]] = None,
    ) -> ChatRoom:
        """Create a new chat room with optional initial invitation message."""
        # Check if chat room already exists between these users
        existing = self.repository.get_by_users(
            self.session, obj_in.user1_id, obj_in.user2_id
        )
        if existing:
            raise ValueError(
                f"Chat room already exists between user {obj_in.user1_id} and user {obj_in.user2_id}"
            )

        chatroom = self.repository.create_with_session(self.session, obj_in=obj_in)

        # Create initial invitation message if provided and valid
        if invitation_data and "sender_id" in invitation_data:
            message_repo = ChatMessageRepository(self.session)
            invitation_message = ChatMessageCreate(
                chat_room_id=chatroom.id,
                sender_id=invitation_data["sender_id"],
                text="Invitation to meet up",
                is_mine=False,
                message_type="invitation",
                invitation_data=json.dumps(invitation_data),
            )
            message_repo.create_with_session(self.session, obj_in=invitation_message)

        return chatroom

    def create_chat_room(self, *, obj_in: ChatRoomCreate) -> ChatRoom:
        """Create a new chat room."""
        # Ensure is_closed is set
        if not hasattr(obj_in, "is_closed"):
            obj_in.is_closed = False
        return self.create_chatroom_with_invitation(obj_in=obj_in)

    def get_chat_room_by_id(self, chat_room_id: str) -> Optional[ChatRoom]:
        """Get chat room by ID."""
        return self.repository.get(chat_room_id)

    def get_all_chat_rooms(self, skip: int = 0, limit: int = 100) -> List[ChatRoom]:
        """Get all chat rooms with pagination."""
        return self.repository.get_multi(skip=skip, limit=limit)

    def update_chat_room(
        self, *, chat_room_id: str, obj_in: Dict[str, Any]
    ) -> Optional[ChatRoom]:
        """Update an existing chat room."""
        chat_room = self.repository.get(chat_room_id)
        if not chat_room:
            return None

        return self.repository.update(db_obj=chat_room, obj_in=obj_in)

    def delete_chat_room(self, chat_room_id: str) -> Optional[ChatRoom]:
        """Delete a chat room by ID."""
        return self.repository.delete(id=chat_room_id)

    def get_user_chat_rooms(self, user_id: int) -> List[ChatRoom]:
        """Get all chat rooms for a user."""
        return self.repository.get_by_user(self.session, user_id)

    def get_chat_room_between_users(
        self, user1_id: int, user2_id: int
    ) -> Optional[ChatRoom]:
        """Get chat room between two specific users."""
        return self.repository.get_by_users(self.session, user1_id, user2_id)

    def get_chat_rooms_by_restaurant(self, restaurant: str) -> List[ChatRoom]:
        """Get all chat rooms for a specific restaurant."""
        return self.repository.get_by_restaurant(self.session, restaurant)

    def close_chat_room(self, chat_room_id: str) -> Optional[ChatRoom]:
        """Close a chat room (mark as closed)."""
        return self.update_chat_room(
            chat_room_id=chat_room_id, obj_in={"is_closed": True}
        )

    def get_or_create_chat_room(
        self, user1_id: int, user2_id: int, restaurant: str
    ) -> ChatRoom:
        """Get existing chat room between users or create a new one."""
        existing = self.repository.get_by_users(self.session, user1_id, user2_id)
        if existing:
            return existing

        chat_room_data = ChatRoomCreate(
            user1_id=user1_id, user2_id=user2_id, restaurant=restaurant, is_closed=False
        )
        return self.create_chat_room(obj_in=chat_room_data)
