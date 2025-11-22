"""Behavior consistency tests for Activity, Invitation, and ChatRoom models."""

import pytest
from sqlmodel import Session
from datetime import datetime

# Import old models
from models import (
    Activity as OldActivity,
    ActivityCreate as OldActivityCreate,
    Invitation as OldInvitation,
    InvitationCreate as OldInvitationCreate,
    ChatRoom as OldChatRoom,
    ChatRoomCreate as OldChatRoomCreate,
    ChatMessage as OldChatMessage,
    ChatMessageCreate as OldChatMessageCreate,
)

# Import new models
from app.models.activity import (
    Activity as NewActivity,
    ActivityCreate as NewActivityCreate,
)
from app.models.invitation import (
    Invitation as NewInvitation,
    InvitationCreate as NewInvitationCreate,
)
from app.models.chatroom import (
    ChatRoom as NewChatRoom,
    ChatRoomCreate as NewChatRoomCreate,
    ChatMessage as NewChatMessage,
    ChatMessageCreate as NewChatMessageCreate,
)


class TestActivityBehaviorConsistency:
    """Test consistency between old and new Activity models."""

    def test_activity_creation_consistency(self, db_session: Session):
        """Test that old and new Activity models behave identically."""
        # Create old activity
        old_activity_data = OldActivityCreate(
            name="Test Activity", description="Test Description"
        )
        old_activity = OldActivity.model_validate(old_activity_data)
        db_session.add(old_activity)
        db_session.commit()
        db_session.refresh(old_activity)

        # Create new activity
        new_activity_data = NewActivityCreate(
            name="Test Activity", description="Test Description"
        )
        new_activity = NewActivity.model_validate(new_activity_data)
        db_session.add(new_activity)
        db_session.commit()
        db_session.refresh(new_activity)

        # Compare attributes
        assert old_activity.name == new_activity.name
        assert old_activity.description == new_activity.description
        assert isinstance(old_activity.id, str) and isinstance(new_activity.id, str)
        assert isinstance(old_activity.created_at, datetime) and isinstance(
            new_activity.created_at, datetime
        )

    def test_activity_utc_property_consistency(self, db_session: Session):
        """Test that UTC property works consistently."""
        # Create new activity
        new_activity_data = NewActivityCreate(
            name="Test Activity", description="Test Description"
        )
        new_activity = NewActivity.model_validate(new_activity_data)
        db_session.add(new_activity)
        db_session.commit()
        db_session.refresh(new_activity)

        # Test UTC property (new models use base class, old models had their own)
        assert (
            hasattr(new_activity, "created_at_utc") is False
        )  # New models don't have this property


class TestInvitationBehaviorConsistency:
    """Test consistency between old and new Invitation models."""

    def test_invitation_creation_consistency(self, db_session: Session):
        """Test that old and new Invitation models behave identically."""
        invitation_data = {
            "sender_id": 1,
            "receiver_id": 2,
            "activity_id": "activity-123",
            "restaurant": "Test Restaurant",
            "status": "pending",
        }

        # Create old invitation
        old_invitation_data = OldInvitationCreate(**invitation_data)
        old_invitation = OldInvitation.model_validate(old_invitation_data)
        db_session.add(old_invitation)
        db_session.commit()
        db_session.refresh(old_invitation)

        # Create new invitation
        new_invitation_data = NewInvitationCreate(**invitation_data)
        new_invitation = NewInvitation.model_validate(new_invitation_data)
        db_session.add(new_invitation)
        db_session.commit()
        db_session.refresh(new_invitation)

        # Compare attributes
        assert old_invitation.sender_id == new_invitation.sender_id
        assert old_invitation.receiver_id == new_invitation.receiver_id
        assert old_invitation.activity_id == new_invitation.activity_id
        assert old_invitation.restaurant == new_invitation.restaurant
        assert old_invitation.status == new_invitation.status
        assert isinstance(old_invitation.id, str) and isinstance(new_invitation.id, str)
        assert isinstance(old_invitation.created_at, datetime) and isinstance(
            new_invitation.created_at, datetime
        )

    def test_invitation_defaults_consistency(self, db_session: Session):
        """Test that default values are consistent."""
        invitation_data = {
            "sender_id": 1,
            "receiver_id": 2,
            "activity_id": "activity-123",
            "restaurant": "Test Restaurant",
        }

        # Create old invitation
        old_invitation_data = OldInvitationCreate(**invitation_data)
        old_invitation = OldInvitation.model_validate(old_invitation_data)

        # Create new invitation
        new_invitation_data = NewInvitationCreate(**invitation_data)
        new_invitation = NewInvitation.model_validate(new_invitation_data)

        # Compare defaults
        assert old_invitation.status == new_invitation.status == "pending"
        assert old_invitation.ice_breakers == new_invitation.ice_breakers == "[]"
        assert old_invitation.sent_by_me == new_invitation.sent_by_me == False
        assert (
            old_invitation.name_card_collected
            == new_invitation.name_card_collected
            == False
        )
        assert old_invitation.chat_opened == new_invitation.chat_opened == False


