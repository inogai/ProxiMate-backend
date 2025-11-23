import pytest
from fastapi.testclient import TestClient
from sqlmodel import select
from models import User, Location, Activity, ChatRoom, ChatMessage


class TestHealthEndpoint:
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestUserEndpoints:
    def test_create_user(self, client, sample_user_data):
        """Test creating a user via API."""
        response = client.post("/users/", json=sample_user_data)
        assert response.status_code == 200

        data = response.json()
        assert data["id"] is not None
        assert data["username"] == sample_user_data["username"]
        assert data["school"] == sample_user_data["school"]
        assert data["major"] == sample_user_data["major"]
        assert data["interests"] == sample_user_data["interests"]
        assert data["bio"] == sample_user_data["bio"]
        assert "created_at" in data

    def test_create_duplicate_user(self, client, sample_user_data):
        """Test creating a user with duplicate username fails."""
        # Create first user
        response1 = client.post("/users/", json=sample_user_data)
        assert response1.status_code == 200

        # Try to create duplicate
        response2 = client.post("/users/", json=sample_user_data)
        assert response2.status_code == 400
        assert "Username already exists" in response2.json()["detail"]

    def test_get_user(self, client, sample_user_data):
        """Test getting a user by ID."""
        # Create user first
        create_response = client.post("/users/", json=sample_user_data)
        user_id = create_response.json()["id"]

        # Get user
        response = client.get(f"/users/{user_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == user_id
        assert data["username"] == sample_user_data["username"]

    def test_get_nonexistent_user(self, client):
        """Test getting a non-existent user returns 404."""
        response = client.get("/users/99999")
        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]

    def test_get_users_with_filters(self, client):
        """Test getting users with filters."""
        # Create test users
        user1_data = {
            "username": "student1",
            "school": "Stanford University",
            "major": "Computer Science",
            "interests": "Hiking",
            "bio": "Love coding"
        }
        user2_data = {
            "username": "student2",
            "school": "Stanford University",
            "major": "Engineering",
            "interests": "Hiking",
            "bio": "Love hiking"
        }

        client.post("/users/", json=user1_data)
        client.post("/users/", json=user2_data)

        # Filter by school
        response = client.get("/users/?school=Stanford%20University")
        assert response.status_code == 200
        users = response.json()
        assert len(users) == 2

        # Filter by major
        response = client.get("/users/?major=Computer%20Science")
        assert response.status_code == 200
        users = response.json()
        assert len(users) == 1
        assert users[0]["major"] == "Computer Science"


class TestLocationEndpoints:
    def test_update_user_location(self, client, sample_location_data):
        """Test updating user location."""
        # Create user first
        user_data = {"username": "location_user"}
        create_response = client.post("/users/", json=user_data)
        user_id = create_response.json()["id"]

        # Update location
        response = client.post(f"/users/{user_id}/location", json=sample_location_data)
        assert response.status_code == 200

        data = response.json()
        assert data["user_id"] == user_id
        assert data["latitude"] == sample_location_data["latitude"]
        assert data["longitude"] == sample_location_data["longitude"]

    def test_get_nearby_users(self, client):
        """Test getting nearby users."""
        # Create users
        user1_data = {"username": "nearby_user1"}
        user2_data = {"username": "nearby_user2"}

        user1_response = client.post("/users/", json=user1_data)
        user1_id = user1_response.json()["id"]

        user2_response = client.post("/users/", json=user2_data)
        user2_id = user2_response.json()["id"]

        # Add locations - user1 at San Francisco, user2 close by
        sf_location = {"latitude": 37.7749, "longitude": -122.4194}
        nearby_location = {"latitude": 37.7849, "longitude": -122.4094}

        client.post(f"/users/{user1_id}/location", json=sf_location)
        client.post(f"/users/{user2_id}/location", json=nearby_location)

        # Get nearby users from SF location
        response = client.get(
            f"/users/nearby?latitude={sf_location['latitude']}&longitude={sf_location['longitude']}&radius_km=5"
        )
        assert response.status_code == 200
        users = response.json()
        assert len(users) >= 1

        # Check that users have distance field
        for user in users:
            assert "distance_km" in user
            assert isinstance(user["distance_km"], (float, type(None)))


