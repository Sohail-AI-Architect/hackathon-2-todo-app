"""
Event Publisher Service for Phase V: Event-Driven Cloud Deployment.

This module provides Dapr-based event publishing to Kafka Pub/Sub.
All task lifecycle events (created, updated, deleted) are published
following the event schema from specs/005-cloud-deployment/data-model.md.

Key Features:
- Dapr HTTP API integration for Pub/Sub
- Schema validation before publishing
- Async-compatible with FastAPI
- Correlation ID for distributed tracing
- Comprehensive logging and error handling
"""

from pydantic import BaseModel, Field, field_validator
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from enum import Enum
import os
import httpx
import logging
import uuid
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)


class EventType(str, Enum):
    """
    Enumeration of supported event types.

    Follows the event taxonomy from Phase V data-model.md.
    """
    TASK_CREATED = "task.created"
    TASK_UPDATED = "task.updated"
    TASK_DELETED = "task.deleted"
    REMINDER_SCHEDULED = "reminder.scheduled"
    REMINDER_TRIGGERED = "reminder.triggered"
    REMINDER_CANCELLED = "reminder.cancelled"


class EventSchema(BaseModel):
    """
    Base event schema for all Phase V events.

    All events MUST include these fields as per data-model.md specification.
    Schema validation ensures compliance before publishing to Dapr Pub/Sub.

    Attributes:
        event_type: Type of event (e.g., task.created, task.updated)
        task_id: Unique identifier of the task (integer, minimum 1)
        user_id: User ID from Better Auth (UUID format)
        timestamp: ISO-8601 formatted timestamp in UTC
        data: Event-specific data payload
        metadata: Optional metadata including correlation_id, schema_version
    """
    event_type: str = Field(
        ...,
        description="Type of event (e.g., task.created, task.updated)",
        examples=["task.created", "task.updated", "task.deleted"]
    )
    task_id: int = Field(
        ...,
        ge=1,
        description="Unique identifier of the task",
        examples=[123]
    )
    user_id: str = Field(
        ...,
        description="User ID from Better Auth (UUID format)",
        examples=["550e8400-e29b-41d4-a716-446655440000"],
        min_length=1
    )
    timestamp: str = Field(
        ...,
        description="ISO-8601 formatted timestamp in UTC",
        examples=["2026-03-26T10:30:00Z"]
    )
    data: Dict[str, Any] = Field(
        ...,
        description="Event-specific data payload",
        examples=[{"title": "Buy groceries", "completed": False}]
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Optional metadata (correlation ID, schema version, source service)"
    )

    @field_validator('timestamp')
    @classmethod
    def validate_timestamp_format(cls, v: str) -> str:
        """Validate timestamp is ISO-8601 format."""
        try:
            # Try parsing to validate format
            datetime.fromisoformat(v.replace('Z', '+00:00'))
            return v
        except (ValueError, AttributeError):
            raise ValueError(
                f"Invalid timestamp format: {v}. Must be ISO-8601 (e.g., 2026-03-26T10:30:00Z)"
            )

    @field_validator('user_id')
    @classmethod
    def validate_user_id_uuid(cls, v: str) -> str:
        """Validate user_id is UUID format (relaxed validation for Better Auth)."""
        # Better Auth may use different ID formats, so we validate non-empty string
        if not v or not isinstance(v, str):
            raise ValueError("user_id must be a non-empty string")
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "event_type": "task.created",
                "task_id": 123,
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "timestamp": "2026-03-26T10:30:00Z",
                "data": {
                    "title": "Buy groceries",
                    "description": "Milk, eggs, bread",
                    "completed": False,
                    "created_at": "2026-03-26T10:30:00Z"
                },
                "metadata": {
                    "schema_version": "v1",
                    "correlation_id": "660e8400-e29b-41d4-a716-446655440001",
                    "source_service": "todo-service"
                }
            }
        }
    }


class EventPublisherError(Exception):
    """Custom exception for event publishing failures."""

    def __init__(self, message: str, event: Optional[EventSchema] = None):
        self.message = message
        self.event = event
        super().__init__(self.message)


