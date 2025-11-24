"""Connection API endpoints."""

from typing import List
from pydantic import BaseModel

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session

from app.database import get_session
from app.models.connection import ConnectionCreate, ConnectionRead, TwoHopConnection
from app.services.connection_service import ConnectionService

router = APIRouter(prefix="/connections", tags=["connections"])


def get_connection_service(
    session: Session = Depends(get_session),
) -> ConnectionService:
    """Dependency to get connection service."""
    return ConnectionService(session)


class ConnectionCreateRequest(BaseModel):
    user1_id: int
    user2_id: int
    invitation_id: str
    status: str = "pending"


@router.post("/", response_model=ConnectionRead, status_code=201)
def create_connection(
    request: ConnectionCreateRequest,
    connection_service: ConnectionService = Depends(get_connection_service),
):
    """Create a new connection between two users."""
    connection = connection_service.create_connection(
        user1_id=request.user1_id,
        user2_id=request.user2_id,
        invitation_id=request.invitation_id,
        status=request.status,
    )
    return ConnectionRead.model_validate(connection)


@router.get("/", response_model=List[ConnectionRead])
def get_connections(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    connection_service: ConnectionService = Depends(get_connection_service),
):
    """Get multiple connections with pagination."""
    connections = connection_service.get_all_connections(skip=skip, limit=limit)
    return [ConnectionRead.model_validate(connection) for connection in connections]


@router.get("/{connection_id}", response_model=ConnectionRead)
def get_connection(
    connection_id: str,
    connection_service: ConnectionService = Depends(get_connection_service),
):
    """Get a connection by ID."""
    connection = connection_service.get_connection_by_id(connection_id)
    if not connection:
        raise HTTPException(status_code=404, detail="Connection not found")
    return ConnectionRead.model_validate(connection)


@router.get("/users/{user_id}", response_model=List[ConnectionRead])
def get_user_connections(
    user_id: int,
    connection_service: ConnectionService = Depends(get_connection_service),
):
    """Get all connections for a user."""
    connections = connection_service.get_user_connections(user_id)
    return [ConnectionRead.model_validate(connection) for connection in connections]


@router.get("/between/{user1_id}/{user2_id}", response_model=ConnectionRead)
def get_connection_between_users(
    user1_id: int,
    user2_id: int,
    connection_service: ConnectionService = Depends(get_connection_service),
):
    """Get connection between two users."""
    connection = connection_service.get_connection_between_users(user1_id, user2_id)
    if not connection:
        raise HTTPException(status_code=404, detail="Connection not found")
    return ConnectionRead.model_validate(connection)


@router.get("/check/{user1_id}/{user2_id}")
def check_if_connected(
    user1_id: int,
    user2_id: int,
    connection_service: ConnectionService = Depends(get_connection_service),
):
    """Check if two users are connected."""
    are_connected = connection_service.are_users_connected(user1_id, user2_id)
    return {"connected": are_connected}


@router.get("/1hop/{user_id}")
def get_1hop_connections(
    user_id: int,
    connection_service: ConnectionService = Depends(get_connection_service),
) -> list[ConnectionRead]:
    """Get 1-hop connections (accepted) for a user."""
    connections = connection_service.get_user_connections_accepted(user_id)
    return [ConnectionRead.model_validate(connection) for connection in connections]


@router.get("/2hop/{user_id}")
def get_2hop_connections(
    user_id: int,
    connection_service: ConnectionService = Depends(get_connection_service),
) -> list[TwoHopConnection]:
    """Get 2-hop user IDs for a user."""
    connections = connection_service.get_2hop_user_ids(user_id)
    return connections


@router.get("/pending/{user_id}")
def get_pending_connections(
    user_id: int,
    connection_service: ConnectionService = Depends(get_connection_service),
):
    """Get pending connections for a user."""
    connections = connection_service.get_user_connections_pending(user_id)
    return [ConnectionRead.model_validate(connection) for connection in connections]
