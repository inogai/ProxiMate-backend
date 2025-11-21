#!/usr/bin/env python3
import requests
import json

BASE_URL = "http://localhost:8000"

# Create second user first
user_data = {
    "username": "alice_smith",
    "school": "MIT",
    "major": "Physics",
    "interests": "Reading, Hiking, Cooking",
    "bio": "Graduate student looking to meet new people",
}

response = requests.post(f"{BASE_URL}/users/", json=user_data)
print("Create User Status:", response.status_code)
user2 = response.json()
print("User 2 ID:", user2["id"])

# Test invitation creation
invitation_data = {
    "sender_id": 1,
    "receiver_id": user2["id"],
    "activity_id": "34e98e08-24e1-4d1e-87e2-ea97c6a3d781",
    "restaurant": "Local Cafe",
    "ice_breakers": '[{"question": "What is your favorite food?", "answer": "Italian"}]',
    "sent_by_me": True,
}

response = requests.post(f"{BASE_URL}/invitations", json=invitation_data)
print("\nInvitation Status:", response.status_code)
print("Invitation Response:", response.json())

# Test chat room creation
chatroom_data = {
    "peer_id": user2["id"],
    "peer_name": user2["username"],
    "restaurant": "Local Cafe",
}

response = requests.post(f"{BASE_URL}/chatrooms", json=chatroom_data)
print("\nChat Room Status:", response.status_code)
chatroom = response.json()
print("Chat Room Response:", chatroom)

# Test accepting invitation
invitation_id = "66773700-9451-4989-a084-23540ae50671"
response = requests.put(f"{BASE_URL}/invitations/{invitation_id}/accept")
print("\nAccept Invitation Status:", response.status_code)
print("Accept Invitation Response:", response.json())

# Test marking chat as opened
response = requests.put(f"{BASE_URL}/invitations/{invitation_id}/chat-opened")
print("\nChat Opened Status:", response.status_code)
print("Chat Opened Response:", response.json())

# Test collecting name card
response = requests.put(f"{BASE_URL}/invitations/{invitation_id}/collect-name-card")
print("\nCollect Name Card Status:", response.status_code)
print("Collect Name Card Response:", response.json())

# Test sending chat message
chatroom_id = chatroom["id"]
message_data = {
    "sender_id": 1,
    "text": "Hi! Looking forward to meeting you!",
    "is_mine": True,
}

response = requests.post(
    f"{BASE_URL}/chatrooms/{chatroom_id}/messages", json=message_data
)
print("\nSend Message Status:", response.status_code)
print("Send Message Response:", response.json())

# Test getting chat messages
response = requests.get(f"{BASE_URL}/chatrooms/{chatroom_id}/messages")
print("\nGet Messages Status:", response.status_code)
print("Get Messages Response:", response.json())
