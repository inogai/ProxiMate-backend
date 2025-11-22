"""ChatRoom service implementation."""

from typing import List, Optional
from sqlmodel import Session

from app.models.chatroom import ChatRoom, ChatRoomCreate
from app.repositories.chatroom_repository import ChatRoomRepository


class ChatRoomService:
    """Service for ChatRoom business logic."""

    def __init__(self, session: Session):
        self.session = session
        self.repository = ChatRoomRepository(session)

    def create_chat_room(self, *, obj_in: ChatRoomCreate) -> ChatRoom:
        """Create a new chat room."""
        # Check if chat room already exists between these users
        existing = self.repository.get_by_users(
            self.session, obj_in.user1_id, obj_in.user2_id
        )
        if existing:
            raise ValueError(
                f"Chat room already exists between user {obj_in.user1_id} and user {obj_in.user2_id}"
            )

        return self.repository.create_with_session(self.session, obj_in=obj_in)

    def get_chat_room_by_id(self, chat_room_id: str) -> Optional[ChatRoom]:
        """Get chat room by ID."""
        return self.repository.get(chat_room_id)

    def get_all_chat_rooms(self, skip: int = 0, limit: int = 100) -> List[ChatRoom]:
        """Get all chat rooms with pagination."""
        return self.repository.get_multi(skip=skip, limit=limit)

    def update_chat_room(
        self, *, chat_room_id: str, obj_in: dict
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

    def get_or_create_chat_room(
        self, user1_id: int, user2_id: int, restaurant: str
    ) -> ChatRoom:
        """Get existing chat room between users or create a new one."""
        existing = self.repository.get_by_users(self.session, user1_id, user2_id)
        if existing:
            return existing

        chat_room_data = ChatRoomCreate(
            user1_id=user1_id, user2_id=user2_id, restaurant=restaurant
        )
        return self.create_chat_room(obj_in=chat_room_data)
