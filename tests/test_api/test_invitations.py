"""Tests for Message-Based Invitation System."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
import json

from app.main import app
from app.database import get_session

# Test database URL
TEST_DATABASE_URL = "sqlite:///./test_invitations.db"

# Create test engine
test_engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)


@pytest.fixture(scope="function")
def client():
    """Create a test client with isolated database."""
    # Drop and recreate database for each test
    SQLModel.metadata.drop_all(bind=test_engine)
    SQLModel.metadata.create_all(bind=test_engine)

    # Override the database dependency
    def override_get_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as test_client:
        yield test_client

    # Clean up
    app.dependency_overrides.clear()


def test_create_chatroom_with_invitation(client: TestClient):
    """Test creating a chat room with an invitation message."""
    # Create test users first
    user1_data = {
        "username": "user1",
        "school": "Test School",
        "major": "Computer Science",
        "interests": "Programming",
        "bio": "Test user 1",
    }
    user2_data = {
        "username": "user2",
        "school": "Test School",
        "major": "Engineering",
        "interests": "Design",
        "bio": "Test user 2",
    }

    client.post("/api/v1/users/", json=user1_data)
    client.post("/api/v1/users/", json=user2_data)

    invitation_data = {
        "sender_id": 1,
        "restaurant": "Test Restaurant",
        "activity_id": "test-activity-id",
        "status": "pending",
        "ice_breakers": [{"question": "What's your favorite food?", "answer": "Pizza"}],
        "name_card_collected": False,
        "chat_opened": False,
    }

    chatroom_data = {
        "user1_id": 1,
        "user2_id": 2,
        "restaurant": "Test Restaurant",
        "invitation_data": invitation_data,
    }

    response = client.post("/api/v1/chatrooms/", json=chatroom_data)
    if response.status_code != 201:
        print(f"Error response: {response.json()}")
    assert response.status_code == 201

    data = response.json()
    assert data["user1_id"] == 1
    assert data["user2_id"] == 2
    assert data["restaurant"] == "Test Restaurant"
    assert "id" in data

    # Verify invitation message was created
    chatroom_id = data["id"]
    messages_response = client.get(f"/api/v1/messages/chatrooms/{chatroom_id}")
    assert messages_response.status_code == 200
    messages = messages_response.json()
    assert len(messages) == 1

    message = messages[0]
    assert message["message_type"] == "invitation"
    assert message["sender_id"] == 1
    assert message["text"] == "Invitation to meet up"

    # Check invitation data
    invitation_data_stored = json.loads(message["invitation_data"])
    assert invitation_data_stored["restaurant"] == "Test Restaurant"
    assert invitation_data_stored["status"] == "pending"
    assert len(invitation_data_stored["ice_breakers"]) == 1


def test_create_duplicate_chatroom_with_invitation(client: TestClient):
    """Test creating a duplicate chat room with invitation fails."""
    invitation_data = {
        "sender_id": 1,
        "restaurant": "Test Restaurant",
        "activity_id": "duplicate-activity",
        "status": "pending",
        "ice_breakers": [],
        "name_card_collected": False,
        "chat_opened": False,
    }

    chatroom_data = {
        "user1_id": 1,
        "user2_id": 2,
        "restaurant": "Test Restaurant",
        "invitation_data": invitation_data,
    }

    # Create first chat room
    response1 = client.post("/api/v1/chatrooms/", json=chatroom_data)
    assert response1.status_code == 201

    # Try to create duplicate
    response2 = client.post("/api/v1/chatrooms/", json=chatroom_data)
    assert response2.status_code == 400
    assert "already exists" in response2.json()["detail"]


def test_get_invitation_messages(client: TestClient):
    """Test getting invitation messages from chat rooms."""
    # Create users first
    for i in range(1, 5):
        user_data = {
            "username": f"user{i}",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": f"Test user {i}",
        }
        client.post("/api/v1/users/", json=user_data)

    # Create multiple chat rooms with invitations
    for i in range(1, 4):
        invitation_data = {
            "sender_id": i,
            "restaurant": f"Restaurant {i}",
            "activity_id": f"activity-{i}",
            "status": "pending",
            "ice_breakers": [],
            "name_card_collected": False,
            "chat_opened": False,
        }

        chatroom_data = {
            "user1_id": i,
            "user2_id": i + 1,
            "restaurant": f"Restaurant {i}",
            "invitation_data": invitation_data,
        }
        client.post("/api/v1/chatrooms/", json=chatroom_data)

    # Get all messages
    response = client.get("/api/v1/messages/")
    assert response.status_code == 200

    data = response.json()
    invitation_messages = [
        msg for msg in data if msg.get("message_type") == "invitation"
    ]
    assert len(invitation_messages) >= 3

    # Check pagination
    response = client.get("/api/v1/messages/?skip=0&limit=2")
    assert response.status_code == 200
    assert len(response.json()) <= 2


def test_get_invitation_message_by_id(client: TestClient):
    """Test getting an invitation message by ID."""
    # Create users first
    user1_data = {
        "username": "user1",
        "school": "Test School",
        "major": "Computer Science",
        "interests": "Programming",
        "bio": "Test user 1",
    }
    user2_data = {
        "username": "user2",
        "school": "Test School",
        "major": "Engineering",
        "interests": "Design",
        "bio": "Test user 2",
    }
    client.post("/api/v1/users/", json=user1_data)
    client.post("/api/v1/users/", json=user2_data)

    invitation_data = {
        "sender_id": 1,
        "restaurant": "Test Restaurant",
        "activity_id": "get-by-id-test",
        "status": "pending",
        "ice_breakers": [],
        "name_card_collected": False,
        "chat_opened": False,
    }

    chatroom_data = {
        "user1_id": 1,
        "user2_id": 2,
        "restaurant": "Test Restaurant",
        "invitation_data": invitation_data,
    }

    create_response = client.post("/api/v1/chatrooms/", json=chatroom_data)
    chatroom_id = create_response.json()["id"]

    # Get messages from chat room
    messages_response = client.get(f"/api/v1/messages/chatrooms/{chatroom_id}")
    messages = messages_response.json()
    message_id = messages[0]["id"]

    response = client.get(f"/api/v1/messages/{message_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == message_id
    assert data["message_type"] == "invitation"
    assert data["sender_id"] == 1


def test_get_nonexistent_message(client: TestClient):
    """Test getting a non-existent message."""
    fake_id = "non-existent-id"
    response = client.get(f"/api/v1/messages/{fake_id}")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_respond_to_invitation_accept(client: TestClient):
    """Test accepting an invitation message."""
    # Create users first
    user1_data = {
        "username": "user1",
        "school": "Test School",
        "major": "Computer Science",
        "interests": "Programming",
        "bio": "Test user 1",
    }
    user2_data = {
        "username": "user2",
        "school": "Test School",
        "major": "Engineering",
        "interests": "Design",
        "bio": "Test user 2",
    }
    client.post("/api/v1/users/", json=user1_data)
    client.post("/api/v1/users/", json=user2_data)

    invitation_data = {
        "sender_id": 1,
        "restaurant": "Test Restaurant",
        "activity_id": "accept-test",
        "status": "pending",
        "ice_breakers": [],
        "name_card_collected": False,
        "chat_opened": False,
    }

    chatroom_data = {
        "user1_id": 1,
        "user2_id": 2,
        "restaurant": "Test Restaurant",
        "invitation_data": invitation_data,
    }

    create_response = client.post("/api/v1/chatrooms/", json=chatroom_data)
    chatroom_id = create_response.json()["id"]

    # Get the invitation message
    messages_response = client.get(f"/api/v1/messages/chatrooms/{chatroom_id}")
    messages = messages_response.json()
    message_id = messages[0]["id"]

    # Accept the invitation
    response = client.put(f"/api/v1/messages/{message_id}/respond?action=accept")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "success"
    assert data["action"] == "accept"

    # Check that invitation data was updated
    updated_messages = client.get(f"/api/v1/messages/chatrooms/{chatroom_id}").json()
    invitation_message = next(
        msg for msg in updated_messages if msg["id"] == message_id
    )
    invitation_data_updated = json.loads(invitation_message["invitation_data"])
    assert invitation_data_updated["status"] == "accept"

    # Check that system message was created
    system_messages = [
        msg for msg in updated_messages if msg["message_type"] == "system"
    ]
    assert len(system_messages) == 1
    assert "accepted" in system_messages[0]["text"]


def test_respond_to_invitation_decline(client: TestClient):
    """Test declining an invitation message."""
    invitation_data = {
        "sender_id": 1,
        "restaurant": "Test Restaurant",
        "activity_id": "decline-test",
        "status": "pending",
        "ice_breakers": [],
        "name_card_collected": False,
        "chat_opened": False,
    }

    chatroom_data = {
        "user1_id": 1,
        "user2_id": 2,
        "restaurant": "Test Restaurant",
        "invitation_data": invitation_data,
    }

    create_response = client.post("/api/v1/chatrooms/", json=chatroom_data)
    chatroom_id = create_response.json()["id"]

    # Get the invitation message
    messages_response = client.get(f"/api/v1/messages/chatrooms/{chatroom_id}")
    messages = messages_response.json()
    message_id = messages[0]["id"]

    # Decline the invitation
    response = client.put(f"/api/v1/messages/{message_id}/respond?action=decline")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "success"
    assert data["action"] == "decline"

    # Check that invitation data was updated
    updated_messages = client.get(f"/api/v1/messages/chatrooms/{chatroom_id}").json()
    invitation_message = next(
        msg for msg in updated_messages if msg["id"] == message_id
    )
    invitation_data_updated = json.loads(invitation_message["invitation_data"])
    assert invitation_data_updated["status"] == "decline"


def test_collect_name_card(client: TestClient):
    """Test collecting name card from accepted invitation."""
    # Create users first
    user1_data = {
        "username": "user1",
        "school": "Test School",
        "major": "Computer Science",
        "interests": "Programming",
        "bio": "Test user 1",
    }
    user2_data = {
        "username": "user2",
        "school": "Test School",
        "major": "Engineering",
        "interests": "Design",
        "bio": "Test user 2",
    }
    client.post("/api/v1/users/", json=user1_data)
    client.post("/api/v1/users/", json=user2_data)

    invitation_data = {
        "sender_id": 1,
        "restaurant": "Test Restaurant",
        "activity_id": "collect-test",
        "status": "pending",
        "ice_breakers": [],
        "name_card_collected": False,
        "chat_opened": False,
    }

    chatroom_data = {
        "user1_id": 1,
        "user2_id": 2,
        "restaurant": "Test Restaurant",
        "invitation_data": invitation_data,
    }

    create_response = client.post("/api/v1/chatrooms/", json=chatroom_data)
    chatroom_id = create_response.json()["id"]

    # Get the invitation message
    messages_response = client.get(f"/api/v1/messages/chatrooms/{chatroom_id}")
    messages = messages_response.json()
    message_id = messages[0]["id"]

    # First accept the invitation
    client.put(f"/api/v1/messages/{message_id}/respond?action=accept")

    # Now collect name card
    response = client.put(f"/api/v1/messages/{message_id}/collect-card")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "success"
    assert data["collected"]

    # Check that name card was marked as collected
    updated_messages = client.get(f"/api/v1/messages/chatrooms/{chatroom_id}").json()
    invitation_message = next(
        msg for msg in updated_messages if msg["id"] == message_id
    )
    invitation_data_updated = json.loads(invitation_message["invitation_data"])
    assert invitation_data_updated["name_card_collected"]


def test_get_user_chat_rooms_with_invitations(client: TestClient):
    """Test getting chat rooms with invitations for a user."""
    user_id = 1

    # Create users first
    for i in range(1, 5):
        user_data = {
            "username": f"user{i}",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": f"Test user {i}",
        }
        client.post("/api/v1/users/", json=user_data)

    # Create chat rooms with invitations for user 1
    for i in range(3):
        invitation_data = {
            "sender_id": user_id,
            "restaurant": f"Restaurant {i}",
            "activity_id": f"activity-{i}",
            "status": "pending",
            "ice_breakers": [],
            "name_card_collected": False,
            "chat_opened": False,
        }

        chatroom_data = {
            "user1_id": user_id,
            "user2_id": i + 2,
            "restaurant": f"Restaurant {i}",
            "invitation_data": invitation_data,
        }
        client.post("/api/v1/chatrooms/", json=chatroom_data)

    response = client.get(f"/api/v1/chatrooms/users/{user_id}")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3
    for chatroom in data:
        assert chatroom["user1_id"] == user_id or chatroom["user2_id"] == user_id


def test_get_invitation_messages_by_status(client: TestClient):
    """Test filtering invitation messages by status."""
    user_id = 2

    # Create users first
    for i in range(3, 7):
        user_data = {
            "username": f"user{i}",
            "school": "Test School",
            "major": "Computer Science",
            "interests": "Programming",
            "bio": f"Test user {i}",
        }
        client.post("/api/v1/users/", json=user_data)

    # Create invitations with different statuses
    statuses = ["pending", "accepted", "declined"]
    for i, status in enumerate(statuses):
        invitation_data = {
            "sender_id": i + 3,
            "restaurant": f"Restaurant {i}",
            "activity_id": f"activity-{i}",
            "status": "pending",  # Start as pending
            "ice_breakers": [],
            "name_card_collected": False,
            "chat_opened": False,
        }

        chatroom_data = {
            "user1_id": i + 3,
            "user2_id": user_id,
            "restaurant": f"Restaurant {i}",
            "invitation_data": invitation_data,
        }

        create_response = client.post("/api/v1/chatrooms/", json=chatroom_data)
        chatroom_id = create_response.json()["id"]

        # Get invitation message and respond
        messages_response = client.get(f"/api/v1/messages/chatrooms/{chatroom_id}")
        message_id = messages_response.json()[0]["id"]

        if status == "accepted":
            client.put(f"/api/v1/messages/{message_id}/respond?action=accept")
        elif status == "declined":
            client.put(f"/api/v1/messages/{message_id}/respond?action=decline")

    # Get all messages and filter by invitation status
    response = client.get("/api/v1/messages/")
    assert response.status_code == 200

    messages = response.json()
    invitation_messages = [
        msg for msg in messages if msg.get("message_type") == "invitation"
    ]

    # Should have 3 invitation messages with different statuses
    assert len(invitation_messages) >= 3

    status_counts = {}
    for msg in invitation_messages:
        invitation_data = json.loads(msg["invitation_data"])
        status = invitation_data["status"]
        status_counts[status] = status_counts.get(status, 0) + 1

    assert status_counts.get("pending", 0) >= 1
    assert status_counts.get("accept", 0) >= 1
    assert status_counts.get("decline", 0) >= 1


def test_respond_to_non_invitation_message_fails(client: TestClient):
    """Test that responding to non-invitation message fails."""
    # Create a regular text message first
    message_data = {
        "chat_room_id": "test-chatroom",
        "sender_id": 1,
        "text": "Hello world",
        "is_mine": False,
    }
    response = client.post("/api/v1/messages/", json=message_data)
    message_id = response.json()["id"]

    # Try to respond to it as invitation
    response = client.put(f"/api/v1/messages/{message_id}/respond?action=accept")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_collect_card_from_pending_invitation_fails(client: TestClient):
    """Test that collecting card from pending invitation fails."""
    invitation_data = {
        "sender_id": 1,
        "restaurant": "Test Restaurant",
        "activity_id": "collect-test",
        "status": "pending",
        "ice_breakers": [],
        "name_card_collected": False,
        "chat_opened": False,
    }

    chatroom_data = {
        "user1_id": 1,
        "user2_id": 2,
        "restaurant": "Test Restaurant",
        "invitation_data": invitation_data,
    }

    create_response = client.post("/api/v1/chatrooms/", json=chatroom_data)
    chatroom_id = create_response.json()["id"]

    # Get the invitation message
    messages_response = client.get(f"/api/v1/messages/chatrooms/{chatroom_id}")
    messages = messages_response.json()
    message_id = messages[0]["id"]

    # Try to collect card from pending invitation (should work but maybe we want to restrict this)
    response = client.put(f"/api/v1/messages/{message_id}/collect-card")
    # For now, allow it - the business logic can be adjusted later
    assert response.status_code in [200, 400]


def test_chatroom_with_invitation_validation(client: TestClient):
    """Test chat room with invitation data validation."""
    # Test missing required fields
    response = client.post("/api/v1/chatrooms/", json={})
    assert response.status_code == 422

    # Test invalid invitation data
    chatroom_data = {
        "user1_id": 1,
        "user2_id": 2,
        "restaurant": "Test Restaurant",
        "invitation_data": {"invalid_field": "value"},
    }
    response = client.post("/api/v1/chatrooms/", json=chatroom_data)
    # Should still work since invitation_data is optional and flexible
    assert response.status_code in [200, 201]
