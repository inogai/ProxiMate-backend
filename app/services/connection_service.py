"""Connection service implementation."""

from typing import List, Optional
from sqlmodel import Session

from app.models.connection import Connection, ConnectionCreate
from app.repositories.connection_repository import ConnectionRepository


class ConnectionService:
    """Service for Connection business logic."""

    def __init__(self, session: Session):
        self.session = session
        self.repository = ConnectionRepository(session)

    def create_connection(
        self,
        *,
        user1_id: int,
        user2_id: int,
        invitation_id: str,
    ) -> Connection:
        """Create a new connection between two users."""
        connection_data = ConnectionCreate(
            user1_id=user1_id,
            user2_id=user2_id,
            invitation_id=invitation_id,
        )
        return self.repository.create_with_session(self.session, obj_in=connection_data)

    def get_connection_by_id(self, connection_id: str) -> Optional[Connection]:
        """Get connection by ID."""
        return self.repository.get(connection_id)

    def get_connection_between_users(
        self, user1_id: int, user2_id: int
    ) -> Optional[Connection]:
        """Get connection between two users."""
        return self.repository.get_by_users(self.session, user1_id, user2_id)

    def get_user_connections(self, user_id: int) -> List[Connection]:
        """Get all connections for a user."""
        return self.repository.get_by_user(self.session, user_id)

    def get_connection_by_invitation(self, invitation_id: str) -> Optional[Connection]:
        """Get connection created by a specific invitation."""
        return self.repository.get_by_invitation(self.session, invitation_id)

    def get_all_connections(self, skip: int = 0, limit: int = 100) -> List[Connection]:
        """Get all connections with pagination."""
        return self.repository.get_multi(skip=skip, limit=limit)

    def are_users_connected(self, user1_id: int, user2_id: int) -> bool:
        """Check if two users are connected."""
        connection = self.get_connection_between_users(user1_id, user2_id)
        return connection is not None
