"""Connection repository implementation."""

from typing import List, Optional
from sqlmodel import Session, select

from app.models.connection import Connection, ConnectionCreate
from app.repositories.base import BaseRepository


class ConnectionRepository(
    BaseRepository[Connection, ConnectionCreate, ConnectionCreate]
):
    """Repository for Connection model operations."""

    def __init__(self, session: Session):
        super().__init__(Connection, session)

    def get_by_users(
        self, session: Session, user1_id: int, user2_id: int
    ) -> Optional[Connection]:
        """Get connection between two users (order doesn't matter)."""
        statement = select(Connection).where(
            ((Connection.user1_id == user1_id) & (Connection.user2_id == user2_id))
            | ((Connection.user1_id == user2_id) & (Connection.user2_id == user1_id))
        )
        result = session.exec(statement).first()
        return result

    def get_by_user(self, session: Session, user_id: int, status: str = "accepted") -> List[Connection]:
        """Get all connections for a user filtered by status."""
        statement = select(Connection).where(
            ((Connection.user1_id == user_id) | (Connection.user2_id == user_id)) &
            (Connection.status == status)
        )
        result = list(session.exec(statement).all())
        return result

    def get_by_invitation(
        self, session: Session, invitation_id: str
    ) -> Optional[Connection]:
        """Get connection created by a specific invitation."""
        statement = select(Connection).where(Connection.invitation_id == invitation_id)
        result = session.exec(statement).first()
        return result

    def get_2hop_users(self, session: Session, user_id: int) -> List[int]:
        """Get 2-hop user IDs (users connected to direct connections, excluding self)."""
        # Get direct connections
        direct_connections = self.get_by_user(session, user_id, status="accepted")
        connected_user_ids = set()
        for conn in direct_connections:
            connected_user_ids.add(conn.user1_id)
            connected_user_ids.add(conn.user2_id)
        connected_user_ids.discard(user_id)

        # For each connected user, get their connections
        two_hop_users = set()
        for conn_user_id in connected_user_ids:
            conn_conns = self.get_by_user(session, conn_user_id, status="accepted")
            for c in conn_conns:
                two_hop_users.add(c.user1_id)
                two_hop_users.add(c.user2_id)

        # Remove self and direct connections
        two_hop_users.discard(user_id)
        two_hop_users -= connected_user_ids

        return list(two_hop_users)

    def create_with_session(
        self, session: Session, *, obj_in: ConnectionCreate
    ) -> Connection:
        """Create a new connection with explicit session."""
        # Check if connection already exists
        existing = self.get_by_users(session, obj_in.user1_id, obj_in.user2_id)
        if existing:
            return existing

        db_obj = Connection.model_validate(obj_in)
        session.add(db_obj)
        session.commit()
        session.refresh(db_obj)
        return db_obj
