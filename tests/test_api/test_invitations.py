"""Tests for Invitation API endpoints."""

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.main import app

client = TestClient(app)


def test_create_invitation(db_session: Session):
    """Test creating a new invitation."""
    invitation_data = {
        "sender_id": 1,
        "receiver_id": 2,
        "activity_id": "test-activity-id",
        "restaurant": "Test Restaurant",
        "status": "pending",
        "ice_breakers": "[]",
        "sent_by_me": True,
        "name_card_collected": False,
        "chat_opened": False,
    }
    response = client.post("/api/v1/invitations/", json=invitation_data)
    assert response.status_code == 201

    data = response.json()
    assert data["sender_id"] == invitation_data["sender_id"]
    assert data["receiver_id"] == invitation_data["receiver_id"]
    assert data["activity_id"] == invitation_data["activity_id"]
    assert data["restaurant"] == invitation_data["restaurant"]
    assert data["status"] == invitation_data["status"]
    assert "id" in data
    assert "created_at" in data


def test_create_duplicate_invitation(db_session: Session):
    """Test creating a duplicate invitation fails."""
    invitation_data = {
        "sender_id": 1,
        "receiver_id": 2,
        "activity_id": "duplicate-activity",
        "restaurant": "Test Restaurant",
        "status": "pending",
        "ice_breakers": "[]",
        "sent_by_me": True,
        "name_card_collected": False,
        "chat_opened": False,
    }

    # Create first invitation
    response1 = client.post("/api/v1/invitations/", json=invitation_data)
    assert response1.status_code == 201

    # Try to create duplicate
    response2 = client.post("/api/v1/invitations/", json=invitation_data)
    assert response2.status_code == 400
    assert "already exists" in response2.json()["detail"]


def test_get_invitations(db_session: Session):
    """Test getting multiple invitations."""
    # Create test invitations
    invitations = [
        {
            "sender_id": i,
            "receiver_id": i + 1,
            "activity_id": f"activity-{i}",
            "restaurant": f"Restaurant {i}",
            "status": "pending",
            "ice_breakers": "[]",
            "sent_by_me": True,
            "name_card_collected": False,
            "chat_opened": False,
        }
        for i in range(1, 4)
    ]

    for invitation in invitations:
        client.post("/api/v1/invitations/", json=invitation)

    response = client.get("/api/v1/invitations/")
    assert response.status_code == 200

    data = response.json()
    assert len(data) >= 3

    # Check pagination
    response = client.get("/api/v1/invitations/?skip=0&limit=2")
    assert response.status_code == 200
    assert len(response.json()) <= 2


