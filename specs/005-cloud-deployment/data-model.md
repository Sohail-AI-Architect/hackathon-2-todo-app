# Data Model & Event Schemas - Phase V: Event-Driven Cloud Deployment

**Created**: 2026-03-26
**Feature**: 005-cloud-deployment
**Purpose**: Document event schemas, service data models, and data relationships for Phase V

---

## Overview

Phase V introduces event-driven architecture with strict schema governance. This document defines:
- Event schemas for all topics
- Service data models
- Database schema for audit logs
- State transitions and validation rules

**Key Principle**: All events MUST follow defined schemas. Schema evolution must be backward compatible.

---

## Event Schemas

### Base Event Schema (All Events)

All events share a common base structure:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "title": "Base Event Schema",
  "description": "Base schema for all events in Phase V",
  "required": ["event_type", "task_id", "user_id", "timestamp", "data"],
  "properties": {
    "event_type": {
      "type": "string",
      "description": "Type of event (e.g., task.created, task.updated)",
      "enum": [
        "task.created",
        "task.updated",
        "task.deleted",
        "reminder.scheduled",
        "reminder.triggered",
        "reminder.cancelled"
      ]
    },
    "task_id": {
      "type": "integer",
      "description": "Unique identifier of the task",
      "minimum": 1
    },
    "user_id": {
      "type": "string",
      "description": "User ID from Better Auth (UUID format)",
      "format": "uuid",
      "pattern": "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
    },
    "timestamp": {
      "type": "string",
      "description": "ISO-8601 formatted timestamp",
      "format": "date-time"
    },
    "data": {
      "type": "object",
      "description": "Event-specific data payload"
    },
    "metadata": {
      "type": "object",
      "description": "Optional metadata (schema version, correlation ID, etc.)",
      "properties": {
        "schema_version": {
          "type": "string",
          "default": "v1"
        },
        "correlation_id": {
          "type": "string",
          "format": "uuid"
        },
        "source_service": {
          "type": "string"
        }
      }
    }
  }
}
```

---

## Topic-Specific Event Schemas

### 1. task-events Topic

**Purpose**: Core task lifecycle events (create, update, delete)

#### Event: task.created

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "title": "Task Created Event",
  "allOf": [{ "$ref": "#/definitions/BaseEvent" }],
  "properties": {
    "event_type": {
      "const": "task.created"
    },
    "data": {
      "type": "object",
      "required": ["title", "completed"],
      "properties": {
        "title": {
          "type": "string",
          "minLength": 1,
          "maxLength": 200,
          "description": "Task title"
        },
        "description": {
          "type": "string",
          "maxLength": 1000,
          "description": "Optional task description"
        },
        "completed": {
          "type": "boolean",
          "default": false,
          "description": "Task completion status"
        },
        "created_at": {
          "type": "string",
          "format": "date-time",
          "description": "Task creation timestamp"
        }
      }
    }
  }
}
```

**Example**:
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

#### Event: task.updated

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "title": "Task Updated Event",
  "allOf": [{ "$ref": "#/definitions/BaseEvent" }],
  "properties": {
    "event_type": {
      "const": "task.updated"
    },
    "data": {
      "type": "object",
      "required": ["updated_fields"],
      "properties": {
        "title": {
          "type": "string",
          "minLength": 1,
          "maxLength": 200,
          "description": "New task title (if updated)"
        },
        "description": {
          "type": "string",
          "maxLength": 1000,
          "description": "New description (if updated)"
        },
        "completed": {
          "type": "boolean",
          "description": "New completion status (if updated)"
        },
        "updated_fields": {
          "type": "array",
          "items": {
            "type": "string",
            "enum": ["title", "description", "completed"]
          },
          "description": "List of fields that were updated"
        },
        "previous_values": {
          "type": "object",
          "description": "Previous values before update",
          "properties": {
            "title": { "type": "string" },
            "description": { "type": "string" },
            "completed": { "type": "boolean" }
          }
        }
      }
    }
  }
}
```

**Example**:
```json
{
  "event_type": "task.updated",
  "task_id": 123,
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2026-03-26T11:00:00Z",
  "data": {
    "title": "Buy groceries and cook",
    "completed": false,
    "updated_fields": ["title"],
    "previous_values": {
      "title": "Buy groceries"
    }
  }
}
```

#### Event: task.deleted

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "title": "Task Deleted Event",
  "allOf": [{ "$ref": "#/definitions/BaseEvent" }],
  "properties": {
    "event_type": {
      "const": "task.deleted"
    },
    "data": {
      "type": "object",
      "properties": {
        "deleted_at": {
          "type": "string",
          "format": "date-time",
          "description": "Task deletion timestamp"
        },
        "title": {
          "type": "string",
          "description": "Task title (for audit purposes)"
        }
      }
    }
  }
}
```

