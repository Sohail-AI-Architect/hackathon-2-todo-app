"""
Backend services for Phase V: Event-Driven Cloud Deployment.

This package contains service modules for event-driven architecture:
- event_publisher: Dapr-based event publishing to Kafka Pub/Sub
"""

from backend.services.event_publisher import (
    EventPublisher,
    EventSchema,
    EventType,
    EventPublisherError,
    get_event_publisher
)

__all__ = [
    "EventPublisher",
    "EventSchema",
    "EventType",
    "EventPublisherError",
    "get_event_publisher"
]
