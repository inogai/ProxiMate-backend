# ProxiMate Backend

FastAPI backend with DuckDB for the ProxiMate application.

## Setup

1. Install dependencies with uv:
```bash
uv sync
```

2. Run the application:
```bash
uv run python main.py
```

Or run directly:
```bash
uv run uvicorn main:app --reload
```

## API Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check
- `POST /users/` - Create user
- `GET /users/{user_id}` - Get user by ID
- `POST /locations/` - Create location
- `GET /locations/{user_id}` - Get user locations

## Database

Uses DuckDB with two main tables:
- `users` - User information
- `locations` - Location data with user relationships