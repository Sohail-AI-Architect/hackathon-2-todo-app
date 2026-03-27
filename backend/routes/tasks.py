"""
Task API routes.

This module implements the REST API endpoints for task CRUD operations.
All endpoints enforce user ownership - users can only access their own tasks.

Security: All endpoints require valid JWT authentication and verify task ownership.
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime

from db import get_db
from models import Task, User
from schemas import TaskCreate, TaskRead, TaskUpdate, TaskCompleteToggle
from dependencies import get_current_user

# Configure logger for security audit trail
logger = logging.getLogger(__name__)

# API Router with prefix for task endpoints
router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    responses={
        401: {"description": "Unauthorized - Missing or invalid JWT token"},
        403: {"description": "Forbidden - User doesn't own the resource"},
        404: {"description": "Not Found - Task doesn't exist"},
    },
)


@router.post("/", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    """
    Create a new task owned by the authenticated user.
    
    - **title**: Task title (1-200 characters, required)
    - **description**: Optional task description (0-1000 characters)
    
    Returns the created task with 201 status code.
    """
    # Create task with user_id from authenticated user
    task = Task.from_orm(task_data)
    task.user_id = current_user.id
    task.created_at = datetime.utcnow()
    task.updated_at = datetime.utcnow()
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    return task


@router.get("/", response_model=List[TaskRead])
def list_tasks(
    status_filter: Optional[str] = Query(
        default="all",
        alias="status",
        description="Filter by completion status: all, pending, completed",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[Task]:
    """
    List all tasks owned by the authenticated user.

    - **status**: Optional filter (all|pending|completed)

    Returns empty list if user has no tasks.
    Tasks are sorted by created_at DESC (newest first).
    """
    # Build query filtered by current user's ID, ordered by created_at DESC
    statement = (
        select(Task)
        .where(Task.user_id == current_user.id)
        .order_by(Task.created_at.desc())
    )

    # Apply status filter if specified
    if status_filter == "pending":
        statement = (
            select(Task)
            .where(Task.user_id == current_user.id, Task.completed == False)
            .order_by(Task.created_at.desc())
        )
    elif status_filter == "completed":
        statement = (
            select(Task)
            .where(Task.user_id == current_user.id, Task.completed == True)
            .order_by(Task.created_at.desc())
        )
    # "all" returns without additional filter

    tasks = db.exec(statement).all()
    return tasks


@router.get("/{task_id}", response_model=TaskRead)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    """
    Get a specific task by ID (must be owned by authenticated user).
    
    Returns 404 if task doesn't exist or belongs to different user.
    """
    # Fetch task by ID
    task = db.get(Task, task_id)
    
    # Check if task exists
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    
    # Verify ownership
    if task.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this task",
        )
    
    return task


@router.put("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    """
    Update title and/or description of an existing task.
    
    Only provided fields are updated. Returns updated task.
    Returns 404 if task doesn't exist, 403 if not owned by user.
    """
    # Fetch task by ID
    task = db.get(Task, task_id)
    
    # Check if task exists
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    
    # Verify ownership
    if task.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to modify this task",
        )
    
    # Update only provided fields
    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)
    
    task.updated_at = datetime.utcnow()
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """
    Permanently delete a task (must be owned by authenticated user).
    
    Returns 204 No Content on success.
    Returns 404 if task doesn't exist, 403 if not owned by user.
    """
    # Fetch task by ID
    task = db.get(Task, task_id)
    
    # Check if task exists
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    
    # Verify ownership
    if task.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to delete this task",
        )
    
    db.delete(task)
    db.commit()


@router.patch("/{task_id}/complete", response_model=TaskRead)
def toggle_task_complete(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    """
    Toggle the completion status of a task (false ↔ true).
    
    Idempotent operation - can be called multiple times safely.
    Returns updated task with new completion status.
    """
    # Fetch task by ID
    task = db.get(Task, task_id)
    
    # Check if task exists
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    
    # Verify ownership
    if task.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to modify this task",
        )
    
    # Toggle completion status
    task.completed = not task.completed
    task.updated_at = datetime.utcnow()
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    return task
