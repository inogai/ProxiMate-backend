"""Behavior consistency tests for API endpoints."""

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.main import app

client = TestClient(app)


class TestActivityAPIConsistency:
    """Test consistency of Activity API endpoints."""

    def test_activity_crud_consistency(self, db_session: Session):
        """Test that Activity CRUD operations work consistently."""
        # Create activity
        activity_data = {
            "name": "Consistency Test Activity",
            "description": "Testing API consistency",
        }
        create_response = client.post("/api/v1/activities/", json=activity_data)
        assert create_response.status_code == 201

        activity_id = create_response.json()["id"]

        # Read activity
        get_response = client.get(f"/api/v1/activities/{activity_id}")
        assert get_response.status_code == 200

        activity_data = get_response.json()
        assert activity_data["name"] == "Consistency Test Activity"
        assert activity_data["description"] == "Testing API consistency"

        # Update activity
        update_data = {"description": "Updated description"}
        update_response = client.put(
            f"/api/v1/activities/{activity_id}", json=update_data
        )
        assert update_response.status_code == 200

        updated_data = update_response.json()
        assert updated_data["description"] == "Updated description"
        assert updated_data["name"] == "Consistency Test Activity"  # Unchanged

        # Delete activity
        delete_response = client.delete(f"/api/v1/activities/{activity_id}")
        assert delete_response.status_code == 204

        # Verify deletion
        get_response = client.get(f"/api/v1/activities/{activity_id}")
        assert get_response.status_code == 404

    def test_activity_search_consistency(self, db_session: Session):
        """Test that activity search works consistently."""
        # Create test activities
        activities = [
            {"name": "Hiking Adventure", "description": "Mountain hiking"},
            {"name": "Mountain Biking", "description": "Trail biking"},
            {"name": "City Walking", "description": "Urban exploration"},
        ]

        created_ids = []
        for activity in activities:
            response = client.post("/api/v1/activities/", json=activity)
            created_ids.append(response.json()["id"])

        # Search for "mountain" (case-insensitive)
        search_response = client.get("/api/v1/activities/search?q=mountain")
        assert search_response.status_code == 200

        results = search_response.json()
        assert len(results) == 2

        # Verify both expected activities are found
        names = [result["name"] for result in results]
        assert "Hiking Adventure" in names
        assert "Mountain Biking" in names

        # Clean up
        for activity_id in created_ids:
            client.delete(f"/api/v1/activities/{activity_id}")


