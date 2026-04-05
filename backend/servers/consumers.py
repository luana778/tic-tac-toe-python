import json

# Base class for handling async WebSocket connections
from channels.generic.websocket import AsyncWebsocketConsumer

# Allows running synchronous DB operations safely in async code
from channels.db import database_sync_to_async

# Used to decode and validate JWT access tokens
from rest_framework_simplejwt.tokens import AccessToken

# Your custom User model (MongoEngine or similar)
from db.models import User

# Game logic functions (synchronous)
from controller.game_controller import make_move, get_room


class GameConsumer(AsyncWebsocketConsumer):
    """
    Handles real-time game communication via WebSockets.
    Each client connects to a specific game room and receives updates.
    """

    async def connect(self):
        """
        Called when a client initiates a WebSocket connection.
        """

        # Get room_id from the URL (ws/game/<room_id>/)
        self.room_id = self.scope['url_route']['kwargs']['room_id']

        # Create a unique group name for this room
        # All players in the same room will join this group
        self.group_name = f'game_{self.room_id}'

        # Get raw query string from connection (e.g., "token=abc123")
        query = self.scope.get('query_string', b'').decode()

        # Extract JWT token manually from query string
        token_str = ''
        for part in query.split('&'):
            if part.startswith('token='):
                token_str = part.split('=', 1)[1]

        # Authenticate user using the token
        self.user = await self.get_user(token_str)

        # If token is invalid or user not found → reject connection
        if not self.user:
            await self.close()
            return

        # Add this connection to the room group (for broadcasting updates)
        await self.channel_layer.group_add(self.group_name, self.channel_name)

        # Accept the WebSocket connection
        await self.accept()

        # Fetch current game state from database
        room_data, _ = await database_sync_to_async(get_room)(self.room_id)

        # Send initial state to the connected client
        await self.send(json.dumps({
            'type': 'room_state',
            'data': room_data
        }))

    async def disconnect(self, code):
        """
        Called when the client disconnects.
        """

        # Remove connection from the room group
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        """
        Called when a message is received from the client.
        """

        # Convert JSON string to Python dictionary
        msg = json.loads(text_data)

        # Handle "move" action (player makes a move)
        if msg.get('type') == 'move':
            position = msg.get('position')

            # Call game logic to process move (sync → async wrapped)
            data, error = await database_sync_to_async(make_move)(
                self.room_id, self.user, position
            )

            # If move is invalid → send error back to this client only
            if error:
                await self.send(json.dumps({
                    'type': 'error',
                    'message': error
                }))
                return

            # Broadcast updated game state to ALL players in the room
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'game_update',  # Calls game_update()
                    'data': data
                }
            )

    async def game_update(self, event):
        """
        Called when a message is sent to the group with type 'game_update'.
        """

        # Send updated game state to this client
        await self.send(json.dumps({
            'type': 'room_state',
            'data': event['data']
        }))

    @database_sync_to_async
    def get_user(self, token_str):
        """
        Decode JWT token and fetch the corresponding user.

        Args:
            token_str (str): JWT token from query string

        Returns:
            User or None
        """
        try:
            # Decode token (also validates expiration & signature)
            token = AccessToken(token_str)

            # Fetch user from database using ID stored in token
            return User.objects(id=token['user_id']).first()

        except Exception:
            # If token is invalid, expired, or user not found
            return None