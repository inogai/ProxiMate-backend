# ProxiMate Backend API Documentation

## Overview
This is a REST API for a social dining app that helps users connect for meals and activities.

## Base URL
```
http://localhost:8000
```

## Models

### User
```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com",
  "school": "Stanford University",
  "major": "Computer Science",
  "interests": "Hiking, Cooking, Photography",
  "background": "Software engineer who loves meeting new people",
  "profile_image": null,
  "created_at": "2025-11-21T14:07:58.393977"
}
```

### Activity
```json
{
  "id": "dfb411ff-54df-40f8-8839-44fdeee51c5e",
  "name": "Coffee Chat",
  "description": "Meet for coffee and conversation",
  "created_at": "2025-11-21T14:07:58.393977"
}
```

### Invitation
```json
{
  "id": "9f47d183-20b3-4319-936a-1079b1beb1de",
  "sender_id": 1,
  "receiver_id": 2,
  "activity_id": "dfb411ff-54df-40f8-8839-44fdeee51c5e",
  "restaurant": "Local Cafe",
  "status": "accepted",
  "ice_breakers": "[{\"question\": \"What's your favorite food?\", \"answer\": \"Italian\"}]",
  "sent_by_me": true,
  "name_card_collected": true,
  "chat_opened": true,
  "created_at": "2025-11-21T14:07:58.393977"
}
```

### ChatRoom
```json
{
  "id": "d1c6c941-4a53-4821-aaf2-4f8876edfa34",
  "peer_id": 2,
  "peer_name": "Bob Johnson",
  "restaurant": "Local Cafe",
  "created_at": "2025-11-21T14:07:58.393977"
}
```

### ChatMessage
```json
{
  "id": "a3181dba-bd19-4e84-a803-ca0a267052ab",
  "chat_room_id": "d1c6c941-4a53-4821-aaf2-4f8876edfa34",
  "sender_id": 1,
  "text": "Hi! Looking forward to meeting you!",
  "is_mine": true,
  "timestamp": "2025-11-21T14:10:04.868666"
}
```

### Location
```json
{
  "id": 1,
  "user_id": 1,
  "latitude": 37.7749,
  "longitude": -122.4194,
  "timestamp": "2025-11-21T14:07:58.393977"
}
```

## Endpoints

### Health Check
- **GET** `/health` - Check if API is running

### Users
- **GET** `/users/` - Get all users (supports filtering by school, major, interests)
- **GET** `/users/{user_id}` - Get user by ID
- **POST** `/users/` - Create new user
- **PUT** `/users/{user_id}` - Update user profile
- **POST** `/users/{user_id}/profile-image` - Upload profile image
- **DELETE** `/users/{user_id}/profile-image` - Delete profile image

### Activities
- **GET** `/activities` - Get all activities
- **POST** `/activities` - Create new activity
- **DELETE** `/activities/{activity_id}` - Delete activity

### Invitations
- **GET** `/invitations?user_id={id}` - Get user's invitations (sent/received)
- **POST** `/invitations` - Send invitation
- **PUT** `/invitations/{invitation_id}/accept` - Accept invitation
- **PUT** `/invitations/{invitation_id}/decline` - Decline invitation
- **PUT** `/invitations/{invitation_id}/chat-opened` - Mark chat as opened
- **PUT** `/invitations/{invitation_id}/collect-name-card` - Collect name card
- **PUT** `/invitations/{invitation_id}/not-good-match` - Mark as not good match

### Chat Rooms
- **GET** `/chatrooms?user_id={id}` - Get user's chat rooms
- **POST** `/chatrooms` - Create chat room
- **GET** `/chatrooms/{chatroom_id}` - Get chat room details
- **GET** `/chatrooms/{chatroom_id}/messages` - Get chat messages
- **POST** `/chatrooms/{chatroom_id}/messages` - Send message

### Location
- **POST** `/users/{user_id}/location` - Update user location
- **GET** `/users/nearby?latitude={lat}&longitude={lng}&radius_km={radius}` - Get nearby users

## Usage Examples

### Create a User
```bash
curl -X POST "http://localhost:8000/users/" \
-H "Content-Type: application/json" \
-d '{
  "name": "John Doe",
  "email": "john@example.com",
  "school": "Stanford University",
  "major": "Computer Science",
  "interests": "Hiking, Cooking, Photography",
  "background": "Software engineer who loves meeting new people"
}'
```

### Get Nearby Users
```bash
curl -X GET "http://localhost:8000/users/nearby?latitude=37.7749&longitude=-122.4194&radius_km=5"
```

### Send Invitation
```bash
curl -X POST "http://localhost:8000/invitations/" \
-H "Content-Type: application/json" \
-d '{
  "sender_id": 1,
  "receiver_id": 2,
  "activity_id": "activity-uuid",
  "restaurant": "Local Cafe",
  "ice_breakers": "[{\"question\": \"What's your favorite food?\", \"answer\": \"Italian\"}]",
  "sent_by_me": true
}'
```

### Send Chat Message
```bash
curl -X POST "http://localhost:8000/chatrooms/{chatroom_id}/messages" \
-H "Content-Type: application/json" \
-d '{
  "sender_id": 1,
  "text": "Hi! Looking forward to meeting you!",
  "is_mine": true
}'
```

## Database
- Uses SQLite database (`proximate.db`)
- Auto-creates tables on startup
- Includes SQLModel for ORM functionality

## Features
- User profiles with filtering
- Location-based user discovery
- Activity management
- Invitation system with status tracking
- Real-time chat functionality
- Profile image upload
- Ice breaker questions
- Name card collection

## Running the Server
```bash
uv run python main.py
```

The server will start on `http://localhost:8000` with auto-reload enabled.
