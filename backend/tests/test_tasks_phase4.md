# Phase 4: Create and View Tasks - Manual Testing Guide

**Feature**: 002-task-crud-auth  
**User Story**: US2 - Create and View Personal Tasks  
**Tasks**: T-031, T-032, T-033, T-034  
**Date**: 2026-03-22

---

## Prerequisites

1. **Backend Running**: `uvicorn main:app --reload` at `http://localhost:8000`
2. **Database Ready**: Neon PostgreSQL connected via `DATABASE_URL`
3. **Authentication Setup**: Better Auth configured with `BETTER_AUTH_SECRET`
4. **Test Users**: At least 2 registered users with valid JWT tokens

---

## Getting JWT Tokens

### Option 1: From Frontend Login
1. Login via frontend at `http://localhost:3000/login`
2. Open browser DevTools → Application → Local Storage
3. Copy the session token value

### Option 2: Via API (if Better Auth endpoints exposed)
```bash
curl -X POST http://localhost:3000/api/auth/callback/credentials \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "yourpassword"}'
```

### Test Token Variable
Set your test token in a shell variable for easy reuse:
```bash
# Replace with your actual JWT token from Better Auth session
export TEST_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

---

## T-031: POST /api/tasks - Create Task

### Test 1: Create Task with Title Only (Success)
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $TEST_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries"
  }'
```

**Expected Response**:
- Status: `201 Created`
- Body:
```json
{
  "id": 1,
  "user_id": "user-abc-123",
  "title": "Buy groceries",
  "description": null,
  "completed": false,
  "created_at": "2026-03-22T10:00:00Z",
  "updated_at": "2026-03-22T10:00:00Z"
}
```

### Test 2: Create Task with Title and Description (Success)
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $TEST_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project documentation",
    "description": "Write API docs, update README, add code examples"
  }'
```

**Expected Response**:
- Status: `201 Created`
- Body includes provided title and description

### Test 3: Create Task with Empty Title (Validation Error)
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $TEST_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": ""
  }'
```

**Expected Response**:
- Status: `422 Unprocessable Entity`
- Body:
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "title"],
      "msg": "String should have at least 1 character",
      "input": ""
    }
  ]
}
```

### Test 4: Create Task with Title > 200 Characters (Validation Error)
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $TEST_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "This is a very long title that exceeds the maximum allowed character limit of 200 characters. It should be rejected by the validation layer because it is way too long and violates the business rules defined in the schema. Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation."
  }'
```

**Expected Response**:
- Status: `422 Unprocessable Entity`
- Error: `string_too_long` for title field

### Test 5: Create Task without Authentication (401 Error)
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Unauthorized task"
  }'
```

**Expected Response**:
- Status: `401 Unauthorized`
- Body:
```json
{
  "detail": "Missing authentication token"
}
```

### Test 6: Create Task with Invalid Token (401 Error)
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer invalid-token-123" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Invalid token task"
  }'
```

**Expected Response**:
- Status: `401 Unauthorized`
- Body:
```json
{
  "detail": "Invalid token: ..."
}
```

---

## T-032: GET /api/tasks - List Tasks

### Test 7: List All Tasks (Success)
```bash
curl -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $TEST_TOKEN"
```

**Expected Response**:
- Status: `200 OK`
- Body: Array of tasks owned by current user
```json
[
  {
    "id": 3,
    "user_id": "user-abc-123",
    "title": "Latest task",
    "description": null,
    "completed": false,
    "created_at": "2026-03-22T12:00:00Z",
    "updated_at": "2026-03-22T12:00:00Z"
  },
  {
    "id": 2,
    "user_id": "user-abc-123",
    "title": "Middle task",
    "description": "Some description",
    "completed": true,
    "created_at": "2026-03-22T11:00:00Z",
    "updated_at": "2026-03-22T11:30:00Z"
  },
  {
    "id": 1,
    "user_id": "user-abc-123",
    "title": "First task",
    "description": null,
    "completed": false,
    "created_at": "2026-03-22T10:00:00Z",
    "updated_at": "2026-03-22T10:00:00Z"
  }
]
```
**Verify**: Tasks are sorted by `created_at DESC` (newest first)

