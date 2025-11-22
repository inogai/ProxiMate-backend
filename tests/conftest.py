"""Test configuration and fixtures."""

import pytest
from sqlmodel import Session, SQLModel, create_engine

from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService

# Test database URL
TEST_DATABASE_URL = "sqlite:///./test.db"

# Create test engine
test_engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test."""
    # Drop all tables first to ensure clean state
    SQLModel.metadata.drop_all(bind=test_engine)
    # Create tables
    SQLModel.metadata.create_all(bind=test_engine)
    with Session(test_engine) as session:
        yield session


@pytest.fixture
def user_repository(db_session: Session) -> UserRepository:
    """Create a user repository fixture."""
    return UserRepository(db_session)


@pytest.fixture
def user_service(db_session: Session) -> UserService:
    """Create a user service fixture."""
    return UserService(db_session)


@pytest.fixture
def sample_user_create():
    """Sample user creation data."""
    from app.models.user import UserCreate

    return UserCreate(
        username="testuser",
        school="Test School",
        major="Computer Science",
        interests="Programming, AI",
        bio="Test user bio",
    )
