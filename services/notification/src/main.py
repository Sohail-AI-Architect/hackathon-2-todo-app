#!/usr/bin/env python3
"""
Notification Service - Phase V: Event-Driven Cloud Deployment

Consumes events from Kafka via Dapr Pub/Sub and sends notifications to users.
Subscribes to: task-events, reminders topics
"""

from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any
import logging
import os
import httpx

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Notification Service",
    description="Consumes events and sends notifications to users",
    version="1.0.0"
)

# Configuration
DAPR_HTTP_PORT = os.getenv("DAPR_HTTP_PORT", "3500")
SERVICE_PORT = os.getenv("PORT", "8080")


# Event Schema
class EventSchema(BaseModel):
    event_type: str
    task_id: int
    user_id: str
    timestamp: str
    data: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


# Notification Model
class Notification(BaseModel):
    user_id: str
    event_type: str
    message: str
    channel: str = "log"  # log, api, websocket
    status: str = "pending"  # pending, sent, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    sent_at: Optional[datetime] = None
    retry_count: int = 0


class NotificationService:
    """Service for sending notifications via multiple channels"""
    
    def __init__(self):
        self.dapr_url = f"http://localhost:{DAPR_HTTP_PORT}"
    
    async def send_notification(self, notification: Notification) -> bool:
        """Send notification via configured channel"""
        try:
            if notification.channel == "log":
                await self._send_log(notification)
            elif notification.channel == "api":
                await self._send_api(notification)
            elif notification.channel == "websocket":
                await self._send_websocket(notification)
            else:
                logger.warning(f"Unknown channel: {notification.channel}")
                return False
            
            notification.status = "sent"
            notification.sent_at = datetime.utcnow()
            logger.info(f"Notification sent: {notification.user_id} - {notification.event_type}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send notification: {str(e)}")
            notification.status = "failed"
            notification.retry_count += 1
            return False
    
    async def _send_log(self, notification: Notification):
        """Send notification as log message (initial implementation)"""
        logger.info(
            f"NOTIFICATION [LOG] | User: {notification.user_id} | "
            f"Event: {notification.event_type} | Message: {notification.message}"
        )
    
    async def _send_api(self, notification: Notification):
        """Send notification via API call (future implementation)"""
        # TODO: Implement API notification delivery
        logger.info(f"NOTIFICATION [API] | User: {notification.user_id}")
    
    async def _send_websocket(self, notification: Notification):
        """Send notification via WebSocket (future implementation)"""
        # TODO: Implement WebSocket notification delivery
        logger.info(f"NOTIFICATION [WEBSOCKET] | User: {notification.user_id}")


# Initialize service
notification_service = NotificationService()


# Dapr Subscription Routes

@app.post("/notify")
async def handle_task_notification(event: EventSchema):
    """
    Handle task event notifications from Dapr Pub/Sub
    
    Subscribes to: task-events topic
    """
    logger.info(f"Received task event: {event.event_type} for user {event.user_id}")
    
    # Format notification message based on event type
    message = format_task_message(event)
    
    # Create notification
    notification = Notification(
        user_id=event.user_id,
        event_type=event.event_type,
        message=message,
        channel="log"  # Initial implementation
    )
    
    # Send notification
    await notification_service.send_notification(notification)
    
    return {"status": "success"}


@app.post("/reminders")
async def handle_reminder_notification(event: EventSchema):
    """
    Handle reminder notifications from Dapr Pub/Sub
    
    Subscribes to: reminders topic
    """
    logger.info(f"Received reminder event for user {event.user_id}")
    
    # Format reminder message
    message = f"Reminder: {event.data.get('message', 'Task reminder')}"
    
    # Create notification
    notification = Notification(
        user_id=event.user_id,
        event_type="reminder.triggered",
        message=message,
        channel="log"
    )
    
    # Send notification
    await notification_service.send_notification(notification)
    
    return {"status": "success"}


# Helper Functions

def format_task_message(event: EventSchema) -> str:
    """Format notification message based on event type"""
    event_type = event.event_type
    task_title = event.data.get("title", "Task")
    
    if event_type == "task.created":
        return f"Task created: {task_title}"
    elif event_type == "task.updated":
        updated_fields = event.data.get("updated_fields", [])
        return f"Task updated: {task_title} ({', '.join(updated_fields)})"
    elif event_type == "task.deleted":
        return f"Task deleted: {task_title}"
    elif event_type == "task.completed":
        return f"Task completed: {task_title}"
    else:
        return f"Task event: {event_type} - {task_title}"


# Health Check Endpoints

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "notification-service"}


@app.get("/ready")
async def readiness_check():
    """Readiness check endpoint"""
    return {"status": "ready", "service": "notification-service"}


# Main Entry Point

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(SERVICE_PORT))
