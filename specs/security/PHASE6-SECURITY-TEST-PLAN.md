# Phase 6: Security Validation Test Plan

**Feature**: 002-task-crud-auth - Full-Stack Task CRUD with Authentication  
**User Story**: US4 - Security Validation  
**Tasks**: T-053 through T-062  
**Date**: 2026-03-22  
**Version**: 1.0.0  

---

## Executive Summary

| Metric | Value |
|--------|-------|
| **Total Tests** | 20 |
| **Tests Passed** | 0 |
| **Tests Failed** | 0 |
| **Overall Status** | Not Started |
| **Last Updated** | 2026-03-22 |

### Test Categories

| Category | Test Count | Priority |
|----------|------------|----------|
| Authentication Tests | 5 | Critical |
| Authorization Tests | 5 | Critical |
| User Isolation Tests | 4 | High |
| Edge Cases | 4 | Medium |
| Input Validation | 2 | Medium |

---

## Test Environment Setup

### Prerequisites

1. **Backend Running**: FastAPI server at `http://localhost:8000`
   ```bash
   cd /home/sohailnawaz/todo-app/backend
   source ../.venv/bin/activate
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Database Ready**: Neon PostgreSQL connected via `DATABASE_URL`
   ```bash
   # Verify connection
   echo $DATABASE_URL
   ```

3. **Authentication Configured**: Better Auth with `BETTER_AUTH_SECRET`
   ```bash
   # Verify secret is set
   echo $BETTER_AUTH_SECRET
   ```

4. **Frontend Running** (optional for UI tests): Next.js at `http://localhost:3000`
   ```bash
   cd /home/sohailnawaz/todo-app/frontend
   npm run dev
   ```

---

## Test Account Setup

### Creating Test Users

You need two distinct user accounts for security testing:

#### User A (Primary Test User)
- **Email**: `usera@test.com`
- **Password**: `TestPassword123!`
- **Purpose**: Task owner, primary authenticated user

#### User B (Secondary Test User)
- **Email**: `userb@test.com`
- **Password**: `TestPassword123!`
- **Purpose**: Attempting to access User A's resources (isolation testing)

### Obtaining JWT Tokens

#### Method 1: Via Frontend Login (Recommended)

1. Open browser at `http://localhost:3000/login`
2. Login as User A (`usera@test.com`)
3. Open DevTools → Application → Local Storage → `better-auth.session_token`
4. Copy the token value
5. Set environment variable:
   ```bash
   export USER_A_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
   ```
6. Logout and repeat for User B:
   ```bash
   export USER_B_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
   ```

#### Method 2: Via API (if endpoints exposed)

```bash
# User A login
curl -X POST http://localhost:3000/api/auth/callback/credentials \
  -H "Content-Type: application/json" \
  -d '{"email": "usera@test.com", "password": "TestPassword123!"}'

# User B login
curl -X POST http://localhost:3000/api/auth/callback/credentials \
  -H "Content-Type: application/json" \
  -d '{"email": "userb@test.com", "password": "TestPassword123!"}'
```

### Setting Up Test Data

Create initial tasks for User A:

```bash
# Create 3 tasks as User A
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User A Task 1", "description": "Private task for User A"}'

curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User A Task 2", "description": "Another private task"}'

curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User A Task 3", "description": "Third task for User A"}'
```

Create 1 task for User B:

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_B_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User B Task 1", "description": "Private task for User B"}'
```

---

## Section 1: Authentication Tests

**Purpose**: Verify JWT authentication is properly enforced on all endpoints.

### AUTH-001: Valid Login Returns JWT Token

| Field | Value |
|-------|-------|
| **Test ID** | AUTH-001 |
| **Description** | Verify that valid credentials return a valid JWT token |
| **Priority** | Critical |
| **Prerequisites** | User A account exists in database |

**Steps to Reproduce**:
1. Navigate to login page at `http://localhost:3000/login`
2. Enter email: `usera@test.com`
3. Enter password: `TestPassword123!`
4. Click "Sign In" button
5. Inspect browser's Application → Local Storage
6. Verify `better-auth.session_token` is present

