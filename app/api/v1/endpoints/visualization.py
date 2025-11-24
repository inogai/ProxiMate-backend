"""Visualization endpoints for database data."""

from typing import Sequence
from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from sqlmodel import Session, select, desc

from app.database import get_session
from app.models import (
    User,
    Location,
    Activity,
    ChatRoom,
    ChatMessage,
    InvitationMessage,
    Connection,
)

router = APIRouter()


@router.get("/visualize", response_class=HTMLResponse)
async def visualize_db(session: Session = Depends(get_session)):
    """Generate HTML visualization of all database data."""
    # Get all data
    users = session.exec(select(User)).all()
    locations = session.exec(select(Location).order_by(desc(Location.timestamp))).all()
    activities = session.exec(select(Activity)).all()
    chatrooms = session.exec(select(ChatRoom)).all()
    chat_messages = session.exec(
        select(ChatMessage).order_by(desc(ChatMessage.timestamp))
    ).all()
    invitations = session.exec(
        select(InvitationMessage).order_by(desc(InvitationMessage.created_at))
    ).all()
    connections = session.exec(select(Connection)).all()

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
            .status-pending {{ background-color: #fff3cd; color: #856404; }}
            .status-accepted {{ background-color: #d4edda; color: #155724; }}
            .status-declined {{ background-color: #f8d7da; color: #721c24; }}
            .status-not_good_match {{ background-color: #e2e3e5; color: #383d41; }}
        </style>
    </head>
    <body>
        <h1>ProxiMate Database Visualization</h1>

        <div class="stats">
            <h3>Database Statistics</h3>
            <p><strong>Total Users:</strong> {len(users)}</p>
            <p><strong>Total Locations:</strong> {len(locations)}</p>
            <p><strong>Total Activities:</strong> {len(activities)}</p>
            <p><strong>Total Chat Rooms:</strong> {len(chatrooms)}</p>
            <p><strong>Total Chat Messages:</strong> {len(chat_messages)}</p>
            <p><strong>Total Invitations:</strong> {len(invitations)}</p>
            <p><strong>Total Connections:</strong> {len(connections)}</p>
        </div>

        <h2>Users ({len(users)})</h2>
        {_generate_users_table(users) if users else '<p class="empty">No users found in database.</p>'}

        <h2>Activities ({len(activities)})</h2>
        {_generate_activities_table(activities) if activities else '<p class="empty">No activities found in database.</p>'}

        <h2>Chat Rooms ({len(chatrooms)})</h2>
        {_generate_chatrooms_table(chatrooms) if chatrooms else '<p class="empty">No chat rooms found in database.</p>'}

        <h2>Chat Messages ({len(chat_messages)})</h2>
        {_generate_chat_messages_table(chat_messages) if chat_messages else '<p class="empty">No chat messages found in database.</p>'}

        <h2>Invitations ({len(invitations)})</h2>
        {_generate_invitations_table(invitations) if invitations else '<p class="empty">No invitations found in database.</p>'}

        <h2>Connections ({len(connections)})</h2>
        {_generate_connections_table(connections) if connections else '<p class="empty">No connections found in database.</p>'}

        <h2>Locations ({len(locations)})</h2>
        {_generate_locations_table(locations) if locations else '<p class="empty">No locations found in database.</p>'}

        <script>
            // Auto-refresh every 30 seconds
            setTimeout(() => location.reload(), 30000);
        </script>
    </body>
    </html>
    """

    return html_content


def _generate_users_table(users: Sequence[User]) -> str:
    """Generate HTML table for users."""
    rows = ""
    for user in users:
        avatar_display = user.avatar_url if user.avatar_url else "None"
        rows += f"""
        <tr>
            <td>{user.id}</td>
            <td>{user.displayname}</td>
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
                <th>Display Name</th>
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


def _generate_locations_table(locations: Sequence[Location]) -> str:
    """Generate HTML table for locations."""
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


def _generate_activities_table(activities: Sequence[Activity]) -> str:
    """Generate HTML table for activities."""
    rows = ""
    for activity in activities:
        rows += f"""
        <tr>
            <td>{activity.id}</td>
            <td>{activity.name}</td>
            <td>{activity.description}</td>
            <td>{activity.created_at}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Description</th>
                <th>Created At</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


def _generate_chatrooms_table(chatrooms: Sequence[ChatRoom]) -> str:
    """Generate HTML table for chatrooms."""
    rows = ""
    for chatroom in chatrooms:
        rows += f"""
        <tr>
            <td>{chatroom.id}</td>
            <td>{chatroom.user1_id}</td>
            <td>{chatroom.user2_id}</td>
            <td>{chatroom.restaurant}</td>
            <td>{chatroom.created_at}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>User1 ID</th>
                <th>User2 ID</th>
                <th>Restaurant</th>
                <th>Created At</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


def _generate_chat_messages_table(messages: Sequence[ChatMessage]) -> str:
    """Generate HTML table for chat messages."""
    rows = ""
    for message in messages:
        invitation_data_display = message.invitation_data if message.invitation_data else ""
        rows += f"""
        <tr>
            <td>{message.id}</td>
            <td>{message.chat_room_id}</td>
            <td>{message.sender_id}</td>
            <td>{message.text}</td>
            <td>{message.message_type}</td>
            <td>{message.invitation_id or ""}</td>
            <td>{invitation_data_display}</td>
            <td>{message.timestamp}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Chat Room ID</th>
                <th>Sender ID</th>
                <th>Message</th>
                <th>Message Type</th>
                <th>Invitation ID</th>
                <th>Invitation Data</th>
                <th>Timestamp</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


def _generate_invitations_table(invitations: Sequence[InvitationMessage]) -> str:
    """Generate HTML table for invitations."""
    rows = ""
    for invitation in invitations:
        status_class = (
            f"status-{invitation.status}"
            if invitation.status in ["pending", "accepted", "declined"]
            else ""
        )
        rows += f"""
        <tr class="{status_class}">
            <td>{invitation.id}</td>
            <td>{invitation.invitation_id}</td>
            <td>{invitation.activity_id}</td>
            <td>{invitation.restaurant}</td>
            <td>{invitation.status}</td>
            <td>{invitation.ice_breakers}</td>
            <td>{invitation.name_card_collected}</td>
            <td>{invitation.response_deadline}</td>
            <td>{invitation.created_at}</td>
            <td>{invitation.updated_at}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Invitation ID</th>
                <th>Activity ID</th>
                <th>Restaurant</th>
                <th>Status</th>
                <th>Ice Breakers</th>
                <th>Name Card Collected</th>
                <th>Response Deadline</th>
                <th>Created At</th>
                <th>Updated At</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """


def _generate_connections_table(connections: Sequence[Connection]) -> str:
    """Generate HTML table for connections."""
    rows = ""
    for connection in connections:
        status_class = (
            f"status-{connection.status}"
            if connection.status in ["pending", "accepted", "declined"]
            else ""
        )
        rows += f"""
        <tr class="{status_class}">
            <td>{connection.id}</td>
            <td>{connection.user1_id}</td>
            <td>{connection.user2_id}</td>
            <td>{connection.invitation_id}</td>
            <td>{connection.status}</td>
            <td>{connection.created_at}</td>
        </tr>
        """

    return f"""
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>User1 ID</th>
                <th>User2 ID</th>
                <th>Invitation ID</th>
                <th>Status</th>
                <th>Created At</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """
