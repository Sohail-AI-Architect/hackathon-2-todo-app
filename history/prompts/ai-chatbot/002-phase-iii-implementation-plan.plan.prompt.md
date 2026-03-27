---
id: 002
title: Phase III Implementation Plan Created
stage: plan
date: 2026-03-23
surface: agent
model: qwen-max
feature: ai-chatbot
branch: 003-ai-chatbot
user: sohailnawaz
command: /sp.plan
labels: ["plan", "phase-iii", "ai-chatbot", "mcp-tools", "openai-agents"]
links:
  spec: specs/003-ai-chatbot/spec.md
  plan: specs/003-ai-chatbot/plan.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-ai-chatbot/plan.md
  - specs/003-ai-chatbot/research.md
  - specs/003-ai-chatbot/data-model.md
  - specs/003-ai-chatbot/quickstart.md
  - specs/003-ai-chatbot/contracts/chat-api.yaml
  - QWEN.md
tests:
  - Constitution check passed (8 gates)
  - Phase 1 artifacts complete
---

## Prompt

/sp.plan # speckit.plan - Phase III: AI Todo Chatbot

## Overview & Architectural Approach
Phase III transforms the Phase II full-stack Todo app into an AI-native chatbot while preserving the existing web UI and REST API.

Core architecture:
- **Stateless backend** (FastAPI): Every /chat request is independent; fetches history from DB.
- **Agentic loop**: OpenAI Agents SDK + MCP tools for task operations.
- **LLM provider**: OpenRouter (free tier only) – OpenAI-compatible client.
- **Frontend**: Next.js App Router with embedded OpenAI ChatKit on /chat page.
- **Database**: Neon PostgreSQL – add conversation/message tables.
- **Auth**: Continue Better Auth JWT; enforce user_id isolation everywhere.
- **Scope**: Only Basic Todo features via natural language.

High-level components:
1. Database layer (SQLModel + migrations)
2. MCP Server / Tools (official MCP SDK)
3. Chat API endpoint + Agent Runner (FastAPI + OpenAI Agents SDK)
4. Frontend Chat UI (Next.js + ChatKit + live preview sidebar)
5. Shared utilities (JWT verification middleware, env config)

## Technology & Dependency Decisions
- Python: FastAPI, SQLModel, openai (for Agents SDK & client)
- LLM client: openai.OpenAI(base_url="https://openrouter.ai/api/v1", api_key=env.OPENROUTER_API_KEY)
- Preferred free models (strong tool-calling/agent support in March 2026):
  - Primary: qwen/qwen3-coder:free or qwen/qwen3-next-80b-a3b-instruct:free (excellent agentic/tool use, 262K context)
  - Strong fallback: nvidia/nemotron-3-super-120b-a12b:free (good tool calling, 262K context)
  - Other free options: stepfun/step-3.5-flash:free, z-ai/glm-4.5-air:free
- Temperature: 0.7; max_tokens: 4000
- Frontend: OpenAI ChatKit (domain allowlist required for production Vercel URL)
- No new heavy deps (keep monorepo light)

## High-Level Implementation Sequence
1. Database migrations & models (first – foundational)
2. MCP tools implementation (core intelligence layer)
3. Chat endpoint + agent integration (main logic)
4. Frontend /chat page with ChatKit + sidebar
5. Integration testing & polish (auth, errors, UX)

## Detailed Plan Breakdown

### 1. Database Layer
- Add SQLModel classes: Conversation, Message (exact schema from constitution)
- Create Alembic migration script to add tables + indexes
  - Indexes: conversation.user_id, message(conversation_id, created_at)
- Utility functions: 
  - get_or_create_conversation(user_id, conversation_id?)
  - append_message(conversation_id, role, content)
  - get_conversation_history(conversation_id) → list of {"role":, "content":}

### 2. MCP Tools Layer
- Use official MCP Python SDK
- Create MCP server (can run integrated in FastAPI or separate)
- Implement exactly 5 tools as functions:
  - add_task(...)
  - list_tasks(...)
  - complete_task(...)
  - delete_task(...)
  - update_task(...)
