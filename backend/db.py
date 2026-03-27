"""
Database configuration and session management.

This module provides database engine initialization, table creation,
and session dependency injection for FastAPI endpoints.
"""

from sqlmodel import SQLModel, create_engine, Session
from typing import Generator

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Database URL from environment variable
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

# Create database engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL query logging
    pool_size=10,
    max_overflow=20,
)


def create_db_and_tables() -> None:
    """
    Create all database tables defined by SQLModel classes.
    
    This should be called once on application startup.
    In production, use explicit migrations instead.
    """
    SQLModel.metadata.create_all(engine)


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency for FastAPI endpoints.
    
    Yields a database session and ensures proper cleanup.
    Use with Depends() in endpoint signatures.
    
    Yields:
        Session: SQLModel database session
        
    Example:
        @router.get("/tasks")
        def list_tasks(db: Session = Depends(get_db)):
            ...
    """
    session = Session(engine)
    try:
        yield session
    finally:
        session.close()
