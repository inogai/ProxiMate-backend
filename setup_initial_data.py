#!/usr/bin/env python3

from models import get_session, User, Activity, create_db_and_tables
from sqlmodel import Session, select
from datetime import datetime, timezone


def setup_initial_data():
    """Create initial data with Alice and Bob users and 5 lunch activities."""

    # Create tables if they don't exist
    create_db_and_tables()

    session = next(get_session())

    try:
        # Check if data already exists
        existing_users = session.exec(select(User)).all()
        existing_activities = session.exec(select(Activity)).all()

        if len(existing_users) > 0 or len(existing_activities) > 0:
            print(
                f"Data already exists: {len(existing_users)} users, {len(existing_activities)} activities"
            )
            return

        # Create Alice user
        alice = User(
            username="alice",
            school="Stanford University",
            major="Computer Science",
            interests="hiking, reading, photography",
            bio="Love exploring new places and meeting new people!",
            created_at=datetime.now(timezone.utc),
        )
        session.add(alice)

        # Create Bob user
        bob = User(
            username="bob",
            school="MIT",
            major="Electrical Engineering",
            interests="gaming, cooking, traveling",
            bio="Food enthusiast always looking for lunch buddies!",
            created_at=datetime.now(timezone.utc),
        )
        session.add(bob)

        session.commit()
        session.refresh(alice)
        session.refresh(bob)

        print(f"Created users: Alice (ID: {alice.id}), Bob (ID: {bob.id})")

        # Create 5 lunch activities at different places
        lunch_activities = [
            {
                "name": "Sushi Lunch Break",
                "description": "Fresh sushi rolls and miso soup at Sakura Sushi Bar",
            },
            {
                "name": "Pizza Party Lunch",
                "description": "Wood-fired pizzas and salads at Tony's Pizzeria",
            },
            {
                "name": "Taco Tuesday Lunch",
                "description": "Authentic Mexican tacos and guacamole at Casa Mexicana",
            },
            {
                "name": "Healthy Bowl Lunch",
                "description": "Fresh grain bowls and smoothies at Green Garden Cafe",
            },
            {
                "name": "Burger Joint Lunch",
                "description": "Gourmet burgers and fries at The Classic Burger Co.",
            },
        ]

        created_activities = []
        for activity_data in lunch_activities:
            activity = Activity(
                name=activity_data["name"],
                description=activity_data["description"],
                created_at=datetime.now(timezone.utc),
            )
            session.add(activity)
            created_activities.append(activity)

        session.commit()

        for activity in created_activities:
            session.refresh(activity)

        print(f"Created {len(created_activities)} lunch activities:")
        for activity in created_activities:
            print(f"  - {activity.name} (ID: {activity.id})")

        print("\nInitial data setup completed successfully!")

    except Exception as e:
        print(f"Error setting up initial data: {e}")
        session.rollback()
    finally:
        session.close()


if __name__ == "__main__":
    setup_initial_data()