- Each tool:
  - Validates user_id against authenticated user
  - Uses existing Task model/queries from Phase II
  - Returns exact dict format (e.g. {"task_id": ..., "status": "created", ...})
- Register tools with MCP SDK for agent discovery

### 3. Chat API & Agent Layer
- Add middleware: JWT verify + user_id match (reuse/extend Phase II)
- Endpoint: POST /api/{user_id}/chat
- Logic inside:
  - Parse body (conversation_id?, message)
  - Load/create conversation & fetch history
  - Save user message
  - Build messages array: system prompt + history + new user message
  - Initialize OpenAI client with OpenRouter config
  - Create Agent (OpenAI Agents SDK) with:
    - Model: preferred free (e.g. qwen/qwen3-coder:free)
    - Tools: MCP tools
    - System prompt: role as Todo assistant + tool usage rules + polite confirmations
  - Run agent → get response + tool_calls
  - Execute tool calls via MCP if any
  - Save assistant response
  - Return {"conversation_id":, "response": final_text, "tool_calls": [...]}

### 4. Frontend /chat Page
- New route: app/chat/page.tsx (protected route – redirect if not logged in)
- Layout:
  - Header: title + user info/logout
  - Main: <ChatKit /> component (pass custom apiEndpoint, domainKey, theme)
  - Right sidebar (Tailwind responsive): collapsible "Tasks Overview"
    - Pending count
    - List of recent 5 tasks (title + status icon)
    - Simple fetch from /api/{user_id}/tasks?status=pending or polling
- ChatKit props:
  - quickReplies: ["Add task", "Show pending", "Show all", "Help"]
  - initialMessages: welcome + examples
  - onMessage callback: trigger sidebar refresh if needed
- Fallback: Show loading/typing indicator

### 5. Cross-Cutting Concerns
- Env vars: OPENROUTER_API_KEY, OPENAI_API_BASE, NEXT_PUBLIC_OPENAI_DOMAIN_KEY
- Error handling:
  - 401/403 → friendly redirect or message
  - Tool errors → "Sorry, couldn't process that. Try again?"
  - LLM timeouts → retry or fallback message
- Logging: Use FastAPI logger; no keys in logs
- Testing plan:
  - Unit: MCP tools individually
  - Integration: End-to-end chat flow with mock agent
  - Manual: Natural language examples ("add task...", "complete task 3")

## Dependencies & Risks
- Risk: OpenRouter free tier rate limits / model availability → fallback chain in code
- Risk: ChatKit domain allowlist → must configure Vercel URL early
- Dependency order: DB → MCP → API → Frontend

## Milestones for Implementation
1. DB models + migration complete
2. MCP tools registered & testable
3. /chat endpoint responds with dummy agent response
4. Full agent loop working (tool calls succeed)
5. Frontend ChatKit renders & talks to backend
6. Sidebar live updates + polish

This plan provides a clear, sequential path from spec to code generation.
Next: Break into granular speckit.tasks for Claude Code to implement step-by-step.

## Response snapshot

Completed Phase III planning with comprehensive implementation plan. Created plan.md with 8 constitution gates (all passed), research.md with 7 technical decisions documented, data-model.md with SQLModel entities (Conversation, Message), quickstart.md for developer onboarding, and contracts/chat-api.yaml for API specification. Updated Qwen agent context with Phase III technology stack. All design artifacts comply with constitutional requirements.

## Outcome

- ✅ Impact: Phase III planning complete with all design artifacts ready for task creation
- 🧪 Tests: Constitution check passed (8/8 gates), Phase 1 artifacts complete
- 📁 Files: 5 planning documents created across specs/003-ai-chatbot/
- 🔁 Next prompts: Run /sp.tasks to break plan into implementable tasks
- 🧠 Reflection: All technical decisions pre-determined by constitution, no clarifications needed

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Constitution check PASS (8/8 gates)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed to task creation with /sp.tasks
