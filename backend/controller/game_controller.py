# Import models
from db.models import User, GameRoom

# Utility to generate unique room IDs
from utils.auth import generate_room_id

# Game logic (checks winner or draw)
from utils.game_logic import check_winner

# Allows calling async functions from sync code
from asgiref.sync import async_to_sync

# Channel layer for WebSocket communication
from channels.layers import get_channel_layer


def _broadcast_lobby():
    """
    Send updated room list to all clients connected to the lobby WebSocket.

    This is used whenever:
    - A room is created
    - A player joins
    - A game finishes
    """
    channel_layer = get_channel_layer()

    # Only send if channel layer is properly configured
    if channel_layer:
        async_to_sync(channel_layer.group_send)(
            'lobby',  # Group name (all lobby subscribers)
            {
                'type': 'lobby_update',  # Triggers lobby_update() in consumer
                'rooms': list_all_rooms()  # Fresh room list
            }
        )


def create_room(creator: User, name: str = ''):
    """
    Create a new game room.

    Args:
        creator (User): User creating the room
        name (str): Optional room name

    Returns:
        (room_data, error)
    """

    # Create new room document
    room = GameRoom(
        room_id=generate_room_id(),  # Unique short ID
        name=name.strip() or f"{creator.username}'s Room",  # Default name
        creator=creator,
        players=[creator],  # Creator is first player
        current_turn=creator,  # Creator starts first
        status='waiting',  # Waiting for second player
    )

    # Save to database
    room.save()

    # Notify all lobby clients
    _broadcast_lobby()

    return room.to_dict(), None


def join_room(room_id: str, user: User):
    """
    Join an existing room.

    Args:
        room_id (str): Room identifier
        user (User): User joining

    Returns:
        (room_data, error)
    """

    # Fetch room from database
    room = GameRoom.objects(room_id=room_id).first()

    if not room:
        return None, 'Room not found'

    # Only allow joining if room is waiting
    if room.status != 'waiting':
        return None, 'Room is not available'

    # Ensure max 2 players
    if len(room.players) >= 2:
        return None, 'Room is full'

    # Prevent duplicate joins
    if user in room.players:
        return None, 'Already in room'

    # Add user to players list
    room.players.append(user)

    # Change status to active (game starts)
    room.status = 'active'

    # Save changes
    room.save()

    # Notify lobby about updated room list
    _broadcast_lobby()

    return room.to_dict(), None


def make_move(room_id: str, user: User, position: int):
    """
    Process a player's move.

    Args:
        room_id (str): Room identifier
        user (User): Player making the move
        position (int): Board index (0–8)

    Returns:
        (updated_room_data, error)
    """

    # Fetch room
    room = GameRoom.objects(room_id=room_id).first()

    if not room:
        return None, 'Room not found'

    # Game must be active
    if room.status != 'active':
        return None, 'Game is not active'

    # Ensure it's the player's turn
    if room.current_turn.id != user.id:
        return None, 'Not your turn'

    # Validate position range
    if position < 0 or position > 8:
        return None, 'Invalid position'

    # Ensure cell is empty
    if room.board[position] != '':
        return None, 'Cell already taken'

    # Assign symbol:
    # Creator = 'X', second player = 'O'
    symbol = 'X' if user.id == room.creator.id else 'O'

    # Update board
    room.board[position] = symbol

    # Check if game has ended (win or draw)
    result = check_winner(room.board)

    if result:
        # Game finished
        room.status = 'finished'

        # If not draw → assign winner
        if result != 'draw':
            room.winner = user

        # Notify lobby (room status changed)
        _broadcast_lobby()

    else:
        # Switch turn to the other player
        other = [p for p in room.players if p.id != user.id]
        room.current_turn = other[0] if other else user

    # Save updated state
    room.save()

    return room.to_dict(), None


def get_room(room_id: str):
    """
    Retrieve a specific room.

    Args:
        room_id (str)

    Returns:
        (room_data, error)
    """

    room = GameRoom.objects(room_id=room_id).first()

    if not room:
        return None, 'Room not found'

    return room.to_dict(), None


def list_all_rooms():
    """
    Get all game rooms (latest first).

    Returns:
        list of room dictionaries
    """

    # Query all rooms sorted by creation time (newest first)
    rooms = GameRoom.objects().order_by('-created_at')

    # Convert each room to dictionary format
    return [r.to_dict() for r in rooms]