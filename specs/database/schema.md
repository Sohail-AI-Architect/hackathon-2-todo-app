# Database Schema Specification

**Feature**: 002-task-crud-auth
**Date**: 2026-03-22
**Database**: Neon PostgreSQL
**ORM**: SQLModel

---

## Overview

This document defines the database schema for the Phase II task management system. The database is managed by SQLModel ORM with Neon PostgreSQL as the storage backend.

---

## Entity Relationship Diagram

```
┌─────────────┐         ┌─────────────┐
│    User     │         │    Task     │
├─────────────┤         ├─────────────┤
│ id (PK)     │◄────────│ user_id (FK)│
│ email       │    1:N  │ id (PK)     │
│ hashed_pw   │         │ title       │
│ created_at  │         │ description │
└─────────────┘         │ completed   │
                        │ created_at  │
                        │ updated_at  │
                        └─────────────┘
```

**Relationship**: One User → Many Tasks (1:N)
- Each task belongs to exactly one user
- Users table is managed by Better Auth (auto-created)
- Tasks table references users.id via foreign key

---

## Entity: User

**Managed By**: Better Auth (automatic)
**Table Name**: `users`

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | str (UUID) | PK, NOT NULL | Unique user identifier |
| email | str | UNIQUE, NOT NULL | User's email address |
| hashed_password | str | NOT NULL | Bcrypt hashed password |
| created_at | datetime | NOT NULL, DEFAULT now() | Account creation timestamp |

### Validation Rules

- **email**: Must be valid email format, unique across system
- **id**: Auto-generated UUID by Better Auth
- **Password**: Minimum 8 characters (enforced by Better Auth)

### Notes

- User entity is NOT manually implemented - Better Auth creates and manages this table
- Backend reads user.id from JWT token payload (not from database on each request)
- User table schema is defined by Better Auth library defaults

---

## Entity: Task

**Managed By**: Application (SQLModel)
**Table Name**: `tasks`

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | int | PK, AUTO INCREMENT | Unique task identifier |
| user_id | str | FK → users.id, INDEX, NOT NULL | Owner's user ID |
| title | str | 1-200 chars, NOT NULL | Task title |
| description | str | 0-1000 chars, NULLABLE | Optional task description |
| completed | bool | NOT NULL, DEFAULT false | Completion status |
| created_at | datetime | NOT NULL, DEFAULT now() | Creation timestamp |
| updated_at | datetime | NOT NULL, DEFAULT now() | Last update timestamp |

### SQLModel Definition

```python
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional

class TaskBase(SQLModel):
    title: str = Field(max_length=200, min_length=1)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False)

class Task(TaskBase, table=True):
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class TaskCreate(TaskBase):
    """Request body for creating a task"""
    pass

class TaskUpdate(SQLModel):
    """Request body for updating a task"""
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: Optional[bool] = None

class TaskRead(TaskBase):
    """Response body for a task"""
    id: int
    user_id: str
    created_at: datetime
    updated_at: datetime
```

### Validation Rules

- **title**: Required, 1-200 characters, strip whitespace
- **description**: Optional, 0-1000 characters, can be empty string or null
- **user_id**: Must match authenticated user's id (enforced by backend logic)
- **completed**: Boolean, defaults to false
- **Timestamps**: Auto-generated on create/update

### Indexes

```sql
-- Primary index (auto-created by PK)
CREATE UNIQUE INDEX idx_tasks_id ON tasks(id);

-- Foreign key index (required for efficient user filtering)
CREATE INDEX idx_tasks_user_id ON tasks(user_id);

-- Optional composite index (for filtered lists)
CREATE INDEX idx_tasks_user_completed ON tasks(user_id, completed);
```

---

## State Transitions

```
┌──────────────┐
│  Task Created│
│ (completed=F)│
└──────┬───────┘
       │
       │ PATCH /complete
       ▼
┌──────────────┐
│ Task Completed│
│ (completed=T)│
└──────┬───────┘
       │
       │ PATCH /complete
       ▼
┌──────────────┐
│ Task Reopened │
│ (completed=F)│
└──────────────┘
```

**Transition Rules**:
- Toggle is idempotent (can call multiple times safely)
- Only task owner can trigger transitions
- updated_at timestamp changes on every transition

---

## Query Patterns

All queries MUST include user_id filter for security:

### List Tasks (All)
```python
statement = select(Task).where(Task.user_id == current_user.id)
```

### List Tasks (Filtered by Status)
```python
statement = select(Task).where(
    Task.user_id == current_user.id,
    Task.completed == status  # True or False
)
```

### Get Single Task
```python
statement = select(Task).where(
    Task.id == task_id,
    Task.user_id == current_user.id
)
```

### Create Task
```python
task = Task.from_(create_data, user_id=current_user.id)
session.add(task)
session.commit()
```

### Update Task
```python
update_data = update_data.model_dump(exclude_unset=True)
statement = update(Task).where(
    Task.id == task_id,
    Task.user_id == current_user.id
).values(**update_data)
```

### Delete Task
```python
task = session.get(Task, task_id)
if task and task.user_id == current_user.id:
    session.delete(task)
    session.commit()
```

---

## Database Initialization

### Migration Script (SQL)

```sql
-- Create tasks table
CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    description VARCHAR(1000),
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Create index on user_id for efficient filtering
CREATE INDEX IF NOT EXISTS idx_tasks_user_id ON tasks(user_id);

-- Optional: composite index for filtered lists
CREATE INDEX IF NOT EXISTS idx_tasks_user_completed ON tasks(user_id, completed);
```

### SQLModel Auto-Creation

For development, SQLModel can auto-create tables:

```python
from sqlmodel import create_db_and_tables

# Call once on application startup
create_db_and_tables()
```

**Note**: Use explicit migrations for production deployments.

---

## Data Retention

- Tasks are retained indefinitely until user deletes them
- Deleting a user cascades to delete all their tasks (ON DELETE CASCADE)
- No soft delete implemented in Phase II (save for later phases)

---

## Security Considerations

1. **User Isolation**: Every query filters by user_id
2. **Foreign Key**: Ensures task always belongs to valid user
3. **Cascade Delete**: Prevents orphaned tasks when user deleted
4. **No Direct Access**: Frontend never queries database directly (always via backend API)

---

## References

- Source Document: `specs/002-task-crud-auth/data-model.md`
- Feature Spec: `specs/features/task-crud.md`
- API Contract: `specs/api/rest-endpoints.md`
- SQLModel Documentation: https://sqlmodel.tiangolo.com/
- Neon PostgreSQL: https://neon.tech/docs
