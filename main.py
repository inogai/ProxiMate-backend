from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Annotated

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


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
