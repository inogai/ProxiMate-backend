"""Invitation API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session

from app.database import get_session
from app.models.invitation import InvitationCreate, InvitationRead
from app.services.invitation_service import InvitationService

router = APIRouter(prefix="/invitations", tags=["invitations"])


def get_invitation_service(
    session: Session = Depends(get_session),
) -> InvitationService:
    """Dependency to get invitation service."""
    return InvitationService(session)


@router.post("/", response_model=InvitationRead, status_code=201)
def create_invitation(
    invitation_create: InvitationCreate,
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Create a new invitation."""
    try:
        invitation = invitation_service.create_invitation(obj_in=invitation_create)
        return InvitationRead.model_validate(invitation)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[InvitationRead])
def get_invitations(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Get multiple invitations with pagination."""
    invitations = invitation_service.get_all_invitations(skip=skip, limit=limit)
    return [InvitationRead.model_validate(invitation) for invitation in invitations]


@router.get("/{invitation_id}", response_model=InvitationRead)
def get_invitation(
    invitation_id: str,
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Get an invitation by ID."""
    invitation = invitation_service.get_invitation_by_id(invitation_id)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")
    return InvitationRead.model_validate(invitation)


@router.put("/{invitation_id}", response_model=InvitationRead)
def update_invitation(
    invitation_id: str,
    invitation_update: dict,
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Update an invitation."""
    try:
        invitation = invitation_service.update_invitation(
            invitation_id=invitation_id, obj_in=invitation_update
        )
        if not invitation:
            raise HTTPException(status_code=404, detail="Invitation not found")
        return InvitationRead.model_validate(invitation)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{invitation_id}", status_code=204)
def delete_invitation(
    invitation_id: str,
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Delete an invitation."""
    invitation = invitation_service.delete_invitation(invitation_id)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")


@router.post("/{invitation_id}/accept", response_model=InvitationRead)
def accept_invitation(
    invitation_id: str,
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Accept an invitation."""
    invitation = invitation_service.accept_invitation(invitation_id)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")
    return InvitationRead.model_validate(invitation)


@router.post("/{invitation_id}/decline", response_model=InvitationRead)
def decline_invitation(
    invitation_id: str,
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Decline an invitation."""
    invitation = invitation_service.decline_invitation(invitation_id)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")
    return InvitationRead.model_validate(invitation)


@router.get("/sent/{user_id}", response_model=List[InvitationRead])
def get_sent_invitations(
    user_id: int,
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Get all invitations sent by a user."""
    invitations = invitation_service.get_sent_invitations(user_id)
    return [InvitationRead.model_validate(invitation) for invitation in invitations]


@router.get("/received/{user_id}", response_model=List[InvitationRead])
def get_received_invitations(
    user_id: int,
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Get all invitations received by a user."""
    invitations = invitation_service.get_received_invitations(user_id)
    return [InvitationRead.model_validate(invitation) for invitation in invitations]


@router.get("/pending/{user_id}", response_model=List[InvitationRead])
def get_pending_invitations(
    user_id: int,
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Get all pending invitations for a user."""
    invitations = invitation_service.get_pending_invitations(user_id)
    return [InvitationRead.model_validate(invitation) for invitation in invitations]


@router.get("/activity/{activity_id}", response_model=List[InvitationRead])
def get_activity_invitations(
    activity_id: str,
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    """Get all invitations for an activity."""
    invitations = invitation_service.get_activity_invitations(activity_id)
    return [InvitationRead.model_validate(invitation) for invitation in invitations]