**Expected Result**:
- Login succeeds with HTTP 200/302
- Session token is stored in local storage
- Token is a valid JWT format (three base64 segments separated by dots)
- User is redirected to dashboard

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```
Token format: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.xxxxx.xxxxx
Token stored: [Yes/No]
Redirect occurred: [Yes/No]
```

---

### AUTH-002: Invalid Credentials Rejected

| Field | Value |
|-------|-------|
| **Test ID** | AUTH-002 |
| **Description** | Verify that invalid credentials are rejected with appropriate error |
| **Priority** | Critical |
| **Prerequisites** | User A account exists in database |

**Steps to Reproduce**:
1. Navigate to login page at `http://localhost:3000/login`
2. Enter email: `usera@test.com`
3. Enter password: `WrongPassword123!` (incorrect)
4. Click "Sign In" button

**Expected Result**:
- Login fails with HTTP 401/403
- Error message displayed: "Invalid email or password"
- No session token is stored
- User remains on login page

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# API response (if available)
curl -X POST http://localhost:3000/api/auth/callback/credentials \
  -H "Content-Type: application/json" \
  -d '{"email": "usera@test.com", "password": "WrongPassword123!"}'
```

---

### AUTH-003: Missing Token Returns 401

| Field | Value |
|-------|-------|
| **Test ID** | AUTH-003 |
| **Description** | Verify that requests without Authorization header are rejected |
| **Priority** | Critical |
| **Prerequisites** | Backend running, tasks exist in database |

**Steps to Reproduce**:
1. Send GET request to `/tasks` without Authorization header
2. Send POST request to `/tasks` without Authorization header
3. Send GET request to `/tasks/1` without Authorization header

**Expected Result**:
- All requests return HTTP 401 Unauthorized
- Response body contains: `{"detail": "Missing authentication token"}`
- Response includes `WWW-Authenticate: Bearer` header

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# Test GET /tasks without auth
curl -v -X GET http://localhost:8000/tasks

# Test POST /tasks without auth
curl -v -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Unauthorized task"}'

# Test GET /tasks/1 without auth
curl -v -X GET http://localhost:8000/tasks/1
```

---

### AUTH-004: Expired Token Returns 401

| Field | Value |
|-------|-------|
| **Test ID** | AUTH-004 |
| **Description** | Verify that expired JWT tokens are rejected |
| **Priority** | Critical |
| **Prerequisites** | Valid JWT token obtained, ability to manipulate token expiration |

**Steps to Reproduce**:
1. Obtain a valid JWT token for User A
2. Decode the token payload to find `exp` claim
3. Wait until token expires OR manually create expired token
4. Send request with expired token to `/tasks`

**Expected Result**:
- Request returns HTTP 401 Unauthorized
- Response body contains: `{"detail": "Token has expired"}`
- Response includes `WWW-Authenticate: Bearer` header

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# Decode token to check expiration (using jwt-cli or similar)
jwt decode $USER_A_TOKEN

# Test with expired token
curl -v -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer EXPIRED_TOKEN_HERE"
```

---

### AUTH-005: Tampered Token Returns 401

| Field | Value |
|-------|-------|
| **Test ID** | AUTH-005 |
| **Description** | Verify that modified/tampered JWT tokens are rejected |
| **Priority** | Critical |
| **Prerequisites** | Valid JWT token obtained |

**Steps to Reproduce**:
1. Obtain a valid JWT token for User A
2. Modify the token payload (e.g., change user_id or email in the base64 string)
3. Send request with tampered token to `/tasks`

**Expected Result**:
- Request returns HTTP 401 Unauthorized
- Response body contains: `{"detail": "Invalid token: ..."}`
- Signature verification fails

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# Valid token: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.PAYLOAD.SIGNATURE
# Tamper with payload section (middle part)
TAMPERED_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.TAMPERED.SIGNATURE"

curl -v -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $TAMPERED_TOKEN"
```

---

