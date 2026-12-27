"""
FastAPI application entry point.

This module creates and configures the FastAPI application instance
with CORS middleware, routers, and startup events.
"""

from fastapi import FastAPI
from cors_config import configure_cors

from db import create_db_and_tables
from routes import tasks
from routes import auth
from routes import chat

# Create FastAPI application instance
app = FastAPI(
    title="Task Management API",
    description="REST API for multi-user task management with JWT authentication",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

configure_cors(app)


@app.on_event("startup")
def on_startup() -> None:
    """
    Application startup event handler.
    
    Creates database tables if they don't exist.
    Called automatically when FastAPI starts.
    """
    create_db_and_tables()


@app.get("/")
def root() -> dict:
    """
    Root endpoint - API health check and welcome message.
    
    Returns basic API information.
    """
    return {
        "message": "Welcome to the Task Management API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }


# Include task routes
app.include_router(tasks.router, prefix="/tasks")

# Include auth routes
app.include_router(auth.router, prefix="/auth")

# Include chat routes
app.include_router(chat.router, prefix="/chat")


# Get current user endpoint
@app.get("/users/me")
def get_current_user_info():
    """
    Get current authenticated user information.
    This is a placeholder - in production, this would verify JWT and return user info.
    """
    return {"message": "User info endpoint - implement JWT verification"}


# Health check endpoint
@app.get("/health")
def health_check() -> dict:
    """
    Health check endpoint for monitoring and load balancers.
    
    Returns API status.
    """
    return {"status": "healthy"}
