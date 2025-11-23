# ProxiMate Backend Tests

This directory contains comprehensive tests for the ProxiMate backend API.

## Test Structure

```
tests/
├── conftest.py              # Test configuration and fixtures
├── README.md                # This documentation
├── api/
│   └── v1/
│       └── test_endpoints/  # API endpoint integration tests
│           ├── __init__.py
│           └── test_users.py # User API tests
├── services/                # Service layer unit tests
│   ├── __init__.py
│   └── test_user_service.py # User service tests
└── repositories/            # Repository layer unit tests
    ├── __init__.py
    └── test_user_repository.py # User repository tests
```

## Test Categories

### Unit Tests (`pytest --marker=unit`)

- **Repository Tests**: Test database operations in isolation
- **Service Tests**: Test business logic without HTTP components

### Integration Tests (`pytest --marker=integration`)

- **API Endpoint Tests**: Test full HTTP request/response cycles

## Running Tests

### Run All Tests

```bash
pytest tests/
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest -m unit tests/

# Integration tests only
pytest -m integration tests/

# Slow tests only (if any)
pytest -m slow tests/
```

### Run Specific Test Files

```bash
# Repository tests
pytest tests/repositories/

# Service tests
pytest tests/services/

# API integration tests
pytest tests/api/v1/test_endpoints/
```

### Run With Coverage

```bash
# Run tests with coverage report
pytest --cov=app --cov-report=html tests/

# View coverage report in browser
open htmlcov/index.html
```

### Run Tests in Verbose Mode

```bash
# Verbose output showing test details
pytest -v tests/

# Short traceback for failures
pytest --tb=short tests/
```

## Test Configuration

The test configuration in `conftest.py` provides:

- **Test Database**: In-memory SQLite database for fast, isolated testing
- **Test Client**: FastAPI TestClient for API endpoint testing
- **Fixtures**: Sample data and database sessions
- **Cleanup**: Automatic database rollback after each test

## Key Test Fixtures

- `db_session`: Isolated database session per test function
- `client`: FastAPI test client for API testing
- `sample_user`: Single user instance for testing
- `sample_users`: List of multiple users for batch testing

## Test Coverage

The current test suite covers:

### User Management (Complete)

- ✅ Create users
- ✅ Get users by ID and username
- ✅ Update users
- ✅ Delete users
- ✅ Username uniqueness validation
- ✅ Pagination for listing users
- ✅ Error handling (404, 400, 422 responses)

### Database Operations (Complete)

- ✅ CRUD operations in repositories
- ✅ Transaction management
- ✅ Cascade operations
- ✅ Constraint validation

### API Integration (Complete for Users)

- ✅ Full HTTP request/response cycles
- ✅ Request validation
- ✅ Response formatting
- ✅ Error response handling

## Adding New Tests

When adding tests for new endpoints/services:

1. **Create corresponding test files** in the appropriate directory
2. **Use existing fixtures** from `conftest.py` where possible
3. **Follow naming conventions**:
   - Test functions: `test_descriptive_name`
   - Test classes: `TestEndpointName`
4. **Test error scenarios** alongside happy paths
5. **Use parameterized tests** for similar test cases

## Example Test

```python
import pytest
from sqlmodel import Session

from app.services.user_service import UserService
from app.models.user import UserCreate

class TestUserService:
    def test_create_user(self, db_session: Session):
        """Test creating a new user."""
        service = UserService(db_session)
        user_create = UserCreate(
            username="testuser",
            school="Test University"
        )

        user = service.create_user(user_create)

        assert user.id is not None
        assert user.username == "testuser"
```

## Continuous Integration

These tests are designed to run in CI/CD pipelines:

- Fast execution with in-memory database
- No external dependencies required
- Comprehensive coverage of all functionality
- Clear pass/fail criteria

## Troubleshooting

### Common Issues

1. **Database errors**: Make sure test database is properly configured in `conftest.py`
2. **Import errors**: Ensure all dependencies are installed with `pip install -e ".[dev]"`
3. **Fixture issues**: Check that fixtures in `conftest.py` are properly scoped

### Debugging Tests

- Use `pytest --pdb` to drop into debugger on failures
- Use `pytest -s` to see print statements
- Use `pytest --lf` to rerun only failed tests