## Section 2: Authorization Tests

**Purpose**: Verify that authenticated users can only perform operations on their own resources.

### AUTHZ-001: Owner Can CRUD Own Tasks

| Field | Value |
|-------|-------|
| **Test ID** | AUTHZ-001 |
| **Description** | Verify that task owner can create, read, update, and delete their own tasks |
| **Priority** | Critical |
| **Prerequisites** | User A logged in with valid token, no existing tasks |

**Steps to Reproduce**:
1. **Create**: User A creates a task
2. **Read**: User A lists all tasks
3. **Read Single**: User A gets the created task by ID
4. **Update**: User A updates the task title
5. **Delete**: User A deletes the task

**Expected Result**:
- Create: HTTP 201 Created, task returned with `user_id` = User A's ID
- Read List: HTTP 200 OK, task appears in list
- Read Single: HTTP 200 OK, task details returned
- Update: HTTP 200 OK, task title updated
- Delete: HTTP 204 No Content, task no longer exists

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# CREATE
CREATE_RESP=$(curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "My own task", "description": "Testing CRUD"}')
echo "Create: $CREATE_RESP" | jq '.'
TASK_ID=$(echo $CREATE_RESP | jq -r '.id')

# READ (list)
echo "List tasks:"
curl -s -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq '.'

# READ (single)
echo "Get task $TASK_ID:"
curl -s -X GET "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq '.'

# UPDATE
echo "Update task:"
curl -s -X PUT "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated title"}' | jq '.'

# DELETE
echo "Delete task:"
curl -v -X DELETE "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_A_TOKEN"
```

---

### AUTHZ-002: Non-Owner Cannot View Other's Tasks

| Field | Value |
|-------|-------|
| **Test ID** | AUTHZ-002 |
| **Description** | Verify that User B cannot view User A's tasks by ID |
| **Priority** | Critical |
| **Prerequisites** | User A has at least one task, both users have valid tokens |

**Steps to Reproduce**:
1. User A creates a task (note the task ID)
2. User B attempts to GET `/tasks/{task_id}` for User A's task

**Expected Result**:
- HTTP 403 Forbidden OR HTTP 404 Not Found
- Response body: `{"detail": "You don't have permission to access this task"}` OR `{"detail": "Task with id X not found"}`
- User B never sees User A's task data

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# User A creates task
CREATE_RESP=$(curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User A private task"}')
TASK_ID=$(echo $CREATE_RESP | jq -r '.id')
echo "User A created task ID: $TASK_ID"

# User B tries to access User A's task
echo "User B accessing task $TASK_ID:"
curl -v -X GET "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_B_TOKEN"
```

---

### AUTHZ-003: Non-Owner Cannot Update Other's Tasks

| Field | Value |
|-------|-------|
| **Test ID** | AUTHZ-003 |
| **Description** | Verify that User B cannot update User A's tasks |
| **Priority** | Critical |
| **Prerequisites** | User A has at least one task, both users have valid tokens |

**Steps to Reproduce**:
1. User A creates a task (note the task ID)
2. User B attempts to PUT `/tasks/{task_id}` with modified title

**Expected Result**:
- HTTP 403 Forbidden OR HTTP 404 Not Found
- Response body: `{"detail": "You don't have permission to modify this task"}`
- Task title remains unchanged

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# User A creates task
CREATE_RESP=$(curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Original title"}')
TASK_ID=$(echo $CREATE_RESP | jq -r '.id')

# User B tries to update User A's task
echo "User B updating task $TASK_ID:"
curl -v -X PUT "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_B_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Hacked title by User B"}'

