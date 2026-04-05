import json

# Base class for async WebSocket handling
from channels.generic.websocket import AsyncWebsocketConsumer

# Allows safe execution of sync DB operations in async code
from channels.db import database_sync_to_async

# JWT token handler (for authentication)
from rest_framework_simplejwt.tokens import AccessToken

# Your custom User model
from db.models import User

# Function to retrieve all active rooms (sync function)
from controller.game_controller import list_all_rooms


class LobbyConsumer(AsyncWebsocketConsumer):
    """
    Handles real-time lobby updates.
    Clients connect here to see available game rooms.
    """

    async def connect(self):
        """
        Called when a client connects to the lobby WebSocket.
        """

        # Extract query string (e.g., "token=abc123")
        query = self.scope.get('query_string', b'').decode()

        # Initialize token string
        token_str = ''

        # Manually parse query string to extract token
        for part in query.split('&'):
            if part.startswith('token='):
                token_str = part.split('=', 1)[1]

        # Authenticate user using JWT token
        self.user = await self.get_user(token_str)

        # If authentication fails → reject connection
        if not self.user:
            await self.close()
            return

        # Add this connection to the "lobby" group
        # This allows broadcasting updates to all connected lobby users
        await self.channel_layer.group_add('lobby', self.channel_name)

        # Accept the WebSocket connection
        await self.accept()

        # Fetch all available rooms from database
        rooms = await database_sync_to_async(list_all_rooms)()

        # Send initial room list to the client
        await self.send(json.dumps({
            'type': 'lobby_update',
            'rooms': rooms
        }))

    async def disconnect(self, code):
        """
        Called when the client disconnects.
        """

        # Remove connection from lobby group
        await self.channel_layer.group_discard('lobby', self.channel_name)

    async def receive(self, text_data):
        """
        Called when the client sends a message.
        Currently used as a manual refresh trigger.
        """

        # Fetch updated room list
        rooms = await database_sync_to_async(list_all_rooms)()

        # Send updated list back to this client
        await self.send(json.dumps({
            'type': 'lobby_update',
            'rooms': rooms
        }))

    async def lobby_update(self, event):
        """
        Called when a message is broadcast to the "lobby" group.
        """

        # Send updated room list to this client
        await self.send(json.dumps({
            'type': 'lobby_update',
            'rooms': event['rooms']
        }))

    @database_sync_to_async
    def get_user(self, token_str):
        """
        Decode JWT token and fetch user from database.

        Args:
            token_str (str): JWT token

        Returns:
            User or None
        """
        try:
            # Decode and validate token
            token = AccessToken(token_str)

            # Retrieve user using ID stored in token
            return User.objects(id=token['user_id']).first()

        except Exception:
            # Invalid/expired token → return None
            return None