class TestInvitationAPIConsistency:
    """Test consistency of Invitation API endpoints."""

    def test_invitation_crud_consistency(self, db_session: Session):
        """Test that Invitation CRUD operations work consistently."""
        invitation_data = {
            "sender_id": 1,
            "receiver_id": 2,
            "activity_id": "test-activity",
            "restaurant": "Test Restaurant",
            "status": "pending",
            "ice_breakers": "[]",
            "sent_by_me": True,
            "name_card_collected": False,
            "chat_opened": False,
        }

        # Create invitation
        create_response = client.post("/api/v1/invitations/", json=invitation_data)
        assert create_response.status_code == 201

        invitation_id = create_response.json()["id"]

        # Read invitation
        get_response = client.get(f"/api/v1/invitations/{invitation_id}")
        assert get_response.status_code == 200

        invitation_data = get_response.json()
        assert invitation_data["sender_id"] == 1
        assert invitation_data["receiver_id"] == 2
        assert invitation_data["status"] == "pending"

        # Update invitation (accept)
        accept_response = client.post(f"/api/v1/invitations/{invitation_id}/accept")
        assert accept_response.status_code == 200

        accepted_data = accept_response.json()
        assert accepted_data["status"] == "accepted"

        # Delete invitation
        delete_response = client.delete(f"/api/v1/invitations/{invitation_id}")
        assert delete_response.status_code == 204

        # Verify deletion
        get_response = client.get(f"/api/v1/invitations/{invitation_id}")
        assert get_response.status_code == 404

    def test_invitation_status_transitions(self, db_session: Session):
        """Test that invitation status transitions work consistently."""
        invitation_data = {
            "sender_id": 1,
            "receiver_id": 2,
            "activity_id": "test-activity",
            "restaurant": "Test Restaurant",
            "status": "pending",
            "ice_breakers": "[]",
            "sent_by_me": True,
            "name_card_collected": False,
            "chat_opened": False,
        }

        # Create invitation
        create_response = client.post("/api/v1/invitations/", json=invitation_data)
        invitation_id = create_response.json()["id"]

        # Test accept transition
        accept_response = client.post(f"/api/v1/invitations/{invitation_id}/accept")
        assert accept_response.status_code == 200
        assert accept_response.json()["status"] == "accepted"

        # Create another invitation for decline test
        create_response2 = client.post("/api/v1/invitations/", json=invitation_data)
        invitation_id2 = create_response2.json()["id"]

        # Test decline transition
        decline_response = client.post(f"/api/v1/invitations/{invitation_id2}/decline")
        assert decline_response.status_code == 200
        assert decline_response.json()["status"] == "declined"

        # Clean up
        client.delete(f"/api/v1/invitations/{invitation_id}")
        client.delete(f"/api/v1/invitations/{invitation_id2}")

    def test_invitation_user_queries(self, db_session: Session):
        """Test that user-specific invitation queries work consistently."""
        # Create invitations for user 1 as sender
        for i in range(3):
            invitation_data = {
                "sender_id": 1,
                "receiver_id": i + 2,
                "activity_id": f"activity-{i}",
                "restaurant": f"Restaurant {i}",
                "status": "pending",
                "ice_breakers": "[]",
                "sent_by_me": True,
                "name_card_collected": False,
                "chat_opened": False,
            }
            client.post("/api/v1/invitations/", json=invitation_data)

        # Test sent invitations
        sent_response = client.get("/api/v1/invitations/sent/1")
        assert sent_response.status_code == 200
        sent_invitations = sent_response.json()
        assert len(sent_invitations) == 3
        for invitation in sent_invitations:
            assert invitation["sender_id"] == 1

        # Test received invitations for user 2
        received_response = client.get("/api/v1/invitations/received/2")
        assert received_response.status_code == 200
        received_invitations = received_response.json()
        assert len(received_invitations) >= 1
        for invitation in received_invitations:
            assert invitation["receiver_id"] == 2


