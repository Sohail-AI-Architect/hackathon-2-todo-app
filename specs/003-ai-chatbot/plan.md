# Implementation Plan: Phase III AI Todo Chatbot

**Branch**: `003-ai-chatbot` | **Date**: 2026-03-23 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-ai-chatbot/spec.md`

## Summary

Transform Phase II full-stack Todo web app into an AI-powered natural language chatbot interface while preserving existing web UI. Users can manage tasks via conversation using exactly 5 MCP tools, with all operations validated through JWT authentication and stateless architecture.

**Technical Approach**:
- Stateless FastAPI backend with OpenAI Agents SDK + MCP Python SDK
- OpenRouter free tier for LLM (qwen/qwen3-coder:free primary)
- New database tables: Conversation, Message
- Next.js ChatKit integration at /chat route
- Live task preview sidebar with auto-refresh

## Technical Context

**Language/Version**: 
- Backend: Python 3.11+
- Frontend: TypeScript 5+, Next.js 16+

**Primary Dependencies**: 
- Backend: FastAPI, SQLModel, openai (Agents SDK), official MCP Python SDK
- Frontend: Next.js 16+, OpenAI ChatKit, Tailwind CSS
- Database: Neon Serverless PostgreSQL
- LLM: OpenRouter (OpenAI-compatible endpoint)

**Storage**: Neon PostgreSQL (conversation, message tables + existing Phase II tables)

**Testing**: pytest (backend MCP tools), manual integration testing

**Target Platform**: Web application (browser-based chat interface)

**Project Type**: Web application with monorepo structure (frontend + backend)

**Performance Goals**: 
- Chat response latency: <5 seconds per message
- Conversation history load: <2 seconds
- Sidebar refresh: <3 seconds after action
- Support OpenRouter free tier rate limits

**Constraints**: 
- Stateless architecture (no in-memory conversation state)
- Exactly 5 MCP tools (no more, no less)
- OpenRouter free tier models only
- JWT authentication required on all endpoints
- User isolation enforced (401/403 on violations)
- No Phase IV/V features (recurring, priorities, due dates, etc.)

**Scale/Scope**: 
- Basic task operations only (add, list, complete, delete, update)
- Conversation history persisted in database
- Horizontal scaling possible (stateless design)
- Demo video ≤90 seconds

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Gate 1: Spec-Driven Development ✅ PASS
- Plan derived directly from approved specification (spec.md)
- All technical decisions traceable to constitutional requirements
- No freestyle/vibe coding - Qwen Code will implement from specs

### Gate 2: Hierarchy of Authority ✅ PASS
- Constitution → Specification → Plan → Tasks → Implementation chain maintained
- Human refines specs, AI implements from specs

### Gate 3: Technology Stack Compliance ✅ PASS
- Backend: FastAPI + SQLModel + OpenAI Agents SDK + MCP Python SDK ✓
- Frontend: Next.js 16+ + ChatKit + Tailwind CSS ✓
- Database: Neon PostgreSQL with new Conversation/Message tables ✓
- LLM: OpenRouter free tier (qwen/qwen3-coder:free) ✓
- Auth: Better Auth JWT (continued from Phase II) ✓

### Gate 4: Monorepo Structure Mandatory ✅ PASS
- Root: .qwen/, .spec-kit/, specs/, README.md
- /frontend/ → Next.js app with new /chat route
- /backend/ → FastAPI app with MCP server + chat endpoint
- /.qwen/skills/ and /.qwen/agents/ for reusable intelligence

### Gate 5: Authentication & Security First ✅ PASS
- JWT verification on /api/{user_id}/chat endpoint
- User ownership enforced on all MCP tools
- 401 Unauthorized on missing/invalid token
- 403 Forbidden on user_id mismatch
- No sensitive data in responses

### Gate 6: Reusable Intelligence ✅ PASS
- Skills and agents will be used from .qwen/skills/ and .qwen/agents/
- Qwen Code will be explicitly invoked in implementation prompts

### Gate 7: Stateless Architecture (Phase III) ✅ PASS
- No in-memory conversation state
- All conversations persisted in database tables
- Any instance can handle any request

### Gate 8: MCP Tools Only (Phase III) ✅ PASS
- Exactly 5 MCP tools defined
- Agent cannot access database directly
- All tool calls validate user_id against authenticated user

**Overall Gate Status**: ✅ ALL PASS - Proceed to Phase 0

### Post-Phase 1 Re-Check ✅ PASS (Anticipated)

After completing Phase 1 design artifacts:
- **research.md**: All technical decisions align with constitution ✅
- **data-model.md**: SQLModel entities with proper relationships ✅
- **contracts/**: API contracts match constitutional requirements ✅
- **quickstart.md**: Setup instructions for monorepo structure ✅
- **Agent context**: Updated with Phase III technology stack ✅

**All design artifacts comply with constitutional requirements.**

## Project Structure

### Documentation (this feature)

```text
specs/003-ai-chatbot/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output
```

### Source Code (repository root)

```text
backend/
├── main.py              # FastAPI app entry point (add chat router)
├── db.py                # Database engine and session dependency
├── models.py            # SQLModel models (add Conversation, Message)
├── schemas.py           # Pydantic schemas (add ChatRequest, ChatResponse)
├── dependencies.py      # JWT verification and user extraction
├── routes/
│   ├── tasks.py         # Existing task CRUD endpoints
│   └── chat.py          # NEW: Chat endpoint + agent runner
├── mcp_server/
│   ├── __init__.py      # MCP server initialization
│   ├── tools.py         # NEW: 5 MCP tool implementations
│   └── server.py        # NEW: MCP server setup
└── utils/
    ├── jwt.py           # JWT verification utilities
    └── conversation.py  # NEW: Conversation history helpers

