"""
JWT Verification Middleware for Chat Endpoint.

This module provides JWT verification specifically for the chat endpoint,
extracting user_id from the token and comparing it with the path parameter.
"""

from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from typing import Optional
import os

from dotenv import load_dotenv

load_dotenv()

# Security scheme for Bearer token authentication
security = HTTPBearer(
    auto_error=False,
    description="JWT Bearer token for chat endpoint authentication"
)

# JWT configuration (must match Phase II authentication settings)
JWT_SECRET = os.getenv("BETTER_AUTH_SECRET")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 30

if not JWT_SECRET:
    raise ValueError("BETTER_AUTH_SECRET environment variable is not set")


def verify_chat_jwt(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> str:
    """
    Verify JWT token and extract user_id for chat endpoint.

    This dependency:
    1. Extracts Bearer token from Authorization header
    2. Decodes and validates JWT using shared secret
    3. Returns user_id from token payload

    Args:
        credentials: HTTP Bearer credentials from request headers

    Returns:
        str: User ID extracted from token

    Raises:
        HTTPException: 401 Unauthorized on missing/invalid/expired token
    """
    # Check if credentials were provided
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials

    try:
        # Decode JWT token using shared secret
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
            options={"verify_exp": True}  # Verify expiration
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract user information from token payload
    user_id = payload.get("sub") or payload.get("user_id")

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing user ID",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_id


def validate_user_id_match(token_user_id: str, path_user_id: str) -> None:
    """
    Validate that the user_id from JWT matches the path parameter.

    This is a security measure to prevent users from accessing
    other users' conversations.

    Args:
        token_user_id: User ID extracted from JWT token
        path_user_id: User ID from the URL path parameter

    Raises:
        HTTPException: 403 Forbidden if user IDs don't match
    """
    if token_user_id != path_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User ID mismatch: You can only access your own conversations",
        )
