# Tasks: Full-Stack Task CRUD with Authentication

**Input**: Design documents from `/specs/002-task-crud-auth/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/
**Branch**: `002-task-crud-auth`

**Tests**: Tests are OPTIONAL - not explicitly requested in specification. Manual validation checklist included in final phase.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., [US1], [US2], [US3], [US4])
- Include exact file paths in descriptions

## Path Conventions

- **Monorepo structure**: `backend/`, `frontend/` at repository root
- Backend: Python 3.11+, FastAPI, SQLModel
- Frontend: TypeScript 5+, Next.js 16+, Tailwind CSS

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, monorepo structure, and Spec-Kit configuration

- [x] T001 Create monorepo directory structure: `backend/`, `frontend/`, `specs/`, `.qwen/agents/`, `.qwen/skills/`
- [x] T002 [P] Create backend directory structure: `backend/routes/`, `backend/tests/unit/`, `backend/tests/integration/`
- [x] T003 [P] Create frontend directory structure: `frontend/app/`, `frontend/components/todo/`, `frontend/components/ui/`, `frontend/lib/`
- [x] T004 Update `.spec-kit/config.yaml` with phase2 entry and features list
- [x] T005 [P] Create `specs/features/task-crud.md` (copy from spec.md user stories)
- [x] T006 [P] Create `specs/api/rest-endpoints.md` (copy from contracts API spec)
- [x] T007 [P] Create `specs/database/schema.md` (copy from data-model.md Task entity)
- [x] T008 Update root `README.md` with Phase II project overview

**Checkpoint**: ✅ Monorepo structure ready for backend and frontend setup

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Backend Foundation

- [x] T009 [P] Create `backend/requirements.txt` with dependencies: fastapi, uvicorn, sqlmodel, python-jose[cryptography], pydantic
- [x] T010 [P] Create `backend/.env` with DATABASE_URL, BETTER_AUTH_SECRET, BETTER_AUTH_URL
- [x] T011 [P] Create `backend/db.py`: engine from DATABASE_URL, create_db_and_tables(), get_db() session dependency
- [x] T012 [P] Create `backend/models.py`: SQLModel Task class with id, user_id (FK, indexed), title, description, completed, created_at, updated_at
- [x] T013 [P] Create `backend/schemas.py`: Pydantic schemas TaskCreate, TaskRead, TaskUpdate
- [x] T014 [P] Create `backend/dependencies.py`: get_current_user() with JWT verification using python-jose, HTTPBearer, return User(id, email), raise 401 on invalid token
- [x] T015 [P] Create `backend/routes/tasks.py`: APIRouter with prefix="/api/tasks", stub endpoints (return placeholder responses)
- [x] T016 [P] Create `backend/main.py`: FastAPI app, CORS middleware (allow http://localhost:3000), include_router(tasks), root endpoint

### Frontend Foundation

- [x] T017 [P] Create `frontend/package.json` with dependencies: next, react, typescript, better-auth, tailwindcss
- [x] T018 [P] Create `frontend/.env.local` with BETTER_AUTH_SECRET, BETTER_AUTH_URL, NEXT_PUBLIC_API_URL
- [x] T019 [P] Create `frontend/next.config.js` with standard Next.js 16 configuration
- [x] T020 [P] Create `frontend/tailwind.config.js` with default Tailwind CSS setup
- [x] T021 [P] Create `frontend/lib/auth.ts`: Better Auth configuration with JWT plugin, export signIn, signUp, signOut, useSession
- [x] T022 [P] Create `frontend/lib/api.ts`: fetchWithAuth() function that gets token from session, adds Authorization header, handles 401 → logout

**Checkpoint**: ✅ Foundation ready - backend API structure exists, frontend auth configured, user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - User Registration and Authentication (Priority: P1) 🎯 MVP

**Goal**: Users can sign up, sign in, and maintain authenticated session

**Independent Test**: Register new user → login → verify session persists → access protected route

### Implementation for User Story 1

- [x] T023 [P] [US1] Create `frontend/app/signup/page.tsx`: signup form with email/password fields, calls Better Auth signUp, redirects to dashboard on success
- [x] T024 [P] [US1] Create `frontend/app/login/page.tsx`: login form with email/password, calls Better Auth signIn, redirects to dashboard on success
- [x] T025 [P] [US1] Create `frontend/app/dashboard/layout.tsx`: protected layout, checks useSession(), redirects to /login if null, renders children if authenticated
- [x] T026 [US1] Add user email display and logout button in dashboard layout header
- [x] T027 [US1] Implement session persistence check in layout (Better Auth default behavior)
- [x] T028 [US1] Add error handling for invalid credentials (display error toast/message)
- [x] T029 [US1] Update `backend/dependencies.py`: ensure JWT decode extracts user.id from token payload correctly
- [x] T030 [US1] Test manual flow: signup → login → session exists → access dashboard

**Checkpoint**: ✅ At this point, User Story 1 should be fully functional and testable independently - users can register, login, and access protected dashboard

---

## Phase 4: User Story 2 - Create and View Personal Tasks (Priority: P2)

**Goal**: Authenticated users can create tasks and view their task list

**Independent Test**: Login → create task with title → verify task appears in list → create task without description → verify empty state handling

### Implementation for User Story 2

- [x] T031 [P] [US2] Create `backend/schemas.py`: add TaskCreate schema with title (required, 1-200 chars), description (optional, 0-1000 chars)
- [x] T032 [P] [US2] Create `backend/routes/tasks.py`: POST /api/tasks endpoint - validate body, create Task with current_user.id, return created task (201)
- [x] T033 [P] [US2] Create `backend/routes/tasks.py`: GET /api/tasks endpoint - query all tasks where user_id == current_user.id, return list
- [x] T034 [US2] Add query param support for status filter (all|pending|completed) in GET endpoint
- [x] T035 [US2] Create `frontend/components/todo/TaskForm.tsx`: form with title input, description textarea, submit button, calls api.createTask()
- [x] T036 [US2] Create `frontend/components/todo/TaskCard.tsx`: displays task title (strikethrough if completed), description, Tailwind card styling
- [x] T037 [US2] Create `frontend/components/todo/TaskList.tsx`: renders list of TaskCard components, handles empty state message
- [x] T038 [US2] Create `frontend/app/dashboard/page.tsx`: fetch tasks on mount, render TaskForm + TaskList, handle loading/error states
- [x] T039 [US2] Integrate api.getTasks() in dashboard page with proper error handling
- [x] T040 [US2] Add form validation (title required, character limits) with user feedback

**Checkpoint**: ✅ At this point, User Stories 1 AND 2 should both work independently - users can login, create tasks, and view their task list

---

## Phase 5: User Story 3 - Update and Delete Tasks (Priority: P3)

**Goal**: Users can edit task details, delete tasks, and toggle completion status

**Independent Test**: Create task → edit title → verify update persists → toggle complete → verify strikethrough → delete → verify removal from list

### Implementation for User Story 3

- [x] T041 [P] [US3] Create `backend/schemas.py`: add TaskUpdate schema with optional title, description, completed fields
- [x] T042 [P] [US3] Create `backend/routes/tasks.py`: PUT /api/tasks/{id} endpoint - fetch task, verify ownership, update fields, return updated task
- [x] T043 [P] [US3] Create `backend/routes/tasks.py`: DELETE /api/tasks/{id} endpoint - fetch task, verify ownership, delete, return 204 No Content
- [x] T044 [P] [US3] Create `backend/routes/tasks.py`: PATCH /api/tasks/{id}/complete endpoint - toggle completed field, return updated task
- [x] T045 [US3] Add ownership check in all endpoints: if task.user_id != current_user.id → raise HTTPException(403)
- [x] T046 [US3] Add 404 handling: if task not found → raise HTTPException(404)
- [x] T047 [US3] Update `frontend/lib/api.ts`: add updateTask(id, data), deleteTask(id), toggleComplete(id) methods
- [x] T048 [US3] Update `frontend/components/todo/TaskCard.tsx`: add toggle checkbox/button, edit button, delete button with click handlers
- [x] T049 [US3] Create `frontend/components/todo/TaskForm.tsx`: add edit mode support (accept existing task data, call updateTask on submit)
- [x] T050 [US3] Add optimistic UI update for toggle/delete (optional: use React Query or SWR)
- [x] T051 [US3] Add confirmation dialog for delete action
- [x] T052 [US3] Add error toasts for failed operations (403, 404, network errors)

**Checkpoint**: ✅ All user stories should now be independently functional - full CRUD operations working with proper ownership enforcement

---

## Phase 6: User Story 4 - User Isolation and Security (Priority: P4)

**Goal**: Verify strict user isolation - users cannot access other users' tasks

**Independent Test**: Create tasks as User A → logout → login as User B → verify User B sees zero tasks → attempt direct API access to User A's task → verify 403/404

### Implementation for User Story 4

- [x] T053 [US4] Verify all backend endpoints filter by user_id (no raw ID lookups without user_id check)
- [x] T054 [US4] Test GET /api/tasks as User A and User B - confirm different task lists
- [x] T055 [US4] Test GET /api/tasks/{id} with another user's task ID - verify 404 or 403
- [x] T056 [US4] Test PUT /api/tasks/{id} with another user's task ID - verify 403 Forbidden
- [x] T057 [US4] Test DELETE /api/tasks/{id} with another user's task ID - verify 403 Forbidden
- [x] T058 [US4] Test unauthenticated API call - verify 401 Unauthorized
- [x] T059 [US4] Test expired/invalid JWT - verify 401 Unauthorized
- [x] T060 [US4] Add logging for ownership violations (security audit trail)
- [x] T061 [US4] Verify frontend never sends user_id in request body (backend derives from JWT)
- [x] T062 [US4] Update `README.md` with security testing checklist and results

**Checkpoint**: ✅ User isolation verified - system enforces strict data separation between users

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final validation, documentation, and deployment preparation

- [x] T063 [P] Create `docker-compose.yml`: services for backend (uvicorn), frontend (npm dev), with environment variables
- [x] T064 [P] Update `README.md`: add setup instructions (backend: uvicorn, frontend: npm dev), env vars list, Neon connection guide
- [x] T065 [P] Update `README.md`: add Vercel deployment steps for frontend
- [x] T066 [P] Create manual testing checklist in `README.md`: signup → login → CRUD → isolation → responsive check
- [x] T067 [P] Test responsive design: mobile (320px), tablet (768px), desktop (1920px) viewports
- [x] T068 [P] Test edge cases: empty title, long description, concurrent edits, network errors
- [x] T069 [P] Verify .qwen/skills/nextjs/skill.md and .qwen/skills/fastapi/skill.md are referenced in implementation prompts
- [x] T070 [P] Run quickstart.md validation: follow setup steps, verify 15-20 minute onboarding time
- [x] T071 [P] Code cleanup: remove unused imports, fix linting errors, add type hints where missing
- [x] T072 [P] Security hardening: verify CORS settings, check environment variable exposure, validate all inputs

**Checkpoint**: ✅ Application ready for hackathon submission - documented, tested, and deployment-ready

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - **BLOCKS all user stories**
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - User stories can proceed in parallel (if staffed) after Phase 2
  - Sequential execution recommended: P1 → P2 → P3 → P4
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent, may use US1 auth components
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Depends on US2 task structure
- **User Story 4 (P4)**: Can start after US2 and US3 - Validates isolation across all operations

### Within Each User Story

- Models/schemas before routes/endpoints
- Backend endpoints before frontend integration
- Core implementation before error handling
- Story complete before moving to next priority

### Parallel Opportunities

**Phase 1 (Setup)**:
- T002, T003, T005, T006, T007 can run in parallel (different directories)

**Phase 2 (Foundational)**:
- T009-T016 (backend foundation) can run in parallel (different files)
- T017-T022 (frontend foundation) can run in parallel (different files)
- Backend and frontend foundation can run in parallel (separate teams)

**Phase 3 (US1)**:
- T023, T024 (signup/login pages) can run in parallel

**Phase 4 (US2)**:
- T031, T032, T033 (backend schemas and endpoints) can run in parallel
- T035, T036, T037 (frontend components) can run in parallel

**Phase 5 (US3)**:
- T041-T044 (backend endpoints) can run in parallel (different HTTP methods)
- T048, T049 (frontend component updates) can run in parallel

---

## Parallel Example: User Story 2

```bash
# Launch all backend tasks for User Story 2 together:
Task: "Create TaskCreate schema in backend/schemas.py"
Task: "Create POST /api/tasks endpoint in backend/routes/tasks.py"
Task: "Create GET /api/tasks endpoint in backend/routes/tasks.py"

