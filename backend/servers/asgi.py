import os
import sys

# Ensure the backend project root is in Python's module search path.
# This allows imports like "config", "servers", etc. to work correctly
# no matter where this file is executed from.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set the default Django settings module.
# If the environment variable is not already defined,
# it will use 'config.settings'.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Initialize Django BEFORE importing models, routing, or consumers.
# This sets up apps, database connections, and configurations.
import django
django.setup()

# Import Django's ASGI application handler (for HTTP requests)
from django.core.asgi import get_asgi_application

# Channels utilities for routing different protocol types
from channels.routing import ProtocolTypeRouter, URLRouter

# Middleware that adds authentication support to WebSocket connections
# (similar to Django sessions/auth for HTTP)
from channels.auth import AuthMiddlewareStack

# Django URL routing utility (used here for WebSocket paths)
from django.urls import path

# Import your WebSocket consumers (handlers)
# These define how messages are received/sent over WebSockets
from servers.consumers import GameConsumer
from servers.lobby_consumer import LobbyConsumer


# Main ASGI application
# This routes incoming connections based on protocol type (HTTP vs WebSocket)
application = ProtocolTypeRouter({

    # Handle standard HTTP requests (like Django views, APIs, admin panel)
    'http': get_asgi_application(),

    # Handle WebSocket connections
    'websocket': AuthMiddlewareStack(

        # URLRouter maps WebSocket URLs to specific consumers
        URLRouter([

            # WebSocket endpoint for lobby (e.g., matchmaking, room list)
            # Example: ws://localhost:8000/ws/lobby/
            path('ws/lobby/', LobbyConsumer.as_asgi()),

            # WebSocket endpoint for a specific game room
            # <room_id> is a dynamic parameter passed to the consumer
            # Example: ws://localhost:8000/ws/game/ABCD1234/
            path('ws/game/<str:room_id>/', GameConsumer.as_asgi()),
        ])
    ),
})