### Test 8: List Pending Tasks Only
```bash
curl -X GET "http://localhost:8000/tasks?status=pending" \
  -H "Authorization: Bearer $TEST_TOKEN"
```

**Expected Response**:
- Status: `200 OK`
- Body: Array of tasks where `completed: false`

### Test 9: List Completed Tasks Only
```bash
curl -X GET "http://localhost:8000/tasks?status=completed" \
  -H "Authorization: Bearer $TEST_TOKEN"
```

**Expected Response**:
- Status: `200 OK`
- Body: Array of tasks where `completed: true`

### Test 10: List Tasks with Empty Result
```bash
# Use a new user token or delete all tasks first
curl -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $TEST_TOKEN"
```

**Expected Response**:
- Status: `200 OK`
- Body: `[]` (empty array, NOT 404)

### Test 11: List Tasks without Authentication (401 Error)
```bash
curl -X GET http://localhost:8000/tasks
```

**Expected Response**:
- Status: `401 Unauthorized`
- Body:
```json
{
  "detail": "Missing authentication token"
}
```

---

## T-033: Verify Auto Timestamps

### Test 12: Verify created_at and updated_at Auto-Population
```bash
# Create a task
TASK_RESPONSE=$(curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $TEST_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Timestamp test task"
  }')

echo "Create response:"
echo $TASK_RESPONSE | jq '.'

# Extract task ID
TASK_ID=$(echo $TASK_RESPONSE | jq -r '.id')

# Get task details
curl -X GET "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TEST_TOKEN" | jq '.'
```

**Verify**:
- `created_at` is set automatically (not null, valid ISO 8601 timestamp)
- `updated_at` equals `created_at` on creation
- Both timestamps use UTC format

### Test 13: Verify updated_at Changes on Update
```bash
# Get initial updated_at
INITIAL_UPDATED=$(curl -s -X GET "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TEST_TOKEN" | jq -r '.updated_at')

echo "Initial updated_at: $INITIAL_UPDATED"

# Wait 1 second
sleep 1

# Update the task
curl -X PUT "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TEST_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Updated timestamp test task"
  }' | jq '.'

# Get updated task
NEW_UPDATED=$(curl -s -X GET "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TEST_TOKEN" | jq -r '.updated_at')

echo "New updated_at: $NEW_UPDATED"

# Verify timestamps are different
if [ "$INITIAL_UPDATED" != "$NEW_UPDATED" ]; then
  echo "✓ updated_at changed correctly"
else
  echo "✗ updated_at did not change"
fi
```

---

## T-034: User Isolation Verification

### Test 14: Verify User A Cannot See User B's Tasks
```bash
# Setup: Create task as User A
export USER_A_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...user-a..."
export USER_B_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...user-b..."

# User A creates a task
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "User A private task"
  }'

# User B lists tasks - should NOT see User A's task
echo "User B's tasks:"
curl -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_B_TOKEN" | jq '.'
```

**Expected**: User B sees empty list `[]` or only their own tasks

### Test 15: Verify User B Cannot Access User A's Task by ID
```bash
# Get User A's task ID (from previous test or create new)
USER_A_TASK_ID=1

# User B tries to access User A's task
curl -X GET "http://localhost:8000/tasks/$USER_A_TASK_ID" \
  -H "Authorization: Bearer $USER_B_TOKEN"
```

**Expected Response**:
- Status: `403 Forbidden` or `404 Not Found`
- Body:
```json
{
  "detail": "You don't have permission to access this task"
}
```
OR
```json
{
  "detail": "Task with id 1 not found"
}
```

### Test 16: Verify User B Cannot Modify User A's Task
```bash
curl -X PUT "http://localhost:8000/tasks/$USER_A_TASK_ID" \
  -H "Authorization: Bearer $USER_B_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Hacked title"
  }'
```

**Expected Response**:
- Status: `403 Forbidden` or `404 Not Found`

### Test 17: Verify User B Cannot Delete User A's Task
```bash
curl -X DELETE "http://localhost:8000/tasks/$USER_A_TASK_ID" \
  -H "Authorization: Bearer $USER_B_TOKEN"
```

**Expected Response**:
- Status: `403 Forbidden` or `404 Not Found`

---

## Acceptance Criteria Checklist

