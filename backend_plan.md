# ProxiMate Backend Plan

## Overview

ProxiMate is a social networking app for connecting people who want to meet for meals and activities. This backend plan outlines the required data schemas, API endpoints, and architecture to support the Flutter frontend.

## Core Features

- User profile management
- Peer discovery and matching
- Activity creation and management
- Invitation system for meetups
- Real-time chat functionality
- Connection/network management
- User rating system
- Restaurant selection

## Data Schemas

### Users Collection

```typescript
interface User {
  id: string; // UUID
  userName: string;
  email?: string;
  school?: string;
  major?: string;
  interests?: string; // Comma-separated tags
  background?: string;
  profileImagePath?: string;
  profileImageUrl?: string;
  location?: {
    latitude: number;
    longitude: number;
    lastUpdated: Date;
  };
  preferences?: {
    maxDistance: number; // km
    dietaryRestrictions?: string[];
    preferredMealTimes?: string[];
  };
  createdAt: Date;
  updatedAt: Date;
  isActive: boolean;
  lastActiveAt: Date;
}
```

### Activities Collection

```typescript
interface Activity {
  id: string; // UUID
  name: string;
  description: string;
  creatorId: string; // User ID
  type: "search" | "custom";
  status: "active" | "completed" | "cancelled";
  location?: {
    latitude: number;
    longitude: number;
    address?: string;
  };
  maxParticipants?: number;
  currentParticipants: number;
  scheduledAt?: Date;
  createdAt: Date;
  updatedAt: Date;
}
```

### Invitations Collection

```typescript
interface Invitation {
  id: string; // UUID
  fromUserId: string;
  toUserId: string;
  activityId: string;
  restaurant: string;
  status: "pending" | "accepted" | "declined";
  iceBreakers: Array<{
    question: string;
    answer: string;
  }>;
  nameCardCollected: boolean;
  chatOpened: boolean;
  createdAt: Date;
  respondedAt?: Date;
  expiresAt: Date;
}
```

### Connections Collection

```typescript
interface Connection {
  id: string; // UUID
  fromUserId: string;
  toUserId: string;
  restaurant: string;
  status: "accepted" | "blocked";
  notes?: string;
  collectedAt: Date;
  createdAt: Date;
}
```

### Chat Rooms Collection

```typescript
interface ChatRoom {
  id: string; // UUID
  participantIds: string[]; // [2] for 1-on-1
  activityId?: string;
  restaurant?: string;
  lastMessage?: {
    text: string;
    senderId: string;
    timestamp: Date;
  };
  createdAt: Date;
  updatedAt: Date;
}
```

### Chat Messages Collection

```typescript
interface ChatMessage {
  id: string; // UUID
  chatRoomId: string;
  senderId: string;
  text: string;
  messageType: "text" | "image" | "location";
  isRead: boolean;
  readAt?: Date;
  createdAt: Date;
  editedAt?: Date;
}
```

### User Ratings Collection

```typescript
interface UserRating {
  id: string; // UUID
  ratedUserId: string;
  ratedByUserId: string;
  rating: number; // 1-5
  reason?: string; // Required for 1-2 star ratings
  invitationId?: string;
  createdAt: Date;
}
```

### Restaurants Collection (Optional)

```typescript
interface Restaurant {
  id: string; // UUID
  name: string;
  address: string;
  location: {
    latitude: number;
    longitude: number;
  };
  cuisine: string[];
  priceRange: number; // 1-4
  rating: number;
  imageUrl?: string;
  isOpen: boolean;
  hours: {
    [key: string]: string; // day: hours
  };
}
```

## API Endpoints

### Authentication

```
POST   /api/auth/register
POST   /api/auth/login
POST   /api/auth/logout
POST   /api/auth/refresh
GET    /api/auth/me
```

### Users

```
GET    /api/users/profile
PUT    /api/users/profile
POST   /api/users/avatar
GET    /api/users/:id
PUT    /api/users/location
GET    /api/users/search
```

### Activities

```
GET    /api/activities
POST   /api/activities
GET    /api/activities/:id
PUT    /api/activities/:id
DELETE /api/activities/:id
POST   /api/activities/:id/join
POST   /api/activities/:id/leave
```

### Peer Discovery

```
GET    /api/peers/nearby
GET    /api/peers/recommendations
GET    /api/peers/:id
POST   /api/peers/calculate-match
```

### Invitations

```
GET    /api/invitations
POST   /api/invitations
GET    /api/invitations/:id
PUT    /api/invitations/:id/accept
PUT    /api/invitations/:id/decline
PUT    /api/invitations/:id/read
```

### Connections

```
GET    /api/connections
POST   /api/connections
GET    /api/connections/:id
PUT    /api/connections/:id/notes
DELETE /api/connections/:id
GET    /api/connections/network/:userId
```

### Chat

