---
id: 001
title: Phase II Atomic Tasks Generated
stage: tasks
date: 2026-03-22
surface: agent
model: qwen-max
feature: task-crud-auth
branch: 002-task-crud-auth
user: sohailnawaz
command: /sp.tasks
labels: ["tasks", "phase-ii", "implementation", "fullstack", "task-breakdown"]
links:
  spec: specs/002-task-crud-auth/spec.md
  plan: specs/002-task-crud-auth/plan.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-task-crud-auth/tasks.md
tests:
  - Format validation: All tasks follow checklist format
  - Task count verification: 72 total tasks across 7 phases
---

## Prompt

/sp.tasks # SP.tasks – Phase II Atomic Implementation Breakdown (Full-Stack Todo Web App)

Phase: II  
Status: Active  
Version: 1.0  
Date: 2025  
Linked Specification: SP.specification (Phase II)  
Linked Plan: SP.plan (Phase II)  
Linked Constitution: SP.constitution (Phase II)  
Linked Agents: fullstack-crud-agent, frontend-ui-agent, backend-api-agent, jwt-auth-agent, testing-agent, monorepo-orchestrator  
Linked Skills: .qwen/skills/nextjs/skill.md, .qwen/skills/fastapi/skill.md, etc.  
Environment: Neon DB URL, BETTER_AUTH_SECRET, BETTER_AUTH_URL fixed as provided

## Task List (Execute Sequentially – One at a Time)

### T-001: Monorepo & Spec-Kit Setup
- Description: Create full monorepo structure and configure Spec-Kit for Phase II.
- Artifacts:
  - .spec-kit/config.yaml (add phase2 entry)
  - specs/features/task-crud.md
  - specs/api/rest-endpoints.md
  - specs/database/schema.md
  - root CLAUDE.md (adapted for Qwen Code)
  - .qwen/agents/ and .qwen/skills/ folders (already have)
- Expected output: All folders/files exist, config.yaml has phases: phase2 with features [task-crud, authentication]
- Acceptance: Qwen Code can reference @specs/... correctly

### T-002: Backend – Database Connection & Models
- Description: Setup Neon DB connection and define SQLModel Task model.
- Artifacts: /backend/db.py, /backend/models.py
- Expected output:
  - db.py: create_engine(DATABASE_URL), get_db dependency
  - models.py: Task class with user_id: str (Indexed), title, description, completed, timestamps
- Acceptance: Qwen Code can run create_all() without errors (test locally)

### T-003: Backend – JWT Authentication Dependency
- Description: Implement get_current_user dependency with JWT verification.
- Artifacts: /backend/dependencies.py
- Expected output:
  - Use jose.jwt.decode with BETTER_AUTH_SECRET
  - HTTPBearer security scheme
  - Return User(id: str, email: str)
  - Raise 401 on invalid/expired/missing token
- Acceptance: Test with invalid token → 401, valid token → user.id extracted

### T-004: Backend – Task CRUD Router & Endpoints
- Description: Create full tasks router with all 6 endpoints.
- Artifacts: /backend/routes/tasks.py, /backend/main.py (include_router)
- Expected output:
  - APIRouter(prefix="/api/tasks")
  - All endpoints use Depends(get_current_user), Depends(get_db)
  - Filter WHERE user_id == current_user.id
  - Ownership check before update/delete/toggle → 403 if mismatch
  - Pydantic schemas: TaskCreate, TaskRead, TaskUpdate
- Acceptance: All endpoints documented in OpenAPI (/docs), basic curl tests pass

### T-005: Backend – CORS & Main App Config
- Description: Configure CORS and basic app settings.
- Artifacts: /backend/main.py
- Expected output:
  - CORS middleware allow origin http://localhost:3000
  - uvicorn main:app --reload --port 8000 ready
- Acceptance: Frontend can call backend without CORS errors

### T-006: Frontend – Better Auth + JWT Setup
- Description: Install & configure Better Auth with JWT plugin.
- Artifacts: /frontend/lib/auth.ts (or app/providers.tsx), package.json deps
- Expected output:
  - better-auth/nextjs installed
  - JWT enabled, secret from env
  - signIn, signUp, signOut, useSession hooks ready
