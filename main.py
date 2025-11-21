from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
from typing import Annotated, Sequence

from models import (
    User,
    UserCreate,
    UserUpdate,
    UserRead,
    Location,
    LocationCreate,
    LocationRead,
    create_db_and_tables,
    get_session,
)
from sqlmodel import Session, select, desc


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(
    title="ProxiMate Backend",
    description="Backend API for ProxiMate application",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "ProxiMate Backend API is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/users/", response_model=UserRead)
async def create_user(
    user: UserCreate,
    session: Annotated[Session, Depends(get_session)],
):
    db_user = User.model_validate(user)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@app.get("/users/{user_id}", response_model=UserRead)
async def get_user(
    user_id: int,
    session: Annotated[
        Session,
        Depends(get_session),
    ],
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.put("/users/{user_id}", response_model=UserRead)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    session: Annotated[Session, Depends(get_session)],
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user = user.sqlmodel_update(user_update)

    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@app.post("/locations/", response_model=LocationRead)
async def create_location(
    location: LocationCreate, session: Annotated[Session, Depends(get_session)]
):
    db_location = Location.model_validate(location)
    session.add(db_location)
    session.commit()
    session.refresh(db_location)
    return db_location


@app.get("/locations/{user_id}", response_model=list[LocationRead])
async def get_user_locations(
    user_id: int,
    session: Annotated[
        Session,
        Depends(get_session),
    ],
):
    statement = (
        select(Location)
        .where(Location.user_id == user_id)
        .order_by(desc(Location.timestamp))
    )
    locations = session.exec(statement).all()
    return locations


@app.get("/visualize", response_class=HTMLResponse)
async def visualize_db(session: Annotated[Session, Depends(get_session)]):
    # Get all users
    users = session.exec(select(User)).all()

    # Get all locations
    locations = session.exec(select(Location).order_by(desc(Location.timestamp))).all()

    # Generate HTML
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>ProxiMate Database Visualization</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1, h2 {{ color: #333; }}
            table {{ border-collapse: collapse; width: 100%; margin-bottom: 30px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            tr:nth-child(even) {{ background-color: #f9f9f9; }}
            .stats {{ background-color: #e8f4fd; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
            .empty {{ color: #666; font-style: italic; }}
        </style>
    </head>
    <body>
        <h1>ProxiMate Database Visualization</h1>
        
        <div class="stats">
            <h3>Database Statistics</h3>
            <p><strong>Total Users:</strong> {len(users)}</p>
            <p><strong>Total Locations:</strong> {len(locations)}</p>
        </div>
        
        <h2>Users ({len(users)})</h2>
        {generate_users_table(users) if users else '<p class="empty">No users found in database.</p>'}
        
        <h2>Locations ({len(locations)})</h2>
        {generate_locations_table(locations) if locations else '<p class="empty">No locations found in database.</p>'}
        
        <script>
            // Auto-refresh every 30 seconds
            setTimeout(() => location.reload(), 30000);
        </script>
    </body>
    </html>
    """

    return html_content


def generate_users_table(users: Sequence[User]) -> str:
    rows = ""
    for user in users:
        avatar_display = user.avatar_url if user.avatar_url else "None"
        rows += f"""
        <tr>
            <td>{user.id}</td>
            <td>{user.username}</td>
            <td>{user.school or ""}</td>
            <td>{user.major or ""}</td>
            <td>{user.interests or ""}</td>
            <td>{user.bio or ""}</td>
            <td>{avatar_display}</td>
            <td>{user.created_at}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Username</th>
                <th>School</th>
                <th>Major</th>
                <th>Interests</th>
                <th>Bio</th>
                <th>Avatar URL</th>
                <th>Created At</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


def generate_locations_table(locations: Sequence[Location]) -> str:
    rows = ""
    for location in locations:
        rows += f"""
        <tr>
            <td>{location.id}</td>
            <td>{location.user_id}</td>
            <td>{location.latitude}</td>
            <td>{location.longitude}</td>
            <td>{location.timestamp}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>User ID</th>
                <th>Latitude</th>
                <th>Longitude</th>
                <th>Timestamp</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