---

### 2. task-updates Topic

**Purpose**: Stream of all task updates for real-time updates and audit

**Schema**: Same as task-events, but includes ALL task updates (not just lifecycle events)

**Additional Events**:
- `task.viewed` - User viewed task
- `task.shared` - Task shared with another user (future feature)

---

### 3. reminders Topic

**Purpose**: Scheduled reminder events

#### Event: reminder.scheduled

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "title": "Reminder Scheduled Event",
  "properties": {
    "event_type": {
      "const": "reminder.scheduled"
    },
    "data": {
      "type": "object",
      "required": ["reminder_id", "scheduled_time"],
      "properties": {
        "reminder_id": {
          "type": "integer",
          "description": "Unique reminder identifier"
        },
        "scheduled_time": {
          "type": "string",
          "format": "date-time",
          "description": "When reminder should trigger"
        },
        "message": {
          "type": "string",
          "description": "Reminder message"
        },
        "recurrence": {
          "type": "object",
          "properties": {
            "cron": {
              "type": "string",
              "description": "Cron expression for recurring reminders"
            },
            "enabled": {
              "type": "boolean"
            }
          }
        }
      }
    }
  }
}
```

#### Event: reminder.triggered

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "title": "Reminder Triggered Event",
  "properties": {
    "event_type": {
      "const": "reminder.triggered"
    },
    "data": {
      "type": "object",
      "required": ["reminder_id", "triggered_at"],
      "properties": {
        "reminder_id": {
          "type": "integer"
        },
        "triggered_at": {
          "type": "string",
          "format": "date-time"
        },
        "message": {
          "type": "string"
        },
        "task_id": {
          "type": "integer",
          "description": "Associated task ID (if any)"
        }
      }
    }
  }
}
```

---

## Service Data Models

### 1. Todo Service Data Model

**Responsibilities**: Task CRUD, event publishing

**Data Entities**:
```python
class Task(SQLModel, table=True):
    __tablename__ = "tasks"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id")
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    user: "User" = Relationship(back_populates="tasks")
```

**Event Publisher**:
```python
class EventPublisher:
    async def publish_task_created(self, task: Task):
        event = {
            "event_type": "task.created",
            "task_id": task.id,
            "user_id": task.user_id,
            "timestamp": datetime.utcnow().isoformat(),
            "data": {
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat()
            }
        }
        await self._publish_to_dapr("task-events", event)
```

---

### 2. Notification Service Data Model

**Responsibilities**: Consume events, send notifications

**Data Entities**:
```python
class Notification(SQLModel, table=True):
    __tablename__ = "notifications"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id")
    event_type: str
    message: str
    channel: str = Field(default="log")  # log, api, websocket, email
    status: str = Field(default="pending")  # pending, sent, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    sent_at: Optional[datetime] = None
    retry_count: int = Field(default=0)
```

**Event Consumer**:
```python
class NotificationConsumer:
    @DaprSubscription(pubsub="kafka-pubsub", topic="task-events")
    async def handle_task_event(self, event: dict):
        notification = Notification(
            user_id=event["user_id"],
            event_type=event["event_type"],
            message=self._format_message(event),
            channel="log"  # Initial implementation
        )
        await self._send_notification(notification)
```

---

### 3. Reminder Service Data Model

**Responsibilities**: Schedule reminders via Dapr Jobs

**Data Entities**:
```python
class Reminder(SQLModel, table=True):
    __tablename__ = "reminders"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id")
    task_id: Optional[int] = Field(default=None, foreign_key="tasks.id")
    message: str
    scheduled_time: datetime
    recurrence_cron: Optional[str] = None
    status: str = Field(default="scheduled")  # scheduled, triggered, cancelled
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

**Dapr Jobs Integration**:
```python
class ReminderScheduler:
    async def schedule_reminder(self, reminder: Reminder):
        job_data = {
            "schedule": reminder.scheduled_time.isoformat(),
            "data": {
                "reminder_id": reminder.id,
                "user_id": reminder.user_id,
                "task_id": reminder.task_id,
                "message": reminder.message,
                "type": "task_reminder"
            }
        }
        await self._create_dapr_job(f"reminder-{reminder.id}", job_data)
```

---

### 4. Audit Service Data Model

**Responsibilities**: Log all events for compliance

**Data Entities**:
```python
class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_logs"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    event_type: str
    task_id: int
    user_id: str
    timestamp: datetime
    event_data: dict = Field(sa_column=Column(JSON))  # Full event payload
    received_at: datetime = Field(default_factory=datetime.utcnow)
    processed: bool = Field(default=False)
    
    # Indexes for fast querying
    __table_args__ = (
        Index('ix_audit_user_id', 'user_id'),
        Index('ix_audit_task_id', 'task_id'),
        Index('ix_audit_timestamp', 'timestamp'),
    )
```

**Event Consumer**:
```python
class AuditConsumer:
    @DaprSubscription(pubsub="kafka-pubsub", topic="task-events")
    @DaprSubscription(pubsub="kafka-pubsub", topic="task-updates")
    @DaprSubscription(pubsub="kafka-pubsub", topic="reminders")
    async def handle_all_events(self, event: dict):
        audit_log = AuditLog(
            event_type=event["event_type"],
            task_id=event["task_id"],
            user_id=event["user_id"],
            timestamp=event["timestamp"],
            event_data=event
        )
        await self._store_audit_log(audit_log)
```

---

## Database Schema (Audit Logs)

```sql
-- Audit logs table for Phase V
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(100) NOT NULL,
    task_id INTEGER NOT NULL,
    user_id VARCHAR(255) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    event_data JSONB NOT NULL,
    received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed BOOLEAN DEFAULT FALSE
);

-- Indexes for fast querying
CREATE INDEX ix_audit_user_id ON audit_logs(user_id);
CREATE INDEX ix_audit_task_id ON audit_logs(task_id);
CREATE INDEX ix_audit_timestamp ON audit_logs(timestamp);
CREATE INDEX ix_audit_event_type ON audit_logs(event_type);
```

---

## State Transitions

### Task Lifecycle

```
[Created] → [Updated]* → [Completed] → [Deleted]
     ↓           ↓            ↓           ↓
  publish    publish      publish     publish
task.created task.updated task.updated task.deleted
```

### Reminder Lifecycle

```
[Scheduled] → [Triggered] → [Notified]
     ↓             ↓
  create       publish
Dapr Job    reminder.triggered
```

---

## Validation Rules

### Event Validation

All events MUST:
1. Include all required fields (event_type, task_id, user_id, timestamp, data)
2. Have valid UUID format for user_id
3. Have ISO-8601 format for timestamp
4. Match event_type enum values
5. Include valid data payload for event type

### Schema Evolution

Rules for schema changes:
1. **Additive changes only** (new optional fields allowed)
2. **No breaking changes** (can't remove required fields)
3. **Version metadata** (include schema_version in metadata)
4. **Backward compatibility** (consumers must handle old schema versions)

---

## Quick Reference

### Event Types by Topic

| Topic | Event Types |
|-------|-------------|
| task-events | task.created, task.updated, task.deleted |
| task-updates | task.created, task.updated, task.deleted, task.viewed |
| reminders | reminder.scheduled, reminder.triggered, reminder.cancelled |

### Service Subscriptions

| Service | Subscribes To |
|---------|---------------|
| Notification Service | task-events, reminders |
| Audit Service | task-events, task-updates, reminders |
| WebSocket Service | task-events, task-updates |
| Reminder Service | (none - uses Dapr Jobs) |

---

**This data model supports Phase V event-driven architecture while maintaining backward compatibility with Phase III/IV.**
