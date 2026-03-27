# Research: Full-Stack Task CRUD with Authentication

**Feature**: 002-task-crud-auth  
**Date**: 2026-03-22  
**Purpose**: Document technical decisions and best practices for Phase II implementation

## Overview

All technical decisions are pre-determined by the Phase II constitution. This research document confirms best practices and implementation patterns for the mandated technology stack.

---

## Decision 1: Authentication Flow with Better Auth JWT

**Decision**: Use Better Auth with JWT plugin on frontend, verify tokens in backend using python-jose

**Rationale**: 
- Constitution mandates Better Auth for frontend authentication
- JWT provides stateless authentication suitable for REST API
- Shared secret (BETTER_AUTH_SECRET) enables both sides to sign/verify tokens
- python-jose is the standard library for JWT operations in Python/FastAPI

**Alternatives Considered**:
- Session-based auth: Rejected - requires server-side session storage, violates stateless API principle
- OAuth2 providers: Rejected - overkill for Phase II, save for later phases
- Custom JWT implementation: Rejected - Better Auth provides battle-tested, secure implementation

**Best Practices**:
1. Store JWT in httpOnly cookies for security (Better Auth default)
2. Always verify token signature and expiration on backend
3. Extract user.id from JWT payload - never trust client-sent user_id
4. Use HTTPS in production (http://localhost for development)
5. Implement token refresh strategy if sessions expire

---

## Decision 2: Database Schema with User Isolation

**Decision**: Task model with user_id foreign key to users.id, indexed for query performance

**Rationale**:
- Constitution mandates Neon PostgreSQL as database
- SQLModel provides ORM with Pydantic integration for FastAPI
- Foreign key ensures referential integrity
- Index on user_id enables efficient filtering by current user

**Schema Structure**:
```python
class Task(SQLModel, table=True):
    __tablename__ = "tasks"
    
    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True, nullable=False)
    title: str = Field(max_length=200, nullable=False)
    description: str | None = Field(default=None, max_length=1000)
    completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

**Best Practices**:
1. Always filter by user_id in every query (enforced by dependency injection)
2. Use cascade delete if users table supports it
3. Add composite indexes if querying by (user_id, completed) frequently
4. Use datetime.utcnow for automatic timestamps

---

## Decision 3: API Endpoint Design (RESTful CRUD)

**Decision**: RESTful endpoints under /api/tasks with JWT required on all routes

**Rationale**:
- Constitution specifies exact endpoint structure
- RESTful design is standard for web APIs
- Centralized authentication via dependency injection
- Consistent error responses (401, 403, 404)

**Endpoint Summary**:
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | /api/tasks | Create new task | Required |
| GET | /api/tasks | List user's tasks | Required |
| GET | /api/tasks/{id} | Get single task | Required |
| PUT | /api/tasks/{id} | Update task | Required |
| DELETE | /api/tasks/{id} | Delete task | Required |
| PATCH | /api/tasks/{id}/complete | Toggle completion | Required |

**Best Practices**:
1. Use HTTPException for consistent error responses
2. Return 404 (not 403) for non-existent tasks to avoid information leakage
3. Validate request bodies with Pydantic schemas
4. Use status_code=201 for POST (resource created)
5. Return 204 No Content for successful DELETE

---

## Decision 4: Frontend API Client Pattern

**Decision**: Centralized API client (/lib/api.ts) with automatic JWT attachment

**Rationale**:
- Single source of truth for API calls
- Automatic token handling reduces boilerplate
- Centralized error handling (401 → logout)
- Easier to test and maintain

**Implementation Pattern**:
```typescript
// /frontend/lib/api.ts
export async function fetchWithAuth(url: string, options: RequestInit = {}) {
  const session = await getSession(); // Better Auth
  const token = session?.accessToken;
  
  const response = await fetch(url, {
    ...options,
    headers: {
      ...options.headers,
      'Content-Type': 'application/json',
      'Authorization': token ? `Bearer ${token}` : '',
    },
  });
  
  if (response.status === 401) {
    // Redirect to login
    window.location.href = '/login';
  }
  
  return response.json();
}
```

**Best Practices**:
1. Abstract all API calls through this client
2. Handle network errors gracefully with user feedback
3. Use React Query or SWR for caching and optimistic updates (optional)
4. Implement request deduplication for concurrent calls

---

## Decision 5: CORS Configuration for Local Development

**Decision**: Backend CORS allows http://localhost:3000 origin with credentials

**Rationale**:
- Frontend runs on port 3000 (Next.js default)
- Backend runs on port 8000 (FastAPI default)
- CORS required for cross-origin requests
- Credentials needed for httpOnly cookies

**Configuration**:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Best Practices**:
1. Restrict to specific origin in production (not *)
2. Allow credentials for cookie-based auth
3. Limit allowed methods to actual needs (GET, POST, PUT, DELETE, PATCH)
4. Document CORS requirements in README

---

## Decision 6: Environment Variable Management

**Decision**: Use .env files for local development, docker-compose for orchestration

**Rationale**:
- Constitution specifies fixed environment variables
- BETTER_AUTH_SECRET must match between frontend and backend
- DATABASE_URL is backend-only (Neon connection)
- NEXT_PUBLIC_API_URL tells frontend where backend lives

**Required Variables**:
```bash
# Backend (.env)
DATABASE_URL=postgresql://neondb_owner:npg_iZKl84fUYBkg@ep-orange-flower-a7frlsz8-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require
BETTER_AUTH_SECRET=zUbHH0fuh2m7hK7AbMzblkaQzo26f7w3
BETTER_AUTH_URL=http://localhost:3000

# Frontend (.env.local)
BETTER_AUTH_SECRET=zUbHH0fuh2m7hK7AbMzblkaQzo26f7w3
BETTER_AUTH_URL=http://localhost:3000
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Best Practices**:
1. Never commit .env files to git (add to .gitignore)
2. Use docker-compose.yml for containerized deployment
3. Document all required variables in README
4. Use different secrets for production

---

## Decision 7: Monorepo Structure

**Decision**: Separate frontend/ and backend/ directories with shared specs/

**Rationale**:
- Constitution mandates monorepo structure
- Clear separation of concerns
- Independent deployment possible
- Shared documentation in specs/

**Key Directories**:
- `/backend/` - FastAPI application, database models, API routes
- `/frontend/` - Next.js application, components, Better Auth
- `/specs/` - Feature specifications, API contracts, database schemas
- `/.qwen/` - Reusable skills and agents for Qwen Code
- `/.specify/` - Spec-Driven Development templates and scripts

**Best Practices**:
1. Keep backend and frontend dependencies separate
2. Use root-level docker-compose for orchestration
3. Document setup steps for each directory in README
4. Use consistent code style across both projects

---

## Summary of Resolved Clarifications

All technical decisions were pre-determined by the Phase II constitution. No NEEDS CLARIFICATION markers remain.

| Topic | Decision | Source |
|-------|----------|--------|
| Authentication | Better Auth JWT + python-jose verification | Constitution |
| Database | Neon PostgreSQL with SQLModel | Constitution |
| API Design | RESTful /api/tasks endpoints | Constitution |
| Frontend Framework | Next.js 16+ App Router | Constitution |
| Styling | Tailwind CSS | Constitution |
| Project Structure | Monorepo (frontend/ + backend/) | Constitution |
| Environment Variables | Fixed values provided | Constitution |

---

## Next Steps

Proceed to Phase 1: Design & Contracts
1. Create data-model.md with SQLModel entities
2. Generate API contracts (OpenAPI schema)
3. Write quickstart.md for developer onboarding
4. Update agent context with technology stack
