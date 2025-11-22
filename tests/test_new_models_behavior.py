"""Behavior consistency tests for new models only."""

import pytest
from sqlmodel import Session
from datetime import datetime

# Import new models only
from app.models.activity import Activity, ActivityCreate
from app.models.invitation import Invitation, InvitationCreate
from app.models.chatroom import ChatRoom, ChatRoomCreate, ChatMessage, ChatMessageCreate


class TestNewModelsBehavior:
    """Test behavior of new models to ensure they work correctly."""

    def test_activity_model_behavior(self, db_session: Session):
        """Test Activity model behavior."""
        # Create activity
        activity_data = ActivityCreate(
            name="Test Activity", description="Test Description"
        )
        activity = Activity.model_validate(activity_data)
        db_session.add(activity)
        db_session.commit()
        db_session.refresh(activity)

        # Verify attributes
        assert activity.name == "Test Activity"
        assert activity.description == "Test Description"
        assert isinstance(activity.id, str)
        assert isinstance(activity.created_at, datetime)

    def test_invitation_model_behavior(self, db_session: Session):
        """Test Invitation model behavior."""
        # Create invitation
        invitation_data = InvitationCreate(
            sender_id=1,
            receiver_id=2,
            activity_id="activity-123",
            restaurant="Test Restaurant",
        )
        invitation = Invitation.model_validate(invitation_data)
        db_session.add(invitation)
        db_session.commit()
        db_session.refresh(invitation)

        # Verify attributes and defaults
        assert invitation.sender_id == 1
        assert invitation.receiver_id == 2
        assert invitation.activity_id == "activity-123"
        assert invitation.restaurant == "Test Restaurant"
        assert invitation.status == "pending"  # Default value
        assert invitation.ice_breakers == "[]"  # Default value
        assert invitation.sent_by_me == False  # Default value
        assert invitation.name_card_collected == False  # Default value
        assert invitation.chat_opened == False  # Default value
        assert isinstance(invitation.id, str)
        assert isinstance(invitation.created_at, datetime)

    def test_chatroom_model_behavior(self, db_session: Session):
        """Test ChatRoom model behavior."""
        # Create chat room
        chatroom_data = ChatRoomCreate(
            user1_id=1, user2_id=2, restaurant="Test Restaurant"
        )
        chatroom = ChatRoom.model_validate(chatroom_data)
        db_session.add(chatroom)
        db_session.commit()
        db_session.refresh(chatroom)

        # Verify attributes
        assert chatroom.user1_id == 1
        assert chatroom.user2_id == 2
        assert chatroom.restaurant == "Test Restaurant"
        assert isinstance(chatroom.id, str)
        assert isinstance(chatroom.created_at, datetime)

    def test_chatmessage_model_behavior(self, db_session: Session):
        """Test ChatMessage model behavior."""
        # Create chat message
        message_data = ChatMessageCreate(
            chat_room_id="chatroom-123", sender_id=1, text="Hello, world!"
        )
        message = ChatMessage.model_validate(message_data)
        db_session.add(message)
        db_session.commit()
        db_session.refresh(message)

        # Verify attributes and defaults
        assert message.chat_room_id == "chatroom-123"
        assert message.sender_id == 1
        assert message.text == "Hello, world!"
        assert message.is_mine == False  # Default value
        assert message.invitation_id is None  # Default value
        assert isinstance(message.id, str)
        assert isinstance(message.timestamp, datetime)

    def test_chatmessage_timestamp_utc_property(self, db_session: Session):
        """Test ChatMessage timestamp_utc property."""
        # Create chat message
        message_data = ChatMessageCreate(
            chat_room_id="chatroom-123", sender_id=1, text="Hello, world!"
        )
        message = ChatMessage.model_validate(message_data)
        db_session.add(message)
        db_session.commit()
        db_session.refresh(message)

        # Test UTC property
        assert hasattr(message, "timestamp_utc")
        assert isinstance(message.timestamp_utc, datetime)

    def test_model_relationships(self, db_session: Session):
        """Test that models can work together in relationships."""
        # Create activity
        activity_data = ActivityCreate(
            name="Dining", description="Group dining activity"
        )
        activity = Activity.model_validate(activity_data)
        db_session.add(activity)
        db_session.commit()
        db_session.refresh(activity)

        # Create invitation for the activity
        invitation_data = InvitationCreate(
            sender_id=1,
            receiver_id=2,
            activity_id=activity.id,
            restaurant="Test Restaurant",
        )
        invitation = Invitation.model_validate(invitation_data)
        db_session.add(invitation)
        db_session.commit()
        db_session.refresh(invitation)

        # Create chat room
        chatroom_data = ChatRoomCreate(
            user1_id=1, user2_id=2, restaurant="Test Restaurant"
        )
        chatroom = ChatRoom.model_validate(chatroom_data)
        db_session.add(chatroom)
        db_session.commit()
        db_session.refresh(chatroom)

        # Create chat message linked to invitation
        message_data = ChatMessageCreate(
            chat_room_id=chatroom.id,
            sender_id=1,
            text="Would you like to join?",
            invitation_id=invitation.id,
        )
        message = ChatMessage.model_validate(message_data)
        db_session.add(message)
        db_session.commit()
        db_session.refresh(message)

        # Verify relationships work
        assert invitation.activity_id == activity.id
        assert message.chat_room_id == chatroom.id
        assert message.invitation_id == invitation.id