# Verify task unchanged (User A checks)
echo "User A verifies task unchanged:"
curl -s -X GET "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq '.title'
```

---

### AUTHZ-004: Non-Owner Cannot Delete Other's Tasks

| Field | Value |
|-------|-------|
| **Test ID** | AUTHZ-004 |
| **Description** | Verify that User B cannot delete User A's tasks |
| **Priority** | Critical |
| **Prerequisites** | User A has at least one task, both users have valid tokens |

**Steps to Reproduce**:
1. User A creates a task (note the task ID)
2. User B attempts to DELETE `/tasks/{task_id}`

**Expected Result**:
- HTTP 403 Forbidden OR HTTP 404 Not Found
- Response body: `{"detail": "You don't have permission to delete this task"}`
- Task still exists in database

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# User A creates task
CREATE_RESP=$(curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Task to protect"}')
TASK_ID=$(echo $CREATE_RESP | jq -r '.id')

# User B tries to delete User A's task
echo "User B deleting task $TASK_ID:"
curl -v -X DELETE "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_B_TOKEN"

# Verify task still exists (User A checks)
echo "User A verifies task still exists:"
curl -s -X GET "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq '.'
```

---

### AUTHZ-005: Non-Owner Cannot Toggle Other's Tasks

| Field | Value |
|-------|-------|
| **Test ID** | AUTHZ-005 |
| **Description** | Verify that User B cannot toggle completion status of User A's tasks |
| **Priority** | Critical |
| **Prerequisites** | User A has at least one task, both users have valid tokens |

**Steps to Reproduce**:
1. User A creates a task (note the task ID, initial completed=false)
2. User B attempts to PATCH `/tasks/{task_id}/complete`

