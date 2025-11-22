"""Tests for ChatRoom API endpoints."""

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.main import app

client = TestClient(app)


def test_create_chat_room(db_session: Session):
    """Test creating a new chat room."""
    chat_room_data = {"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"}
    response = client.post("/api/v1/chatrooms/", json=chat_room_data)
    assert response.status_code == 201

    data = response.json()
    assert data["user1_id"] == chat_room_data["user1_id"]
    assert data["user2_id"] == chat_room_data["user2_id"]
    assert data["restaurant"] == chat_room_data["restaurant"]
    assert "id" in data
    assert "created_at" in data


def test_create_duplicate_chat_room(db_session: Session):
    """Test creating a duplicate chat room fails."""
    chat_room_data = {"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"}

    # Create first chat room
    response1 = client.post("/api/v1/chatrooms/", json=chat_room_data)
    assert response1.status_code == 201

    # Try to create duplicate
    response2 = client.post("/api/v1/chatrooms/", json=chat_room_data)
    assert response2.status_code == 400
    assert "already exists" in response2.json()["detail"]


def test_get_chat_rooms(db_session: Session):
    """Test getting multiple chat rooms."""
    # Create test chat rooms
    chat_rooms = [
        {"user1_id": i, "user2_id": i + 1, "restaurant": f"Restaurant {i}"}
        for i in range(1, 4)
    ]

    for chat_room in chat_rooms:
        client.post("/api/v1/chatrooms/", json=chat_room)

    response = client.get("/api/v1/chatrooms/")
    assert response.status_code == 200

    data = response.json()
    assert len(data) >= 3

    # Check pagination
    response = client.get("/api/v1/chatrooms/?skip=0&limit=2")
    assert response.status_code == 200
    assert len(response.json()) <= 2


