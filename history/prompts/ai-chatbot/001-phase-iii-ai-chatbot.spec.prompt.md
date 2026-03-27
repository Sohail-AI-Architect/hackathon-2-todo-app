---
id: 001
title: Phase III AI Chatbot Specification
stage: spec
date: 2026-03-23
surface: agent
model: qwen-max
feature: ai-chatbot
branch: 003-ai-chatbot
user: sohailnawaz
command: /sp.specify
labels: ["specification", "phase-iii", "ai-chatbot", "mcp-tools", "natural-language"]
links:
  spec: specs/003-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-ai-chatbot/spec.md
  - specs/003-ai-chatbot/checklists/requirements.md
tests:
  - Specification quality validation checklist
---

## Prompt

/sp.specify # speckit.specify - Phase III: AI Todo Chatbot

## Project Overview & Goals
Evolve the Phase II full-stack Todo web app into an **AI-powered natural language chatbot interface** while keeping the existing web UI functional. Primary goal: Allow authenticated users to manage their personal Todo list (Basic Level features only) via conversational input instead of manual forms/buttons.

Key constraints:
- Stateless backend server (no in-memory session state)
- All task operations MUST go through exactly 5 MCP tools
- Use OpenRouter free tier for LLM inference (OpenAI-compatible endpoint)
- Frontend: Embed OpenAI ChatKit in a new /chat route
- Preserve Phase II REST API + web UI for backward compatibility
- Scope limited to Basic features: Add Task, View/List Tasks, Update Task, Delete Task, Mark as Complete

## User Stories
- As a logged-in user, I can navigate to /chat and start a conversation with an AI assistant to manage my todos naturally.
- As a user, I can say things like "add task buy milk", "show my pending tasks", "complete task 4", "delete old meeting", "change task 2 to call doctor".
- As a user, my conversation history persists across page refreshes and server restarts (stored in DB).
- As a user, the AI always confirms actions clearly and politely (e.g., "Added 'Buy milk' as task #8").
- As a user, if something goes wrong (e.g., task not found), I get a friendly error message without technical details.

## Acceptance Criteria (High-Level)
- Chatbot handles all 5 Basic Todo operations via natural language.
- Every successful action is confirmed with formatted response (Markdown: bold, bullets).
- Conversation resumes correctly if user provides existing conversation_id.
- New conversations auto-create if no id provided.
- UI includes quick-reply suggestions to reduce typing friction.
- Live task preview sidebar updates after actions (polling or simple refresh).
- No Phase IV/V features (recurring, due dates, priorities, Kafka, Dapr, etc.) allowed.
- All LLM calls route through OpenRouter free models.
- 401/403 on invalid/mismatched JWT user_id.
- Full end-to-end demo possible in <90 seconds video.

## Functional Requirements

### 1. Chat Endpoint & Flow
- Endpoint: POST /api/{user_id}/chat
- Authentication: JWT Bearer token required; verify user_id matches path param.
- Request body: 
  ```json
  {
    "conversation_id": integer | null,
    "message": string (user's natural language input)
  }
  ```
- Response:
  ```json
  {
    "conversation_id": integer,
    "response": string (final assistant message to show),
    "tool_calls": array of objects (optional, for debug/transparency)
  }
  ```
- Flow (stateless):
  1. Authenticate & extract user_id
  2. If conversation_id provided → load history from DB; else create new Conversation
  3. Append user message to Message table
  4. Build full message history array (system prompt + past messages + new user message)
  5. Run OpenAI Agents SDK agent with MCP tools attached
  6. Agent decides tool calls (if any) → execute via MCP
  7. Agent generates final response
  8. Save assistant message to DB
  9. Return response to frontend

### 2. MCP Tools Integration
- Use official MCP Python SDK
- Expose exactly these 5 tools (signatures from constitution):
  1. add_task(user_id: str, title: str, description: str | None) → {"task_id": int, "status": "created", "title": str}
  2. list_tasks(user_id: str, status: str | None = "all") → list of task dicts
  3. complete_task(user_id: str, task_id: int) → {"task_id": int, "status": "completed", "title": str}
  4. delete_task(user_id: str, task_id: int) → {"task_id": int, "status": "deleted", "title": str}
  5. update_task(user_id: str, task_id: int, title: str | None, description: str | None) → {"task_id": int, "status": "updated", "title": str}
- Each tool MUST validate user_id matches authenticated user
- Tools use existing SQLModel Task model from Phase II

### 3. Database Additions
- New tables (SQLModel):
  - Conversation: id (PK int), user_id (FK str), created_at, updated_at
  - Message: id (PK int), conversation_id (FK int), user_id (str), role ("user"|"assistant"), content (str), created_at
