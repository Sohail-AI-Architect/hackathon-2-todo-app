"""
Pydantic schemas for request/response validation.

This module defines the data transfer objects (DTOs) for the Task API.
Schemas ensure proper validation and serialization of API payloads.
"""

from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional


class TaskCreate(BaseModel):
    """
    Request schema for creating a new task.
    
    Used in POST /api/tasks request body.
    Excludes id, user_id, and timestamps (set by backend).
    """
    title: str = Field(
        min_length=1,
        max_length=200,
        description="Task title (1-200 characters, required)"
    )
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Optional task description (0-1000 characters)"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Buy groceries",
                "description": "Milk, eggs, bread"
            }
        }
    )


class TaskRead(BaseModel):
    """
    Response schema for task data.
    
    Used in GET /api/tasks and GET /api/tasks/{id} responses.
    Includes all task fields including id, user_id, and timestamps.
    """
    id: int = Field(description="Task unique identifier")
    user_id: str = Field(description="Owner's user ID")
    title: str = Field(description="Task title")
    description: Optional[str] = Field(description="Task description")
    completed: bool = Field(description="Completion status")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "user_id": "abc123",
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "completed": False,
                "created_at": "2026-03-22T10:00:00Z",
                "updated_at": "2026-03-22T10:00:00Z"
            }
        }
    )


class TaskUpdate(BaseModel):
    """
    Request schema for updating a task.

    Used in PUT /api/tasks/{id} request body.
    All fields are optional - only provided fields are updated.
    Note: completed field is excluded - use PATCH /{id}/complete instead.
    """
    title: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=200,
        description="Task title (1-200 characters)"
    )
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Task description (0-1000 characters)"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Updated task title",
                "description": "Updated description"
            }
        }
    )


class TaskCompleteToggle(BaseModel):
    """
    Response schema for task completion toggle.
    
    Used in PATCH /api/tasks/{id}/complete response.
    Returns the updated task with new completion status.
    """
    id: int = Field(description="Task unique identifier")
    user_id: str = Field(description="Owner's user ID")
    title: str = Field(description="Task title")
    description: Optional[str] = Field(description="Task description")
    completed: bool = Field(description="Updated completion status")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")

    model_config = ConfigDict(from_attributes=True)
