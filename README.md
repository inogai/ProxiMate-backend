# ProxiMate Backend

FastAPI backend for the ProxiMate application.

## Setup

### Local Development

1. Install dependencies with uv:
```bash
uv sync
```

2. Run the application:
```bash
uv run uvicorn app.main:app --reload --port 8500
```

### Docker - Production

Run the full production stack (FastAPI + PostgreSQL):

```bash
# First time setup
cp .env.example .env
# Edit .env with your configuration

# Start services
docker compose up -d

# View logs
docker compose logs -f

# Stop services
docker compose down

# Stop and remove volumes (fresh start)
docker compose down -v
```

Access the API at:
- API: http://localhost:8500
- API Docs: http://localhost:8500/docs

### Docker - Development

Run with hot reload and SQLite:

```bash
docker compose -f docker-compose.dev.yml up

# Or in detached mode
docker compose -f docker-compose.dev.yml up -d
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