- Acceptance: /login and /signup pages work, token generated on login

### T-007: Frontend – API Client with JWT Auto-Attach
- Description: Build centralized API fetcher with token attachment.
- Artifacts: /frontend/lib/api.ts
- Expected output:
  - fetchWithAuth function gets token from useSession()
  - Adds Authorization: Bearer <token>
  - Methods for getTasks, createTask, updateTask, deleteTask, toggleComplete
  - Handle 401 → signOut & redirect
- Acceptance: API calls include token, 401 triggers logout

### T-008: Frontend – Auth Pages & Protected Layout
- Description: Create login/signup pages and protected dashboard layout.
- Artifacts: /frontend/app/login/page.tsx, /frontend/app/signup/page.tsx, /frontend/app/dashboard/layout.tsx
- Expected output:
  - Login/Signup forms using Better Auth
  - Dashboard layout: session check → redirect to login if null
  - Header with user email + logout button
- Acceptance: Unauthenticated → redirect, authenticated → dashboard visible

### T-009: Frontend – Task UI Components
- Description: Build reusable UI components for tasks.
- Artifacts: /frontend/components/todo/TaskCard.tsx, TaskForm.tsx, TaskList.tsx
- Expected output:
  - TaskCard: title (strikethrough if completed), desc, toggle/delete buttons
  - TaskForm: input for title + textarea for desc + submit
  - TaskList: responsive grid/list of TaskCards
  - Tailwind for modern look (cards, hover, transitions)
- Acceptance: Components render correctly with mock data

### T-010: Frontend – Dashboard Page Integration
- Description: Connect dashboard to API for full CRUD flow.
- Artifacts: /frontend/app/dashboard/page.tsx
- Expected output:
  - Fetch tasks on mount (useEffect or React Query)
  - Add form → createTask → refresh list
  - Each task: toggle → toggleComplete, delete → deleteTask, edit (optional)
  - Loading/error states
  - Responsive layout
- Acceptance: End-to-end: login → see/add/edit/delete own tasks only

### T-011: End-to-End Testing & Validation
- Description: Verify full integration and user isolation.
- Artifacts: Manual checklist in README.md
- Expected output:
  - Signup user A → create tasks → logout
  - Signup user B → cannot see A's tasks
  - Toggle/delete works only for own
  - Mobile view responsive
  - No crashes on bad token/inputs
- Acceptance: All 5 basic features + auth/isolation working

### T-012: Final Polish & Submission Prep
- Description: README, docker-compose, Vercel notes.
- Artifacts: README.md, docker-compose.yml
- Expected output:
  - Setup instructions
  - Env vars list
  - Vercel deployment guide (frontend only)
  - Demo video checklist
- Acceptance: Ready for hackathon submission (GitHub + Vercel link + video)

Execution Order: T-001 → T-012
Each task must be completed and tested before next.
Qwen Code generates code per task only – reference agents/skills where needed.
No extra features allowed in Phase II.

## Response snapshot

Generated comprehensive tasks.md with 72 atomic tasks organized into 7 phases aligned with user stories from spec.md. Tasks follow strict checklist format with IDs, parallel markers, story labels, and exact file paths. Dependency graph shows execution order with parallel opportunities identified. MVP scope defined as first 30 tasks (Phases 1-3: Setup + Foundational + Auth).

## Outcome

- ✅ Impact: Actionable task list created for Phase II implementation with clear execution order
- 🧪 Tests: Format validation passed - all 72 tasks follow checklist format with IDs, story labels, file paths
- 📁 Files: specs/002-task-crud-auth/tasks.md
- 🔁 Next prompts: Run /sp.implement to start executing tasks sequentially, or /sp.analyze for consistency check
- 🧠 Reflection: Tasks organized by user story enable independent implementation and testing - each story is an MVP increment

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Format validation PASS (72/72 tasks correctly formatted)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin implementation with /sp.implement starting from T001
