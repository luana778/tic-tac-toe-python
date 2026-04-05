import os
from pathlib import Path
from datetime import timedelta

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent

# Secret key used for cryptographic signing (sessions, tokens, etc.)
# ⚠️ NEVER expose this in production
SECRET_KEY = 'django-insecure-tictactoe-secret-key-change-in-production'

# Debug mode (shows detailed errors)
# ⚠️ Must be False in production
DEBUG = True

# Allowed hosts (domains that can access the app)
# '*' allows all → not safe for production
ALLOWED_HOSTS = ['*']


# =========================
# 📦 Installed Applications
# =========================
INSTALLED_APPS = [
    'django.contrib.contenttypes',  # Required for Django models
    'django.contrib.auth',          # Auth system (used partially)
    'django.contrib.staticfiles',   # Static file handling

    'rest_framework',               # Django REST Framework (API)
    'corsheaders',                 # Handle cross-origin requests
    'channels',                    # WebSocket support

    'api',                         # Your custom app
]


# =========================
# ⚙️ Middleware
# =========================
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # Allow cross-origin requests
    'django.middleware.common.CommonMiddleware',
]


# Root URL configuration
ROOT_URLCONF = 'routes.urls'


# =========================
# 🎨 Templates (minimal use)
# =========================
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],        # No custom template directories
        'APP_DIRS': True,  # Look inside app folders
        'OPTIONS': {
            'context_processors': [],  # No extra context
        },
    },
]


# =========================
# 🗄️ Database (MongoDB setup)
# =========================

# Disable default Django SQL database (using MongoDB instead)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.dummy',
    }
}

# Disable migrations for apps that expect SQL DB
# Since you're using MongoEngine instead of Django ORM
MIGRATION_MODULES = {
    'auth': None,
    'contenttypes': None,
    'admin': None,
}

# Connect MongoEngine to MongoDB
import mongoengine
mongoengine.connect(
    db='tictactoe',
    host='mongodb://localhost:27017/tictactoe'
)


# =========================
# 🔐 Django REST Framework
# =========================
REST_FRAMEWORK = {
    # Use JWT authentication for API endpoints
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),

    # Require authentication by default
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
}


# =========================
# 🔑 JWT Configuration
# =========================
SIMPLE_JWT = {
    # Access token validity (used for API requests)
    'ACCESS_TOKEN_LIFETIME': timedelta(days=1),

    # Refresh token validity (used to get new access tokens)
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),

    # Authorization header format: "Bearer <token>"
    'AUTH_HEADER_TYPES': ('Bearer',),
}


# =========================
# 🌐 CORS (Cross-Origin)
# =========================
# Allow requests from any origin (frontend apps, etc.)
# ⚠️ In production, restrict this to your frontend domain
CORS_ALLOW_ALL_ORIGINS = True


# =========================
# 📁 Static Files
# =========================
STATIC_URL = '/static/'


# =========================
# ⚡ Channels (WebSockets)
# =========================

# ASGI entry point (used by Daphne/ASGI server)
ASGI_APPLICATION = 'servers.asgi.application'

# Channel layer configuration
# InMemoryChannelLayer is for development only
# ⚠️ Use Redis in production
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    },
}


# =========================
# 🔢 Default Primary Key
# =========================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'