**Expected Result**:
- HTTP 403 Forbidden OR HTTP 404 Not Found
- Response body: `{"detail": "You don't have permission to modify this task"}`
- Task completion status remains unchanged

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# User A creates task
CREATE_RESP=$(curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Task completion test"}')
TASK_ID=$(echo $CREATE_RESP | jq -r '.id')

# Verify initial state (completed=false)
echo "Initial state:"
curl -s -X GET "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq '.completed'

# User B tries to toggle User A's task
echo "User B toggling task $TASK_ID:"
curl -v -X PATCH "http://localhost:8000/tasks/$TASK_ID/complete" \
  -H "Authorization: Bearer $USER_B_TOKEN"

# Verify task unchanged (User A checks)
echo "User A verifies completion status unchanged:"
curl -s -X GET "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq '.completed'
```

---

## Section 3: User Isolation Tests

**Purpose**: Verify complete data isolation between users - no data leakage.

### ISO-001: User A's Tasks Not Visible to User B

| Field | Value |
|-------|-------|
| **Test ID** | ISO-001 |
| **Description** | Verify that User B's task list does not include User A's tasks |
| **Priority** | High |
| **Prerequisites** | User A has 3 tasks, User B has 1 task |

**Steps to Reproduce**:
1. User A creates 3 tasks
2. User B creates 1 task
3. User B lists all tasks with GET `/tasks`

**Expected Result**:
- HTTP 200 OK
- Response contains exactly 1 task (User B's own task)
- User A's 3 tasks are NOT in the response
- No data leakage between users

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# User A creates 3 tasks
echo "User A creating 3 tasks..."
curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User A Task 1"}' > /dev/null

curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User A Task 2"}' > /dev/null

curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User A Task 3"}' > /dev/null

# User B creates 1 task
echo "User B creating 1 task..."
curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_B_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User B Task 1"}' > /dev/null

# User B lists tasks
echo "User B's task list:"
USER_B_TASKS=$(curl -s -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_B_TOKEN" | jq '.')
echo "$USER_B_TASKS" | jq '.'

# Count tasks
TASK_COUNT=$(echo "$USER_B_TASKS" | jq 'length')
echo "User B has $TASK_COUNT task(s) - Expected: 1"
```

---

### ISO-002: User B's Tasks Not Visible to User A

| Field | Value |
|-------|-------|
| **Test ID** | ISO-002 |
| **Description** | Verify that User A's task list does not include User B's tasks |
| **Priority** | High |
| **Prerequisites** | User A has 3 tasks, User B has 1 task |

**Steps to Reproduce**:
1. User A creates 3 tasks
2. User B creates 1 task
3. User A lists all tasks with GET `/tasks`

**Expected Result**:
- HTTP 200 OK
- Response contains exactly 3 tasks (User A's own tasks)
- User B's task is NOT in the response
- No data leakage between users

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# User A lists tasks
echo "User A's task list:"
USER_A_TASKS=$(curl -s -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq '.')
echo "$USER_A_TASKS" | jq '.'

# Count tasks
TASK_COUNT=$(echo "$USER_A_TASKS" | jq 'length')
echo "User A has $TASK_COUNT task(s) - Expected: 3"

# Verify User B's task title not in response
echo "Verifying User B's task not in User A's list..."
echo "$USER_A_TASKS" | jq '.[].title' | grep -q "User B Task 1"
if [ $? -eq 0 ]; then
  echo "FAIL: User B's task found in User A's list!"
else
  echo "PASS: User B's task not in User A's list"
fi
```

---

### ISO-003: Task Counts Are Isolated

| Field | Value |
|-------|-------|
| **Test ID** | ISO-003 |
| **Description** | Verify that task counts are accurate per user |
| **Priority** | High |
| **Prerequisites** | User A has 3 tasks, User B has 2 tasks |

**Steps to Reproduce**:
1. User A creates 3 tasks
2. User B creates 2 tasks
3. User A counts their tasks
4. User B counts their tasks

**Expected Result**:
- User A sees exactly 3 tasks
- User B sees exactly 2 tasks
- Counts match creation numbers exactly

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# Setup: Clear and recreate
# User A creates 3 tasks
for i in 1 2 3; do
  curl -s -X POST http://localhost:8000/tasks \
    -H "Authorization: Bearer $USER_A_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"title\": \"User A Task $i\"}" > /dev/null
done

# User B creates 2 tasks
for i in 1 2; do
  curl -s -X POST http://localhost:8000/tasks \
    -H "Authorization: Bearer $USER_B_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"title\": \"User B Task $i\"}" > /dev/null
done

# Count User A's tasks
USER_A_COUNT=$(curl -s -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq 'length')

# Count User B's tasks
USER_B_COUNT=$(curl -s -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_B_TOKEN" | jq 'length')

echo "User A task count: $USER_A_COUNT (Expected: 3)"
echo "User B task count: $USER_B_COUNT (Expected: 2)"

if [ "$USER_A_COUNT" -eq 3 ] && [ "$USER_B_COUNT" -eq 2 ]; then
  echo "PASS: Task counts are correctly isolated"
else
  echo "FAIL: Task count mismatch - possible data leakage"
fi
```

---

### ISO-004: Filtered Queries Respect User Isolation

| Field | Value |
|-------|-------|
| **Test ID** | ISO-004 |
| **Description** | Verify that status filters (?status=pending|completed) respect user isolation |
| **Priority** | High |
| **Prerequisites** | User A has 2 pending + 1 completed task, User B has 1 pending task |

**Steps to Reproduce**:
1. User A creates 2 pending tasks and 1 completed task
2. User B creates 1 pending task
3. User B queries `/tasks?status=pending`
4. User A queries `/tasks?status=completed`

**Expected Result**:
- User B's pending query returns only User B's pending task (count=1)
- User A's completed query returns only User A's completed task (count=1)
- Filters do not leak other users' data

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# User A creates tasks
curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User A Pending 1"}' > /dev/null

curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User A Pending 2"}' > /dev/null

# Create and complete one task for User A
CREATE_RESP=$(curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User A Completed 1"}')
TASK_ID=$(echo $CREATE_RESP | jq -r '.id')
curl -s -X PATCH "http://localhost:8000/tasks/$TASK_ID/complete" \
  -H "Authorization: Bearer $USER_A_TOKEN" > /dev/null

# User B creates pending task
curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_B_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "User B Pending 1"}' > /dev/null

# User B queries pending
echo "User B pending tasks:"
USER_B_PENDING=$(curl -s -X GET "http://localhost:8000/tasks?status=pending" \
  -H "Authorization: Bearer $USER_B_TOKEN" | jq '.')
echo "$USER_B_PENDING" | jq 'length'
echo "Expected: 1"

# User A queries completed
echo "User A completed tasks:"
USER_A_COMPLETED=$(curl -s -X GET "http://localhost:8000/tasks?status=completed" \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq '.')
echo "$USER_A_COMPLETED" | jq 'length'
echo "Expected: 1"
```

---

## Section 4: Edge Cases

**Purpose**: Verify proper handling of boundary conditions and error scenarios.

### EDGE-001: Non-Existent Task ID Returns 404

| Field | Value |
|-------|-------|
| **Test ID** | EDGE-001 |
| **Description** | Verify that requesting a non-existent task returns 404 |
| **Priority** | Medium |
| **Prerequisites** | User A logged in, no task with ID 99999 exists |

**Steps to Reproduce**:
1. User A sends GET request to `/tasks/99999` (non-existent ID)
2. User A sends PUT request to `/tasks/99999`
3. User A sends DELETE request to `/tasks/99999`

**Expected Result**:
- GET: HTTP 404 Not Found, `{"detail": "Task with id 99999 not found"}`
- PUT: HTTP 404 Not Found, `{"detail": "Task with id 99999 not found"}`
- DELETE: HTTP 404 Not Found, `{"detail": "Task with id 99999 not found"}`

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# GET non-existent task
echo "GET /tasks/99999:"
curl -v -X GET http://localhost:8000/tasks/99999 \
  -H "Authorization: Bearer $USER_A_TOKEN"

# PUT non-existent task
echo "PUT /tasks/99999:"
curl -v -X PUT http://localhost:8000/tasks/99999 \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Update non-existent"}'

# DELETE non-existent task
echo "DELETE /tasks/99999:"
curl -v -X DELETE http://localhost:8000/tasks/99999 \
  -H "Authorization: Bearer $USER_A_TOKEN"
```

---

### EDGE-002: Invalid Task ID Format Returns 422

| Field | Value |
|-------|-------|
| **Test ID** | EDGE-002 |
| **Description** | Verify that invalid task ID formats are rejected with 422 |
| **Priority** | Medium |
| **Prerequisites** | User A logged in |

**Steps to Reproduce**:
1. User A sends GET request to `/tasks/abc` (string instead of int)
2. User A sends GET request to `/tasks/-1` (negative number)
3. User A sends GET request to `/tasks/0` (zero)

**Expected Result**:
- `/tasks/abc`: HTTP 422 Unprocessable Entity (path parameter validation)
- `/tasks/-1`: HTTP 404 Not Found (no task with negative ID)
- `/tasks/0`: HTTP 404 Not Found (no task with ID 0)

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# String ID
echo "GET /tasks/abc:"
curl -v -X GET http://localhost:8000/tasks/abc \
  -H "Authorization: Bearer $USER_A_TOKEN"

# Negative ID
echo "GET /tasks/-1:"
curl -v -X GET http://localhost:8000/tasks/-1 \
  -H "Authorization: Bearer $USER_A_TOKEN"

# Zero ID
echo "GET /tasks/0:"
curl -v -X GET http://localhost:8000/tasks/0 \
  -H "Authorization: Bearer $USER_A_TOKEN"
```

---

### EDGE-003: Concurrent Modifications Handled Safely

| Field | Value |
|-------|-------|
| **Test ID** | EDGE-003 |
| **Description** | Verify that concurrent updates to the same task are handled safely |
| **Priority** | Medium |
| **Prerequisites** | User A logged in, has at least one task |

**Steps to Reproduce**:
1. User A creates a task
2. Simultaneously send 5 PUT requests to update the same task
3. Verify final state is consistent

**Expected Result**:
- All requests complete without database errors
- Final task state reflects one of the updates (no corruption)
- `updated_at` timestamp is updated
- No race condition errors

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# Create task
CREATE_RESP=$(curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Concurrent test task"}')
TASK_ID=$(echo $CREATE_RESP | jq -r '.id')

# Send concurrent updates (using background processes)
for i in 1 2 3 4 5; do
  curl -s -X PUT "http://localhost:8000/tasks/$TASK_ID" \
    -H "Authorization: Bearer $USER_A_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"title\": \"Update $i\"}" &
done
wait

# Verify final state
echo "Final task state:"
curl -s -X GET "http://localhost:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq '.'
```

---

### EDGE-004: Database Constraint Violations Handled

| Field | Value |
|-------|-------|
| **Test ID** | EDGE-004 |
| **Description** | Verify that database constraint violations return appropriate errors |
| **Priority** | Medium |
| **Prerequisites** | User A logged in |

**Steps to Reproduce**:
1. User A creates task with title exceeding 200 characters
2. User A creates task with empty title
3. User A creates task with description exceeding 1000 characters

**Expected Result**:
- Title > 200 chars: HTTP 422 Unprocessable Entity
- Empty title: HTTP 422 Unprocessable Entity
- Description > 1000 chars: HTTP 422 Unprocessable Entity
- Error messages are descriptive

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# Title > 200 chars
LONG_TITLE=$(python3 -c "print('A' * 201)")
echo "Creating task with title > 200 chars:"
curl -v -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"title\": \"$LONG_TITLE\"}"

# Empty title
echo "Creating task with empty title:"
curl -v -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": ""}'

# Description > 1000 chars
LONG_DESC=$(python3 -c "print('B' * 1001)")
echo "Creating task with description > 1000 chars:"
curl -v -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"title\": \"Valid title\", \"description\": \"$LONG_DESC\"}"
```

---

## Section 5: Input Validation Tests

**Purpose**: Verify that input validation prevents malicious or malformed data.

### VALID-001: XSS Prevention in Task Fields

| Field | Value |
|-------|-------|
| **Test ID** | VALID-001 |
| **Description** | Verify that XSS payloads in task fields are handled safely |
| **Priority** | Medium |
| **Prerequisites** | User A logged in |

**Steps to Reproduce**:
1. User A creates task with XSS payload in title
2. User A creates task with XSS payload in description
3. Retrieve and verify the stored data

**Expected Result**:
- Task creation succeeds (input is valid string)
- Data is stored as-is (no server-side sanitization required)
- Frontend is responsible for output encoding
- Backend does not execute any scripts

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# XSS in title
echo "Creating task with XSS in title:"
curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "<script>alert(\"XSS\")</script>", "description": "Normal desc"}' | jq '.'

# XSS in description
echo "Creating task with XSS in description:"
curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Normal title", "description": "<img src=x onerror=alert(1)>"}' | jq '.'
```

---

### VALID-002: SQL Injection Prevention

| Field | Value |
|-------|-------|
| **Test ID** | VALID-002 |
| **Description** | Verify that SQL injection payloads are handled safely |
| **Priority** | Medium |
| **Prerequisites** | User A logged in |

**Steps to Reproduce**:
1. User A creates task with SQL injection payload in title
2. User A creates task with SQL injection payload in description
3. List tasks to verify no database errors

**Expected Result**:
- Task creation succeeds (ORM handles parameterization)
- SQL payload is stored as literal string
- No database errors or unexpected behavior
- SQLModel/SQLAlchemy prevents injection

**Actual Result**: _[To be filled during testing]_

**Pass/Fail**: _[To be filled]_

**Evidence/Notes**:
```bash
# SQL injection in title
echo "Creating task with SQL injection in title:"
curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test\"; DROP TABLE tasks; --", "description": "Normal desc"}' | jq '.'

# SQL injection in description
echo "Creating task with SQL injection in description:"
curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Normal title", "description": "1; DELETE FROM tasks WHERE 1=1; --"}' | jq '.'

# Verify database intact
echo "Listing all tasks (database should be intact):"
curl -s -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $USER_A_TOKEN" | jq 'length'
```

---

## Test Execution Summary

### Test Results Dashboard

| Category | Total | Passed | Failed | Blocked | Not Run |
|----------|-------|--------|--------|---------|---------|
| Authentication | 5 | 0 | 0 | 0 | 5 |
| Authorization | 5 | 0 | 0 | 0 | 5 |
| User Isolation | 4 | 0 | 0 | 0 | 4 |
| Edge Cases | 4 | 0 | 0 | 0 | 4 |
| Input Validation | 2 | 0 | 0 | 0 | 2 |
| **TOTAL** | **20** | **0** | **0** | **0** | **20** |

### Test Execution Log

| Test ID | Execution Date | Executed By | Status | Notes |
|---------|----------------|-------------|--------|-------|
| AUTH-001 | | | Not Run | |
| AUTH-002 | | | Not Run | |
| AUTH-003 | | | Not Run | |
| AUTH-004 | | | Not Run | |
| AUTH-005 | | | Not Run | |
| AUTHZ-001 | | | Not Run | |
| AUTHZ-002 | | | Not Run | |
| AUTHZ-003 | | | Not Run | |
| AUTHZ-004 | | | Not Run | |
| AUTHZ-005 | | | Not Run | |
| ISO-001 | | | Not Run | |
| ISO-002 | | | Not Run | |
| ISO-003 | | | Not Run | |
| ISO-004 | | | Not Run | |
| EDGE-001 | | | Not Run | |
| EDGE-002 | | | Not Run | |
| EDGE-003 | | | Not Run | |
| EDGE-004 | | | Not Run | |
| VALID-001 | | | Not Run | |
| VALID-002 | | | Not Run | |

---

## Security Checklist

Before marking Phase 6 as complete, verify:

- [ ] All 20 tests executed
- [ ] All authentication tests pass (AUTH-001 through AUTH-005)
- [ ] All authorization tests pass (AUTHZ-001 through AUTHZ-005)
- [ ] All user isolation tests pass (ISO-001 through ISO-004)
- [ ] All edge case tests pass (EDGE-001 through EDGE-004)
- [ ] All input validation tests pass (VALID-001 through VALID-002)
- [ ] No 401/403/404 responses where 200/201/204 expected
- [ ] No 200/201/204 responses where 401/403/404 expected
- [ ] No data leakage between users
- [ ] No SQL injection vulnerabilities
- [ ] Error messages are descriptive but don't leak sensitive info

---

## Related Documents

- **Specification**: `/specs/002-task-crud-auth/spec.md`
- **API Contract**: `/specs/002-task-crud-auth/contracts/rest-api.yaml`
- **Data Model**: `/specs/002-task-crud-auth/data-model.md`
- **Phase 5 Summary**: `/specs/002-task-crud-auth/PHASE5-IMPLEMENTATION-SUMMARY.md`
- **Manual Testing Guide**: `/specs/002-task-crud-auth/PHASE5-TEST-INSTRUCTIONS.md`

---

## Appendix A: Quick Reference Commands

### Token Management
```bash
# Set tokens
export USER_A_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
export USER_B_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

# Decode token (requires jwt-cli)
jwt decode $USER_A_TOKEN
```

### Common Test Patterns
```bash
# Create task
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Task title"}'

# List tasks
curl -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $TOKEN"

# Get single task
curl -X GET http://localhost:8000/tasks/1 \
  -H "Authorization: Bearer $TOKEN"

# Update task
curl -X PUT http://localhost:8000/tasks/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "New title"}'

# Delete task
curl -X DELETE http://localhost:8000/tasks/1 \
  -H "Authorization: Bearer $TOKEN"

# Toggle completion
curl -X PATCH http://localhost:8000/tasks/1/complete \
  -H "Authorization: Bearer $TOKEN"
```

### Filter Tests
```bash
# Pending tasks
curl -X GET "http://localhost:8000/tasks?status=pending" \
  -H "Authorization: Bearer $TOKEN"

# Completed tasks
curl -X GET "http://localhost:8000/tasks?status=completed" \
  -H "Authorization: Bearer $TOKEN"
```

---

**Document Version**: 1.0.0  
**Created**: 2026-03-22  
**Status**: Ready for Execution (T-054 through T-062)
