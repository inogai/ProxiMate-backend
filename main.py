from fastapi import FastAPI, HTTPException, Depends, Query, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from typing import Annotated, Sequence
import os
import uuid
from PIL import Image

from models import (
    User,
    UserCreate,
    UserUpdate,
    UserRead,
    UserReadWithDistance,
    Location,
    LocationCreate,
    LocationRead,
    create_db_and_tables,
    get_session,
    haversine_distance,
)
from sqlmodel import Session, select, desc
from urllib.parse import urlparse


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

# Mount static files directory
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


def add_host_to_url(url: str | None, base_url: str) -> str | None:
    """Add host to URL if it doesn't have one"""
    if not url:
        return None

    parsed = urlparse(url)
    if parsed.scheme:  # URL already has scheme (http/https)
        return url

    # URL is relative, add host
    return f"{base_url}{url}"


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


@app.get("/users/nearby", response_model=list[UserReadWithDistance])
async def get_nearby_users(
    request: Request,
    session: Annotated[Session, Depends(get_session)],
    latitude: Annotated[float, Query(description="Current latitude", ge=-90, le=90)],
    longitude: Annotated[
        float, Query(description="Current longitude", ge=-180, le=180)
    ],
    radius_km: Annotated[
        float, Query(description="Search radius in kilometers", ge=0.1, le=1000)
    ] = 5.0,
    limit: Annotated[int, Query(description="Maximum results", ge=1, le=100)] = 20,
):
    # Get all users and their latest locations
    users = session.exec(select(User)).all()
    nearby_users = []

    base_url = f"{request.url.scheme}://{request.url.netloc}"

    for user in users:
        # Skip users without valid IDs
        if user.id is None:
            continue

        # Get latest location for this user
        location_statement = (
            select(Location)
            .where(Location.user_id == user.id)
            .order_by(desc(Location.timestamp))
            .limit(1)
        )
        latest_location = session.exec(location_statement).first()

        if latest_location:
            distance = haversine_distance(
                latitude, longitude, latest_location.latitude, latest_location.longitude
            )

            if distance <= radius_km:
                user_with_distance = UserReadWithDistance(
                    id=user.id,
                    username=user.username,
                    school=user.school,
                    major=user.major,
                    interests=user.interests,
                    bio=user.bio,
                    avatar_url=add_host_to_url(user.avatar_url, base_url),
                    created_at=user.created_at,
                    distance_km=round(distance, 2),
                )
                nearby_users.append(user_with_distance)

    # Sort by distance and limit results
    nearby_users.sort(key=lambda x: x.distance_km or float("inf"))

    if not nearby_users:
        raise HTTPException(
            status_code=404, detail=f"No users found within {radius_km}km radius"
        )

    return nearby_users[:limit]


@app.get("/users/", response_model=list[UserRead])
async def get_users(
    request: Request,
    session: Annotated[Session, Depends(get_session)],
    school: Annotated[str | None, Query(description="Filter by school name")] = None,
    major: Annotated[
        str | None, Query(description="Filter by major/field of study")
    ] = None,
    interests: Annotated[
        str | None, Query(description="Filter by interests (partial match)")
    ] = None,
    limit: Annotated[
        int, Query(description="Maximum number of results", ge=1, le=1000)
    ] = 50,
    offset: Annotated[int, Query(description="Pagination offset", ge=0)] = 0,
):
    # Get all users first and filter in memory for simplicity
    statement = select(User)
    all_users = session.exec(statement).all()

    base_url = f"{request.url.scheme}://{request.url.netloc}"
    filtered_users = []
    for user in all_users:
        if school and school.lower() not in user.school.lower():
            continue
        if major and major.lower() not in user.major.lower():
            continue
        if interests and interests.lower() not in user.interests.lower():
            continue

        # Add host to avatar URL if needed
        user.avatar_url = add_host_to_url(user.avatar_url, base_url)
        filtered_users.append(user)

    # Apply pagination
    start_idx = offset
    end_idx = start_idx + limit
    return filtered_users[start_idx:end_idx]


@app.get("/users/{user_id}", response_model=UserRead)
async def get_user(
    user_id: int,
    request: Request,
    session: Annotated[
        Session,
        Depends(get_session),
    ],
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Add host to avatar URL if needed
    base_url = f"{request.url.scheme}://{request.url.netloc}"
    user.avatar_url = add_host_to_url(user.avatar_url, base_url)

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

    # Get only the fields that were explicitly set in the request
    update_data = user_update.model_dump(exclude_unset=True)

    # Update only the fields that were provided
    for field, value in update_data.items():
        setattr(user, field, value)

    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@app.post("/users/{user_id}/avatar", response_model=dict)
async def upload_avatar(
    user_id: int,
    request: Request,
    session: Annotated[Session, Depends(get_session)],
    file: UploadFile = File(...),
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    # Generate unique filename
    file_extension = file.filename.split(".")[-1] if file.filename else "jpg"
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = f"uploads/avatars/{unique_filename}"

    # Save file
    try:
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        # Optional: Resize and optimize image
        try:
            with Image.open(file_path) as img:
                # Resize to max 500x500 while maintaining aspect ratio
                img.thumbnail((500, 500), Image.Resampling.LANCZOS)
                img.save(file_path, optimize=True, quality=85)
        except Exception:
            # If image processing fails, keep original
            pass

        # Update user's avatar URL (store relative URL in database)
        avatar_url = f"/uploads/avatars/{unique_filename}"
        user.avatar_url = avatar_url
        session.add(user)
        session.commit()
        session.refresh(user)

        # Return full URL for the response
        base_url = f"{request.url.scheme}://{request.url.netloc}"
        full_avatar_url = f"{base_url}{avatar_url}"

        return {
            "message": "Avatar uploaded successfully",
            "avatar_url": full_avatar_url,
        }

    except Exception as e:
        # Clean up file if upload failed
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=500, detail=f"Failed to upload avatar: {str(e)}"
        )


@app.delete("/users/{user_id}/avatar", response_model=dict)
async def delete_avatar(
    user_id: int,
    session: Annotated[Session, Depends(get_session)],
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.avatar_url:
        raise HTTPException(status_code=404, detail="No avatar found for this user")

    # Remove file if it exists
    if user.avatar_url.startswith("/uploads/"):
        file_path = user.avatar_url[1:]  # Remove leading slash
        if os.path.exists(file_path):
            os.remove(file_path)

    # Update user's avatar URL
    user.avatar_url = None
    session.add(user)
    session.commit()
    session.refresh(user)

    return {"message": "Avatar deleted successfully"}


@app.get("/locations/batch", response_model=list[LocationRead])
async def get_batch_locations(
    session: Annotated[Session, Depends(get_session)],
    user_ids: Annotated[str, Query(description="Comma-separated list of user IDs")],
):
    # Parse comma-separated user IDs
    try:
        user_id_list = [int(id.strip()) for id in user_ids.split(",") if id.strip()]
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user IDs format")

    if not user_id_list:
        raise HTTPException(status_code=400, detail="At least one user ID is required")

    # Get latest location for each user
    locations = []
    for user_id in user_id_list:
        statement = (
            select(Location)
            .where(Location.user_id == user_id)
            .order_by(desc(Location.timestamp))
            .limit(1)
        )
        location = session.exec(statement).first()
        if location:
            locations.append(location)

    return locations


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