class TestActivityEndpoints:
    def test_create_activity(self, client, sample_activity_data):
        """Test creating an activity."""
        response = client.post("/activities", json=sample_activity_data)
        assert response.status_code == 200

        data = response.json()
        assert data["id"] is not None
        assert data["name"] == sample_activity_data["name"]
        assert data["description"] == sample_activity_data["description"]

    def test_get_activities(self, client, sample_activity_data):
        """Test getting all activities."""
        # Create an activity first
        client.post("/activities", json=sample_activity_data)

        response = client.get("/activities")
        assert response.status_code == 200
        activities = response.json()
        assert len(activities) >= 1

        # Check structure
        activity = activities[0]
        assert "id" in activity
        assert "name" in activity
        assert "description" in activity

    def test_delete_activity(self, client, sample_activity_data):
        """Test deleting an activity."""
        # Create activity
        create_response = client.post("/activities", json=sample_activity_data)
        activity_id = create_response.json()["id"]

        # Delete activity
        delete_response = client.delete(f"/activities/{activity_id}")
        assert delete_response.status_code == 200
        assert "deleted successfully" in delete_response.json()["message"]


class TestChatRoomEndpoints:
    def test_create_chatroom(self, client):
        """Test creating a chat room."""
        # Create users first
        user1_data = {"username": "chat_user1"}
        user2_data = {"username": "chat_user2"}

        user1_response = client.post("/users/", json=user1_data)
        user1_id = user1_response.json()["id"]

        user2_response = client.post("/users/", json=user2_data)
        user2_id = user2_response.json()["id"]

        # Create chatroom
        chatroom_data = {
            "user1_id": user1_id,
            "user2_id": user2_id,
            "restaurant": "Chat Restaurant"
        }

        response = client.post("/chatrooms", json=chatroom_data)
        assert response.status_code == 201

        data = response.json()
        assert data["id"] is not None
        assert data["user1_id"] == user1_id
        assert data["user2_id"] == user2_id
        assert data["restaurant"] == "Chat Restaurant"

    def test_create_duplicate_chatroom(self, client):
        """Test creating duplicate chatroom fails."""
        # Create users and first chatroom
        user1_data = {"username": "dup_user1"}
        user2_data = {"username": "dup_user2"}

        user1_response = client.post("/users/", json=user1_data)
        user1_id = user1_response.json()["id"]

        user2_response = client.post("/users/", json=user2_data)
        user2_id = user2_response.json()["id"]

        chatroom_data = {
            "user1_id": user1_id,
            "user2_id": user2_id,
            "restaurant": "Test Restaurant"
        }

        # Create first chatroom
        client.post("/chatrooms", json=chatroom_data)

        # Try to create duplicate
        response = client.post("/chatrooms", json=chatroom_data)
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]


class TestChatMessageEndpoints:
    def test_send_chat_message(self, client):
        """Test sending a chat message."""
        # Create users and chatroom first
        user1_data = {"username": "msg_user1"}
        user2_data = {"username": "msg_user2"}

        user1_response = client.post("/users/", json=user1_data)
        user1_id = user1_response.json()["id"]

        user2_response = client.post("/users/", json=user2_data)
        user2_id = user2_response.json()["id"]

        # Create chatroom
        chatroom_data = {
            "user1_id": user1_id,
            "user2_id": user2_id,
            "restaurant": "Message Restaurant"
        }
        chatroom_response = client.post("/chatrooms", json=chatroom_data)
        chatroom_id = chatroom_response.json()["id"]

        # Send message
        message_data = {
            "sender_id": user1_id,
            "text": "Hello, this is a test message!"
        }

        response = client.post(f"/chatrooms/{chatroom_id}/messages", json=message_data)
        assert response.status_code == 200

        data = response.json()
        assert data["id"] is not None
        assert data["chat_room_id"] == chatroom_id
        assert data["sender_id"] == user1_id
        assert data["text"] == "Hello, this is a test message!"

    def test_get_chat_messages(self, client):
        """Test getting chat messages."""
        # Create setup as above
        user1_data = {"username": "get_msg_user1"}
        user2_data = {"username": "get_msg_user2"}

        user1_response = client.post("/users/", json=user1_data)
        user1_id = user1_response.json()["id"]

        user2_response = client.post("/users/", json=user2_data)
        user2_id = user2_response.json()["id"]

        chatroom_data = {
            "user1_id": user1_id,
            "user2_id": user2_id,
            "restaurant": "Get Messages Restaurant"
        }
        chatroom_response = client.post("/chatrooms", json=chatroom_data)
        chatroom_id = chatroom_response.json()["id"]

        # Send a message
        message_data = {
            "sender_id": user1_id,
            "text": "Test message for retrieval"
        }
        client.post(f"/chatrooms/{chatroom_id}/messages", json=message_data)

        # Get messages
        response = client.get(f"/chatrooms/{chatroom_id}/messages")
        assert response.status_code == 200
        messages = response.json()
        assert len(messages) >= 1

        # Check message structure
        message = messages[0]
        assert "id" in message
        assert "text" in message
        assert "sender_id" in message
        assert "timestamp" in message


class TestRootEndpoint:
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert "ProxiMate Backend API is running" in response.json()["message"]
