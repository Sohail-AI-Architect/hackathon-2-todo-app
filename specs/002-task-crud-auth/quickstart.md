# Quickstart: Phase II Task Management Application

**Feature**: 002-task-crud-auth  
**Date**: 2026-03-22  
**Time to Complete**: 15-20 minutes

---

## Overview

This quickstart guide helps developers set up and run the Phase II task management application locally. The application consists of a Next.js frontend and FastAPI backend with JWT authentication and Neon PostgreSQL database.

---

## Prerequisites

Ensure you have the following installed:

- **Python 3.11+** (backend)
- **Node.js 18+** (frontend)
- **Git** (version control)
- **Docker** (optional, for containerized deployment)

---

## Step 1: Clone Repository

```bash
cd /home/sohailnawaz/todo-app
git checkout 002-task-crud-auth
```

---

## Step 2: Backend Setup

### 2.1 Create Virtual Environment

```bash
cd /home/sohailnawaz/todo-app/backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2.2 Install Dependencies

```bash
pip install fastapi uvicorn sqlmodel python-jose[cryptography] pydantic
```

### 2.3 Configure Environment Variables

Create `/home/sohailnawaz/todo-app/backend/.env`:

```bash
DATABASE_URL=postgresql://neondb_owner:npg_iZKl84fUYBkg@ep-orange-flower-a7frlsz8-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require
BETTER_AUTH_SECRET=zUbHH0fuh2m7hK7AbMzblkaQzo26f7w3
BETTER_AUTH_URL=http://localhost:3000
```

### 2.4 Initialize Database

```bash
cd /home/sohailnawaz/todo-app/backend
python -c "from sqlmodel import create_db_and_tables; create_db_and_tables()"
```

### 2.5 Start Backend Server

```bash
uvicorn main:app --reload --port 8000
```

**Verify**: Open http://localhost:8000/docs to see FastAPI Swagger UI.

---

## Step 3: Frontend Setup

### 3.1 Install Dependencies

```bash
cd /home/sohailnawaz/todo-app/frontend
npm install
```

### 3.2 Configure Environment Variables

Create `/home/sohailnawaz/todo-app/frontend/.env.local`:

```bash
BETTER_AUTH_SECRET=zUbHH0fuh2m7hK7AbMzblkaQzo26f7w3
BETTER_AUTH_URL=http://localhost:3000
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3.3 Install Better Auth

```bash
npm install better-auth
```

### 3.4 Start Frontend Development Server

```bash
npm run dev
```

**Verify**: Open http://localhost:3000 to see the Next.js app.

---

## Step 4: Test the Application

### 4.1 Create Account

1. Navigate to http://localhost:3000/signup
2. Enter email and password (min 8 characters)
3. Click "Sign Up"
4. You should be automatically logged in and redirected to dashboard

### 4.2 Create First Task

1. On dashboard, enter task title in the form
2. Optionally add description
3. Click "Add Task"
4. Task should appear in the task list

### 4.3 Test CRUD Operations

- **Toggle Complete**: Click the checkbox or toggle button on a task
- **Edit Task**: Click edit button, modify title/description, save
- **Delete Task**: Click delete button, confirm deletion
- **View Tasks**: Create multiple tasks, verify they all appear

### 4.4 Test User Isolation

1. Logout from current account
2. Create a new account with different email
3. Verify new user sees empty task list (cannot see first user's tasks)

---

## Step 5: API Testing (Optional)

### Get JWT Token

Use browser DevTools to inspect Better Auth session cookie, or use frontend login.

### Test Endpoints with curl

```bash
# List tasks
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Create task
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Task", "description": "Test Description"}'

# Toggle complete
curl -X PATCH http://localhost:8000/api/tasks/1/complete \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

---

## Troubleshooting

### Backend won't start

**Error**: `ModuleNotFoundError`
- **Solution**: Ensure virtual environment is activated and dependencies installed

**Error**: `DATABASE_URL connection failed`
- **Solution**: Check internet connection, verify Neon URL is correct

**Error**: `CORS error in browser console`
- **Solution**: Ensure backend CORS middleware allows `http://localhost:3000`

### Frontend won't start

**Error**: `npm install fails`
- **Solution**: Delete `node_modules` and `package-lock.json`, then reinstall

**Error**: `Better Auth not configured`
- **Solution**: Verify `.env.local` has correct `BETTER_AUTH_SECRET` and `BETTER_AUTH_URL`

### Authentication Issues

**Error**: `401 Unauthorized on every API call`
- **Solution**: Check if JWT token is being attached to requests (inspect in DevTools)

**Error**: `Cannot access other user's tasks`
- **Solution**: This is expected behavior - user isolation is working correctly

---

## Development Workflow

### Running Tests

**Backend**:
```bash
cd backend
pytest
```

**Frontend**:
```bash
cd frontend
npm test
```

### Hot Reload

Both servers support hot reload:
- Backend: `uvicorn --reload` detects Python file changes
- Frontend: `npm run dev` detects React/TypeScript changes

### Database Inspection

Use Neon's web console or connect with psql:

```bash
psql "$DATABASE_URL"
```

---

## Next Steps

1. **Customize UI**: Modify Tailwind styles in frontend components
2. **Add Features**: Extend with priorities, due dates (save for later phases)
3. **Deploy**: Follow deployment guide for Vercel (frontend) and backend hosting
4. **Testing**: Write comprehensive test suites for both frontend and backend

---

## References

- **Specification**: [spec.md](./spec.md)
- **API Contract**: [contracts/rest-api.yaml](./contracts/rest-api.yaml)
- **Data Model**: [data-model.md](./data-model.md)
- **Research**: [research.md](./research.md)
- **Constitution**: [.specify/memory/constitution.md](../../.specify/memory/constitution.md)

---

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review specification and API contracts
3. Consult constitution for Phase II requirements
