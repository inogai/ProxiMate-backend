"""Connection service implementation."""

from typing import List, Optional, TypedDict
from sqlmodel import Session

from app.models.connection import Connection, ConnectionCreate
from app.repositories.connection_repository import ConnectionRepository


class TwoHopConnection(TypedDict):
    """TypedDict for 2-hop connection results."""
    two_hop_user_id: int
    one_hop_user_id: int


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
        status: str = "pending",
    ) -> Connection:
        """Create a new connection between two users."""
        connection_data = ConnectionCreate(
            user1_id=user1_id,
            user2_id=user2_id,
            invitation_id=invitation_id,
            status=status,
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
        return connection is not None and connection.status == "accepted"

    def get_user_connections_accepted(self, user_id: int) -> list[Connection]:
        """Get all accepted connections for a user (1-hop)."""
        return self.repository.get_by_user(self.session, user_id, status="accepted")

    def get_user_connections_pending(self, user_id: int) -> list[Connection]:
        """Get all pending connections for a user."""
        return self.repository.get_by_user(self.session, user_id, status="pending")

    def get_2hop_user_ids(self, user_id: int) -> list[TwoHopConnection]:
        """Get 2-hop users with their intermediate 1-hop connections.
        
        Returns a list of dictionaries with:
        - two_hop_user_id: The 2-hop user ID
        - one_hop_user_id: The intermediate 1-hop user ID that connects them
        """
        return self.repository.get_2hop_users(self.session, user_id)

    def update_connection_status(self, connection_id: str, status: str) -> Optional[Connection]:
        """Update the status of a connection."""
        connection = self.get_connection_by_id(connection_id)
        if connection:
            connection.status = status
            self.session.add(connection)
            self.session.commit()
            self.session.refresh(connection)
            return connection
        return None