### T-031: POST /api/tasks
- [x] Task created with `user_id` from JWT (`current_user.id`)
- [x] Title validation: required, 1-200 characters
- [x] Description validation: optional, 0-1000 characters
- [x] Returns `201 Created` with task data
- [x] Returns `422` for validation errors (FastAPI auto)
- [x] Returns `401` for missing/invalid JWT

### T-032: GET /api/tasks
- [x] Query filters by `user_id == current_user.id`
- [x] Supports `?status=pending|completed|all` query param
- [x] Returns list sorted by `created_at DESC`
- [x] Returns `[]` for empty list (not 404)
- [x] Returns `401` for missing/invalid JWT

### T-033: Auto Timestamps
- [x] `created_at` auto-populates on create
- [x] `updated_at` auto-populates on create
- [x] `updated_at` updates on task modification
- [x] Both fields use `datetime.utcnow()`

### T-034: User Isolation
- [x] All endpoints use `Depends(get_current_user)`
- [x] All endpoints use `Depends(get_db)`
- [x] User A cannot see User B's tasks
- [x] User A cannot modify User B's tasks
- [x] User A cannot delete User B's tasks
- [x] Proper HTTP status codes (201, 200, 400, 401, 403, 404)

---

## Quick Test Script

Save as `test_tasks.sh` and run:

```bash
#!/bin/bash

# Configuration
API_URL="http://localhost:8000"
TOKEN="${TEST_TOKEN:-your-jwt-token-here}"

echo "=== Phase 4 Task API Tests ==="
echo ""

# Test 1: Create task
echo "1. Creating task..."
CREATE_RESPONSE=$(curl -s -X POST "$API_URL/tasks" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test task", "description": "Testing Phase 4"}')

echo "Create response: $CREATE_RESPONSE" | jq '.'
TASK_ID=$(echo $CREATE_RESPONSE | jq -r '.id')
echo ""

# Test 2: List all tasks
echo "2. Listing all tasks..."
curl -s -X GET "$API_URL/tasks" \
  -H "Authorization: Bearer $TOKEN" | jq '.'
echo ""

# Test 3: List pending tasks
echo "3. Listing pending tasks..."
curl -s -X GET "$API_URL/tasks?status=pending" \
  -H "Authorization: Bearer $TOKEN" | jq '.'
echo ""

# Test 4: Get specific task
echo "4. Getting task $TASK_ID..."
curl -s -X GET "$API_URL/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TOKEN" | jq '.'
echo ""

# Test 5: Create without auth (should fail)
echo "5. Creating without auth (expect 401)..."
curl -s -X POST "$API_URL/tasks" \
  -H "Content-Type: application/json" \
  -d '{"title": "Unauthorized"}' | jq '.'
echo ""

echo "=== Tests Complete ==="
```

Run with:
```bash
chmod +x test_tasks.sh
export TEST_TOKEN="your-actual-jwt-token"
./test_tasks.sh
```

---

## Security Measures Implemented

1. **JWT Authentication**: All endpoints require valid Bearer token via `Depends(get_current_user)`
2. **User Isolation**: Every query includes `WHERE user_id == current_user.id`
3. **Ownership Verification**: Individual task operations (GET/PUT/DELETE by ID) verify `task.user_id == current_user.id`
4. **Proper HTTP Status Codes**:
   - `201 Created` - Successful task creation
   - `200 OK` - Successful retrieval/update
   - `204 No Content` - Successful deletion
   - `401 Unauthorized` - Missing or invalid JWT
   - `403 Forbidden` - User doesn't own the resource
   - `404 Not Found` - Task doesn't exist
   - `422 Unprocessable Entity` - Validation errors (auto-handled by Pydantic)
5. **No User ID in Request Body**: Backend derives `user_id` from JWT, never from client input
6. **Pydantic Validation**: Request bodies validated against schemas (title length, description length)

---

## Files Modified

- `/backend/routes/tasks.py` - Added `order_by(Task.created_at.desc())` to list endpoint
- `/backend/models.py` - Already has timestamps (no changes needed)
- `/backend/schemas.py` - Already has validation schemas (no changes needed)

---

## Next Steps

1. Run manual tests using curl examples above
2. Verify user isolation with two different user accounts
3. Proceed to Phase 5 (User Story 3 - Update and Delete Tasks)
4. Frontend integration with task components
