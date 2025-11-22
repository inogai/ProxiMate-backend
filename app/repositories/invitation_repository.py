"""Invitation repository implementation."""

from typing import List, Optional
from sqlmodel import Session, select

from app.models.invitation import Invitation, InvitationCreate
from app.repositories.base import BaseRepository


class InvitationRepository(
    BaseRepository[Invitation, InvitationCreate, InvitationCreate]
):
    """Repository for Invitation model operations."""

    def __init__(self, session: Session):
        super().__init__(Invitation, session)

    def create_with_session(
        self, session: Session, *, obj_in: InvitationCreate
    ) -> Invitation:
        """Create a new invitation with explicit session."""
        db_obj = Invitation.model_validate(obj_in)
        session.add(db_obj)
        session.commit()
        session.refresh(db_obj)
        return db_obj

    def get_by_sender(self, session: Session, sender_id: int) -> List[Invitation]:
        """Get all invitations sent by a user."""
        statement = select(Invitation).where(Invitation.sender_id == sender_id)
        result = list(session.exec(statement).all())
        return result

    def get_by_receiver(self, session: Session, receiver_id: int) -> List[Invitation]:
        """Get all invitations received by a user."""
        statement = select(Invitation).where(Invitation.receiver_id == receiver_id)
        result = list(session.exec(statement).all())
        return result

    def get_by_activity(self, session: Session, activity_id: str) -> List[Invitation]:
        """Get all invitations for an activity."""
        statement = select(Invitation).where(Invitation.activity_id == activity_id)
        result = list(session.exec(statement).all())
        return result

    def get_by_status(self, session: Session, status: str) -> List[Invitation]:
        """Get all invitations with a specific status."""
        statement = select(Invitation).where(Invitation.status == status)
        result = list(session.exec(statement).all())
        return result

    def get_by_users(
        self, session: Session, sender_id: int, receiver_id: int
    ) -> Optional[Invitation]:
        """Get invitation between two specific users."""
        statement = select(Invitation).where(
            (Invitation.sender_id == sender_id)
            & (Invitation.receiver_id == receiver_id)
        )
        result = session.exec(statement).first()
        return result

    def get_pending_for_user(
        self, session: Session, receiver_id: int
    ) -> List[Invitation]:
        """Get all pending invitations for a user."""
        statement = select(Invitation).where(
            (Invitation.receiver_id == receiver_id) & (Invitation.status == "pending")
        )
        result = list(session.exec(statement).all())
        return result
