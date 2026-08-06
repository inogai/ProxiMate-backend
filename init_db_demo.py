#!/usr/bin/env python3
"""Script to initialize the database with sample data."""

from app.database import engine, SessionLocal
from app.models import ChatRoom, User, Activity, chatroom
from app.models.connection import Connection
from sqlmodel import SQLModel
from datetime import datetime

def main():
    # Clear database
    print("Dropping all tables...")
    SQLModel.metadata.drop_all(engine)

    # Create database tables
    print("Creating all tables...")
    SQLModel.metadata.create_all(engine)

    # Sample users
    users = [
        User(
            displayname="Alex",
            school="HKUST",
            major="Computer Science",
            interests="Coding, Board Games, Music",
            bio="Computer science student passionate about technology.",
            created_at=datetime.now()
        ),
        User(
            displayname="Michael",
            school="HKUST",
            major="Computer Science, Business",
            interests="Coding, Board Games, Sports",
            bio="Engineering student who enjoys coding and playing board games.",
            created_at=datetime.now()
        ),
        User(
            displayname="Sarah",
            school="HKUST",
            major="Electrical Engineering",
            interests="Board Games, Music",
            bio="Electrical engineering student with a love for music and games.",
            created_at=datetime.now()
        ),
    ]

    # Sample activities
    activities = [
        Activity(name="Hiking", description="Outdoor activity involving trails and mountains", created_at=datetime.now()),
        Activity(name="Coding", description="Programming and software development sessions", created_at=datetime.now()),
        Activity(name="Reading", description="Book club and reading discussions", created_at=datetime.now()),
        Activity(name="Cooking", description="Recipe sharing and cooking classes", created_at=datetime.now()),
        Activity(name="Music", description="Music practice and jam sessions", created_at=datetime.now()),
        Activity(name="Board Games", description="Group board game sessions and tournaments", created_at=datetime.now()),
    ]

    connections = [
        Connection(
            user1_id=1,
            user2_id=2,
            invitation_id="invitation_1",
            status="accepted",
            created_at=datetime.now()
        ),
        Connection(
            user1_id=1,
            user2_id=3,
            invitation_id="invitation_2",
            status="accepted",
            created_at=datetime.now()
        ),
    ]

    chatrooms = [
        ChatRoom(
            user1_id=1,
            user2_id=3,
            restaurant="Pasta Place",
            is_closed=False,
            created_at=datetime.now()
        ),
    ]

    print("Inserting sample data...")

    with SessionLocal() as session:
        # Add users
        for user in users:
            session.add(user)
            session.commit()
            session.refresh(user)
            print(f"Added user: {user.displayname}")

        # Add activities
        for activity in activities:
            session.add(activity)
            session.commit()
            session.refresh(activity)
            print(f"Added activity: {activity.name}")

        for connection in connections:
            session.add(connection)
            session.commit()
            session.refresh(connection)
            print(f"Added connection between user {connection.user1_id} and user {connection.user2_id}")

        for chatroom in chatrooms:
            session.add(chatroom)
            session.commit()
            session.refresh(chatroom)
            print(f"Added chatroom between user {chatroom.user1_id} and user {chatroom.user2_id}")

    print("Database initialized successfully!")

if __name__ == "__main__":
    main()