- Indexes: conversation.user_id, message.conversation_id + created_at
- Migrations: Add tables + indexes without dropping data

### 4. Frontend / UI Specification
- ChatKit Integration Details:
  - New Next.js page: app/chat/page.tsx
  - Embed <ChatKit /> component from OpenAI ChatKit SDK
  - Pass props:
    - apiEndpoint: custom "/api/[user_id]/chat" (dynamic based on logged-in user)
    - domainKey: from env NEXT_PUBLIC_OPENAI_DOMAIN_KEY (after allowlist setup)
    - initialMessages: welcome message + examples
    - quickReplies: ["Add new task", "Show pending tasks", "Show all tasks", "Help"]
    - theme: Tailwind-compatible (primary teal-600, rounded bubbles)
- Layout & Components:
  - Full-page layout
  - Header: "AI Todo Assistant" + logout button
  - Main (80% width): ChatKit conversation window
  - Right sidebar (collapsible on mobile): Live task preview
    - Title: "Your Tasks Overview"
    - Pending: count
    - Recent tasks: list of 5 (title + checkbox status)
    - Refresh after each message/action (use polling every 5s or onMessage callback)
- UX Patterns:
  - Welcome: "Hi! I'm your Todo AI. Try: 'add task buy groceries', 'show pending', 'complete task 3'..."
  - Suggestions chips below input bar
  - Bot responses: Use Markdown → bold actions, bullet lists for tasks
  - Error handling: Friendly messages like "Sorry, task #99 not found. Here are your recent ones..."
  - Input: Multi-line textarea + send button + Enter support
- Responsiveness & Accessibility:
  - Mobile: Input bar fixed bottom, sidebar → bottom sheet
  - ARIA labels on interactive elements
  - High contrast, keyboard navigation support

### 5. LLM & OpenRouter Configuration
- Client: OpenAI-compatible (from openai import OpenAI)
- base_url: "https://openrouter.ai/api/v1"
- api_key: os.getenv("OPENROUTER_API_KEY")
- Preferred free models (strong tool-calling/agent support in 2026):
  - Primary: meta-llama/llama-4-scout:free or qwen/qwen3-coder-32b-instruct:free (if available)
  - Fallback: openrouter/free router (auto-selects capable free model)
  - Alternatives: nvidia/nemotron-3-super-120b-a12b:free, deepseek/deepseek-r1:free
- Temperature: 0.7
- Max tokens: 4000
- System prompt: Define agent role + tool usage guidelines + polite confirmation

### 6. Security & Auth Rules
- JWT verification middleware on /api/{user_id}/chat
- user_id from token MUST match URL param
- MCP tools enforce user_id validation
- No sensitive data in responses

### 7. Non-Functional Requirements
- Latency: <5s per response (free models + local Minikube later)
- Scalability: Stateless → horizontal scaling possible
- Rate limits: Respect OpenRouter free tier limits
- Logging: Minimal (no API keys in logs)

## Open Questions / Clarifications Needed
- Exact preferred free model fallback order if primary unavailable?
- Whether to add simple polling for live task sidebar or rely on ChatKit callbacks?
- Any specific system prompt wording for agent behavior?

This specification is complete and ready for speckit.plan generation.

**Next immediate actions:**
1. Save this as `speckit.specify.md` in your specs folder.
2. Commit it with message like: `docs: add Phase III speckit.specify – AI Chatbot features & UI`
3. Tell Claude Code: "Generate speckit.plan from @speckit.specify – focus on implementation steps, database migrations first, then MCP server, chat endpoint, and frontend integration."

If you want any tweaks (e.g., change model preference, add Urdu hints for bonus, adjust sidebar

## Response snapshot

Created comprehensive feature specification for Phase III AI Chatbot. Branch `003-ai-chatbot` created with spec at `specs/003-ai-chatbot/spec.md`. Specification includes 4 prioritized user stories (chat interface, conversation persistence, live sidebar, error handling), 15 functional requirements, 3 key entities (Conversation, Message, Task), and 10 measurable success criteria. No NEEDS CLARIFICATION markers - all decisions documented in Phase III constitution. Quality validation passed all 12 checklist items.

## Outcome

- ✅ Impact: Feature specification created with complete user scenarios, requirements, and success criteria for AI chatbot
- 🧪 Tests: Specification quality validation passed all 12 checklist items
- 📁 Files: specs/003-ai-chatbot/spec.md, specs/003-ai-chatbot/checklists/requirements.md
- 🔁 Next prompts: Run /sp.plan to create technical architecture plan
- 🧠 Reflection: Specification intentionally avoids implementation details (specific SDKs, exact model names) to remain business-focused

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Specification quality checklist PASS (12/12 items)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed to technical planning with /sp.plan
