# Import JWT token decoder
from rest_framework_simplejwt.tokens import AccessToken

# Exception used by DRF for authentication errors
from rest_framework.exceptions import AuthenticationFailed

# Your custom User model
from db.models import User


def get_user_from_token(request):
    """
    Extract and validate JWT from request headers, then return the user.

    Args:
        request: Django/DRF request object

    Returns:
        User: Authenticated user document

    Raises:
        AuthenticationFailed: If token is missing, invalid, or user not found
    """

    # Get Authorization header
    # Expected format: "Bearer <JWT_TOKEN>"
    auth = request.headers.get('Authorization', '')

    # Check if header starts with "Bearer "
    if not auth.startswith('Bearer '):
        raise AuthenticationFailed('No token provided')

    # Extract token string (remove "Bearer " prefix)
    token_str = auth.split(' ')[1]

    try:
        # Decode and validate the token
        # This checks:
        # - signature
        # - expiration
        token = AccessToken(token_str)

        # Extract user_id from token payload
        user_id = token['user_id']

    except Exception:
        # Token is invalid, expired, or malformed
        raise AuthenticationFailed('Invalid or expired token')

    # Fetch user from database using extracted ID
    user = User.objects(id=user_id).first()

    # If user does not exist (deleted or invalid ID)
    if not user:
        raise AuthenticationFailed('User not found')

    # Return authenticated user
    return user