class TestChatRoomAPIConsistency:
    """Test consistency of ChatRoom API endpoints."""

    def test_chatroom_crud_consistency(self, db_session: Session):
        """Test that ChatRoom CRUD operations work consistently."""
        chat_room_data = {"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"}

        # Create chat room
        create_response = client.post("/api/v1/chatrooms/", json=chat_room_data)
        assert create_response.status_code == 201

        chat_room_id = create_response.json()["id"]

        # Read chat room
        get_response = client.get(f"/api/v1/chatrooms/{chat_room_id}")
        assert get_response.status_code == 200

        chat_room_data = get_response.json()
        assert chat_room_data["user1_id"] == 1
        assert chat_room_data["user2_id"] == 2
        assert chat_room_data["restaurant"] == "Test Restaurant"

        # Update chat room
        update_data = {"restaurant": "Updated Restaurant"}
        update_response = client.put(
            f"/api/v1/chatrooms/{chat_room_id}", json=update_data
        )
        assert update_response.status_code == 200

        updated_data = update_response.json()
        assert updated_data["restaurant"] == "Updated Restaurant"
        assert updated_data["user1_id"] == 1  # Unchanged

        # Delete chat room
        delete_response = client.delete(f"/api/v1/chatrooms/{chat_room_id}")
        assert delete_response.status_code == 204

        # Verify deletion
        get_response = client.get(f"/api/v1/chatrooms/{chat_room_id}")
        assert get_response.status_code == 404

    def test_chatroom_get_or_create_consistency(self, db_session: Session):
        """Test that get-or-create chat room works consistently."""
        # First call should create
        create_response = client.post(
            "/api/v1/chatrooms/get-or-create",
            params={"user1_id": 1, "user2_id": 2, "restaurant": "GetOrCreate Test"},
        )
        assert create_response.status_code == 201
        first_id = create_response.json()["id"]

        # Second call should get existing
        get_response = client.post(
            "/api/v1/chatrooms/get-or-create",
            params={
                "user1_id": 1,
                "user2_id": 2,
                "restaurant": "Different Restaurant",  # Should be ignored
            },
        )
        assert get_response.status_code == 201
        second_id = get_response.json()["id"]

        # Should be the same chat room
        assert first_id == second_id
        assert get_response.json()["restaurant"] == "GetOrCreate Test"

    def test_chatroom_user_queries(self, db_session: Session):
        """Test that user-specific chat room queries work consistently."""
        # Create chat rooms for user 1
        chat_room_ids = []
        for i in range(3):
            chat_room_data = {
                "user1_id": 1,
                "user2_id": i + 2,
                "restaurant": f"Restaurant {i}",
            }
            response = client.post("/api/v1/chatrooms/", json=chat_room_data)
            chat_room_ids.append(response.json()["id"])

        # Test user chat rooms
        user_response = client.get("/api/v1/chatrooms/users/1")
        assert user_response.status_code == 200
        user_chat_rooms = user_response.json()
        assert len(user_chat_rooms) == 3

        # Verify bidirectional relationship
        for chat_room in user_chat_rooms:
            assert chat_room["user1_id"] == 1 or chat_room["user2_id"] == 1

        # Test for user 2 (should find chat room with user 1)
        user2_response = client.get("/api/v1/chatrooms/users/2")
        assert user2_response.status_code == 200
        user2_chat_rooms = user2_response.json()
        assert len(user2_chat_rooms) >= 1

        # Clean up
        for chat_room_id in chat_room_ids:
            client.delete(f"/api/v1/chatrooms/{chat_room_id}")


