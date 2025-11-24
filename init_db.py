#!/usr/bin/env python3
"""Script to initialize the database with sample data."""

from app.database import engine, SessionLocal
from app.models import User, Activity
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
            displayname="Alice Johnson",
            school="University of California",
            major="Computer Science",
            interests="Hiking, Reading, Coding",
            bio="Computer science student passionate about outdoor activities and technology.",
            created_at=datetime.now()
        ),
        User(
            displayname="Bob Smith",
            school="Stanford University",
            major="Engineering",
            interests="Cooking, Music, Sports",
            bio="Engineering student who enjoys cooking and playing guitar.",
            created_at=datetime.now()
        )
    ]

    # Sample activities
    activities = [
        Activity(name="Hiking", description="Outdoor activity involving trails and mountains", created_at=datetime.now()),
        Activity(name="Coding", description="Programming and software development sessions", created_at=datetime.now()),
        Activity(name="Reading", description="Book club and reading discussions", created_at=datetime.now()),
        Activity(name="Cooking", description="Recipe sharing and cooking classes", created_at=datetime.now()),
        Activity(name="Music", description="Music practice and jam sessions", created_at=datetime.now()),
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

    print("Database initialized successfully!")

if __name__ == "__main__":
    main()
