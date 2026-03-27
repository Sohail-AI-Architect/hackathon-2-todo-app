---
id: 001
title: Phase II Task CRUD Auth Specification
stage: spec
date: 2026-03-22
surface: agent
model: qwen-max
feature: task-crud-auth
branch: 002-task-crud-auth
user: sohailnawaz
command: /sp.specify
labels: ["specification", "phase-ii", "authentication", "task-crud", "fullstack"]
links:
  spec: specs/002-task-crud-auth/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-task-crud-auth/spec.md
  - specs/002-task-crud-auth/checklists/requirements.md
tests:
  - Specification quality validation checklist
---

## Prompt

/sp.specify # SP.specification – Phase II (Full-Stack Todo Web Application with Neon DB & Better Auth JWT)

Phase: II  
Status: Active  
Version: 1.1  
Date: 2025  

Database Connection: neonctl initialized with postgresql://neondb_owner:npg_iZKl84fUYBkg@ep-orange-flower-a7frlsz8-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require

Environment Variables (fixed & required):
- BETTER_AUTH_SECRET = zUbHH0fuh2m7hK7AbMzblkaQzo26f7w3
- BETTER_AUTH_URL = http://localhost:3000
- NEXT_PUBLIC_API_URL = http://localhost:8000 (backend base)
- DATABASE_URL = (Neon URL above – backend only)

## Objective
Build a secure, multi-user, full-stack Todo web application using monorepo structure. Frontend (Next.js) handles UI + Better Auth (JWT issuance). Backend (FastAPI + SQLModel) handles REST API + Neon PostgreSQL storage + JWT verification. Complete integration: frontend calls backend API with Bearer JWT → backend enforces user isolation.

## User Stories
1. As a user, I can sign up and sign in using email/password via Better Auth.
2. As an authenticated user, I can create, view, update, delete, and toggle completion of my own Todo tasks only.
3. As an authenticated user, I see a clean, responsive dashboard with my task list and add/edit forms.
4. As a user, I cannot access or modify another user's tasks (strict isolation).
5. As a developer, the app uses shared BETTER_AUTH_SECRET for JWT signing/verification.

## Detailed Acceptance Criteria

### 1. Authentication (Better Auth + JWT)
- Frontend: Better Auth configured with JWT plugin enabled.
- Sign-up and sign-in pages at /signup and /login.
- After login, JWT token stored in session/cookies (Better Auth default).
- Every API request from frontend includes Authorization: Bearer <token>.
- Backend: Middleware/dependency verifies JWT using same BETTER_AUTH_SECRET.
- On invalid/missing token → 401 Unauthorized.
- Extract user.id from JWT payload and use it for all task filtering.

### 2. Database (Neon PostgreSQL – backend only)
- Use DATABASE_URL env var (provided Neon URL).
- SQLModel models:
  - User (managed by Better Auth – id: str, email: str, etc.)
  - Task:
    - id: int (PK, auto-increment)
    - user_id: str (FK to users.id, indexed)
    - title: str (not null, max 200 chars)
    - description: str | None (max 1000 chars)
    - completed: bool (default False)
    - created_at: datetime (auto)
    - updated_at: datetime (auto)
- Use SQLModel session dependency for all DB operations.
- All queries filter WHERE user_id = current_user.id

### 3. REST API Endpoints (Backend – exact match)
All endpoints under /api/ and require valid JWT.
- POST /api/tasks
  Body: { "title": str (required), "description": str (optional) }
  → Create task with current_user.id → return created task
- GET /api/tasks
  Query params (optional): status=all|pending|completed
  → Return list of tasks for current user only
- GET /api/tasks/{id}
  → Return single task if owned by current user, else 404/403
- PUT /api/tasks/{id}
  Body: { "title": str (optional), "description": str (optional) }
  → Update if owned, else 403/404
- DELETE /api/tasks/{id}
  → Delete if owned, else 403/404
- PATCH /api/tasks/{id}/complete
  → Toggle completed flag if owned, return updated task

### 4. Frontend UI (Next.js – Best-in-Class Responsive Design)
- Protected layout (/app/dashboard/layout.tsx) checks session → redirect to login if unauthenticated.
- Dashboard page (/app/dashboard/page.tsx):
  - Header with user email + logout
  - Add Task form (title + description)
  - Task list (responsive grid or list)
  - Each task card: title (strikethrough if completed), description, toggle button, delete button, edit button
- Responsive: Mobile (stacked), Tablet/Desktop (grid/cards)
- Use Tailwind CSS for modern, clean look (shadows, hover effects, transitions)
- Loading skeletons + error toasts (optional but recommended)
- Use api client (/lib/api.ts) for all backend calls with JWT auto-attach

### 5. API Client (Frontend)
- Centralized /frontend/lib/api.ts
- Automatically attaches Bearer token from Better Auth session
- Handles 401 → logout/redirect to login
- Methods: getTasks(), createTask(), updateTask(), deleteTask(), toggleComplete()

### 6. Security & Isolation
- Backend enforces ownership on EVERY operation
- No task endpoint allows access without matching user_id
- Frontend never sends user_id in body – backend derives from JWT
- Shared BETTER_AUTH_SECRET used identically in both sides

### 7. Non-Functional Requirements
- Monorepo: frontend/ and backend/ folders
- Qwen Code generates all code (no manual edits)
- Use .qwen/agents/ and .qwen/skills/ for reusable logic
- Environment vars loaded correctly (NEXT_PUBLIC_ for frontend public ones)
- CORS configured in backend for localhost:3000 origin
- No extra features (priorities, due dates, search – save for later)

### Deliverable Checklist for Phase II
- [ ] .spec-kit/config.yaml updated for phase2
- [ ] specs/features/task-crud.md (detailed CRUD + auth)
- [ ] specs/api/rest-endpoints.md (exact endpoints)
- [ ] specs/database/schema.md (Task model + indexes)
- [ ] /frontend/lib/api.ts with JWT
- [ ] Better Auth setup in frontend
- [ ] JWT verification dependency in backend
- [ ] Full CRUD working end-to-end
- [ ] Responsive UI tested
- [ ] User isolation verified (create task as user A → login as B → cannot see A's tasks)

This specification is the single source of truth for Phase II implementation. Qwen Code must generate JWT verification, API client, models, routes, pages, and components strictly following this document and the provided env values.

## Response snapshot

Created feature specification for Phase II full-stack task CRUD with authentication. Branch `002-task-crud-auth` created with spec at `specs/002-task-crud-auth/spec.md`. Specification includes 4 prioritized user stories (authentication, create/view tasks, update/delete tasks, user isolation), 15 functional requirements, key entities (User, Task, Session), and 7 measurable success criteria. Quality validation passed all checklist items.

## Outcome

- ✅ Impact: Feature specification created with complete user scenarios, requirements, and success criteria
- 🧪 Tests: Specification quality validation passed all 16 checklist items
- 📁 Files: specs/002-task-crud-auth/spec.md, specs/002-task-crud-auth/checklists/requirements.md
- 🔁 Next prompts: Run /sp.plan to create technical architecture plan or /sp.clarify for any remaining questions
- 🧠 Reflection: Specification intentionally avoids implementation details (frameworks, APIs) to remain business-focused

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Specification quality checklist PASS (16/16 items)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed to technical planning with /sp.plan