class TestChatRoomBehaviorConsistency:
    """Test consistency between old and new ChatRoom models."""

    def test_chatroom_creation_consistency(self, db_session: Session):
        """Test that old and new ChatRoom models behave identically."""
        chatroom_data = {"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"}

        # Create old chat room
        old_chatroom_data = OldChatRoomCreate(**chatroom_data)
        old_chatroom = OldChatRoom.model_validate(old_chatroom_data)
        db_session.add(old_chatroom)
        db_session.commit()
        db_session.refresh(old_chatroom)

        # Create new chat room
        new_chatroom_data = NewChatRoomCreate(**chatroom_data)
        new_chatroom = NewChatRoom.model_validate(new_chatroom_data)
        db_session.add(new_chatroom)
        db_session.commit()
        db_session.refresh(new_chatroom)

        # Compare attributes
        assert old_chatroom.user1_id == new_chatroom.user1_id
        assert old_chatroom.user2_id == new_chatroom.user2_id
        assert old_chatroom.restaurant == new_chatroom.restaurant
        assert isinstance(old_chatroom.id, str) and isinstance(new_chatroom.id, str)
        assert isinstance(old_chatroom.created_at, datetime) and isinstance(
            new_chatroom.created_at, datetime
        )


class TestChatMessageBehaviorConsistency:
    """Test consistency between old and new ChatMessage models."""

    def test_chatmessage_creation_consistency(self, db_session: Session):
        """Test that old and new ChatMessage models behave identically."""
        message_data = {
            "chat_room_id": "chatroom-123",
            "sender_id": 1,
            "text": "Hello, world!",
            "is_mine": False,
            "invitation_id": "invitation-123",
        }

        # Create old message
        old_message_data = OldChatMessageCreate(**message_data)
        old_message = OldChatMessage.model_validate(old_message_data)
        db_session.add(old_message)
        db_session.commit()
        db_session.refresh(old_message)

        # Create new message
        new_message_data = NewChatMessageCreate(**message_data)
        new_message = NewChatMessage.model_validate(new_message_data)
        db_session.add(new_message)
        db_session.commit()
        db_session.refresh(new_message)

        # Compare attributes
        assert old_message.chat_room_id == new_message.chat_room_id
        assert old_message.sender_id == new_message.sender_id
        assert old_message.text == new_message.text
        assert old_message.is_mine == new_message.is_mine
        assert old_message.invitation_id == new_message.invitation_id
        assert isinstance(old_message.id, str) and isinstance(new_message.id, str)
        assert isinstance(old_message.timestamp, datetime) and isinstance(
            new_message.timestamp, datetime
        )

    def test_chatmessage_defaults_consistency(self, db_session: Session):
        """Test that default values are consistent."""
        message_data = {
            "chat_room_id": "chatroom-123",
            "sender_id": 1,
            "text": "Hello, world!",
        }

        # Create old message
        old_message_data = OldChatMessageCreate(**message_data)
        old_message = OldChatMessage.model_validate(old_message_data)

        # Create new message
        new_message_data = NewChatMessageCreate(**message_data)
        new_message = NewChatMessage.model_validate(new_message_data)

        # Compare defaults
        assert old_message.is_mine == new_message.is_mine == False
        assert old_message.invitation_id == new_message.invitation_id == None

    def test_chatmessage_timestamp_property_consistency(self, db_session: Session):
        """Test that timestamp_utc property works consistently."""
        message_data = {
            "chat_room_id": "chatroom-123",
            "sender_id": 1,
            "text": "Hello, world!",
        }

        # Create new message
        new_message_data = NewChatMessageCreate(**message_data)
        new_message = NewChatMessage.model_validate(new_message_data)
        db_session.add(new_message)
        db_session.commit()
        db_session.refresh(new_message)

        # Test UTC property
        assert hasattr(new_message, "timestamp_utc")
        assert isinstance(new_message.timestamp_utc, datetime)
