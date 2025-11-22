"""Tests for Activity API endpoints."""

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.main import app

client = TestClient(app)


def test_create_activity(db_session: Session):
    """Test creating a new activity."""
    activity_data = {
        "name": "Test Activity",
        "description": "A test activity for unit testing",
    }
    response = client.post("/api/v1/activities/", json=activity_data)
    assert response.status_code == 201

    data = response.json()
    assert data["name"] == activity_data["name"]
    assert data["description"] == activity_data["description"]
    assert "id" in data
    assert "created_at" in data


def test_create_duplicate_activity(db_session: Session):
    """Test creating a duplicate activity fails."""
    activity_data = {
        "name": "Duplicate Activity",
        "description": "A duplicate activity",
    }

    # Create first activity
    response1 = client.post("/api/v1/activities/", json=activity_data)
    assert response1.status_code == 201

    # Try to create duplicate
    response2 = client.post("/api/v1/activities/", json=activity_data)
    assert response2.status_code == 400
    assert "already exists" in response2.json()["detail"]


def test_get_activities(db_session: Session):
    """Test getting multiple activities."""
    # Create test activities
    activities = [
        {"name": f"Activity {i}", "description": f"Description {i}"} for i in range(3)
    ]

    for activity in activities:
        client.post("/api/v1/activities/", json=activity)

    response = client.get("/api/v1/activities/")
    assert response.status_code == 200

    data = response.json()
    assert len(data) >= 3

    # Check pagination
    response = client.get("/api/v1/activities/?skip=0&limit=2")
    assert response.status_code == 200
    assert len(response.json()) <= 2


def test_get_activity_by_id(db_session: Session):
    """Test getting an activity by ID."""
    activity_data = {"name": "Get By ID Test", "description": "Test getting by ID"}

    create_response = client.post("/api/v1/activities/", json=activity_data)
    activity_id = create_response.json()["id"]

    response = client.get(f"/api/v1/activities/{activity_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == activity_id
    assert data["name"] == activity_data["name"]


def test_get_nonexistent_activity():
    """Test getting a non-existent activity."""
    fake_id = "non-existent-id"
    response = client.get(f"/api/v1/activities/{fake_id}")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_update_activity(db_session: Session):
    """Test updating an activity."""
    activity_data = {"name": "Update Test", "description": "Original description"}

    create_response = client.post("/api/v1/activities/", json=activity_data)
    activity_id = create_response.json()["id"]

    update_data = {"description": "Updated description"}
    response = client.put(f"/api/v1/activities/{activity_id}", json=update_data)
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == activity_id
    assert data["description"] == "Updated description"
    assert data["name"] == activity_data["name"]  # Should remain unchanged


def test_update_activity_duplicate_name(db_session: Session):
    """Test updating activity with duplicate name fails."""
    # Create two activities
    activity1_data = {"name": "Activity 1", "description": "First activity"}
    activity2_data = {"name": "Activity 2", "description": "Second activity"}

    client.post("/api/v1/activities/", json=activity1_data)
    response2 = client.post("/api/v1/activities/", json=activity2_data)

    activity2_id = response2.json()["id"]

    # Try to update activity2 with activity1's name
    update_data = {"name": "Activity 1"}
    response = client.put(f"/api/v1/activities/{activity2_id}", json=update_data)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_update_nonexistent_activity():
    """Test updating a non-existent activity."""
    fake_id = "non-existent-id"
    update_data = {"description": "Updated"}
    response = client.put(f"/api/v1/activities/{fake_id}", json=update_data)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_delete_activity(db_session: Session):
    """Test deleting an activity."""
    activity_data = {"name": "Delete Test", "description": "Activity to delete"}

    create_response = client.post("/api/v1/activities/", json=activity_data)
    activity_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/activities/{activity_id}")
    assert response.status_code == 204

    # Verify it's deleted
    get_response = client.get(f"/api/v1/activities/{activity_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_activity():
    """Test deleting a non-existent activity."""
    fake_id = "non-existent-id"
    response = client.delete(f"/api/v1/activities/{fake_id}")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_search_activities(db_session: Session):
    """Test searching activities by name."""
    # Create test activities
    activities = [
        {"name": "Hiking Adventure", "description": "Mountain hiking"},
        {"name": "Mountain Biking", "description": "Trail biking"},
        {"name": "City Walking", "description": "Urban exploration"},
        {"name": "Rock Climbing", "description": "Indoor climbing"},
    ]

    for activity in activities:
        client.post("/api/v1/activities/", json=activity)

    # Search for "mountain"
    response = client.get("/api/v1/activities/search?q=mountain")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 2  # Should find "Hiking Adventure" and "Mountain Biking"

    # Verify case-insensitive search
    response = client.get("/api/v1/activities/search?q=MOUNTAIN")
    assert response.status_code == 200
    assert len(response.json()) == 2

    # Search for partial match
    response = client.get("/api/v1/activities/search?q=walk")
    assert response.status_code == 200
    assert len(response.json()) == 1  # Should find "City Walking"


def test_search_activities_no_results():
    """Test searching activities with no results."""
    response = client.get("/api/v1/activities/search?q=nonexistent")
    assert response.status_code == 200
    assert len(response.json()) == 0


def test_search_activities_empty_query():
    """Test searching activities with empty query."""
    response = client.get("/api/v1/activities/search?q=")
    assert response.status_code == 422  # Validation error


def test_activity_validation():
    """Test activity data validation."""
    # Test missing required fields
    response = client.post("/api/v1/activities/", json={})
    assert response.status_code == 422

    # Test invalid data types
    response = client.post("/api/v1/activities/", json={"name": 123, "description": []})
    assert response.status_code == 422
