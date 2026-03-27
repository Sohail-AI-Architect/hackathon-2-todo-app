"""
MCP Tools Implementation

This module contains the tool implementations that the MCP server exposes
to the AI assistant for managing todo tasks.

All tools validate user_id against the authenticated user and enforce
strict ownership - users can only access their own tasks.
"""

import logging
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from sqlmodel import Session, select

from db import get_db
from models import Task

logger = logging.getLogger(__name__)


@dataclass
class ToolResult:
    """Represents the result of a tool execution."""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class TodoTools:
    """
    Todo Tools for MCP Server

    These tools provide the interface between the AI assistant and the
    Phase II task management system. Each tool validates user authorization
    and interacts with the existing database using SQLModel.
    """

    def __init__(self):
        """Initialize TodoTools."""
        pass

    def _get_db_session(self) -> Session:
        """Get a database session."""
        return next(get_db())

    def _validate_user_ownership(self, task: Task, user_id: str) -> bool:
        """
        Validate that the task belongs to the authenticated user.

        This is a security measure to prevent users from accessing
        or modifying other users' tasks.

        Args:
            task: Task object to validate
            user_id: Authenticated user ID

        Returns:
            True if user owns the task, False otherwise
        """
        return task.user_id == user_id

    async def add_task(self, user_id: str, title: str, description: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a new task for the authenticated user.

        Args:
            user_id: Authenticated user ID
            title: Task title (1-200 characters)
            description: Optional task description (0-1000 characters)

        Returns:
            Dict with task_id, status, and title
        """
        db = self._get_db_session()
        try:
            # Create task with user_id from authenticated user
            task = Task(
                title=title,
                description=description,
                user_id=user_id,
                completed=False
            )

            db.add(task)
            db.commit()
            db.refresh(task)

            logger.info(f"Task created: id={task.id}, title='{title}', user_id={user_id}")

            return {
                "task_id": task.id,
                "status": "created",
                "title": task.title
            }
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating task: {str(e)}")
            raise
        finally:
            db.close()

    async def list_tasks(self, user_id: str, status: Optional[str] = "all") -> List[Dict[str, Any]]:
        """
        List tasks for the authenticated user.

        Args:
            user_id: Authenticated user ID
            status: Filter by status - "all", "pending", or "completed"

        Returns:
            List of task dicts with id, title, description, completed, created_at
        """
        db = self._get_db_session()
        try:
            # Build query filtered by current user's ID
            statement = (
                select(Task)
                .where(Task.user_id == user_id)
                .order_by(Task.created_at.desc())
            )

            # Apply status filter if specified
            if status == "pending":
                statement = (
                    select(Task)
                    .where(Task.user_id == user_id, Task.completed == False)
                    .order_by(Task.created_at.desc())
                )
            elif status == "completed":
                statement = (
                    select(Task)
                    .where(Task.user_id == user_id, Task.completed == True)
                    .order_by(Task.created_at.desc())
                )

            tasks = db.exec(statement).all()

            # Convert to list of dicts
            result = [
                {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat() if task.created_at else None
                }
                for task in tasks
            ]

            logger.info(f"Listed {len(result)} tasks for user {user_id}, status={status}")
            return result
        except Exception as e:
            logger.error(f"Error listing tasks: {str(e)}")
            raise
        finally:
            db.close()

    async def complete_task(self, user_id: str, task_id: int) -> Dict[str, Any]:
        """
        Mark a task as complete.

        Args:
            user_id: Authenticated user ID for authorization
            task_id: Task ID to complete

        Returns:
            Dict with task_id, status, and title

        Raises:
            HTTPException: 404 if task not found, 403 if not owned by user
        """
        db = self._get_db_session()
        try:
            # Fetch task by ID
            task = db.get(Task, task_id)

            # Check if task exists
            if task is None:
                logger.warning(f"Task {task_id} not found for user {user_id}")
                return {
                    "task_id": task_id,
                    "status": "error",
                    "title": "",
                    "error": f"Task {task_id} not found"
                }

            # Verify ownership
            if not self._validate_user_ownership(task, user_id):
                logger.warning(f"User {user_id} attempted to complete task {task_id} belonging to another user")
                return {
                    "task_id": task_id,
                    "status": "error",
                    "title": task.title,
                    "error": "You don't have permission to modify this task"
                }

            # Set task as completed
            task.completed = True
            db.add(task)
            db.commit()

            logger.info(f"Task {task_id} marked as complete by user {user_id}")

            return {
                "task_id": task.id,
                "status": "completed",
                "title": task.title
            }
        except Exception as e:
            db.rollback()
            logger.error(f"Error completing task {task_id}: {str(e)}")
            raise
        finally:
            db.close()

    async def delete_task(self, user_id: str, task_id: int) -> Dict[str, Any]:
        """
        Delete a task.

        Args:
            user_id: Authenticated user ID for authorization
            task_id: Task ID to delete

        Returns:
            Dict with task_id, status, and title

        Raises:
            HTTPException: 404 if task not found, 403 if not owned by user
        """
        db = self._get_db_session()
        try:
            # Fetch task by ID
            task = db.get(Task, task_id)

            # Check if task exists
            if task is None:
                logger.warning(f"Task {task_id} not found for user {user_id}")
                return {
                    "task_id": task_id,
                    "status": "error",
                    "title": "",
                    "error": f"Task {task_id} not found"
                }

            # Verify ownership
            if not self._validate_user_ownership(task, user_id):
                logger.warning(f"User {user_id} attempted to delete task {task_id} belonging to another user")
                return {
                    "task_id": task_id,
                    "status": "error",
                    "title": task.title,
                    "error": "You don't have permission to delete this task"
                }

            deleted_title = task.title
            db.delete(task)
            db.commit()

            logger.info(f"Task {task_id} deleted by user {user_id}")

            return {
                "task_id": task_id,
                "status": "deleted",
                "title": deleted_title
            }
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting task {task_id}: {str(e)}")
            raise
        finally:
            db.close()

    async def update_task(
        self,
        user_id: str,
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Update task details.

        Args:
            user_id: Authenticated user ID for authorization
            task_id: Task ID to update
            title: New task title (optional)
            description: New task description (optional)

        Returns:
            Dict with task_id, status, and title

        Raises:
            HTTPException: 404 if task not found, 403 if not owned by user
        """
        db = self._get_db_session()
        try:
            # Fetch task by ID
            task = db.get(Task, task_id)

            # Check if task exists
            if task is None:
                logger.warning(f"Task {task_id} not found for user {user_id}")
                return {
                    "task_id": task_id,
                    "status": "error",
                    "title": "",
                    "error": f"Task {task_id} not found"
                }

            # Verify ownership
            if not self._validate_user_ownership(task, user_id):
                logger.warning(f"User {user_id} attempted to update task {task_id} belonging to another user")
                return {
                    "task_id": task_id,
                    "status": "error",
                    "title": task.title,
                    "error": "You don't have permission to modify this task"
                }

            # Update only provided fields
            if title is not None:
                task.title = title
            if description is not None:
                task.description = description

            db.add(task)
            db.commit()
            db.refresh(task)

            logger.info(f"Task {task_id} updated by user {user_id}")

            return {
                "task_id": task.id,
                "status": "updated",
                "title": task.title
            }
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating task {task_id}: {str(e)}")
            raise
        finally:
            db.close()
