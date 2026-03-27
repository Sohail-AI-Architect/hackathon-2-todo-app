"""
FastAPI application entry point.

This module creates and configures the FastAPI application instance
with CORS middleware, routers, and startup events.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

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

# Configure CORS middleware
# Allows frontend at http://localhost:3000 to access backend API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Next.js development server
        "http://127.0.0.1:3000",  # Alternative localhost
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, PUT, DELETE, PATCH)
    allow_headers=["*"],  # Allow all headers (including Authorization)
)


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
app.include_router(tasks.router)

# Include auth routes
app.include_router(auth.router)

# Include chat routes
app.include_router(chat.router)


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
