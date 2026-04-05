import hashlib
import hmac
import uuid

# Import JWT token generator from Django REST Framework SimpleJWT
from rest_framework_simplejwt.tokens import RefreshToken

# Import your custom User model (likely from MongoEngine or similar)
from db.models import User


def hash_password(password: str) -> str:
    """
    Hashes a plain-text password using SHA-256.

    Args:
        password (str): The raw password entered by the user.

    Returns:
        str: A hexadecimal string representing the hashed password.

    Notes:
        - SHA-256 is a cryptographic hash function.
        - This implementation does NOT use salt → not ideal for production security.
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    """
    Verifies a password against a stored hash.

    Args:
        password (str): The raw password to check.
        hashed (str): The previously stored hashed password.

    Returns:
        bool: True if the password matches, False otherwise.

    Notes:
        - Uses hmac.compare_digest for secure comparison.
        - Prevents timing attacks (safer than using ==).
    """
    return hmac.compare_digest(hash_password(password), hashed)


def get_tokens_for_user(user: User) -> dict:
    """
    Generates JWT access and refresh tokens for a user.

    Args:
        user (User): The authenticated user object.

    Returns:
        dict: Contains:
            - 'refresh': long-lived refresh token
            - 'access': short-lived access token

    How it works:
        - A RefreshToken is created manually.
        - Custom claims (user_id, username) are added to the token payload.
        - Access token is derived from the refresh token.
    """
    # Create a new refresh token (not tied to Django's default user model)
    refresh = RefreshToken()

    # Add custom payload data (claims)
    refresh['user_id'] = str(user.id)
    refresh['username'] = user.username

    return {
        'refresh': str(refresh),              # Token used to obtain new access tokens
        'access': str(refresh.access_token),  # Token used for authentication
    }


def generate_room_id() -> str:
    """
    Generates a short, unique room ID.

    Returns:
        str: An 8-character uppercase string.

    How it works:
        - uuid4() generates a random UUID (universally unique identifier)
        - Converted to string, then truncated to 8 characters
        - Uppercased for readability (e.g., "A1B2C3D4")

    Notes:
        - Not guaranteed to be collision-free due to truncation,
          but collisions are unlikely for small-scale usage.
    """
    return str(uuid.uuid4())[:8].upper()