---
id: 001
title: Phase II Implementation Plan Created
stage: plan
date: 2026-03-22
surface: agent
model: qwen-max
feature: task-crud-auth
branch: 002-task-crud-auth
user: sohailnawaz
command: /sp.plan
labels: ["plan", "phase-ii", "architecture", "fullstack", "authentication"]
links:
  spec: specs/002-task-crud-auth/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-task-crud-auth/plan.md
  - specs/002-task-crud-auth/research.md
  - specs/002-task-crud-auth/data-model.md
  - specs/002-task-crud-auth/quickstart.md
  - specs/002-task-crud-auth/contracts/rest-api.yaml
  - QWEN.md
tests:
  - Constitution check passed (6 gates)
  - Post-Phase 1 re-check passed
---

## Prompt

/sp.plan # SP.plan – Phase II Implementation Approach (Full-Stack Todo Web Application)

Phase: II  
Status: Active  
Version: 1.0  
Date: 2025  
Linked Specification: SP.specification (Phase II)  
Linked Constitution: SP.constitution (Phase II)  
Environment Fixed:  
- DATABASE_URL: postgresql://neondb_owner:npg_iZKl84fUYBkg@ep-orange-flower-a7frlsz8-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require  
- BETTER_AUTH_SECRET: zUbHH0fuh2m7hK7AbMzblkaQzo26f7w3  
- BETTER_AUTH_URL: http://localhost:3000  
- NEXT_PUBLIC_API_URL: http://localhost:8000  

## High-Level Architecture Overview
Monorepo structure:
- /frontend/ → Next.js 16+ App Router app (UI + Better Auth + API client)
- /backend/ → FastAPI + SQLModel + Neon Postgres (REST API + JWT verification)
- /.qwen/ → agents/ and skills/ folders for Qwen Code reusable intelligence
- /specs/ → features/, api/, database/, ui/
- Root: .spec-kit/config.yaml, CLAUDE.md (adapted for Qwen), README.md, docker-compose.yml

Frontend ↔ Backend communication:
- Frontend → HTTP requests to http://localhost:8000/api/... with Bearer JWT
- Backend → verifies JWT → extracts user.id → filters all data by user_id
- Neon DB used only by backend (DATABASE_URL env)

## Component Breakdown

### 1. Backend (FastAPI + SQLModel)
- Entry point: /backend/main.py (FastAPI app, CORS, routers include)
- Database: /backend/db.py (engine from DATABASE_URL, session dependency)
- Models: /backend/models.py
  - Task (SQLModel): id, user_id (str), title, description, completed, created_at, updated_at
- Schemas: /backend/schemas.py (Pydantic: TaskCreate, TaskRead, TaskUpdate)
- Dependencies: /backend/dependencies.py
  - get_db(): Session
  - get_current_user(): User (from JWT via HTTPBearer + jose.decode)
- Routes: /backend/routes/tasks.py (APIRouter prefix="/api/tasks")
  - All endpoints use Depends(get_current_user) + Depends(get_db)
  - Filter: where(Task.user_id == current_user.id)
  - Ownership check: if task.user_id != current_user.id → 403 Forbidden
- Middleware: optional global JWT check (or per-route dependency)

### 2. Frontend (Next.js App Router)
- Auth setup: /frontend/lib/auth.ts or app/providers.tsx (Better Auth config with JWT)
- API Client: /frontend/lib/api.ts
  - fetchWithAuth() → gets session token → adds Authorization: Bearer
  - Methods: getTasks(), createTask(), updateTask(id, data), deleteTask(id), toggleComplete(id)
- Protected layout: /frontend/app/dashboard/layout.tsx
  - Check session → redirect to /login if not authenticated
- Pages:
  - /app/login/page.tsx → Better Auth signIn form
  - /app/signup/page.tsx → signUp form
  - /app/dashboard/page.tsx → task list + add form
  - /app/dashboard/[id]/edit/page.tsx (optional dynamic edit)
- Components:
  - /components/todo/TaskCard.tsx (client component: title, desc, toggle/delete buttons)
  - /components/todo/TaskForm.tsx (add/edit form)
  - /components/ui/ (Button, Input, Card, etc. – Tailwind styled)
- Global styles + Tailwind config for modern, responsive UI (grid on desktop, stack on mobile)

### 3. Integration Flow
1. User logs in → Better Auth issues JWT → stored in session
2. Dashboard loads → api.getTasks() → sends Bearer token → backend verifies → returns user's tasks
3. Create task → api.createTask({title, description}) → backend inserts with user_id
4. Toggle/Delete/Update → same: frontend sends request → backend checks ownership
5. Logout → signOut() → redirect to login

### 4. Development & Testing Sequence
1. Setup monorepo + .spec-kit/config.yaml + env files
2. Backend first:
   - DATABASE_URL connection + SQLModel init
   - JWT dependency + get_current_user
   - Task model + CRUD router
   - Test endpoints with curl/Postman (with/without token)
3. Frontend:
   - Better Auth install + config (JWT enabled)
   - API client with token attachment
   - Auth pages + protected dashboard
   - Task UI components + API integration
4. End-to-end:
   - Signup → login → create task → verify only own tasks visible
   - Try cross-user access → 403/404
   - Responsive check (browser dev tools mobile view)

### 5. Key Decisions & Patterns
- JWT secret shared via env (BETTER_AUTH_SECRET) – same value both sides
- Backend derives user_id from token – frontend never sends user_id
- Optimistic UI updates optional (use React Query/SWR for better UX)
- Error handling: frontend shows toasts (e.g. "Unauthorized – please login")
- CORS: allow origin http://localhost:3000 in backend
- No extra auth/DB calls – keep simple for Phase II

### 6. Qwen Code Delegation
- Use agents/subagents from .qwen/agents/
- Use skills from .qwen/skills/ (nextjs/skill.md etc.)
- Prompt example: "Using backend-api-agent and jwt-auth-agent, implement the tasks router with Neon DB integration"

This plan is derived strictly from SP.constitution and SP.specification.  
No deviation allowed without updating those files first.
All code generation must follow this plan when executed by Qwen Code.

## Response snapshot

Completed Phase 1 planning for 002-task-crud-auth feature. Created comprehensive implementation plan with constitution check (6 gates passed), research document (7 technical decisions documented), data model (SQLModel entities with user isolation), API contracts (OpenAPI schema), and quickstart guide. Updated Qwen agent context with Phase II technology stack. All design artifacts comply with constitutional requirements.

## Outcome

- ✅ Impact: Phase 1 planning complete with all design artifacts ready for task creation
- 🧪 Tests: Constitution check passed (6/6 gates), Post-Phase 1 re-check passed
- 📁 Files: plan.md, research.md, data-model.md, quickstart.md, contracts/rest-api.yaml, QWEN.md updated
- 🔁 Next prompts: Run /sp.tasks to break plan into implementable tasks
- 🧠 Reflection: All technical decisions pre-determined by constitution, no clarifications needed

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Constitution check PASS (6/6 gates)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed to task creation with /sp.tasks
