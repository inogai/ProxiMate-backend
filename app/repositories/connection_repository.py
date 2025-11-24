"""Connection repository implementation."""

from typing import List, Optional, TypedDict
from sqlmodel import Session, select

from app.models.connection import Connection, ConnectionCreate, TwoHopConnection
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

    def get_2hop_users(self, session: Session, user_id: int) -> List[TwoHopConnection]:
        """Get 2-hop users with their intermediate 1-hop connections.
        
        Returns a list of dictionaries with:
        - two_hop_user_id: The 2-hop user ID
        - one_hop_user_id: The intermediate 1-hop user ID that connects them
        """
        # Get direct connections
        direct_connections = self.get_by_user(session, user_id, status="accepted")
        connected_user_ids: set[int] = set()
        for conn in direct_connections:
            connected_user_ids.add(conn.user1_id)
            connected_user_ids.add(conn.user2_id)
        connected_user_ids.discard(user_id)

        # For each connected user, get their connections
        two_hop_results: list[TwoHopConnection] = []
        for one_hop_user_id in connected_user_ids:
            conn_conns = self.get_by_user(session, one_hop_user_id, status="accepted")
            for c in conn_conns:
                # Determine which user is the 2-hop user
                two_hop_user_id = c.user2_id if c.user1_id == one_hop_user_id else c.user1_id
                
                # Skip if it's the original user or a direct connection
                if two_hop_user_id == user_id or two_hop_user_id in connected_user_ids:
                    continue
                    
                two_hop_results.append({
                    "two_hop_user_id": two_hop_user_id,
                    "one_hop_user_id": one_hop_user_id
                })

        return two_hop_results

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
