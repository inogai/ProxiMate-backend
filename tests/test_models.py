import pytest
from sqlmodel import select
from models import User, Location, Activity, ChatRoom, ChatMessage, haversine_distance, get_utc_now


class TestUserModel:
    def test_create_user(self, session, sample_user_data):
        """Test creating a user."""
        user = User(**sample_user_data)
        session.add(user)
        session.commit()
        session.refresh(user)

        assert user.id is not None
        assert user.username == sample_user_data["username"]
        assert user.school == sample_user_data["school"]
        assert user.major == sample_user_data["major"]
        assert user.interests == sample_user_data["interests"]
        assert user.bio == sample_user_data["bio"]
        assert user.created_at is not None

    def test_user_unique_username(self, session, sample_user_data):
        """Test that usernames must be unique."""
        user1 = User(**sample_user_data)
        session.add(user1)
        session.commit()

        # Try to create user with same username
        user2 = User(**sample_user_data)
        session.add(user2)

        with pytest.raises(Exception):  # Should raise IntegrityError
            session.commit()


class TestLocationModel:
    def test_create_location(self, session, sample_location_data):
        """Test creating a location."""
        from models import UserCreate
        user_data = UserCreate(username="testuser")
        user = User.model_validate(user_data)
        session.add(user)
        session.commit()

        location = Location(**sample_location_data, user_id=user.id)
        session.add(location)
        session.commit()
        session.refresh(location)

        assert location.id is not None
        assert location.user_id == user.id
        assert location.latitude == sample_location_data["latitude"]
        assert location.longitude == sample_location_data["longitude"]
        assert location.timestamp is not None


class TestActivityModel:
    def test_create_activity(self, session, sample_activity_data):
        """Test creating an activity."""
        activity = Activity(**sample_activity_data)
        session.add(activity)
        session.commit()
        session.refresh(activity)

        assert activity.id is not None
        assert activity.name == sample_activity_data["name"]
        assert activity.description == sample_activity_data["description"]
        assert activity.created_at is not None


class TestChatRoomModel:
    def test_create_chatroom(self, session):
        """Test creating a chat room."""
        # Create users first
        user1 = User(username="user1", school="Test University")
        user2 = User(username="user2", school="Test University")
        session.add(user1)
        session.add(user2)
        session.commit()

        chatroom = ChatRoom(
            user1_id=user1.id,
            user2_id=user2.id,
            restaurant="Test Restaurant"
        )
        session.add(chatroom)
        session.commit()
        session.refresh(chatroom)

        assert chatroom.id is not None
        assert chatroom.user1_id == user1.id
        assert chatroom.user2_id == user2.id
        assert chatroom.restaurant == "Test Restaurant"
        assert chatroom.created_at is not None


class TestChatMessageModel:
    def test_create_chat_message(self, session):
        """Test creating a chat message."""
        # Create users and chatroom first
        user1 = User(username="user1", school="Test University")
        user2 = User(username="user2", school="Test University")
        session.add(user1)
        session.add(user2)
        session.commit()

        chatroom = ChatRoom(
            user1_id=user1.id,
            user2_id=user2.id,
            restaurant="Test Restaurant"
        )
        session.add(chatroom)
        session.commit()

        message = ChatMessage(
            chat_room_id=chatroom.id,
            sender_id=user1.id,
            text="Hello, world!"
        )
        session.add(message)
        session.commit()
        session.refresh(message)

        assert message.id is not None
        assert message.chat_room_id == chatroom.id
        assert message.sender_id == user1.id
        assert message.text == "Hello, world!"
        assert message.timestamp is not None


class TestUtilityFunctions:
    def test_haversine_distance(self):
        """Test the haversine distance calculation."""
        # Test distance between two known points (San Francisco and Los Angeles)
        sf_lat, sf_lng = 37.7749, -122.4194
        la_lat, la_lng = 34.0522, -118.2437

        distance = haversine_distance(sf_lat, sf_lng, la_lat, la_lng)
        # Approximate distance should be around 559 km
        assert 550 < distance < 570

        # Test same point distance
        distance_same = haversine_distance(sf_lat, sf_lng, sf_lat, sf_lng)
        assert distance_same == 0

    def test_get_utc_now(self):
        """Test getting current UTC time."""
        utc_now = get_utc_now()
        assert utc_now.tzinfo is not None
        assert utc_now.tzinfo == utc_now.tzinfo  # Should be timezone-aware
