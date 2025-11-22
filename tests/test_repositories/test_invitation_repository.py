"""Tests for Invitation repository."""

import pytest
from sqlmodel import Session

from app.models.invitation import Invitation, InvitationCreate
from app.repositories.invitation_repository import InvitationRepository


class TestInvitationRepository:
    """Test cases for InvitationRepository."""

    def test_create_invitation(self, db_session: Session):
        """Test creating a new invitation."""
        repo = InvitationRepository(db_session)
        invitation_data = InvitationCreate(
            sender_id=1,
            receiver_id=2,
            activity_id="activity-123",
            restaurant="Test Restaurant",
            status="pending",
        )

        invitation = repo.create_with_session(db_session, obj_in=invitation_data)

        assert invitation.id is not None
        assert invitation.sender_id == 1
        assert invitation.receiver_id == 2
        assert invitation.activity_id == "activity-123"
        assert invitation.restaurant == "Test Restaurant"
        assert invitation.status == "pending"
        assert invitation.created_at is not None

    def test_get_by_id(self, db_session: Session):
        """Test getting invitation by ID."""
        repo = InvitationRepository(db_session)
        invitation_data = InvitationCreate(
            sender_id=1,
            receiver_id=2,
            activity_id="activity-123",
            restaurant="Test Restaurant",
        )

        created = repo.create_with_session(db_session, obj_in=invitation_data)
        retrieved = repo.get(created.id)

        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.sender_id == created.sender_id

    def test_get_by_sender(self, db_session: Session):
        """Test getting invitations by sender."""
        repo = InvitationRepository(db_session)

        # Create invitations from same sender
        invitation1 = InvitationCreate(
            sender_id=1,
            receiver_id=2,
            activity_id="activity-1",
            restaurant="Restaurant 1",
        )
        invitation2 = InvitationCreate(
            sender_id=1,
            receiver_id=3,
            activity_id="activity-2",
            restaurant="Restaurant 2",
        )
        invitation3 = InvitationCreate(
            sender_id=2,
            receiver_id=3,
            activity_id="activity-3",
            restaurant="Restaurant 3",
        )

        repo.create_with_session(db_session, obj_in=invitation1)
        repo.create_with_session(db_session, obj_in=invitation2)
        repo.create_with_session(db_session, obj_in=invitation3)

        sender_invitations = repo.get_by_sender(db_session, 1)

        assert len(sender_invitations) == 2
        assert all(inv.sender_id == 1 for inv in sender_invitations)

    def test_update_invitation(self, db_session: Session):
        """Test updating an invitation."""
        repo = InvitationRepository(db_session)
        invitation_data = InvitationCreate(
            sender_id=1,
            receiver_id=2,
            activity_id="activity-123",
            restaurant="Test Restaurant",
            status="pending",
        )

        invitation = repo.create_with_session(db_session, obj_in=invitation_data)
        updated = repo.update(
            db_obj=invitation, obj_in={"status": "accepted", "chat_opened": True}
        )

        assert updated.status == "accepted"
        assert updated.chat_opened is True

    def test_delete_invitation(self, db_session: Session):
        """Test deleting an invitation."""
        repo = InvitationRepository(db_session)
        invitation_data = InvitationCreate(
            sender_id=1,
            receiver_id=2,
            activity_id="activity-123",
            restaurant="Test Restaurant",
        )

        invitation = repo.create_with_session(db_session, obj_in=invitation_data)
        deleted = repo.delete(id=invitation.id)

        assert deleted is not None
        assert repo.get(invitation.id) is None