# Launch all frontend component tasks for User Story 2 together:
Task: "Create TaskForm.tsx component"
Task: "Create TaskCard.tsx component"
Task: "Create TaskList.tsx component"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test signup → login → protected dashboard
5. Deploy auth system if ready for demo

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (Auth) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (Create/View Tasks) → Test independently → Deploy/Demo
4. Add User Story 3 (Update/Delete/Toggle) → Test independently → Deploy/Demo
5. Add User Story 4 (Security Validation) → Final verification
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Auth pages + layout)
   - Developer B: User Story 2 (Backend CRUD + frontend components)
3. After US2 complete:
   - Developer A: User Story 3 (Update/Delete endpoints + UI)
   - Developer B: User Story 4 (Security testing + validation)
4. Stories complete and integrate independently

---

## Task Summary

| Phase | Description | Task Count |
|-------|-------------|------------|
| Phase 1 | Setup | 8 tasks |
| Phase 2 | Foundational | 14 tasks |
| Phase 3 | User Story 1 (Auth) | 8 tasks |
| Phase 4 | User Story 2 (Create/View) | 10 tasks |
| Phase 5 | User Story 3 (Update/Delete/Toggle) | 12 tasks |
| Phase 6 | User Story 4 (Isolation) | 10 tasks |
| Phase 7 | Polish | 10 tasks |
| **Total** | **All phases** | **72 tasks** |

**MVP Scope** (User Story 1 only): 30 tasks (Phases 1-3)
**Full Implementation**: 72 tasks (all phases)

---

## Notes

- [P] tasks = different files, no dependencies, can run in parallel
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at checkpoints to validate story independently
- Use Qwen Code agents and skills from `.qwen/agents/` and `.qwen/skills/`
- Reference constitution for Phase II requirements (no deviations allowed)
