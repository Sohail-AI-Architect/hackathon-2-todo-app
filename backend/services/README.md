# Event Publisher Service - Usage Examples

## Overview

The `EventPublisher` service provides Dapr-based event publishing for Phase V event-driven architecture. It publishes task lifecycle events to Kafka Pub/Sub via Dapr.

## Quick Start

### 1. Import the Event Publisher

```python
from backend.services.event_publisher import get_event_publisher, EventPublisher

# Get the singleton instance
publisher = get_event_publisher()
```

### 2. Publish Task Events

#### Task Created

```python
@router.post("/", response_model=TaskRead)
async def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Create task in database
    db_task = Task(**task.model_dump(), user_id=current_user.id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    
    # Publish event
    await publisher.publish_task_created(db_task)
    
    return db_task
```

#### Task Updated

```python
@router.put("/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Get and verify ownership
    db_task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()
    
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Track changes for event
    updated_fields = []
    previous_values = {}
    
    if task_update.title is not None and task_update.title != db_task.title:
        previous_values["title"] = db_task.title
        db_task.title = task_update.title
        updated_fields.append("title")
    
    if task_update.description is not None and task_update.description != db_task.description:
        previous_values["description"] = db_task.description
        db_task.description = task_update.description
        updated_fields.append("description")
    
    db_task.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_task)
    
    # Publish event if fields were updated
    if updated_fields:
        await publisher.publish_task_updated(
            db_task,
            updated_fields=updated_fields,
            previous_values=previous_values
        )
    
    return db_task
```

#### Task Deleted

```python
@router.delete("/{task_id}")
async def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Get and verify ownership
    db_task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()
    
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Store title for event before deletion
    task_title = db_task.title
    
    # Delete task
    db.delete(db_task)
    db.commit()
    
    # Publish event
    await publisher.publish_task_deleted(
        task_id=task_id,
        user_id=current_user.id,
        task_title=task_title
    )
    
    return {"message": "Task deleted successfully"}
```

### 3. Using the Low-Level publish_event Method

For custom events or advanced use cases:

```python
from backend.services.event_publisher import EventSchema
from datetime import datetime, timezone

event = EventSchema(
    event_type="task.created",
    task_id=task.id,
    user_id=current_user.id,
    timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    data={
        "title": task.title,
        "description": task.description,
        "completed": False,
        "created_at": task.created_at.isoformat()
    },
    metadata={
        "correlation_id": "unique-correlation-id",  # Optional, auto-generated if not provided
        "schema_version": "v1",
        "source_service": "todo-service"
    }
)

success = await publisher.publish_event(event, topic="task-events")
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DAPR_HTTP_PORT` | `3500` | Dapr sidecar HTTP port |
| `DAPR_PUBSUB_NAME` | `kafka-pubsub` | Dapr Pub/Sub component name |
| `DAPR_SOURCE_SERVICE` | `todo-service` | Service identifier for event metadata |

### Custom Configuration

```python
publisher = EventPublisher(
    dapr_port="3501",  # Custom Dapr port
    pubsub_name="custom-pubsub",  # Custom Pub/Sub name
    source_service="my-service"  # Custom service identifier
)
```

## Event Schema

All events follow the Phase V data model specification:

```json
{
  "event_type": "task.created",
  "task_id": 123,
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2026-03-26T10:30:00Z",
  "data": {
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "completed": false,
    "created_at": "2026-03-26T10:30:00Z"
  },
  "metadata": {
    "schema_version": "v1",
    "correlation_id": "660e8400-e29b-41d4-a716-446655440001",
    "source_service": "todo-service"
  }
}
```

## Topics

| Topic | Purpose | Events |
|-------|---------|--------|
| `task-events` | Core task lifecycle | task.created, task.updated, task.deleted |
| `task-updates` | All task updates | task.created, task.updated, task.deleted, task.viewed |
| `reminders` | Reminder events | reminder.scheduled, reminder.triggered, reminder.cancelled |

## Error Handling

The event publisher handles errors gracefully:

- **Validation errors**: Raise `EventPublisherError` with details
- **Dapr connection failures**: Retry up to 3 times with exponential backoff
- **Publish failures**: Return `False` and log error (non-blocking)

```python
try:
    success = await publisher.publish_task_created(task)
    if not success:
        logger.warning("Event publishing failed, but task was created")
except EventPublisherError as e:
    logger.error(f"Event validation failed: {e.message}")
    # Handle validation error
```

## Dapr API

The publisher uses the Dapr HTTP API:

```
POST /v1.0/publish/{pubsub-name}/{topic}
```

Example:
```
POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events
Content-Type: application/json

{
  "event_type": "task.created",
  "task_id": 123,
  ...
}
```

## Testing

### Unit Test Example

```python
import pytest
from unittest.mock import AsyncMock, patch
from backend.services.event_publisher import EventPublisher, EventSchema

@pytest.mark.asyncio
async def test_publish_task_created():
    publisher = EventPublisher()
    
    # Mock task object
    mock_task = AsyncMock()
    mock_task.id = 1
    mock_task.user_id = "test-user-id"
    mock_task.title = "Test Task"
    mock_task.description = "Test Description"
    mock_task.completed = False
    mock_task.created_at = datetime.utcnow()
    
    # Mock HTTP client
    with patch('httpx.AsyncClient.post') as mock_post:
        mock_post.return_value = AsyncMock(status_code=200)
        
        result = await publisher.publish_task_created(mock_task)
        
        assert result is True
        mock_post.assert_called_once()
```

## Integration with FastAPI

Add the publisher to your FastAPI application:

```python
# main.py
from fastapi import FastAPI
from backend.services.event_publisher import get_event_publisher

app = FastAPI()

@app.on_event("startup")
async def startup_event():
    # Initialize event publisher
    publisher = get_event_publisher()
    logger.info("Event publisher initialized")

@app.on_event("shutdown")
async def shutdown_event():
    # Cleanup if needed
    pass
```

## Best Practices

1. **Non-blocking**: Event publishing should not block main operations. If publishing fails, the primary operation (e.g., task creation) should still succeed.

2. **Correlation IDs**: Use correlation IDs for distributed tracing across services.

3. **Schema Version**: Always include `schema_version` in metadata for backward compatibility.

4. **Idempotency**: Design consumers to handle duplicate events (at-least-once delivery).

5. **Logging**: All publish attempts are logged. Check logs for debugging.

6. **Retry Logic**: Built-in retry with exponential backoff handles transient failures.

## Phase V Compliance

This service follows Phase V constitution:
- ✅ Dapr-first design (uses Dapr Pub/Sub abstraction)
- ✅ Zero modifications to Phase III/IV business logic
- ✅ Additive service only
- ✅ Follows event schema from data-model.md
- ✅ Includes correlation_id for tracing
- ✅ Comprehensive logging and error handling
- ✅ Async-compatible with FastAPI
