---
id: 001
title: Phase II Constitution Update
stage: constitution
date: 2026-03-22
surface: agent
model: qwen-max
feature: phase-ii-setup
branch: main
user: sohailnawaz
command: /sp.constitution
labels: ["constitution", "phase-ii", "governance", "architecture"]
links:
  spec: specs/001-task-crud/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - Manual validation of constitution structure
---

## Prompt

/sp.constitution # SP.constitution – Phase II (Full-Stack Web Todo Application)

Phase: II  
Status: Active  
Version: 1.0  
Date: 2025  
Linked Specifications: specs/features/task-crud.md, specs/api/rest-endpoints.md, specs/database/schema.md  
Linked Agents: fullstack-crud-agent, frontend-ui-agent, backend-api-agent, jwt-auth-agent, testing-agent, monorepo-orchestrator  
Linked Skills: .qwen/skills/nextjs/skill.md (and others)

## Core Principles
- Strict Spec-Driven Development only  
  → No manual code writing is allowed. Every line of code, file creation, or modification must be generated or guided directly from approved specifications, plans, and tasks.
- Use Qwen Code (not Claude Code) as the primary implementation agent.
- Constitution > Specification > Plan > Tasks > Implementation (strict hierarchy of authority).
- Human refines specs and tasks → Qwen Code implements across the monorepo.
- Monorepo structure is mandatory (as defined in the hackathon guide).

## Phase II Non-Negotiable Rules
- Technology Stack (exactly as required):
  - Frontend: Next.js 16+ (App Router), TypeScript, Tailwind CSS
  - Backend: Python FastAPI, SQLModel ORM, Neon Serverless PostgreSQL
  - Authentication: Better Auth (frontend) with JWT plugin → JWT verification in FastAPI backend
  - Database: Neon Postgres only; tasks table must have user_id foreign key to users.id
- Project Structure (monorepo only):
  - Root: .qwen/ (for Qwen-specific configs, agents, skills), .spec-kit/config.yaml, specs/, CLAUDE.md (adapted for Qwen), README.md
  - /frontend/ → Next.js app
  - /backend/ → FastAPI app
  - /specs/ → organized subfolders (features/, api/, database/, ui/)
  - /.qwen/skills/ → reusable skills (nextjs/, fastapi/, todo-crud/, etc.)
  - /.qwen/agents/ → reusable agents/subagents
- Authentication & Security:
  - Better Auth issues JWT on frontend login/signup
  - Shared secret: BETTER_AUTH_SECRET environment variable (same value in frontend and backend)
  - Backend: Verify JWT using python-jose or PyJWT; extract user.id
  - Every API endpoint MUST enforce user ownership (filter by user_id == current_user.id)
  - Return 401 Unauthorized on missing/invalid token
  - Return 403 Forbidden or 404 on ownership violation
- API Endpoints (exact match required):
  - GET /api/{user_id}/tasks (or /api/tasks with JWT user_id)
  - POST /api/{user_id}/tasks
  - GET /api/{user_id}/tasks/{id}
  - PUT /api/{user_id}/tasks/{id}
  - DELETE /api/{user_id}/tasks/{id}
  - PATCH /api/{user_id}/tasks/{id}/complete
- Frontend Rules:
  - All API calls via centralized client (/lib/api.ts) with automatic Bearer token attachment
  - Protected routes: use session check in layouts or middleware
  - Responsive UI with Tailwind (mobile + desktop)
- Backend Rules:
  - Use SQLModel for models and queries
  - Dependency injection for DB session and current_user
  - Pydantic models for request/response
  - HTTPException for errors
- Reusable Intelligence (Bonus Goal):
  - Leverage .qwen/agents/ and .qwen/skills/ for cross-phase reuse
  - Skills and agents must be called explicitly in prompts to Qwen Code
- Forbidden in Phase II:
  - Any other auth system
  - Direct frontend-to-database access
  - Non-monorepo structure
  - Advanced features (recurring tasks, priorities, search, voice, Urdu – save for later phases)
  - Manual code edits outside Qwen Code workflow

## Quality & Acceptance Gates
- All 5 basic CRUD operations fully functional as web app
- User can signup, signin, create/view/update/delete/toggle only their own tasks
- Unauthorized access blocked (401/403)
- Data isolation strictly enforced
- Responsive design tested on mobile view
- No crashes on invalid inputs/tokens
- README.md includes:
  - Setup instructions (docker-compose up, env vars, Neon connection)
  - Vercel deployment steps for frontend
  - How to run backend locally (uvicorn)
- Bonus readiness: At least one agent and one skill actively used in implementation

This constitution is the supreme rule for all Phase II decisions.  
Any proposed change that violates these rules must first update this file before proceeding.

## Response snapshot

Updated constitution from Phase I (CLI, in-memory, no dependencies) to Phase II (full-stack web app with monorepo, authentication, and database). Major version bump from 1.0.0 to 2.0.0 due to backward-incompatible changes.

## Outcome

- ✅ Impact: Constitution successfully migrated to Phase II with new technology stack, monorepo structure, authentication requirements, and API endpoint specifications
- 🧪 Tests: Manual validation of constitution structure completed
- 📁 Files: .specify/memory/constitution.md updated with Sync Impact Report
- 🔁 Next prompts: Review and update templates for Phase II alignment, begin Phase II specification work
- 🧠 Reflection: Phase II represents a complete architectural shift requiring careful template synchronization

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual validation PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Update plan-template.md, spec-template.md, and tasks-template.md for Phase II compatibility
