import mongoengine as me
from datetime import datetime


class User(me.Document):
    """
    Represents a user in the system.
    Stored in MongoDB collection: 'users'
    """

    # Unique username for login/identification
    username = me.StringField(required=True, unique=True, max_length=50)

    # User email (must also be unique)
    email = me.StringField(required=True, unique=True)

    # Hashed password (never store plain text!)
    password = me.StringField(required=True)

    # Timestamp when the user was created
    # Defaults to current UTC time
    created_at = me.DateTimeField(default=datetime.utcnow)

    # MongoDB collection name
    meta = {'collection': 'users'}

    def to_dict(self):
        """
        Convert User object to a dictionary for API responses.

        Returns:
            dict: Safe user data (excluding password)
        """
        return {
            'id': str(self.id),  # Convert ObjectId to string
            'username': self.username,
            'email': self.email,
            'created_at': str(self.created_at),
        }


class GameRoom(me.Document):
    """
    Represents a game room for Tic-Tac-Toe.
    Stored in MongoDB collection: 'gamerooms'
    """

    # Unique room identifier (used in URLs and WebSockets)
    room_id = me.StringField(required=True, unique=True)

    # Optional room name (fallback to room_id if empty)
    name = me.StringField(default='')

    # User who created the room
    creator = me.ReferenceField(User, required=True)

    # List of players in the room (max 2 for Tic-Tac-Toe)
    players = me.ListField(me.ReferenceField(User), max_length=2)

    # Game board represented as a list of 9 cells:
    # ['X', 'O', '', '', ...]
    # Default = empty board
    board = me.ListField(me.StringField(), default=lambda: [''] * 9)

    # Whose turn it is (reference to User)
    current_turn = me.ReferenceField(User, null=True)

    # Winner of the game (None if not finished or draw)
    winner = me.ReferenceField(User, null=True)

    # Current status of the room:
    # - 'waiting'  → waiting for second player
    # - 'active'   → game in progress
    # - 'finished' → game ended
    status = me.StringField(
        choices=['waiting', 'active', 'finished'],
        default='waiting'
    )

    # Timestamp when the room was created
    created_at = me.DateTimeField(default=datetime.utcnow)

    # MongoDB collection name
    meta = {'collection': 'gamerooms'}

    def to_dict(self):
        """
        Convert GameRoom object to a dictionary for API/WebSocket responses.

        Returns:
            dict: Serialized room state
        """
        return {
            'room_id': self.room_id,

            # Use custom name if provided, otherwise fallback to room_id
            'name': self.name or self.room_id,

            # Return creator username (avoid exposing full object)
            'creator': self.creator.username if self.creator else None,

            # Convert player references to usernames
            'players': [p.username for p in self.players],

            # Current board state (list of 9 cells)
            'board': self.board,

            # Username of current player turn
            'current_turn': self.current_turn.username if self.current_turn else None,

            # Winner username (None if no winner or draw)
            'winner': self.winner.username if self.winner else None,

            # Game status
            'status': self.status,

            # Convert datetime to string for JSON serialization
            'created_at': str(self.created_at),
        }