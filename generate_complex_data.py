#!/usr/bin/env python3
"""Script to generate 10 people with complex connections."""

import random
from app.database import engine, SessionLocal
from app.models import User, Activity
from app.models.connection import Connection
from app.models.base import get_utc_now
from sqlmodel import SQLModel
from datetime import datetime
import uuid

# Sample data pools
FIRST_NAMES = [
    "Alex",
    "Jordan",
    "Taylor",
    "Morgan",
    "Casey",
    "Riley",
    "Jamie",
    "Avery",
    "Quinn",
    "Sage",
]
LAST_NAMES = [
    "Chen",
    "Johnson",
    "Williams",
    "Brown",
    "Davis",
    "Miller",
    "Wilson",
    "Moore",
    "Taylor",
    "Anderson",
]

SCHOOLS = [
    "Stanford University",
    "MIT",
    "UC Berkeley",
    "Harvard University",
    "Yale University",
    "Princeton University",
    "Columbia University",
    "UCLA",
    "University of Chicago",
    "NYU",
]

MAJORS = [
    "Computer Science",
    "Engineering",
    "Biology",
    "Psychology",
    "Economics",
    "Mathematics",
    "Physics",
    "Chemistry",
    "Literature",
    "Philosophy",
]

INTERESTS_LIST = [
    "Hiking",
    "Reading",
    "Coding",
    "Cooking",
    "Music",
    "Sports",
    "Photography",
    "Travel",
    "Gaming",
    "Art",
    "Dancing",
    "Yoga",
    "Writing",
    "Movies",
    "Coffee",
    "Fitness",
    "Meditation",
    "Volunteering",
]

ACTIVITIES = [
    ("Study Group", "Collaborative academic study sessions"),
    ("Coffee Meetup", "Casual coffee gatherings and conversations"),
    ("Gym Session", "Workout and fitness activities"),
    ("Book Club", "Reading discussions and book recommendations"),
    ("Hackathon", "Programming competitions and projects"),
    ("Movie Night", "Film screenings and discussions"),
    ("Hiking Trip", "Outdoor adventures and nature walks"),
    ("Game Night", "Board games and video games"),
    ("Music Jam", "Musical collaboration and practice"),
    ("Food Tour", "Culinary exploration and restaurant visits"),
]


def generate_user(index):
    """Generate a single user with random attributes."""
    first_name = random.choice(FIRST_NAMES)
    last_name = random.choice(LAST_NAMES)

    # Select 2-4 random interests
    num_interests = random.randint(2, 4)
    interests = ", ".join(random.sample(INTERESTS_LIST, num_interests))

    return User(
        displayname=f"{first_name} {last_name}",
        school=random.choice(SCHOOLS),
        major=random.choice(MAJORS),
        interests=interests,
        bio=f"{random.choice(MAJORS)} student at {random.choice(SCHOOLS)}. Passionate about {interests.lower()}.",
        created_at=get_utc_now(),
    )


def create_complex_connections(users, session):
    """Create complex connections between users."""
    connection_count = 0
    existing_connections = set()

    # Create a network with varying connection densities
    for i, user1 in enumerate(users):
        # Each user connects to 2-6 other users
        num_connections = random.randint(2, min(6, len(users) - 1))

        # Select random users to connect with (avoiding self and duplicates)
        potential_connections = [u for j, u in enumerate(users) if j != i]
        selected_connections = random.sample(
            potential_connections, min(num_connections, len(potential_connections))
        )

        for user2 in selected_connections:
            # Create a unique key for the connection pair
            connection_key = tuple(sorted([user1.id, user2.id]))

            if connection_key not in existing_connections:
                connection = Connection(
                    user1_id=user1.id,
                    user2_id=user2.id,
                    invitation_id=str(uuid.uuid4()),
                    status=random.choice(
                        ["accepted", "accepted", "accepted", "pending"]
                    ),  # 75% accepted
                    created_at=get_utc_now(),
                )
                session.add(connection)
                existing_connections.add(connection_key)
                connection_count += 1

    return connection_count


def main():
    # Clear database
    print("Dropping all tables...")
    SQLModel.metadata.drop_all(engine)

    # Create database tables
    print("Creating all tables...")
    SQLModel.metadata.create_all(engine)

    print("Generating 10 users with complex connections...")

    with SessionLocal() as session:
        # Generate and add users
        users = []
        for i in range(10):
            user = generate_user(i)
            users.append(user)
            session.add(user)
            session.commit()
            session.refresh(user)
            print(f"Added user: {user.displayname}")

        # Add activities
        activities = []
        for name, description in ACTIVITIES:
            activity = Activity(
                name=name, description=description, created_at=get_utc_now()
            )
            activities.append(activity)
            session.add(activity)
            session.commit()
            session.refresh(activity)
            print(f"Added activity: {activity.name}")

        # Create complex connections
        connection_count = create_complex_connections(users, session)
        session.commit()

        print(f"\nGenerated {len(users)} users")
        print(f"Generated {len(activities)} activities")
        print(f"Created {connection_count} connections")

        # Print connection statistics
        print("\nConnection statistics:")
        all_connections = session.query(Connection).all()
        for user in users:
            user_connections = [
                c
                for c in all_connections
                if c.user1_id == user.id or c.user2_id == user.id
            ]
            print(f"  {user.displayname}: {len(user_connections)} connections")

    print("\nDatabase with complex connections initialized successfully!")


if __name__ == "__main__":
    main()
