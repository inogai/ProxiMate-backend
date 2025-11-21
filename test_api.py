#!/usr/bin/env python3
"""
Test script for ProxiMate API endpoints
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"


def test_endpoint(method, endpoint, data=None, params=None):
    """Test an API endpoint"""
    url = f"{BASE_URL}{endpoint}"

    try:
        if method == "GET":
            response = requests.get(url, params=params)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "PUT":
            response = requests.put(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        else:
            print(f"Unsupported method: {method}")
            return False

        print(f"{method} {endpoint}")
        print(f"Status: {response.status_code}")

        if response.status_code < 400:
            try:
                print(f"Response: {json.dumps(response.json(), indent=2)}")
            except:
                print(f"Response: {response.text}")
        else:
            print(f"Error: {response.text}")

        print("-" * 50)
        return response.status_code < 400

    except Exception as e:
        print(f"Error testing {method} {endpoint}: {e}")
        print("-" * 50)
        return False


def main():
    print("Testing ProxiMate API endpoints...")
    print("=" * 50)

    # Test health endpoint
    test_endpoint("GET", "/health")

    # Test user endpoints
    print("\n=== USER ENDPOINTS ===")

    # Create user
    user_data = {
        "name": "Alice Smith",
        "email": "alice@example.com",
        "school": "MIT",
        "major": "Physics",
        "interests": "Reading, Hiking, Cooking",
        "background": "Graduate student looking to meet new people",
    }
    test_endpoint("POST", "/users/", user_data)

    # Get all users
    test_endpoint("GET", "/users/")

    # Get user by ID
    test_endpoint("GET", "/users/1")

    # Test activity endpoints
    print("\n=== ACTIVITY ENDPOINTS ===")

    # Create activity
    activity_data = {
        "name": "Lunch Meetup",
        "description": "Casual lunch at a local restaurant",
    }
    test_endpoint("POST", "/activities/", activity_data)

    # Get all activities
    test_endpoint("GET", "/activities/")

    # Test location endpoints
    print("\n=== LOCATION ENDPOINTS ===")

    # Update user location
    location_data = {"latitude": 37.7749, "longitude": -122.4194}
    test_endpoint("POST", "/users/1/location", location_data)

    # Get nearby users
    test_endpoint(
        "GET",
        "/users/nearby",
        params={"latitude": 37.7749, "longitude": -122.4194, "radius_km": 10},
    )

    # Test invitation endpoints
    print("\n=== INVITATION ENDPOINTS ===")

    # Create another user for invitation
    user2_data = {
        "name": "Bob Johnson",
        "email": "bob@example.com",
        "school": "Stanford",
        "major": "Computer Science",
        "interests": "Gaming, Movies, Music",
        "background": "Software developer who enjoys good food",
    }
    test_endpoint("POST", "/users/", user2_data)

    # Send invitation (using the actual activity ID from previous response)
    invitation_data = {
        "sender_id": 1,
        "receiver_id": 2,
        "activity_id": "dfb411ff-54df-40f8-8839-44fdeee51c5e",
        "restaurant": "Local Cafe",
        "ice_breakers": '[{"question": "What\'s your favorite food?", "answer": "Italian"}]',
        "sent_by_me": True,
    }
    test_endpoint("POST", "/invitations/", invitation_data)

    # Get invitations
    test_endpoint("GET", "/invitations", params={"user_id": 1})

    # Test chat room endpoints
    print("\n=== CHAT ROOM ENDPOINTS ===")

    # Create chat room
    chatroom_data = {
        "peer_id": 2,
        "peer_name": "Bob Johnson",
        "restaurant": "Local Cafe",
    }
    test_endpoint("POST", "/chatrooms/", chatroom_data)

    # Get chat rooms
    test_endpoint("GET", "/chatrooms", params={"user_id": 1})

    print("\nAPI testing completed!")


if __name__ == "__main__":
    main()
