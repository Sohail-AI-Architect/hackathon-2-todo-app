"""
Dependency injection for authentication and authorization.

This module provides the get_current_user dependency that extracts
and validates JWT tokens from Better Auth, returning the authenticated user.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from typing import Optional
import os

from models import User

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Security scheme for Bearer token authentication
security = HTTPBearer(
    auto_error=False,  # Return None instead of raising on missing token
    description="JWT Bearer token from Better Auth session"
)

# JWT configuration (must match Better Auth settings)
JWT_SECRET = os.getenv("BETTER_AUTH_SECRET")
JWT_ALGORITHM = "HS256"  # Better Auth default algorithm
JWT_EXPIRE_MINUTES = 30  # Token expiration time in minutes

if not JWT_SECRET:
    raise ValueError("BETTER_AUTH_SECRET environment variable is not set")


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> User:
    """
    Extract and validate JWT token, return authenticated user.
    
    This dependency:
    1. Extracts Bearer token from Authorization header
    2. Decodes and validates JWT using shared secret
    3. Returns User object with id and email from token payload
    
    Args:
        credentials: HTTP Bearer credentials from request headers
        
    Returns:
        User: Authenticated user with id and email
        
    Raises:
        HTTPException: 401 Unauthorized on missing/invalid/expired token
        
    Example:
        @router.get("/tasks")
        def list_tasks(current_user: User = Depends(get_current_user)):
            # current_user.id and current_user.email available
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
    # Better Auth typically includes: sub (user id), email, name
    user_id = payload.get("sub") or payload.get("user_id")
    email = payload.get("email")
    
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing user ID",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return User(id=user_id, email=email or "unknown")