def test_get_invitation_by_id(db_session: Session):
    """Test getting an invitation by ID."""
    invitation_data = {
        "sender_id": 1,
        "receiver_id": 2,
        "activity_id": "get-by-id-test",
        "restaurant": "Test Restaurant",
        "status": "pending",
        "ice_breakers": "[]",
        "sent_by_me": True,
        "name_card_collected": False,
        "chat_opened": False,
    }

    create_response = client.post("/api/v1/invitations/", json=invitation_data)
    invitation_id = create_response.json()["id"]

    response = client.get(f"/api/v1/invitations/{invitation_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == invitation_id
    assert data["sender_id"] == invitation_data["sender_id"]


def test_get_nonexistent_invitation():
    """Test getting a non-existent invitation."""
    fake_id = "non-existent-id"
    response = client.get(f"/api/v1/invitations/{fake_id}")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_update_invitation(db_session: Session):
    """Test updating an invitation."""
    invitation_data = {
        "sender_id": 1,
        "receiver_id": 2,
        "activity_id": "update-test",
        "restaurant": "Test Restaurant",
        "status": "pending",
        "ice_breakers": "[]",
        "sent_by_me": True,
        "name_card_collected": False,
        "chat_opened": False,
    }

    create_response = client.post("/api/v1/invitations/", json=invitation_data)
    invitation_id = create_response.json()["id"]

    update_data = {"status": "accepted"}
    response = client.put(f"/api/v1/invitations/{invitation_id}", json=update_data)
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == invitation_id
    assert data["status"] == "accepted"


def test_update_invitation_invalid_status(db_session: Session):
    """Test updating invitation with invalid status fails."""
    invitation_data = {
        "sender_id": 1,
        "receiver_id": 2,
        "activity_id": "invalid-status-test",
        "restaurant": "Test Restaurant",
        "status": "pending",
        "ice_breakers": "[]",
        "sent_by_me": True,
        "name_card_collected": False,
        "chat_opened": False,
    }

    create_response = client.post("/api/v1/invitations/", json=invitation_data)
    invitation_id = create_response.json()["id"]

    update_data = {"status": "invalid_status"}
    response = client.put(f"/api/v1/invitations/{invitation_id}", json=update_data)
    assert response.status_code == 400
    assert "Invalid status" in response.json()["detail"]


def test_accept_invitation(db_session: Session):
    """Test accepting an invitation."""
    invitation_data = {
        "sender_id": 1,
        "receiver_id": 2,
        "activity_id": "accept-test",
        "restaurant": "Test Restaurant",
        "status": "pending",
        "ice_breakers": "[]",
        "sent_by_me": True,
        "name_card_collected": False,
        "chat_opened": False,
    }

    create_response = client.post("/api/v1/invitations/", json=invitation_data)
    invitation_id = create_response.json()["id"]

    response = client.post(f"/api/v1/invitations/{invitation_id}/accept")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "accepted"


def test_decline_invitation(db_session: Session):
    """Test declining an invitation."""
    invitation_data = {
        "sender_id": 1,
        "receiver_id": 2,
        "activity_id": "decline-test",
        "restaurant": "Test Restaurant",
        "status": "pending",
        "ice_breakers": "[]",
        "sent_by_me": True,
        "name_card_collected": False,
        "chat_opened": False,
    }

    create_response = client.post("/api/v1/invitations/", json=invitation_data)
    invitation_id = create_response.json()["id"]

    response = client.post(f"/api/v1/invitations/{invitation_id}/decline")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "declined"


def test_get_sent_invitations(db_session: Session):
    """Test getting invitations sent by a user."""
    sender_id = 1

    # Create invitations sent by user 1
    for i in range(3):
        invitation_data = {
            "sender_id": sender_id,
            "receiver_id": i + 2,
            "activity_id": f"sent-activity-{i}",
            "restaurant": f"Restaurant {i}",
            "status": "pending",
            "ice_breakers": "[]",
            "sent_by_me": True,
            "name_card_collected": False,
            "chat_opened": False,
        }
        client.post("/api/v1/invitations/", json=invitation_data)

    response = client.get(f"/api/v1/invitations/sent/{sender_id}")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3
    for invitation in data:
        assert invitation["sender_id"] == sender_id


def test_get_received_invitations(db_session: Session):
    """Test getting invitations received by a user."""
    receiver_id = 2

    # Create invitations received by user 2
    for i in range(3):
        invitation_data = {
            "sender_id": i + 3,
            "receiver_id": receiver_id,
            "activity_id": f"received-activity-{i}",
            "restaurant": f"Restaurant {i}",
            "status": "pending",
            "ice_breakers": "[]",
            "sent_by_me": False,
            "name_card_collected": False,
            "chat_opened": False,
        }
        client.post("/api/v1/invitations/", json=invitation_data)

    response = client.get(f"/api/v1/invitations/received/{receiver_id}")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3
    for invitation in data:
        assert invitation["receiver_id"] == receiver_id


def test_get_pending_invitations(db_session: Session):
    """Test getting pending invitations for a user."""
    receiver_id = 2

    # Create mixed status invitations
    statuses = ["pending", "accepted", "declined", "pending"]
    for i, status in enumerate(statuses):
        invitation_data = {
            "sender_id": i + 3,
            "receiver_id": receiver_id,
            "activity_id": f"pending-activity-{i}",
            "restaurant": f"Restaurant {i}",
            "status": status,
            "ice_breakers": "[]",
            "sent_by_me": False,
            "name_card_collected": False,
            "chat_opened": False,
        }
        client.post("/api/v1/invitations/", json=invitation_data)

    response = client.get(f"/api/v1/invitations/pending/{receiver_id}")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 2  # Only pending invitations
    for invitation in data:
        assert invitation["status"] == "pending"
        assert invitation["receiver_id"] == receiver_id


def test_get_activity_invitations(db_session: Session):
    """Test getting invitations for an activity."""
    activity_id = "test-activity"

    # Create invitations for the same activity
    for i in range(3):
        invitation_data = {
            "sender_id": i + 1,
            "receiver_id": i + 2,
            "activity_id": activity_id,
            "restaurant": f"Restaurant {i}",
            "status": "pending",
            "ice_breakers": "[]",
            "sent_by_me": True,
            "name_card_collected": False,
            "chat_opened": False,
        }
        client.post("/api/v1/invitations/", json=invitation_data)

    response = client.get(f"/api/v1/invitations/activity/{activity_id}")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3
    for invitation in data:
        assert invitation["activity_id"] == activity_id


def test_delete_invitation(db_session: Session):
    """Test deleting an invitation."""
    invitation_data = {
        "sender_id": 1,
        "receiver_id": 2,
        "activity_id": "delete-test",
        "restaurant": "Test Restaurant",
        "status": "pending",
        "ice_breakers": "[]",
        "sent_by_me": True,
        "name_card_collected": False,
        "chat_opened": False,
    }

    create_response = client.post("/api/v1/invitations/", json=invitation_data)
    invitation_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/invitations/{invitation_id}")
    assert response.status_code == 204

    # Verify it's deleted
    get_response = client.get(f"/api/v1/invitations/{invitation_id}")
    assert get_response.status_code == 404


def test_invitation_validation():
    """Test invitation data validation."""
    # Test missing required fields
    response = client.post("/api/v1/invitations/", json={})
    assert response.status_code == 422

    # Test invalid data types
    response = client.post(
        "/api/v1/invitations/",
        json={
            "sender_id": "invalid",
            "receiver_id": 2,
            "activity_id": 123,
            "restaurant": None,
        },
    )
    assert response.status_code == 422