def test_get_chat_room_by_id(db_session: Session):
    """Test getting a chat room by ID."""
    chat_room_data = {"user1_id": 1, "user2_id": 2, "restaurant": "Get By ID Test"}

    create_response = client.post("/api/v1/chatrooms/", json=chat_room_data)
    chat_room_id = create_response.json()["id"]

    response = client.get(f"/api/v1/chatrooms/{chat_room_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == chat_room_id
    assert data["user1_id"] == chat_room_data["user1_id"]


def test_get_nonexistent_chat_room():
    """Test getting a non-existent chat room."""
    fake_id = "non-existent-id"
    response = client.get(f"/api/v1/chatrooms/{fake_id}")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_update_chat_room(db_session: Session):
    """Test updating a chat room."""
    chat_room_data = {"user1_id": 1, "user2_id": 2, "restaurant": "Original Restaurant"}

    create_response = client.post("/api/v1/chatrooms/", json=chat_room_data)
    chat_room_id = create_response.json()["id"]

    update_data = {"restaurant": "Updated Restaurant"}
    response = client.put(f"/api/v1/chatrooms/{chat_room_id}", json=update_data)
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == chat_room_id
    assert data["restaurant"] == "Updated Restaurant"
    assert data["user1_id"] == chat_room_data["user1_id"]  # Should remain unchanged


def test_update_nonexistent_chat_room():
    """Test updating a non-existent chat room."""
    fake_id = "non-existent-id"
    update_data = {"restaurant": "Updated"}
    response = client.put(f"/api/v1/chatrooms/{fake_id}", json=update_data)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_delete_chat_room(db_session: Session):
    """Test deleting a chat room."""
    chat_room_data = {"user1_id": 1, "user2_id": 2, "restaurant": "Delete Test"}

    create_response = client.post("/api/v1/chatrooms/", json=chat_room_data)
    chat_room_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/chatrooms/{chat_room_id}")
    assert response.status_code == 204

    # Verify it's deleted
    get_response = client.get(f"/api/v1/chatrooms/{chat_room_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_chat_room():
    """Test deleting a non-existent chat room."""
    fake_id = "non-existent-id"
    response = client.delete(f"/api/v1/chatrooms/{fake_id}")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_get_user_chat_rooms(db_session: Session):
    """Test getting chat rooms for a user."""
    user_id = 1

    # Create chat rooms for user 1
    for i in range(3):
        chat_room_data = {
            "user1_id": user_id,
            "user2_id": i + 2,
            "restaurant": f"Restaurant {i}",
        }
        client.post("/api/v1/chatrooms/", json=chat_room_data)

    response = client.get(f"/api/v1/chatrooms/users/{user_id}")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3
    for chat_room in data:
        assert chat_room["user1_id"] == user_id or chat_room["user2_id"] == user_id


def test_get_chat_rooms_by_restaurant(db_session: Session):
    """Test getting chat rooms for a specific restaurant."""
    restaurant = "Test Restaurant Chain"

    # Create chat rooms for the same restaurant
    for i in range(3):
        chat_room_data = {
            "user1_id": i + 1,
            "user2_id": i + 2,
            "restaurant": restaurant,
        }
        client.post("/api/v1/chatrooms/", json=chat_room_data)

    response = client.get(f"/api/v1/chatrooms/restaurant/{restaurant}")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3
    for chat_room in data:
        assert chat_room["restaurant"] == restaurant


def test_get_or_create_chat_room_new(db_session: Session):
    """Test get-or-create chat room when it doesn't exist."""
    response = client.post(
        "/api/v1/chatrooms/get-or-create",
        params={"user1_id": 1, "user2_id": 2, "restaurant": "New Restaurant"},
    )
    assert response.status_code == 201

    data = response.json()
    assert data["user1_id"] == 1
    assert data["user2_id"] == 2
    assert data["restaurant"] == "New Restaurant"
    assert "id" in data


def test_get_or_create_chat_room_existing(db_session: Session):
    """Test get-or-create chat room when it already exists."""
    # Create initial chat room
    chat_room_data = {"user1_id": 1, "user2_id": 2, "restaurant": "Existing Restaurant"}
    create_response = client.post("/api/v1/chatrooms/", json=chat_room_data)
    original_id = create_response.json()["id"]

    # Try get-or-create with same users
    response = client.post(
        "/api/v1/chatrooms/get-or-create",
        params={
            "user1_id": 1,
            "user2_id": 2,
            "restaurant": "Different Restaurant",  # This should be ignored
        },
    )
    assert response.status_code == 201

    data = response.json()
    assert data["id"] == original_id  # Should return existing chat room
    assert data["restaurant"] == "Existing Restaurant"  # Original restaurant


def test_chat_room_validation():
    """Test chat room data validation."""
    # Test missing required fields
    response = client.post("/api/v1/chatrooms/", json={})
    assert response.status_code == 422

    # Test invalid data types
    response = client.post(
        "/api/v1/chatrooms/",
        json={"user1_id": "invalid", "user2_id": 2, "restaurant": None},
    )
    assert response.status_code == 422


def test_bidirectional_user_chat_rooms(db_session: Session):
    """Test that chat rooms are found for both users."""
    # Create chat room with user1_id=1, user2_id=2
    chat_room_data = {"user1_id": 1, "user2_id": 2, "restaurant": "Bidirectional Test"}
    client.post("/api/v1/chatrooms/", json=chat_room_data)

    # Check for user 1
    response1 = client.get("/api/v1/chatrooms/users/1")
    assert response1.status_code == 200
    data1 = response1.json()
    assert len(data1) == 1
    assert data1[0]["user1_id"] == 1 or data1[0]["user2_id"] == 1

    # Check for user 2
    response2 = client.get("/api/v1/chatrooms/users/2")
    assert response2.status_code == 200
    data2 = response2.json()
    assert len(data2) == 1
    assert data2[0]["user1_id"] == 2 or data2[0]["user2_id"] == 2
