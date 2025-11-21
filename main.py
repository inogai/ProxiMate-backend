from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import os

from database import db
from models import User, UserCreate, Location, LocationCreate

app = FastAPI(
    title="ProxiMate Backend",
    description="Backend API for ProxiMate application",
    version="1.0.0",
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


@app.post("/users/", response_model=User)
async def create_user(user: UserCreate):
    try:
        result = db.execute_query(
            "INSERT INTO users (username, email) VALUES (?, ?) RETURNING id, username, email, created_at",
            (user.username, user.email),
        )
        user_data = result.fetchone()
        return User(
            id=user_data[0],
            username=user_data[1],
            email=user_data[2],
            created_at=user_data[3],
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int):
    result = db.execute_query(
        "SELECT id, username, email, created_at FROM users WHERE id = ?", (user_id,)
    )
    user_data = result.fetchone()
    if user_data is None:
        raise HTTPException(status_code=404, detail="User not found")
    return User(
        id=user_data[0],
        username=user_data[1],
        email=user_data[2],
        created_at=user_data[3],
    )


@app.post("/locations/", response_model=Location)
async def create_location(location: LocationCreate):
    try:
        result = db.execute_query(
            "INSERT INTO locations (user_id, latitude, longitude) VALUES (?, ?, ?) RETURNING id, user_id, latitude, longitude, timestamp",
            (location.user_id, location.latitude, location.longitude),
        )
        location_data = result.fetchone()
        return Location(
            id=location_data[0],
            user_id=location_data[1],
            latitude=location_data[2],
            longitude=location_data[3],
            timestamp=location_data[4],
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/locations/{user_id}", response_model=List[Location])
async def get_user_locations(user_id: int):
    result = db.execute_query(
        "SELECT id, user_id, latitude, longitude, timestamp FROM locations WHERE user_id = ? ORDER BY timestamp DESC",
        (user_id,),
    )
    locations = result.fetchall()
    return [
        Location(
            id=loc[0],
            user_id=loc[1],
            latitude=loc[2],
            longitude=loc[3],
            timestamp=loc[4],
        )
        for loc in locations
    ]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
