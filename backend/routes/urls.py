from django.urls import path

# Import view functions that handle each endpoint
from api.views import (
    signup, signin,
    create_game_room, join_game_room,
    game_move, room_detail, rooms_list,
)

# URL patterns define how HTTP requests are routed to views
urlpatterns = [

    # =========================
    # 🔐 Authentication Routes
    # =========================

    # User registration endpoint
    # POST /api/auth/signup/
    # Expected: username, password, etc.
    # Creates a new user account
    path('api/auth/signup/', signup),

    # User login endpoint
    # POST /api/auth/signin/
    # Expected: username + password
    # Returns JWT tokens (access + refresh)
    path('api/auth/signin/', signin),


    # =========================
    # 🎮 Game Room Routes
    # =========================

    # Get list of all available game rooms
    # GET /api/rooms/
    # Returns: list of rooms (waiting, active, etc.)
    path('api/rooms/', rooms_list),

    # Create a new game room
    # POST /api/rooms/create/
    # Returns: newly created room info (room_id, players, etc.)
    path('api/rooms/create/', create_game_room),

    # Get details of a specific room
    # GET /api/rooms/<room_id>/
    # Example: /api/rooms/ABCD1234/
    # Returns: room state (players, board, status)
    path('api/rooms/<str:room_id>/', room_detail),

    # Join an existing room
    # POST /api/rooms/<room_id>/join/
    # Adds current user to the room (if slot available)
    path('api/rooms/<str:room_id>/join/', join_game_room),

    # Make a move in a game
    # POST /api/rooms/<room_id>/move/
    # Body: position (0–8 for Tic-Tac-Toe)
    # Updates game state and returns result
    path('api/rooms/<str:room_id>/move/', game_move),
]
