"""Tests for user repository."""


from app.models.user import UserCreate, UserUpdate
from app.repositories.user_repository import UserRepository


class TestUserRepository:
    """Test cases for UserRepository."""

    def test_create_user(
        self, user_repository: UserRepository, sample_user_create: UserCreate
    ):
        """Test creating a new user."""
        user = user_repository.create(obj_in=sample_user_create)

        assert user is not None
        assert user.id is not None
        assert user.username == sample_user_create.username
        assert user.school == sample_user_create.school
        assert user.major == sample_user_create.major
        assert user.interests == sample_user_create.interests
        assert user.bio == sample_user_create.bio
        assert user.created_at is not None

    def test_get_user_by_id(
        self, user_repository: UserRepository, sample_user_create: UserCreate
    ):
        """Test getting a user by ID."""
        created_user = user_repository.create(obj_in=sample_user_create)
        retrieved_user = user_repository.get(created_user.id)

        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.username == created_user.username

    def test_get_user_by_username(
        self, user_repository: UserRepository, sample_user_create: UserCreate
    ):
        """Test getting a user by username."""
        created_user = user_repository.create(obj_in=sample_user_create)
        retrieved_user = user_repository.get_by_username(sample_user_create.username)

        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.username == sample_user_create.username

    def test_get_nonexistent_user(self, user_repository: UserRepository):
        """Test getting a non-existent user."""
        user = user_repository.get(999)
        assert user is None

    def test_get_nonexistent_user_by_username(self, user_repository: UserRepository):
        """Test getting a non-existent user by username."""
        user = user_repository.get_by_username("nonexistent")
        assert user is None

    def test_update_user(
        self, user_repository: UserRepository, sample_user_create: UserCreate
    ):
        """Test updating a user."""
        created_user = user_repository.create(obj_in=sample_user_create)

        update_data = UserUpdate(school="Updated School", major="Updated Major")
        updated_user = user_repository.update(db_obj=created_user, obj_in=update_data)

        assert updated_user.school == "Updated School"
        assert updated_user.major == "Updated Major"
        assert updated_user.username == sample_user_create.username  # Unchanged

    def test_delete_user(
        self, user_repository: UserRepository, sample_user_create: UserCreate
    ):
        """Test deleting a user."""
        created_user = user_repository.create(obj_in=sample_user_create)
        user_id = created_user.id

        deleted_user = user_repository.delete(id=user_id)
        assert deleted_user is not None
        assert deleted_user.id == user_id

        # Verify user is deleted
        assert user_repository.get(user_id) is None

    def test_get_multi_users(
        self, user_repository: UserRepository, sample_user_create: UserCreate
    ):
        """Test getting multiple users with pagination."""
        # Create multiple users
        users = []
        for i in range(5):
            user_data = UserCreate(
                username=f"user{i}", school=f"School {i}", major=f"Major {i}"
            )
            users.append(user_repository.create(obj_in=user_data))

        # Test get_multi
        all_users = user_repository.get_multi()
        assert len(all_users) >= 5

        # Test pagination
        paginated_users = user_repository.get_multi(skip=2, limit=2)
        assert len(paginated_users) == 2

    def test_count_users(
        self, user_repository: UserRepository, sample_user_create: UserCreate
    ):
        """Test counting users."""
        initial_count = user_repository.count()

        # Create a user
        user_repository.create(obj_in=sample_user_create)

        new_count = user_repository.count()
        assert new_count == initial_count + 1

    def test_user_exists(
        self, user_repository: UserRepository, sample_user_create: UserCreate
    ):
        """Test checking if user exists."""
        created_user = user_repository.create(obj_in=sample_user_create)

        assert user_repository.exists(id=created_user.id) is True
        assert user_repository.exists(id=999) is False

    def test_exists_by_username(
        self, user_repository: UserRepository, sample_user_create: UserCreate
    ):
        """Test checking if username exists."""
        user_repository.create(obj_in=sample_user_create)

        assert user_repository.exists_by_username(sample_user_create.username) is True
        assert user_repository.exists_by_username("nonexistent") is False

    def test_get_by_username_or_create_new(
        self, user_repository: UserRepository, sample_user_create: UserCreate
    ):
        """Test getting user by username or creating new one."""
        # Should create new user
        user = user_repository.get_by_username_or_create(obj_in=sample_user_create)
        assert user is not None
        assert user.username == sample_user_create.username

        # Should return existing user
        user2 = user_repository.get_by_username_or_create(obj_in=sample_user_create)
        assert user2.id == user.id
        assert user2.username == user.username
