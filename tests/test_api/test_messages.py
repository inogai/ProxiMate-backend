"""Tests for ChatMessage API endpoints."""

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.main import app

client = TestClient(app)


def test_create_message(db_session: Session):
    """Test creating a new chat message."""
    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    message_data = {
        "chat_room_id": chat_room_id,
        "sender_id": 1,
        "text": "Hello, this is a test message!",
        "is_mine": True,
        "invitation_id": None,
    }
    response = client.post("/api/v1/messages/", json=message_data)
    assert response.status_code == 201

    data = response.json()
    assert data["chat_room_id"] == message_data["chat_room_id"]
    assert data["sender_id"] == message_data["sender_id"]
    assert data["text"] == message_data["text"]
    assert data["is_mine"] == message_data["is_mine"]
    assert "id" in data
    assert "timestamp" in data


def test_get_messages(db_session: Session):
    """Test getting multiple messages."""
    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    # Create test messages
    messages = [
        {
            "chat_room_id": chat_room_id,
            "sender_id": 1,
            "text": f"Message {i}",
            "is_mine": i % 2 == 0,
            "invitation_id": None,
        }
        for i in range(3)
    ]

    for message in messages:
        client.post("/api/v1/messages/", json=message)

    response = client.get("/api/v1/messages/")
    assert response.status_code == 200

    data = response.json()
    assert len(data) >= 3

    # Check pagination
    response = client.get("/api/v1/messages/?skip=0&limit=2")
    assert response.status_code == 200
    assert len(response.json()) <= 2


def test_get_message_by_id(db_session: Session):
    """Test getting a message by ID."""
    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    message_data = {
        "chat_room_id": chat_room_id,
        "sender_id": 1,
        "text": "Get by ID test message",
        "is_mine": True,
        "invitation_id": None,
    }

    create_response = client.post("/api/v1/messages/", json=message_data)
    message_id = create_response.json()["id"]

    response = client.get(f"/api/v1/messages/{message_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == message_id
    assert data["text"] == message_data["text"]


def test_get_nonexistent_message():
    """Test getting a non-existent message."""
    fake_id = "non-existent-id"
    response = client.get(f"/api/v1/messages/{fake_id}")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_update_message(db_session: Session):
    """Test updating a message."""
    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    message_data = {
        "chat_room_id": chat_room_id,
        "sender_id": 1,
        "text": "Original message",
        "is_mine": True,
        "invitation_id": None,
    }

    create_response = client.post("/api/v1/messages/", json=message_data)
    message_id = create_response.json()["id"]

    update_data = {"text": "Updated message"}
    response = client.put(f"/api/v1/messages/{message_id}", json=update_data)
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == message_id
    assert data["text"] == "Updated message"
    assert data["sender_id"] == message_data["sender_id"]  # Should remain unchanged


def test_update_nonexistent_message():
    """Test updating a non-existent message."""
    fake_id = "non-existent-id"
    update_data = {"text": "Updated"}
    response = client.put(f"/api/v1/messages/{fake_id}", json=update_data)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_delete_message(db_session: Session):
    """Test deleting a message."""
    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    message_data = {
        "chat_room_id": chat_room_id,
        "sender_id": 1,
        "text": "Message to delete",
        "is_mine": True,
        "invitation_id": None,
    }

    create_response = client.post("/api/v1/messages/", json=message_data)
    message_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/messages/{message_id}")
    assert response.status_code == 204

    # Verify it's deleted
    get_response = client.get(f"/api/v1/messages/{message_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_message():
    """Test deleting a non-existent message."""
    fake_id = "non-existent-id"
    response = client.delete(f"/api/v1/messages/{fake_id}")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_get_chat_room_messages(db_session: Session):
    """Test getting messages in a chat room."""
    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    # Create messages in the chat room
    for i in range(3):
        message_data = {
            "chat_room_id": chat_room_id,
            "sender_id": 1,
            "text": f"Chat room message {i}",
            "is_mine": True,
            "invitation_id": None,
        }
        client.post("/api/v1/messages/", json=message_data)

    response = client.get(f"/api/v1/messages/chatrooms/{chat_room_id}")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3
    for message in data:
        assert message["chat_room_id"] == chat_room_id


def test_get_user_messages(db_session: Session):
    """Test getting messages sent by a user."""
    sender_id = 1

    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": sender_id, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    # Create messages sent by user 1
    for i in range(3):
        message_data = {
            "chat_room_id": chat_room_id,
            "sender_id": sender_id,
            "text": f"User message {i}",
            "is_mine": True,
            "invitation_id": None,
        }
        client.post("/api/v1/messages/", json=message_data)

    response = client.get(f"/api/v1/messages/users/{sender_id}")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3
    for message in data:
        assert message["sender_id"] == sender_id


def test_get_invitation_messages(db_session: Session):
    """Test getting messages related to an invitation."""
    invitation_id = "test-invitation-id"

    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    # Create messages related to the invitation
    for i in range(3):
        message_data = {
            "chat_room_id": chat_room_id,
            "sender_id": 1,
            "text": f"Invitation message {i}",
            "is_mine": True,
            "invitation_id": invitation_id,
        }
        client.post("/api/v1/messages/", json=message_data)

    response = client.get(f"/api/v1/messages/invitations/{invitation_id}")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3
    for message in data:
        assert message["invitation_id"] == invitation_id


def test_get_latest_message(db_session: Session):
    """Test getting the latest message in a chat room."""
    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    # Create multiple messages
    message_ids = []
    for i in range(3):
        message_data = {
            "chat_room_id": chat_room_id,
            "sender_id": 1,
            "text": f"Message {i}",
            "is_mine": True,
            "invitation_id": None,
        }
        create_response = client.post("/api/v1/messages/", json=message_data)
        message_ids.append(create_response.json()["id"])

    response = client.get(f"/api/v1/messages/chatrooms/{chat_room_id}/latest")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == message_ids[-1]  # Should be the last created message
    assert data["text"] == "Message 2"


def test_get_latest_message_no_messages(db_session: Session):
    """Test getting latest message from empty chat room."""
    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    response = client.get(f"/api/v1/messages/chatrooms/{chat_room_id}/latest")
    assert response.status_code == 404
    assert "No messages found" in response.json()["detail"]


def test_send_message(db_session: Session):
    """Test sending a message using the send endpoint."""
    # First create a chat room
    chat_room_response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
    )
    chat_room_id = chat_room_response.json()["id"]

    response = client.post(
        "/api/v1/messages/send",
        params={
            "chat_room_id": chat_room_id,
            "sender_id": 1,
            "text": "Sent message test",
            "is_mine": True,
            "invitation_id": None,
        },
    )
    assert response.status_code == 201

    data = response.json()
    assert data["chat_room_id"] == chat_room_id
    assert data["sender_id"] == 1
    assert data["text"] == "Sent message test"
    assert data["is_mine"]


def test_message_validation():
    """Test message data validation."""
    # Test missing required fields
    response = client.post("/api/v1/messages/", json={})
    assert response.status_code == 422

    # Test invalid data types
    response = client.post(
        "/api/v1/messages/",
        json={
            "chat_room_id": 123,
            "sender_id": "invalid",
            "text": None,
            "is_mine": "not_boolean",
        },
    )
    assert response.status_code == 422
