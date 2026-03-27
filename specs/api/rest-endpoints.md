# REST API Endpoints Specification

**Feature**: 002-task-crud-auth
**Date**: 2026-03-22
**Base URL**: `http://localhost:8000/api`
**Authentication**: Bearer JWT (required on all endpoints)

---

## Overview

This document defines the REST API contract for the Phase II task management system. All endpoints require valid JWT authentication and enforce strict user isolation.

---

## Authentication

Every request MUST include the `Authorization` header:

```
Authorization: Bearer <jwt_token>
```

**Token Source**: Better Auth session (frontend attaches automatically via API client)

**Error Responses**:
- `401 Unauthorized` - Missing or invalid token
- `403 Forbidden` - Valid token but insufficient permissions (ownership violation)
- `404 Not Found` - Resource doesn't exist or belongs to different user

---

## Response Format

All responses use JSON format with consistent error structure:

**Success Response Example**:
```json
{
  "id": 1,
  "user_id": "abc123",
  "title": "My Task",
  "description": "Task details",
  "completed": false,
  "created_at": "2026-03-22T10:00:00Z",
  "updated_at": "2026-03-22T10:00:00Z"
}
```

**Error Response Example**:
```json
{
  "detail": "Error message describing what went wrong"
}
```

---

## Endpoints

### 1. Create Task

**Endpoint**: `POST /api/tasks`

**Description**: Create a new task owned by the authenticated user.

**Request Headers**:
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "title": "string (required, 1-200 chars)",
  "description": "string (optional, 0-1000 chars)"
}
```

**Success Response** (`201 Created`):
```json
{
  "id": 1,
  "user_id": "abc123",
  "title": "My Task",
  "description": "Task details",
  "completed": false,
  "created_at": "2026-03-22T10:00:00Z",
  "updated_at": "2026-03-22T10:00:00Z"
}
```

**Error Responses**:
- `400 Bad Request` - Invalid input (missing title, too long, etc.)
- `401 Unauthorized` - Missing or invalid token

---

### 2. List Tasks

**Endpoint**: `GET /api/tasks`

**Description**: Retrieve all tasks owned by the authenticated user.

**Request Headers**:
```
Authorization: Bearer <token>
```

**Query Parameters** (optional):
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| status | string | all | Filter by completion status: `all`, `pending`, `completed` |

**Success Response** (`200 OK`):
```json
[
  {
    "id": 1,
    "user_id": "abc123",
    "title": "My Task",
    "description": "Task details",
    "completed": false,
    "created_at": "2026-03-22T10:00:00Z",
    "updated_at": "2026-03-22T10:00:00Z"
  }
]
```

**Empty Response** (`200 OK`):
```json
[]
```

**Error Responses**:
- `401 Unauthorized` - Missing or invalid token

---

### 3. Get Single Task

**Endpoint**: `GET /api/tasks/{id}`

**Description**: Retrieve a specific task by ID (must be owned by authenticated user).

**Request Headers**:
```
Authorization: Bearer <token>
```

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| id | int | Task ID to retrieve |

**Success Response** (`200 OK`):
```json
{
  "id": 1,
  "user_id": "abc123",
  "title": "My Task",
  "description": "Task details",
  "completed": false,
  "created_at": "2026-03-22T10:00:00Z",
  "updated_at": "2026-03-22T10:00:00Z"
}
```

**Error Responses**:
- `401 Unauthorized` - Missing or invalid token
- `404 Not Found` - Task not found or belongs to different user

---

### 4. Update Task

**Endpoint**: `PUT /api/tasks/{id}`

**Description**: Update title and/or description of an existing task.

**Request Headers**:
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| id | int | Task ID to update |

**Request Body** (all fields optional):
```json
{
  "title": "string (1-200 chars)",
  "description": "string (0-1000 chars)"
}
```

**Success Response** (`200 OK`):
```json
{
  "id": 1,
  "user_id": "abc123",
  "title": "Updated Title",
  "description": "Updated description",
  "completed": false,
  "created_at": "2026-03-22T10:00:00Z",
  "updated_at": "2026-03-22T11:00:00Z"
}
```

**Error Responses**:
- `400 Bad Request` - Invalid input (e.g., empty title)
- `401 Unauthorized` - Missing or invalid token
- `403 Forbidden` - Task belongs to different user
- `404 Not Found` - Task not found

---

### 5. Delete Task

**Endpoint**: `DELETE /api/tasks/{id}`

**Description**: Permanently delete a task (must be owned by authenticated user).

**Request Headers**:
```
Authorization: Bearer <token>
```

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| id | int | Task ID to delete |

**Success Response** (`204 No Content`):
```
(Empty body)
```

**Error Responses**:
- `401 Unauthorized` - Missing or invalid token
- `403 Forbidden` - Task belongs to different user
- `404 Not Found` - Task not found

---

### 6. Toggle Task Completion

**Endpoint**: `PATCH /api/tasks/{id}/complete`

**Description**: Toggle the completed status of a task (false ↔ true).

**Request Headers**:
```
Authorization: Bearer <token>
```

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| id | int | Task ID to toggle |

**Success Response** (`200 OK`):
```json
{
  "id": 1,
  "user_id": "abc123",
  "title": "My Task",
  "description": "Task details",
  "completed": true,
  "created_at": "2026-03-22T10:00:00Z",
  "updated_at": "2026-03-22T12:00:00Z"
}
```

**Error Responses**:
- `401 Unauthorized` - Missing or invalid token
- `403 Forbidden` - Task belongs to different user
- `404 Not Found` - Task not found

---

## Security Requirements

1. **JWT Verification**: Every endpoint MUST verify the JWT token before processing
2. **User Isolation**: All queries MUST filter by `user_id` extracted from the JWT token
3. **Ownership Enforcement**: Direct ID lookups MUST include `user_id` in the WHERE clause
4. **Error Consistency**: Return `404 Not Found` instead of `403 Forbidden` for cross-user access (to avoid information leakage)

---

## Testing Guidelines

### Manual Testing with curl

1. **Get JWT Token** (via frontend login or Better Auth directly)
2. **Test each endpoint** with valid and invalid tokens
3. **Test user isolation** by creating tasks as User A, then trying to access as User B

### Example curl Commands

```bash
# Create task
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy groceries", "description": "Milk, eggs, bread"}'

# List all tasks
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN"

# Get pending tasks only
curl -X GET "http://localhost:8000/api/tasks?status=pending" \
  -H "Authorization: Bearer $TOKEN"

# Update task
curl -X PUT http://localhost:8000/api/tasks/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated task title"}'

# Toggle complete
curl -X PATCH http://localhost:8000/api/tasks/1/complete \
  -H "Authorization: Bearer $TOKEN"

# Delete task
curl -X DELETE http://localhost:8000/api/tasks/1 \
  -H "Authorization: Bearer $TOKEN"
```

---

## References

- Source Contract: `specs/002-task-crud-auth/contracts/rest-api.yaml`
- Feature Spec: `specs/features/task-crud.md`
- Data Model: `specs/database/schema.md`