```
GET    /api/chat/rooms
GET    /api/chat/rooms/:id
GET    /api/chat/rooms/:id/messages
POST   /api/chat/rooms/:id/messages
PUT    /api/chat/messages/:id/read
POST   /api/chat/rooms/:id/typing
```

### Ratings

```
GET    /api/ratings
POST   /api/ratings
GET    /api/ratings/user/:userId
GET    /api/ratings/my-ratings
```

### Restaurants

```
GET    /api/restaurants
GET    /api/restaurants/nearby
GET    /api/restaurants/:id
GET    /api/restaurants/search
```

## Real-time Features (WebSocket)

### Events

```typescript
// Connection events
"user_connected";
"user_disconnected";
"location_updated";

// Invitation events
"invitation_received";
"invitation_accepted";
"invitation_declined";
"invitation_expired";

// Chat events
"message_received";
"message_read";
"typing_started";
"typing_stopped";

// Activity events
"activity_updated";
"participant_joined";
"participant_left";
```

## Matching Algorithm

### Proximity Matching

- Filter users within max distance preference
- Consider last known location (with decay factor)
- Factor in user availability status

### Interest Matching

```typescript
function calculateMatchScore(user1: User, user2: User): number {
  const user1Tags = extractTags(user1.interests, user1.major, user1.school);
  const user2Tags = extractTags(user2.interests, user2.major, user2.school);

  const commonTags = user1Tags.filter((tag) => user2Tags.includes(tag));
  const totalUniqueTags = new Set([...user1Tags, ...user2Tags]).size;

  return commonTags.length / totalUniqueTags; // 0.0 to 1.0
}
```

### Distance Scoring

- Closer users get higher scores
- Exponential decay based on distance
- User preference overrides default distance limits

## Database Design

### Primary Collections

- **users**: User profiles and preferences
- **activities**: Activity management
- **invitations**: Invitation tracking
- **connections**: User connections
- **chat_rooms**: Chat session management
- **chat_messages**: Message storage
- **user_ratings**: Rating system
- **restaurants**: Restaurant data

### Indexes

```javascript
// Users collection
db.users.createIndex({ location: "2dsphere" });
db.users.createIndex({ school: 1, major: 1 });
db.users.createIndex({ lastActiveAt: -1 });

// Invitations collection
db.invitations.createIndex({ toUserId: 1, status: 1 });
db.invitations.createIndex({ fromUserId: 1, status: 1 });
db.invitations.createIndex({ activityId: 1 });

// Chat messages collection
db.chat_messages.createIndex({ chatRoomId: 1, createdAt: -1 });
db.chat_messages.createIndex({ senderId: 1, isRead: 1 });

// Connections collection
db.connections.createIndex({ fromUserId: 1 });
db.connections.createIndex({ toUserId: 1 });
```

## Security Considerations

### Authentication & Authorization

- JWT tokens with refresh mechanism
- Rate limiting on sensitive endpoints
- Input validation and sanitization
- CORS configuration

### Data Privacy

- Location data encryption
- User consent for data sharing
- Data retention policies
- GDPR compliance considerations

### Content Moderation

- Automated profanity filtering
- User reporting system
- Admin moderation tools
- Rating abuse prevention

## Scalability Considerations

### Caching Strategy

- Redis for session management
- Cache frequently accessed user profiles
- Restaurant data caching
- Location-based query caching

### Performance Optimization

- Database connection pooling
- Pagination for large datasets
- Image CDN integration
- Background job processing

### Monitoring & Analytics

- API response time monitoring
- User engagement metrics
- Error tracking and alerting
- Performance profiling

## Technology Stack Recommendations

### Backend Framework

- **Node.js + Express** or **Python + FastAPI**
- **TypeScript** for type safety
- **Prisma** or **Mongoose** for database ORM

### Database

- **PostgreSQL** for relational data
- **MongoDB** for flexible document storage
- **Redis** for caching and sessions

### Real-time Communication

- **Socket.IO** for WebSocket connections
- **Redis Pub/Sub** for multi-instance scaling

### Infrastructure

- **Docker** for containerization
- **AWS/Azure/GCP** for cloud hosting
- **Cloudflare** for CDN and security

### Additional Services

- **AWS S3** or **Cloudinary** for image storage
- **SendGrid** for email notifications
- **Twilio** for SMS notifications
- **Google Maps API** for location services

## Development Phases

### Phase 1: Core Functionality

- User authentication and profiles
- Basic peer discovery
- Invitation system
- Simple chat functionality

### Phase 2: Enhanced Features

- Advanced matching algorithms
- Real-time notifications
- Restaurant integration
- Rating system

### Phase 3: Scale & Optimize

- Performance optimization
- Advanced analytics
- Content moderation
- Mobile app enhancements

This backend plan provides a comprehensive foundation for the ProxiMate app, supporting all current features while allowing for future growth and enhancement.

