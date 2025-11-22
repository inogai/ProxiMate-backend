"""Invitation service implementation."""

from typing import List, Optional
from sqlmodel import Session

from app.models.invitation import Invitation, InvitationCreate
from app.repositories.invitation_repository import InvitationRepository


class InvitationService:
    """Service for Invitation business logic."""

    def __init__(self, session: Session):
        self.session = session
        self.repository = InvitationRepository(session)

    def create_invitation(self, *, obj_in: InvitationCreate) -> Invitation:
        """Create a new invitation."""
        # Check if invitation already exists between these users for this activity
        existing = self.repository.get_by_users(
            self.session, obj_in.sender_id, obj_in.receiver_id
        )
        if existing and existing.activity_id == obj_in.activity_id:
            raise ValueError(
                f"Invitation already exists between user {obj_in.sender_id} and user {obj_in.receiver_id} for activity {obj_in.activity_id}"
            )

        return self.repository.create_with_session(self.session, obj_in=obj_in)

    def get_invitation_by_id(self, invitation_id: str) -> Optional[Invitation]:
        """Get invitation by ID."""
        return self.repository.get(invitation_id)

    def get_all_invitations(self, skip: int = 0, limit: int = 100) -> List[Invitation]:
        """Get all invitations with pagination."""
        return self.repository.get_multi(skip=skip, limit=limit)

    def update_invitation(
        self, *, invitation_id: str, obj_in: dict
    ) -> Optional[Invitation]:
        """Update an existing invitation."""
        invitation = self.repository.get(invitation_id)
        if not invitation:
            return None

        # Validate status transitions
        if "status" in obj_in:
            new_status = obj_in["status"]
            valid_statuses = ["pending", "accepted", "declined"]
            if new_status not in valid_statuses:
                raise ValueError(
                    f"Invalid status: {new_status}. Must be one of {valid_statuses}"
                )

        return self.repository.update(db_obj=invitation, obj_in=obj_in)

    def delete_invitation(self, invitation_id: str) -> Optional[Invitation]:
        """Delete an invitation by ID."""
        return self.repository.delete(id=invitation_id)

    def get_sent_invitations(self, sender_id: int) -> List[Invitation]:
        """Get all invitations sent by a user."""
        return self.repository.get_by_sender(self.session, sender_id)

    def get_received_invitations(self, receiver_id: int) -> List[Invitation]:
        """Get all invitations received by a user."""
        return self.repository.get_by_receiver(self.session, receiver_id)

    def get_activity_invitations(self, activity_id: str) -> List[Invitation]:
        """Get all invitations for an activity."""
        return self.repository.get_by_activity(self.session, activity_id)

    def get_invitations_by_status(self, status: str) -> List[Invitation]:
        """Get all invitations with a specific status."""
        return self.repository.get_by_status(self.session, status)

    def get_pending_invitations(self, receiver_id: int) -> List[Invitation]:
        """Get all pending invitations for a user."""
        return self.repository.get_pending_for_user(self.session, receiver_id)

    def accept_invitation(self, invitation_id: str) -> Optional[Invitation]:
        """Accept an invitation."""
        return self.update_invitation(
            invitation_id=invitation_id, obj_in={"status": "accepted"}
        )

    def decline_invitation(self, invitation_id: str) -> Optional[Invitation]:
        """Decline an invitation."""
        return self.update_invitation(
            invitation_id=invitation_id, obj_in={"status": "declined"}
        )

    def mark_name_card_collected(self, invitation_id: str) -> Optional[Invitation]:
        """Mark that name card has been collected."""
        return self.update_invitation(
            invitation_id=invitation_id, obj_in={"name_card_collected": True}
        )

    def mark_chat_opened(self, invitation_id: str) -> Optional[Invitation]:
        """Mark that chat has been opened."""
        return self.update_invitation(
            invitation_id=invitation_id, obj_in={"chat_opened": True}
        )