frontend/
├── app/
│   ├── layout.tsx       # Root layout with AuthProvider
│   ├── page.tsx         # Home page
│   ├── login/
│   │   └── page.tsx     # Login page
│   ├── signup/
│   │   └── page.tsx     # Signup page
│   └── chat/
│       └── page.tsx     # NEW: Chat page with ChatKit
├── components/
│   ├── chat/
│   │   ├── ChatWrapper.tsx  # NEW: ChatKit wrapper component
│   │   └── QuickReplies.tsx # NEW: Quick reply chips
│   └── todo/
│       ├── TaskCard.tsx     # Existing task components
│       ├── TaskList.tsx     # Existing task components
│       └── TaskSidebar.tsx  # NEW: Live task preview sidebar
└── lib/
    ├── auth.ts          # Authentication utilities
    ├── api.ts           # API client (add chat endpoint)
    └── chatkit-config.ts # NEW: ChatKit configuration

specs/
├── 003-ai-chatbot/      # Phase III specifications
├── 002-task-crud-auth/  # Phase II specifications (retained)
└── ...
```

**Structure Decision**: Web application monorepo (existing Phase II structure) with new chat-specific directories. This structure enforces separation of concerns, enables independent scaling, and aligns with hackathon requirements.

## Implementation Sequence

### Phase 1: Database Layer (Foundational)
1. Add SQLModel classes: Conversation, Message
2. Create Alembic migration script
3. Add indexes: conversation.user_id, message(conversation_id, created_at)
4. Create utility functions for conversation management

### Phase 2: MCP Tools Layer (Core Intelligence)
1. Setup MCP Python SDK server
2. Implement 5 tools: add_task, list_tasks, complete_task, delete_task, update_task
3. Each tool validates user_id and uses existing Task model
4. Register tools with MCP SDK for agent discovery

### Phase 3: Chat API & Agent Layer (Main Logic)
1. Add JWT middleware for /api/{user_id}/chat
2. Implement chat endpoint with conversation management
3. Setup OpenAI client with OpenRouter configuration
4. Create agent with system prompt and MCP tools
5. Execute agent loop and save responses

### Phase 4: Frontend /chat Page (User Interface)
1. Create protected /chat route
2. Integrate ChatKit component
3. Build live task preview sidebar
4. Add quick reply suggestions
5. Implement auto-refresh mechanism

### Phase 5: Integration Testing & Polish
1. Test authentication flow
2. Test error handling scenarios
3. Test natural language commands
4. Polish UX and responsive design
5. Record demo video

## Dependencies & Risks

### Dependencies
- Phase II authentication system (Better Auth + JWT) ✅
- Phase II task CRUD REST API ✅
- OpenRouter API service (external)
- OpenAI ChatKit (frontend library)
- Official MCP Python SDK
- OpenAI Agents SDK

### Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| OpenRouter free tier rate limits | High | Implement fallback chain of models |
| ChatKit domain allowlist required | Medium | Configure Vercel URL early in setup |
| LLM service unavailable | Medium | Show friendly error with retry suggestion |
| Long conversation history exceeds token limits | Low | Truncate oldest messages while keeping context |
| MCP tools fail validation | Low | Return friendly error messages to user |

## Milestones for Implementation

1. ✅ DB models + migration complete
2. ✅ MCP tools registered & testable
3. ✅ /chat endpoint responds with dummy agent response
4. ✅ Full agent loop working (tool calls succeed)
5. ✅ Frontend ChatKit renders & talks to backend
6. ✅ Sidebar live updates + polish

## Success Metrics

- Users can complete all 5 basic task operations via chat in under 30 seconds
- 95% of user messages receive appropriate AI responses within 5 seconds
- Conversation history loads and displays within 2 seconds
- 100% of task operations performed via chat are correctly persisted
- Users can successfully resume conversations after page refresh
- Error messages are friendly and non-technical for 100% of failures
- Task sidebar updates within 3 seconds after any chat action
- Full end-to-end demo can be completed in under 90 seconds
