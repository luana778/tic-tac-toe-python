# Django response + decorators
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

# JSON parsing
import json

# Business logic (controllers)
from controller.auth_controller import register_user, login_user
from controller.game_controller import (
    create_room, join_room, make_move, get_room, list_all_rooms
)

# Custom JWT auth helper
from api.middleware import get_user_from_token

# DRF exception for auth errors
from rest_framework.exceptions import AuthenticationFailed


# =========================
# 🔧 Helper Response Methods
# =========================

def ok(data, status=200):
    """
    Standard success response format.
    """
    return JsonResponse({'success': True, 'data': data}, status=status)


def err(msg, status=400):
    """
    Standard error response format.
    """
    return JsonResponse({'success': False, 'error': msg}, status=status)


# =========================
# 🔐 Authentication Endpoints
# =========================

@csrf_exempt
@require_http_methods(['POST'])
def signup(request):
    """
    POST /api/auth/signup/

    Creates a new user.
    """
    # Parse JSON body
    body = json.loads(request.body)

    # Call business logic
    data, error = register_user(
        body.get('username', ''),
        body.get('email', ''),
        body.get('password', ''),
    )

    # Handle error
    if error:
        return err(error)

    # Return created user + tokens
    return ok(data, 201)


@csrf_exempt
@require_http_methods(['POST'])
def signin(request):
    """
    POST /api/auth/signin/

    Authenticates user and returns JWT tokens.
    """
    body = json.loads(request.body)

    data, error = login_user(
        body.get('username', ''),
        body.get('password', '')
    )

    if error:
        return err(error, 401)

    return ok(data)


# =========================
# 🎮 Game Room Endpoints
# =========================

@csrf_exempt
@require_http_methods(['POST'])
def create_game_room(request):
    """
    POST /api/rooms/create/

    Creates a new game room (requires authentication).
    """
    try:
        # Extract authenticated user from JWT
        user = get_user_from_token(request)

    except AuthenticationFailed as e:
        return err(str(e), 401)

    # Parse optional request body
    body = json.loads(request.body) if request.body else {}

    # Create room
    data, error = create_room(user, body.get('name', ''))

    if error:
        return err(error)

    return ok(data, 201)


@csrf_exempt
@require_http_methods(['POST'])
def join_game_room(request, room_id):
    """
    POST /api/rooms/<room_id>/join/

    Join an existing game room.
    """
    try:
        user = get_user_from_token(request)
    except AuthenticationFailed as e:
        return err(str(e), 401)

    data, error = join_room(room_id, user)

    if error:
        return err(error)

    return ok(data)


@csrf_exempt
@require_http_methods(['POST'])
def game_move(request, room_id):
    """
    POST /api/rooms/<room_id>/move/

    Make a move in a game.
    """
    try:
        user = get_user_from_token(request)
    except AuthenticationFailed as e:
        return err(str(e), 401)

    # Parse request body
    body = json.loads(request.body)

    # Convert position to int (default = -1 if missing)
    data, error = make_move(
        room_id,
        user,
        int(body.get('position', -1))
    )

    if error:
        return err(error)

    return ok(data)


@require_http_methods(['GET'])
def room_detail(request, room_id):
    """
    GET /api/rooms/<room_id>/

    Get details of a specific room.
    """
    try:
        user = get_user_from_token(request)
    except AuthenticationFailed as e:
        return err(str(e), 401)

    data, error = get_room(room_id)

    if error:
        return err(error, 404)

    return ok(data)


@require_http_methods(['GET'])
def rooms_list(request):
    """
    GET /api/rooms/

    Get all game rooms.
    """
    try:
        # Just verify token (no need to store user)
        get_user_from_token(request)

    except AuthenticationFailed as e:
        return err(str(e), 401)

    # Return all rooms
    return ok(list_all_rooms())