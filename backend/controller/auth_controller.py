# Import User model
from db.models import User

# Import authentication utilities
from utils.auth import hash_password, verify_password, get_tokens_for_user


def register_user(username: str, email: str, password: str):
    """
    Register a new user.

    Args:
        username (str): Desired username
        email (str): User email
        password (str): Plain-text password

    Returns:
        (data, error)
        - data: user info + JWT tokens
        - error: error message if registration fails
    """

    # Check if username already exists
    if User.objects(username=username).first():
        return None, 'Username already exists'

    # Check if email already exists
    if User.objects(email=email).first():
        return None, 'Email already exists'

    # Create new user with hashed password
    user = User(
        username=username,
        email=email,
        password=hash_password(password)  # NEVER store plain password
    )

    # Save user to database
    user.save()

    # Generate JWT tokens (access + refresh)
    tokens = get_tokens_for_user(user)

    # Return user data (safe fields only) + tokens
    return {
        'user': user.to_dict(),
        'tokens': tokens
    }, None


def login_user(username: str, password: str):
    """
    Authenticate a user and return JWT tokens.

    Args:
        username (str)
        password (str)

    Returns:
        (data, error)
        - data: user info + tokens
        - error: error message if login fails
    """

    # Find user by username
    user = User.objects(username=username).first()

    # Validate:
    # 1. User exists
    # 2. Password matches stored hash
    if not user or not verify_password(password, user.password):
        return None, 'Invalid credentials'

    # Generate new JWT tokens
    tokens = get_tokens_for_user(user)

    # Return authenticated user data + tokens
    return {
        'user': user.to_dict(),
        'tokens': tokens
    }, None