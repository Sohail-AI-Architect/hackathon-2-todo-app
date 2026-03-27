#!/usr/bin/env python3
"""
Audit Service - Phase V: Event-Driven Cloud Deployment

Consumes all events and stores them in audit_logs table for compliance and traceability.
Subscribes to: task-events, task-updates, reminders topics
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict, Any
import logging
import os
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Audit Service",
    description="Consumes all events and stores audit logs for compliance",
    version="1.0.0"
)

# Configuration
SERVICE_PORT = os.getenv("PORT", "8080")


# Event Schema
class EventSchema(BaseModel):
    event_type: str
    task_id: int
    user_id: str
    timestamp: str
    data: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


# Audit Log Model
class AuditLog(BaseModel):
    id: Optional[int] = None
    event_type: str
    task_id: int
    user_id: str
    timestamp: str
    event_data: Dict[str, Any]
    received_at: datetime = Field(default_factory=datetime.utcnow)
    processed: bool = False


# Query Parameters
class AuditQuery(BaseModel):
    user_id: Optional[str] = None
    task_id: Optional[int] = None
    event_type: Optional[str] = None
    from_date: Optional[datetime] = None
    to_date: Optional[datetime] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


# In-Memory Store (Replace with database in production)
# In production, this would use Neon PostgreSQL via Dapr State Store
audit_logs_store: List[Dict[str, Any]] = []


# Dapr Subscription Routes

@app.post("/audit/task-events")
async def audit_task_event(event: EventSchema):
    """
    Audit task events from Dapr Pub/Sub
    
    Subscribes to: task-events topic
    """
    logger.info(f"Auditing task event: {event.event_type} for task {event.task_id}")
    
    # Create audit log entry
    audit_log = {
        "id": len(audit_logs_store) + 1,
        "event_type": event.event_type,
        "task_id": event.task_id,
        "user_id": event.user_id,
        "timestamp": event.timestamp,
        "event_data": event.dict(),
        "received_at": datetime.utcnow().isoformat(),
        "processed": True
    }
    
    # Store audit log
    audit_logs_store.append(audit_log)
    
    logger.info(f"Audit log created: {audit_log['id']}")
    
    return {"status": "success", "audit_id": audit_log["id"]}


@app.post("/audit/task-updates")
async def audit_task_update(event: EventSchema):
    """
    Audit task updates from Dapr Pub/Sub
    
    Subscribes to: task-updates topic
    """
    logger.info(f"Auditing task update for task {event.task_id}")
    
    # Create audit log entry
    audit_log = {
        "id": len(audit_logs_store) + 1,
        "event_type": event.event_type,
        "task_id": event.task_id,
        "user_id": event.user_id,
        "timestamp": event.timestamp,
        "event_data": event.dict(),
        "received_at": datetime.utcnow().isoformat(),
        "processed": True
    }
    
    # Store audit log
    audit_logs_store.append(audit_log)
    
    logger.info(f"Audit log created: {audit_log['id']}")
    
    return {"status": "success", "audit_id": audit_log["id"]}


@app.post("/audit/reminders")
async def audit_reminder_event(event: EventSchema):
    """
    Audit reminder events from Dapr Pub/Sub
    
    Subscribes to: reminders topic
    """
    logger.info(f"Auditing reminder event for user {event.user_id}")
    
    # Create audit log entry
    audit_log = {
        "id": len(audit_logs_store) + 1,
        "event_type": event.event_type,
        "task_id": event.task_id,
        "user_id": event.user_id,
        "timestamp": event.timestamp,
        "event_data": event.dict(),
        "received_at": datetime.utcnow().isoformat(),
        "processed": True
    }
    
    # Store audit log
    audit_logs_store.append(audit_log)
    
    logger.info(f"Audit log created: {audit_log['id']}")
    
    return {"status": "success", "audit_id": audit_log["id"]}


# Query API

@app.get("/audit-logs")
async def query_audit_logs(
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    task_id: Optional[int] = Query(None, description="Filter by task ID"),
    event_type: Optional[str] = Query(None, description="Filter by event type"),
    from_date: Optional[datetime] = Query(None, description="Filter from date"),
    to_date: Optional[datetime] = Query(None, description="Filter to date"),
    limit: int = Query(100, ge=1, le=1000, description="Limit results"),
    offset: int = Query(0, ge=0, description="Offset results")
):
    """
    Query audit logs with filtering
    
    Supports filtering by user_id, task_id, event_type, and date range
    """
    logger.info(f"Querying audit logs: user_id={user_id}, task_id={task_id}")
    
    # Filter audit logs
    filtered_logs = audit_logs_store
    
    if user_id:
        filtered_logs = [log for log in filtered_logs if log["user_id"] == user_id]
    
    if task_id:
        filtered_logs = [log for log in filtered_logs if log["task_id"] == task_id]
    
    if event_type:
        filtered_logs = [log for log in filtered_logs if log["event_type"] == event_type]
    
    if from_date:
        filtered_logs = [
            log for log in filtered_logs
            if datetime.fromisoformat(log["timestamp"]) >= from_date
        ]
    
    if to_date:
        filtered_logs = [
            log for log in filtered_logs
            if datetime.fromisoformat(log["timestamp"]) <= to_date
        ]
    
    # Apply pagination
    total = len(filtered_logs)
    paginated_logs = filtered_logs[offset:offset + limit]
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "audit_logs": paginated_logs
    }


@app.get("/audit-logs/{audit_id}")
async def get_audit_log(audit_id: int):
    """
    Get specific audit log by ID
    """
    for log in audit_logs_store:
        if log["id"] == audit_id:
            return log
    
    raise HTTPException(status_code=404, detail=f"Audit log {audit_id} not found")


# Health Check Endpoints

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "audit-service",
        "audit_logs_count": len(audit_logs_store)
    }


@app.get("/ready")
async def readiness_check():
    """Readiness check endpoint"""
    return {"status": "ready", "service": "audit-service"}


# Main Entry Point

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(SERVICE_PORT))