class TestChatMessageAPIConsistency:
    """Test consistency of ChatMessage API endpoints."""

    def test_message_crud_consistency(self, db_session: Session):
        """Test that ChatMessage CRUD operations work consistently."""
        # First create a chat room
        chat_room_response = client.post(
            "/api/v1/chatrooms/",
            json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
        )
        chat_room_id = chat_room_response.json()["id"]

        message_data = {
            "chat_room_id": chat_room_id,
            "sender_id": 1,
            "text": "Test message",
            "is_mine": True,
            "invitation_id": None,
        }

        # Create message
        create_response = client.post("/api/v1/messages/", json=message_data)
        assert create_response.status_code == 201

        message_id = create_response.json()["id"]

        # Read message
        get_response = client.get(f"/api/v1/messages/{message_id}")
        assert get_response.status_code == 200

        message_data = get_response.json()
        assert message_data["chat_room_id"] == chat_room_id
        assert message_data["sender_id"] == 1
        assert message_data["text"] == "Test message"

        # Update message
        update_data = {"text": "Updated message"}
        update_response = client.put(f"/api/v1/messages/{message_id}", json=update_data)
        assert update_response.status_code == 200

        updated_data = update_response.json()
        assert updated_data["text"] == "Updated message"
        assert updated_data["sender_id"] == 1  # Unchanged

        # Delete message
        delete_response = client.delete(f"/api/v1/messages/{message_id}")
        assert delete_response.status_code == 204

        # Verify deletion
        get_response = client.get(f"/api/v1/messages/{message_id}")
        assert get_response.status_code == 404

    def test_message_chat_room_queries(self, db_session: Session):
        """Test that chat room message queries work consistently."""
        # Create chat room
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
            response = client.post("/api/v1/messages/", json=message_data)
            message_ids.append(response.json()["id"])

        # Test chat room messages
        chat_room_response = client.get(f"/api/v1/messages/chatrooms/{chat_room_id}")
        assert chat_room_response.status_code == 200
        chat_room_messages = chat_room_response.json()
        assert len(chat_room_messages) == 3

        for message in chat_room_messages:
            assert message["chat_room_id"] == chat_room_id

        # Test latest message
        latest_response = client.get(
            f"/api/v1/messages/chatrooms/{chat_room_id}/latest"
        )
        assert latest_response.status_code == 200
        latest_message = latest_response.json()
        assert latest_message["id"] == message_ids[-1]  # Last created message

        # Clean up
        for message_id in message_ids:
            client.delete(f"/api/v1/messages/{message_id}")

    def test_send_message_consistency(self, db_session: Session):
        """Test that send message endpoint works consistently."""
        # Create chat room
        chat_room_response = client.post(
            "/api/v1/chatrooms/",
            json={"user1_id": 1, "user2_id": 2, "restaurant": "Test Restaurant"},
        )
        chat_room_id = chat_room_response.json()["id"]

        # Send message using send endpoint
        send_response = client.post(
            "/api/v1/messages/send",
            params={
                "chat_room_id": chat_room_id,
                "sender_id": 1,
                "text": "Sent via endpoint",
                "is_mine": True,
                "invitation_id": None,
            },
        )
        assert send_response.status_code == 201

        sent_message = send_response.json()
        assert sent_message["chat_room_id"] == chat_room_id
        assert sent_message["sender_id"] == 1
        assert sent_message["text"] == "Sent via endpoint"
        assert sent_message["is_mine"]

        # Verify message exists
        get_response = client.get(f"/api/v1/messages/{sent_message['id']}")
        assert get_response.status_code == 200

        # Clean up
        client.delete(f"/api/v1/messages/{sent_message['id']}")


class TestAPIErrorHandling:
    """Test consistent error handling across APIs."""

    def test_not_found_errors(self):
        """Test that 404 errors are handled consistently."""
        # Test non-existent resources
        endpoints = [
            "/api/v1/activities/non-existent-id",
            "/api/v1/invitations/non-existent-id",
            "/api/v1/chatrooms/non-existent-id",
            "/api/v1/messages/non-existent-id",
        ]

        for endpoint in endpoints:
            response = client.get(endpoint)
            assert response.status_code == 404
            assert "not found" in response.json()["detail"].lower()

    def test_validation_errors(self):
        """Test that validation errors are handled consistently."""
        # Test invalid data for each endpoint
        invalid_data_tests = [
            ("/api/v1/activities/", {}),
            ("/api/v1/invitations/", {}),
            ("/api/v1/chatrooms/", {}),
            ("/api/v1/messages/", {}),
        ]

        for endpoint, data in invalid_data_tests:
            response = client.post(endpoint, json=data)
            assert response.status_code == 422

    def test_duplicate_resource_errors(self, db_session: Session):
        """Test that duplicate resource errors are handled consistently."""
        # Test duplicate activity
        activity_data = {"name": "Duplicate Test", "description": "Test"}
        response1 = client.post("/api/v1/activities/", json=activity_data)
        assert response1.status_code == 201

        response2 = client.post("/api/v1/activities/", json=activity_data)
        assert response2.status_code == 400
        assert "already exists" in response2.json()["detail"]

        # Test duplicate chat room
        chat_room_data = {"user1_id": 1, "user2_id": 2, "restaurant": "Duplicate Test"}
        response3 = client.post("/api/v1/chatrooms/", json=chat_room_data)
        assert response3.status_code == 201

        response4 = client.post("/api/v1/chatrooms/", json=chat_room_data)
        assert response4.status_code == 400
        assert "already exists" in response4.json()["detail"]
