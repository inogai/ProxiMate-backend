"""Test configuration and fixtures."""

import os
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.database import get_session
from app.main import app
from app.models.user import User
from app.models.activity import Activity, ActivityCreate


# Configure test database
TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


@pytest.fixture(scope="session")
def db_engine():
    """Create test database engine."""
    # Create all tables for the test database
    SQLModel.metadata.create_all(test_engine)
    yield test_engine
    # Clean up after tests
    SQLModel.metadata.drop_all(test_engine)


@pytest.fixture(scope="function")
def db_session(db_engine) -> Generator[Session, None, None]:
    """Create test database session with automatic cleanup."""
    connection = db_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)

    # Override get_session dependency to use test session
    def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session

    yield session

    # Rollback transaction and close session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Create test client."""
    with TestClient(app) as c:
        yield c


@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "displayname": "testuser",
        "school": "Test University",
        "major": "Computer Science",
        "interests": "Programming, AI",
        "bio": "A test user",
    }


@pytest.fixture
def sample_user(db_session: Session):
    """Create a sample user in the database."""
    user = User(
        displayname="testuser",
        school="Test University",
        major="Computer Science",
        interests="",
        bio=""
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def sample_activity(db_session: Session):
    """Create a sample activity in the database."""
    activity = Activity(
        name="Test Activity",
        description="A test activity"
    )
    db_session.add(activity)
    db_session.commit()
    db_session.refresh(activity)
    return activity


@pytest.fixture
def sample_users(db_session: Session):
    """Create multiple sample users for testing."""
    users = [
        User(displayname=f"user{i}", school=f"School {i}", major=f"Major {i}", interests="", bio="")
        for i in range(1, 6)
    ]
    for user in users:
        db_session.add(user)
    db_session.commit()
    for user in users:
        db_session.refresh(user)
    return users


def pytest_configure(config):
    """Configure pytest markers."""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "slow: Slow running tests")


def pytest_collection_modifyitems(config, items):
    """Add markers to tests based on file paths."""
    for item in items:
        if "test_api" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "test_services" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "test_repositories" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