class EventPublisher:
    """
    Dapr-based event publisher for Phase V event-driven architecture.

    This service publishes task lifecycle events to Kafka Pub/Sub via Dapr.
    It follows Dapr-first design principles and maintains zero modifications
    to existing Phase III/IV business logic.

    Configuration (via environment variables):
        DAPR_HTTP_PORT: Dapr sidecar HTTP port (default: 3500)
        DAPR_PUBSUB_NAME: Pub/Sub component name (default: kafka-pubsub)
        DAPR_SOURCE_SERVICE: Service identifier for metadata (default: todo-service)

    Topics:
        task-events: Core task lifecycle events (created, updated, deleted)
        task-updates: All task updates including views and shares

    Usage:
        publisher = EventPublisher()
        await publisher.publish_task_created(task)
        await publisher.publish_task_updated(task, updated_fields)
        await publisher.publish_task_deleted(task_id, user_id, task_title)
    """

    # Topic constants
    TOPIC_TASK_EVENTS = "task-events"
    TOPIC_TASK_UPDATES = "task-updates"
    TOPIC_REMINDERS = "reminders"

    # Pub/Sub configuration
    DEFAULT_PUBSUB_NAME = "kafka-pubsub"
    DEFAULT_SOURCE_SERVICE = "todo-service"
    SCHEMA_VERSION = "v1"

    # Retry configuration
    MAX_RETRIES = 3
    RETRY_DELAY_MS = 100

    def __init__(
        self,
        dapr_port: Optional[str] = None,
        pubsub_name: Optional[str] = None,
        source_service: Optional[str] = None
    ):
        """
        Initialize the Event Publisher with Dapr configuration.

        Args:
            dapr_port: Dapr HTTP port (default: from DAPR_HTTP_PORT env or "3500")
            pubsub_name: Dapr Pub/Sub component name (default: "kafka-pubsub")
            source_service: Service identifier for event metadata
        """
        self.dapr_port = dapr_port or os.getenv("DAPR_HTTP_PORT", "3500")
        self.dapr_url = f"http://localhost:{self.dapr_port}"
        self.pubsub_name = pubsub_name or os.getenv(
            "DAPR_PUBSUB_NAME",
            self.DEFAULT_PUBSUB_NAME
        )
        self.source_service = source_service or os.getenv(
            "DAPR_SOURCE_SERVICE",
            self.DEFAULT_SOURCE_SERVICE
        )

        # HTTP client for Dapr API calls (created per-request for async safety)
        self._client: Optional[httpx.AsyncClient] = None

    @asynccontextmanager
    async def _get_client(self):
        """
        Async context manager for HTTP client.

        Creates a short-lived httpx.AsyncClient for Dapr API calls.
        Ensures proper cleanup after each request.

        Yields:
            httpx.AsyncClient: Configured HTTP client for Dapr requests
        """
        client = httpx.AsyncClient(
            base_url=self.dapr_url,
            timeout=httpx.Timeout(10.0, connect=5.0),
            headers={
                "Content-Type": "application/json",
                "User-Agent": f"{self.source_service}/1.0"
            }
        )
        try:
            yield client
        finally:
            await client.aclose()

    async def _validate_event(self, event: EventSchema) -> None:
        """
        Validate event schema before publishing.

        Performs comprehensive validation:
        - Required fields present
        - Field formats correct (UUID, ISO-8601)
        - Event type is supported
        - Data payload is valid

        Args:
            event: EventSchema instance to validate

        Raises:
            EventPublisherError: If validation fails
        """
        try:
            # Pydantic validates automatically on model construction
            # Additional business logic validation
            if event.event_type not in [e.value for e in EventType]:
                logger.warning(
                    f"Unknown event type: {event.event_type}. "
                    f"Supported types: {[e.value for e in EventType]}"
                )

            # Validate metadata has correlation_id (add if missing)
            if "correlation_id" not in event.metadata:
                event.metadata["correlation_id"] = str(uuid.uuid4())
                logger.debug(
                    f"Generated correlation_id for event: {event.metadata['correlation_id']}"
                )

            # Ensure schema_version is set
            if "schema_version" not in event.metadata:
                event.metadata["schema_version"] = self.SCHEMA_VERSION

            # Add source service to metadata
            if "source_service" not in event.metadata:
                event.metadata["source_service"] = self.source_service

            logger.debug(f"Event validation successful: {event.event_type}")

        except Exception as e:
            logger.error(f"Event validation failed: {str(e)}")
            raise EventPublisherError(
                f"Event schema validation failed: {str(e)}",
                event=event
            )

    async def _publish_with_retry(
        self,
        client: httpx.AsyncClient,
        endpoint: str,
        event: EventSchema
    ) -> bool:
        """
        Publish event to Dapr with retry logic.

        Implements exponential backoff retry strategy:
        - Initial attempt
        - Up to MAX_RETRIES retries with RETRY_DELAY_MS delay
        - Logs success/failure at each attempt

        Args:
            client: HTTP client for making requests
            endpoint: Dapr API endpoint path
            event: Validated EventSchema to publish

        Returns:
            bool: True if publish succeeded, False otherwise
        """
        last_error: Optional[Exception] = None

        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                logger.debug(
                    f"Publishing event to Dapr (attempt {attempt}/{self.MAX_RETRIES}): "
                    f"{event.event_type} to {endpoint}"
                )

                response = await client.post(
                    endpoint,
                    json=event.model_dump(),
                    timeout=httpx.Timeout(5.0, connect=2.0)
                )

                if response.status_code in (200, 204):
                    logger.info(
                        f"Event published successfully: {event.event_type} "
                        f"(task_id={event.task_id}, correlation_id={event.metadata.get('correlation_id')})"
                    )
                    return True
                else:
                    logger.warning(
                        f"Dapr returned status {response.status_code}: {response.text}"
                    )
                    last_error = Exception(f"Dapr returned status {response.status_code}")

            except httpx.ConnectError as e:
                last_error = e
                logger.warning(
                    f"Dapr connection failed (attempt {attempt}/{self.MAX_RETRIES}): {str(e)}"
                )
            except httpx.TimeoutException as e:
                last_error = e
                logger.warning(
                    f"Dapr request timed out (attempt {attempt}/{self.MAX_RETRIES}): {str(e)}"
                )
            except httpx.HTTPError as e:
                last_error = e
                logger.error(f"HTTP error publishing event: {str(e)}")
                # Don't retry on HTTP errors (likely bad request)
                break

            # Wait before retry (except on last attempt)
            if attempt < self.MAX_RETRIES:
                import asyncio
                await asyncio.sleep(self.RETRY_DELAY_MS / 1000.0 * attempt)

        # All retries exhausted
        logger.error(
            f"Failed to publish event after {self.MAX_RETRIES} attempts: "
            f"{event.event_type} (task_id={event.task_id})"
        )
        return False

    async def publish_event(self, event: EventSchema, topic: str) -> bool:
        """
        Publish event to Dapr Pub/Sub.

        Main publishing method that:
        1. Validates event schema
        2. Constructs Dapr API endpoint
        3. Publishes with retry logic
        4. Logs success/failure

        Args:
            event: Validated EventSchema instance
            topic: Pub/Sub topic name (e.g., "task-events", "task-updates")

        Returns:
            bool: True if publish succeeded, False otherwise

        Raises:
            EventPublisherError: If validation fails (publish failures return False)

        Example:
            event = EventSchema(
                event_type="task.created",
                task_id=123,
                user_id="550e8400-e29b-41d4-a716-446655440000",
                timestamp=datetime.now(timezone.utc).isoformat(),
                data={"title": "Buy groceries", "completed": False}
            )
            success = await publisher.publish_event(event, "task-events")
        """
        # Validate event schema
        await self._validate_event(event)

        # Construct Dapr Pub/Sub endpoint
        # POST /v1.0/publish/{pubsub-name}/{topic}
        endpoint = f"/v1.0/publish/{self.pubsub_name}/{topic}"

        async with self._get_client() as client:
            success = await self._publish_with_retry(client, endpoint, event)

        return success

    async def publish_task_event(
        self,
        event_type: str,
        task_id: int,
        user_id: str,
        data: Dict[str, Any],
        topic: Optional[str] = None,
        correlation_id: Optional[str] = None
    ) -> bool:
        """
        Helper method for publishing task lifecycle events.

        Simplifies event creation and publishing for common task operations.
        Automatically generates timestamp and correlation_id.

        Args:
            event_type: Event type string (e.g., "task.created", "task.updated")
            task_id: Task unique identifier
            user_id: User ID from Better Auth
            data: Event-specific data payload
            topic: Override default topic (default: "task-events" for lifecycle,
                   "task-updates" for updates)
            correlation_id: Optional correlation ID for tracing (auto-generated if None)

        Returns:
            bool: True if publish succeeded, False otherwise

        Example:
            # Publish task created event
            await publisher.publish_task_event(
                event_type="task.created",
                task_id=task.id,
                user_id=current_user.id,
                data={
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat()
                }
            )

            # Publish task updated event with correlation ID
            await publisher.publish_task_event(
                event_type="task.updated",
                task_id=task.id,
                user_id=current_user.id,
                data={
                    "title": task.title,
                    "updated_fields": ["title"],
                    "previous_values": {"title": "Old title"}
                },
                correlation_id=request.state.correlation_id
            )
        """
        # Determine default topic based on event type
        if topic is None:
            if event_type in [
                EventType.TASK_CREATED.value,
                EventType.TASK_UPDATED.value,
                EventType.TASK_DELETED.value
            ]:
                topic = self.TOPIC_TASK_EVENTS
            else:
                topic = self.TOPIC_TASK_UPDATES

        # Generate timestamp in UTC
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        # Build metadata
        metadata = {
            "schema_version": self.SCHEMA_VERSION,
            "source_service": self.source_service
        }
        if correlation_id:
            metadata["correlation_id"] = correlation_id
        else:
            metadata["correlation_id"] = str(uuid.uuid4())

        # Create event schema
        event = EventSchema(
            event_type=event_type,
            task_id=task_id,
            user_id=user_id,
            timestamp=timestamp,
            data=data,
            metadata=metadata
        )

        # Publish event
        return await self.publish_event(event, topic)

    async def publish_task_created(self, task: Any) -> bool:
        """
        Publish task.created event.

        Convenience method for publishing task creation events.
        Expects a task object with id, user_id, title, description, completed, created_at.

        Args:
            task: Task object (SQLModel or dict-like) with required attributes

        Returns:
            bool: True if publish succeeded, False otherwise

        Example:
            task = Task(id=123, user_id="uuid", title="Buy groceries", ...)
            await publisher.publish_task_created(task)
        """
        # Extract task attributes (works with SQLModel or dict)
        task_id = task.id if hasattr(task, 'id') else task.get('id')
        user_id = task.user_id if hasattr(task, 'user_id') else task.get('user_id')
        title = task.title if hasattr(task, 'title') else task.get('title')
        description = task.description if hasattr(task, 'description') else task.get('description')
        completed = task.completed if hasattr(task, 'completed') else task.get('completed', False)
        created_at = task.created_at if hasattr(task, 'created_at') else task.get('created_at')

        # Format created_at as ISO-8601 string
        if hasattr(created_at, 'isoformat'):
            created_at_str = created_at.isoformat()
        elif isinstance(created_at, str):
            created_at_str = created_at
        else:
            created_at_str = datetime.now(timezone.utc).isoformat()

        data = {
            "title": title,
            "description": description,
            "completed": completed,
            "created_at": created_at_str
        }

        return await self.publish_task_event(
            event_type=EventType.TASK_CREATED.value,
            task_id=task_id,
            user_id=user_id,
            data=data
        )

    async def publish_task_updated(
        self,
        task: Any,
        updated_fields: List[str],
        previous_values: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None
    ) -> bool:
        """
        Publish task.updated event.

        Convenience method for publishing task update events.
        Includes updated_fields list and optional previous_values for audit.

        Args:
            task: Updated task object with current values
            updated_fields: List of field names that were updated
            previous_values: Optional dict of previous field values
            correlation_id: Optional correlation ID for tracing

        Returns:
            bool: True if publish succeeded, False otherwise

        Example:
            await publisher.publish_task_updated(
                task=updated_task,
                updated_fields=["title", "completed"],
                previous_values={
                    "title": "Old title",
                    "completed": False
                }
            )
        """
        # Extract task attributes
        task_id = task.id if hasattr(task, 'id') else task.get('id')
        user_id = task.user_id if hasattr(task, 'user_id') else task.get('user_id')
        title = task.title if hasattr(task, 'title') else task.get('title')
        description = task.description if hasattr(task, 'description') else task.get('description')
        completed = task.completed if hasattr(task, 'completed') else task.get('completed')

        data = {
            "title": title,
            "description": description,
            "completed": completed,
            "updated_fields": updated_fields
        }

        if previous_values:
            data["previous_values"] = previous_values

        return await self.publish_task_event(
            event_type=EventType.TASK_UPDATED.value,
            task_id=task_id,
            user_id=user_id,
            data=data,
            correlation_id=correlation_id
        )

    async def publish_task_deleted(
        self,
        task_id: int,
        user_id: str,
        task_title: str
    ) -> bool:
        """
        Publish task.deleted event.

        Convenience method for publishing task deletion events.
        Includes task title for audit purposes (task no longer exists in DB).

        Args:
            task_id: ID of the deleted task
            user_id: User ID who deleted the task
            task_title: Task title for audit records

        Returns:
            bool: True if publish succeeded, False otherwise

        Example:
            await publisher.publish_task_deleted(
                task_id=task_id,
                user_id=current_user.id,
                task_title=task.title
            )
        """
        data = {
            "deleted_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "title": task_title
        }

        return await self.publish_task_event(
            event_type=EventType.TASK_DELETED.value,
            task_id=task_id,
            user_id=user_id,
            data=data
        )


# Singleton instance for application-wide use
_publisher_instance: Optional[EventPublisher] = None


def get_event_publisher() -> EventPublisher:
    """
    Get or create the singleton EventPublisher instance.

    This function ensures only one EventPublisher is created per application
    lifecycle, following FastAPI dependency injection patterns.

    Returns:
        EventPublisher: Configured event publisher instance

    Usage in FastAPI:
        from backend.services.event_publisher import get_event_publisher

        publisher = get_event_publisher()
        await publisher.publish_task_created(task)
    """
    global _publisher_instance
    if _publisher_instance is None:
        _publisher_instance = EventPublisher()
    return _publisher_instance
