#!/usr/bin/env python3
"""
Reminder Service - Phase V: Event-Driven Cloud Deployment

Schedules and manages reminders using Dapr Jobs API.
Publishes events to: reminders topic
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any
import logging
import os
import httpx
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Reminder Service",
    description="Schedules and manages reminders using Dapr Jobs API",
    version="1.0.0"
)

# Configuration
DAPR_HTTP_PORT = os.getenv("DAPR_HTTP_PORT", "3500")
SERVICE_PORT = os.getenv("PORT", "8080")
DAPR_URL = f"http://localhost:{DAPR_HTTP_PORT}"


# Request/Response Models

class ReminderCreate(BaseModel):
    reminder_id: int
    user_id: str
    task_id: Optional[int] = None
    message: str
    scheduled_time: datetime
    recurrence_cron: Optional[str] = None


class ReminderCancel(BaseModel):
    reminder_id: int


class ReminderResponse(BaseModel):
    status: str
    reminder_id: int
    message: str


# Dapr Jobs Client

class DaprJobsClient:
    """Client for Dapr Jobs API"""
    
    def __init__(self):
        self.dapr_url = DAPR_URL
        self.jobs_component = "jobs"
    
    async def create_job(self, job_name: str, schedule: str, data: Dict[str, Any]) -> bool:
        """
        Create a Dapr Job
        
        Args:
            job_name: Unique job identifier
            schedule: ISO-8601 datetime or cron expression
            data: Job payload
        """
        try:
            job_payload = {
                "schedule": schedule,
                "data": data,
                "recurring": bool(data.get("recurrence_cron"))
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.dapr_url}/v1.0/jobs/{job_name}",
                    json=job_payload,
                    timeout=10.0
                )
                
                if response.status_code == 204:
                    logger.info(f"Dapr Job created: {job_name}")
                    return True
                else:
                    logger.error(f"Failed to create Dapr Job: {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error creating Dapr Job: {str(e)}")
            return False
    
    async def cancel_job(self, job_name: str) -> bool:
        """Cancel a Dapr Job"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.dapr_url}/v1.0/jobs/{job_name}",
                    timeout=10.0
                )
                
                if response.status_code == 204:
                    logger.info(f"Dapr Job cancelled: {job_name}")
                    return True
                else:
                    logger.error(f"Failed to cancel Dapr Job: {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error cancelling Dapr Job: {str(e)}")
            return False


# Initialize client
jobs_client = DaprJobsClient()


# Event Publisher

class EventPublisher:
    """Publish events to Kafka via Dapr Pub/Sub"""
    
    def __init__(self):
        self.dapr_url = DAPR_URL
        self.pubsub_name = "kafka-pubsub"
    
    async def publish_reminder_triggered(self, reminder_id: int, user_id: str, message: str, task_id: Optional[int] = None):
        """Publish reminder.triggered event"""
        event = {
            "event_type": "reminder.triggered",
            "task_id": task_id or 0,
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat(),
            "data": {
                "reminder_id": reminder_id,
                "message": message,
                "triggered_at": datetime.utcnow().isoformat()
            },
            "metadata": {
                "schema_version": "v1",
                "source_service": "reminder-service"
            }
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.dapr_url}/v1.0/publish/{self.pubsub_name}/reminders",
                    json=event,
                    timeout=10.0
                )
                
                if response.status_code == 204:
                    logger.info(f"Published reminder.triggered event for reminder {reminder_id}")
                    return True
                else:
                    logger.error(f"Failed to publish event: {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error publishing event: {str(e)}")
            return False


event_publisher = EventPublisher()


# API Endpoints

@app.post("/reminders")
async def schedule_reminder(reminder: ReminderCreate):
    """
    Schedule a reminder using Dapr Jobs API
    
    Creates a Dapr Job that triggers at the scheduled time
    """
    logger.info(f"Scheduling reminder {reminder.reminder_id} for {reminder.scheduled_time}")
    
    # Create job name
    job_name = f"reminder-{reminder.reminder_id}"
    
    # Determine schedule format
    if reminder.recurrence_cron:
        schedule = reminder.recurrence_cron
    else:
        schedule = reminder.scheduled_time.isoformat()
    
    # Prepare job data
    job_data = {
        "reminder_id": reminder.reminder_id,
        "user_id": reminder.user_id,
        "task_id": reminder.task_id,
        "message": reminder.message,
        "type": "task_reminder",
        "recurrence_cron": reminder.recurrence_cron
    }
    
    # Create Dapr Job
    success = await jobs_client.create_job(job_name, schedule, job_data)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to schedule reminder")
    
    return ReminderResponse(
        status="scheduled",
        reminder_id=reminder.reminder_id,
        message=f"Reminder scheduled for {reminder.scheduled_time}"
    )


@app.delete("/reminders/{reminder_id}")
async def cancel_reminder(reminder_id: int):
    """
    Cancel a scheduled reminder
    
    Cancels the Dapr Job associated with the reminder
    """
    logger.info(f"Cancelling reminder {reminder_id}")
    
    job_name = f"reminder-{reminder_id}"
    
    # Cancel Dapr Job
    success = await jobs_client.cancel_job(job_name)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to cancel reminder")
    
    return ReminderResponse(
        status="cancelled",
        reminder_id=reminder_id,
        message="Reminder cancelled"
    )


@app.post("/jobs/callback/{reminder_id}")
async def handle_job_trigger(reminder_id: int, background_tasks: BackgroundTasks):
    """
    Dapr Jobs callback endpoint
    
    Called by Dapr when a scheduled job triggers
    """
    logger.info(f"Reminder job triggered: {reminder_id}")
    
    # Publish reminder.triggered event
    # In a real implementation, you would fetch reminder details from database
    background_tasks.add_task(
        event_publisher.publish_reminder_triggered,
        reminder_id,
        "user-id-placeholder",  # Would fetch from DB
        f"Reminder {reminder_id}",
        None
    )
    
    return {"status": "processed"}


# Health Check Endpoints

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "reminder-service"}


@app.get("/ready")
async def readiness_check():
    """Readiness check endpoint"""
    return {"status": "ready", "service": "reminder-service"}


# Main Entry Point

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(SERVICE_PORT))
