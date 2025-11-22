#!/usr/bin/env python3
"""
Migration script to convert existing Invitation records to ChatMessage records.

This script migrates the legacy invitation system to the new message-based system.
Run this after deploying the new code but before removing the old invitation tables.
"""

import json
from sqlmodel import Session, select
from app.database import engine
from app.models.chatroom import ChatMessage, ChatRoom
from app.models.invitation import (
    Invitation,
)  # Assuming old model still exists during migration
from app.models.base import get_utc_now


def migrate_invitations_to_messages():
    """Migrate existing invitations to message-based system."""
    with Session(engine) as session:
        # Get all existing invitations
        invitations = session.exec(select(Invitation)).all()

        print(f"Found {len(invitations)} invitations to migrate")

        for invitation in invitations:
            # Find or create chat room for this invitation
            chatroom = session.exec(
                select(ChatRoom).where(
                    (
                        (ChatRoom.user1_id == invitation.sender_id)
                        & (ChatRoom.user2_id == invitation.receiver_id)
                    )
                    | (
                        (ChatRoom.user1_id == invitation.receiver_id)
                        & (ChatRoom.user2_id == invitation.sender_id)
                    )
                )
            ).first()

            if not chatroom:
                # Create chat room if it doesn't exist
                chatroom = ChatRoom(
                    user1_id=invitation.sender_id,
                    user2_id=invitation.receiver_id,
                    restaurant=invitation.restaurant,
                    created_at=get_utc_now(),
                )
                session.add(chatroom)
                session.commit()
                session.refresh(chatroom)
                print(f"Created chat room {chatroom.id} for invitation {invitation.id}")

            # Create invitation message
            invitation_data = {
                "restaurant": invitation.restaurant,
                "activity_id": str(invitation.activity_id),
                "status": invitation.status,
                "ice_breakers": json.loads(invitation.ice_breakers)
                if invitation.ice_breakers
                else [],
                "name_card_collected": invitation.name_card_collected,
                "chat_opened": invitation.chat_opened,
            }

            invitation_message = ChatMessage(
                chat_room_id=chatroom.id,
                sender_id=invitation.sender_id,
                text="Invitation to meet up",
                is_mine=False,
                message_type="invitation",
                invitation_data=json.dumps(invitation_data),
                timestamp=get_utc_now(),
            )
            session.add(invitation_message)

            # Create system message for accepted/declined invitations
            if invitation.status in ["accepted", "declined"]:
                status_text = f"Invitation {invitation.status}!"
                if invitation.status == "accepted":
                    status_text += f" Let's meet at {invitation.restaurant}"

                system_message = ChatMessage(
                    chat_room_id=chatroom.id,
                    sender_id=invitation.receiver_id,
                    text=status_text,
                    is_mine=False,
                    message_type="system",
                    timestamp=get_utc_now(),
                )
                session.add(system_message)

        session.commit()
        print(f"Successfully migrated {len(invitations)} invitations to messages")

        # Note: After verification, you can drop the old invitation tables
        # SQLModel.metadata.drop_all(bind=engine, tables=[Invitation.__table__])


if __name__ == "__main__":
    migrate_invitations_to_messages()
