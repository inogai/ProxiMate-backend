import pytest
import os
from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy.pool import StaticPool

from models import get_session, create_db_and_tables, User, Location, Activity, ChatRoom, ChatMessage


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    """Set up in-memory test database."""
    # Use in-memory SQLite for testing
    test_database_url = "sqlite:///:memory:"
    engine = create_engine(
        test_database_url,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    # Create tables
    SQLModel.metadata.create_all(engine)

    yield engine

    # Clean up
    engine.dispose()


@pytest.fixture(scope="function")
def session(setup_test_db):
    """Create a new database session for each test."""
    with Session(setup_test_db) as session:
        # Start transaction
        session.begin()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


@pytest.fixture
def client(setup_test_db):
    """Test client for FastAPI app."""
    from fastapi.testclient import TestClient
    from main import app

    # Drop all tables and recreate them for a clean state
    SQLModel.metadata.drop_all(setup_test_db)
    SQLModel.metadata.create_all(setup_test_db)

    # Override the database dependency to use test session
    def get_test_session():
        with Session(setup_test_db) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "username": "testuser",
        "school": "Test University",
        "major": "Computer Science",
        "interests": "Coding, Testing",
        "bio": "A test user",
    }


@pytest.fixture
def sample_location_data():
    """Sample location data for testing."""
    return {
        "latitude": 37.7749,
        "longitude": -122.4194,
    }


@pytest.fixture
def sample_activity_data():
    """Sample activity data for testing."""
    return {
        "name": "Coffee Chat",
        "description": "Meet for coffee and conversation",
    }
