"""
Authentication routes for user registration and login.

This module provides authentication endpoints
that issue JWT tokens compatible with the backend's JWT verification.
"""

from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime, timedelta
from jose import jwt
import os
from sqlmodel import Session, select
from pydantic import BaseModel, EmailStr

from db import get_db
from models import User
from dependencies import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRE_MINUTES

router = APIRouter(prefix="/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    """Login request schema"""
    username: str  # email address
    password: str


class RegisterRequest(BaseModel):
    """Registration request schema"""
    email: str
    password: str
    name: str | None = None


class LoginResponse(BaseModel):
    """Login response schema"""
    access_token: str
    token_type: str
    user: dict


class RegisterResponse(BaseModel):
    """Registration response schema"""
    id: str
    email: str
    name: str
    message: str


@router.post("/register", response_model=RegisterResponse)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
):
    """
    Register a new user account.

    - **email**: User's email address (must be unique)
    - **password**: Password (min 8 characters)
    - **name**: Optional display name

    Returns user info without token (login separately to get token)
    """
    # Check if user already exists
    statement = select(User).where(User.email == request.email)
    existing_user = db.exec(statement).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create new user
    user = User(
        email=request.email,
        name=request.name or request.email.split("@")[0],
    )
    user.set_password(request.password)

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "message": "User created successfully. Please login.",
    }


@router.post("/login", response_model=LoginResponse)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    """
    Login endpoint.

    - **username**: Email address
    - **password**: User's password

    Returns access_token and token_type for use in Authorization header.
    """
    # Find user by email
    statement = select(User).where(User.email == request.username)
    user = db.exec(statement).first()

    if not user or not user.verify_password(request.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create JWT token
    access_token_expires = timedelta(minutes=JWT_EXPIRE_MINUTES)
    expire = datetime.utcnow() + access_token_expires

    # Token payload - must match what dependencies.py expects
    to_encode = {
        "sub": user.id,  # User ID (subject)
        "email": user.email,
        "name": user.name,
        "exp": expire,
    }

    access_token = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
        },
    }
