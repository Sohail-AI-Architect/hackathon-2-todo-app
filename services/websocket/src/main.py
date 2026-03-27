#!/usr/bin/env python3
"""
WebSocket Service - Phase V: Event-Driven Cloud Deployment

Provides real-time updates to connected clients via WebSocket.
Subscribes to: task-updates, task-events topics via Dapr Pub/Sub
Broadcasts events to connected users in real-time.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Dict, List, Set, Any, Optional
import logging
import os
import json
import jwt
from jwt import PyJWTError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="WebSocket Service",
    description="Real-time updates via WebSocket for Phase V event-driven architecture",
    version="1.0.0"
)

# Configuration
DAPR_HTTP_PORT = os.getenv("DAPR_HTTP_PORT", "3500")
SERVICE_PORT = os.getenv("PORT", "8080")
JWT_SECRET = os.getenv("BETTER_AUTH_SECRET", "dev-secret-change-in-production")
JWT_ALGORITHM = "HS256"

# Security
security = HTTPBearer(auto_error=False)


# ============ Connection Manager ============

class ConnectionManager:
    """
    Manages active WebSocket connections.
    Maps user_id to their active WebSocket connections.
    Supports multiple connections per user (multiple tabs/devices).
    """
    
    def __init__(self):
        # user_id -> Set of WebSocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # connection_id -> (user_id, WebSocket)
        self.connection_map: Dict[int, tuple] = {}
        self._next_connection_id = 0
    
    async def connect(self, websocket: WebSocket, user_id: str) -> int:
        """
        Accept WebSocket connection and register for user
        Returns connection_id for tracking
        """
        await websocket.accept()
        
        connection_id = self._next_connection_id
        self._next_connection_id += 1
        
        # Add to user's connections
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        
        self.active_connections[user_id].add(websocket)
        self.connection_map[connection_id] = (user_id, websocket)
        
        logger.info(f"WebSocket connected: user={user_id}, connection_id={connection_id}")
        logger.info(f"Total connections for user {user_id}: {len(self.active_connections[user_id])}")
        
        return connection_id
    
    def disconnect(self, connection_id: int):
        """Remove WebSocket connection"""
        if connection_id not in self.connection_map:
            return
        
        user_id, websocket = self.connection_map[connection_id]
        
        # Remove from user's connections
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            
            # Clean up empty user entry
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        
        # Remove from connection map
        del self.connection_map[connection_id]
        
        logger.info(f"WebSocket disconnected: user={user_id}, connection_id={connection_id}")
        logger.info(f"Remaining connections for user {user_id}: {len(self.active_connections.get(user_id, set()))}")
    
    async def broadcast_to_user(self, user_id: str, message: dict):
        """
        Broadcast message to all active connections for a user
        """
        if user_id not in self.active_connections:
            logger.debug(f"No active connections for user {user_id}")
            return
        
        message_text = json.dumps(message)
        
        # Send to all connections for this user
        disconnected = set()
        for websocket in self.active_connections[user_id]:
            try:
                await websocket.send_text(message_text)
            except Exception as e:
                logger.error(f"Error sending to user {user_id}: {str(e)}")
                disconnected.add(websocket)
        
        # Clean up disconnected sockets
        for websocket in disconnected:
            # Find and remove the disconnected connection
            for conn_id, (uid, ws) in list(self.connection_map.items()):
                if ws == websocket:
                    self.disconnect(conn_id)
                    break
    
    async def broadcast_event(self, event: dict):
        """
        Broadcast event to relevant users based on event data
        """
        user_id = event.get("user_id")
        if not user_id:
            logger.warning("Event missing user_id, cannot broadcast")
            return
        
        await self.broadcast_to_user(user_id, event)
    
    def get_stats(self) -> dict:
        """Get connection statistics"""
        return {
            "total_connections": len(self.connection_map),
            "unique_users": len(self.active_connections),
            "connections_by_user": {
                user_id: len(connections)
                for user_id, connections in self.active_connections.items()
            }
        }


# Global connection manager
manager = ConnectionManager()


# ============ Event Schema ============

class WebSocketEvent(BaseModel):
    """Event schema for WebSocket messages"""
    event_type: str
    task_id: int
    user_id: str
    timestamp: str
    data: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)
    
    class Config:
        schema_extra = {
            "example": {
                "event_type": "task.created",
                "task_id": 123,
                "user_id": "user-uuid",
                "timestamp": "2026-03-26T10:30:00Z",
                "data": {
                    "title": "Buy groceries",
                    "completed": False
                },
                "metadata": {
                    "schema_version": "v1",
                    "source_service": "todo-service"
                }
            }
        }


# ============ Authentication ============

async def verify_websocket_jwt(websocket: WebSocket) -> Optional[str]:
    """
    Verify JWT token from WebSocket query parameters
    Returns user_id if valid, None otherwise
    """
    try:
        # Get token from query params
        token = websocket.query_params.get("token")
        if not token:
            logger.warning("No token provided in WebSocket connection")
            return None
        
        # Decode JWT
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
            options={"verify_exp": True}
        )
        
        # Extract user_id
        user_id = payload.get("sub") or payload.get("user_id")
        if not user_id:
            logger.warning("No user_id in JWT token")
            return None
        
        return user_id
        
    except jwt.ExpiredSignatureError:
        logger.warning("JWT token expired")
        return None
    except PyJWTError as e:
        logger.warning(f"JWT verification failed: {str(e)}")
        return None


# ============ WebSocket Endpoint ============

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates
    
    Connection URL: ws://host:port/ws?token=<JWT_TOKEN>
    
    Once connected, client will receive real-time events for:
    - task.created
    - task.updated
    - task.deleted
    - task.completed
    - reminder.triggered
    """
    
    # Verify authentication
    user_id = await verify_websocket_jwt(websocket)
    if not user_id:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    
    # Connect and register
    connection_id = await manager.connect(websocket, user_id)
    
    # Send welcome message
    await websocket.send_json({
        "type": "connected",
        "connection_id": connection_id,
        "user_id": user_id,
        "message": "WebSocket connection established"
    })
    
    try:
        # Keep connection alive and handle client messages
        while True:
            # Receive messages from client (ping/pong, acks, etc.)
            data = await websocket.receive_text()
            
            # Handle client messages
            try:
                message = json.loads(data)
                msg_type = message.get("type")
                
                if msg_type == "ping":
                    await websocket.send_json({"type": "pong", "timestamp": datetime.utcnow().isoformat()})
                elif msg_type == "ack":
                    # Acknowledge receipt of event
                    logger.debug(f"Received ack for event: {message.get('event_id')}")
                else:
                    logger.debug(f"Unknown message type: {msg_type}")
                    
            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON from client: {data}")
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected normally: user={user_id}, connection_id={connection_id}")
    except Exception as e:
        logger.error(f"WebSocket error: user={user_id}, connection_id={connection_id}, error={str(e)}")
    finally:
        # Clean up connection
        manager.disconnect(connection_id)


# ============ Dapr Subscription Routes ============

@app.post("/events/task-updates")
async def handle_task_updates(event: WebSocketEvent):
    """
    Handle task update events from Dapr Pub/Sub
    
    Subscribes to: task-updates topic
    Broadcasts to all connected clients for the user
    """
    logger.info(f"Received task update event: {event.event_type} for user {event.user_id}")
    
    # Format message for WebSocket
    message = {
        "type": "event",
        "event_id": f"{event.event_type}-{event.task_id}-{event.timestamp}",
        "event_type": event.event_type,
        "task_id": event.task_id,
        "user_id": event.user_id,
        "timestamp": event.timestamp,
        "data": event.data,
        "metadata": event.metadata,
        "received_at": datetime.utcnow().isoformat()
    }
    
    # Broadcast to user's connected clients
    await manager.broadcast_event(message)
    
    logger.info(f"Broadcasted event to user {event.user_id}")
    
    return {"status": "success", "broadcasted_to": len(manager.active_connections.get(event.user_id, set()))}


@app.post("/events/task-events")
async def handle_task_events(event: WebSocketEvent):
    """
    Handle task lifecycle events from Dapr Pub/Sub
    
    Subscribes to: task-events topic
    Broadcasts to all connected clients for the user
    """
    logger.info(f"Received task event: {event.event_type} for user {event.user_id}")
    
    # Format message for WebSocket
    message = {
        "type": "event",
        "event_id": f"{event.event_type}-{event.task_id}-{event.timestamp}",
        "event_type": event.event_type,
        "task_id": event.task_id,
        "user_id": event.user_id,
        "timestamp": event.timestamp,
        "data": event.data,
        "metadata": event.metadata,
        "received_at": datetime.utcnow().isoformat()
    }
    
    # Broadcast to user's connected clients
    await manager.broadcast_event(message)
    
    logger.info(f"Broadcasted event to user {event.user_id}")
    
    return {"status": "success", "broadcasted_to": len(manager.active_connections.get(event.user_id, set()))}


# ============ Management Endpoints ============

@app.get("/connections")
async def get_connections():
    """Get WebSocket connection statistics"""
    return manager.get_stats()


@app.get("/connections/{user_id}")
async def get_user_connections(user_id: str):
    """Get connection count for specific user"""
    count = len(manager.active_connections.get(user_id, set()))
    return {
        "user_id": user_id,
        "active_connections": count
    }


# ============ Health Check Endpoints ============

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    stats = manager.get_stats()
    return {
        "status": "healthy",
        "service": "websocket-service",
        "connections": stats["total_connections"],
        "unique_users": stats["unique_users"]
    }


@app.get("/ready")
async def readiness_check():
    """Readiness check endpoint"""
    return {"status": "ready", "service": "websocket-service"}


# ============ Main Entry Point ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(SERVICE_PORT),
        ws_ping_interval=30,
        ws_ping_timeout=10
    )
