---
id: 003
title: Phase III Atomic Tasks Generated
stage: tasks
date: 2026-03-23
surface: agent
model: qwen-max
feature: ai-chatbot
branch: 003-ai-chatbot
user: sohailnawaz
command: /sp.tasks
labels: ["tasks", "phase-iii", "ai-chatbot", "mcp-tools", "task-breakdown"]
links:
  spec: specs/003-ai-chatbot/spec.md
  plan: specs/003-ai-chatbot/plan.md
  tasks: specs/003-ai-chatbot/tasks.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-ai-chatbot/tasks.md
tests:
  - Format validation: All tasks follow checklist format
  - Task count verification: 58 total tasks across 7 phases
---

## Prompt

/sp.tasks # speckit.tasks - Phase III: AI Todo Chatbot

## Task Numbering & Status Legend
- T-XXX: Task ID
- [ ] Not started
- [→] In progress
- [✓] Completed
- References: Links back to speckit.specify and speckit.plan sections

All tasks MUST be implemented via Claude Code referencing the constitution, specify, and plan. No manual code. Each task produces testable artifacts.

## Phase III Task List

### Database Layer Tasks
T-301 [ ] Create SQLModel classes for new tables
- Define Conversation model (id, user_id FK, created_at, updated_at)
- Define Message model (id, conversation_id FK, user_id, role, content, created_at)
- Reference: speckit.specify §3, speckit.plan §1
- Artifact: backend/models.py (append new classes)

T-302 [ ] Generate Alembic migration for conversation & message tables
- Create new revision
- Add tables + foreign keys
- Add required indexes (user_id on conversation, conversation_id + created_at on message)
- Reference: speckit.plan §1
- Artifact: migrations/versions/XXXX_add_chat_tables.py

T-303 [ ] Implement conversation utility functions
- get_or_create_conversation(user_id: str, conversation_id: int | None) → Conversation
- append_message(conversation_id: int, role: str, content: str)
- get_conversation_history(conversation_id: int) → list[dict] with role/content
- Reference: speckit.plan §1
- Artifact: backend/db_utils.py or similar helper file

### MCP Tools Layer Tasks
T-304 [ ] Set up MCP server structure
- Install / import official MCP Python SDK
- Create MCP app / router (can integrate into main FastAPI or separate)
- Reference: speckit.specify §2, speckit.plan §2
- Artifact: backend/mcp_server.py or backend/main.py extension

T-305 [ ] Implement add_task MCP tool
- Signature: user_id (str), title (str), description (str | None)
- Validate user_id == authenticated user
- Create new Task in DB using Phase II logic
- Return {"task_id": int, "status": "created", "title": str}
- Reference: constitution §6, specify §2
- Artifact: backend/mcp_tools.py

T-306 [ ] Implement list_tasks MCP tool
- Signature: user_id (str), status ("all"|"pending"|"completed" | None)
- Filter tasks by user_id and status
- Return list of task dicts (id, title, description, completed, etc.)
- Reference: constitution §6
- Artifact: backend/mcp_tools.py

T-307 [ ] Implement complete_task MCP tool
- Signature: user_id (str), task_id (int)
- Find task, set completed=True, update updated_at
- Return {"task_id": int, "status": "completed", "title": str}
- Reference: constitution §6
- Artifact: backend/mcp_tools.py

T-308 [ ] Implement delete_task MCP tool
- Signature: user_id (str), task_id (int)
- Delete task if belongs to user_id
- Return {"task_id": int, "status": "deleted", "title": str}
- Reference: constitution §6
- Artifact: backend/mcp_tools.py

T-309 [ ] Implement update_task MCP tool
- Signature: user_id (str), task_id (int), title (str | None), description (str | None)
- Update only provided fields, touch updated_at
- Return {"task_id": int, "status": "updated", "title": str}
- Reference: constitution §6
- Artifact: backend/mcp_tools.py

T-310 [ ] Register all 5 tools with MCP SDK
- Expose them so agent can discover/call
- Add any MCP metadata (description, parameters schema)
- Reference: speckit.plan §2
- Artifact: backend/mcp_server.py

### Chat API & Agent Layer Tasks
T-311 [ ] Add JWT verification middleware for /chat endpoint
- Reuse/extend Phase II auth middleware
- Extract user_id from token
- Compare with path user_id
- 401/403 on failure
- Reference: constitution §4, plan §3
- Artifact: backend/middleware.py or main.py

T-312 [ ] Create POST /api/{user_id}/chat endpoint skeleton
- Parse body: conversation_id?, message
- Call utilities to load/create conversation & history
- Reference: speckit.specify §1, plan §3
- Artifact: backend/routes/chat.py

T-313 [ ] Implement OpenRouter LLM client initialization
- client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=env.OPENROUTER_API_KEY)
- Set preferred model (e.g. qwen/qwen3-coder:free or fallback)
- Reference: constitution §6, specify §5
- Artifact: backend/llm_client.py

T-314 [ ] Define system prompt for Todo agent
- Role: Helpful Todo assistant
- Instructions: Use only the 5 MCP tools, confirm actions politely, friendly errors
- Reference: speckit.plan §3
- Artifact: backend/prompts.py or constant in chat endpoint

T-315 [ ] Integrate OpenAI Agents SDK runner in /chat
- Build messages: system + history + user message
- Create agent with model + tools (MCP)
- Run agent → get response + tool_calls
- Execute tool_calls if any
- Save assistant message
- Return final response JSON
- Reference: speckit.specify §1, plan §3
- Artifact: backend/routes/chat.py

### Frontend /chat Page Tasks
T-316 [ ] Create protected /chat page in Next.js
- app/chat/page.tsx
- Redirect to login if not authenticated
- Fetch user_id from session/auth
- Reference: speckit.specify §4, plan §4
- Artifact: frontend/app/chat/page.tsx

T-317 [ ] Embed & configure OpenAI ChatKit component
- Pass apiEndpoint: `/api/${userId}/chat`
- domainKey from env
- quickReplies & initialMessages
- Custom theme (Tailwind teal-600)
- Reference: specify §4.1
- Artifact: frontend/components/ChatInterface.tsx

T-318 [ ] Add live task preview sidebar
- Collapsible component (desktop right, mobile bottom sheet)
- Fetch pending/recent tasks from /api/{user_id}/tasks
- Poll every 5–10s or refresh on message callback
- Show count + list with title + checkbox icon
- Reference: specify §4.2
- Artifact: frontend/components/TaskPreviewSidebar.tsx

T-319 [ ] Add responsive layout & UX polish
- Header with title & logout
- Mobile: bottom-fixed input
- Accessibility: ARIA labels, keyboard nav
- Reference: specify §4.4
- Artifact: frontend/app/chat/layout.tsx & page.tsx

### Testing & Polish Tasks
T-320 [ ] Write basic integration test for /chat endpoint
- Mock agent → verify history saved & response returned
- Reference: speckit.plan §5
- Artifact: backend/tests/test_chat.py

T-321 [ ] Manual test script / demo flow
- 5–7 natural language examples covering all tools
- Verify sidebar updates & confirmations
- Artifact: docs/demo-flow-phase3.md

T-322 [ ] Final review & documentation update
- Update README with Phase III setup & run instructions
- Add OpenRouter config notes
- Reference: hackathon deliverables
- Artifact: README.md

## Completion Criteria for Phase III
- All T-301 to T-322 marked [✓]
- Chatbot handles all Basic operations via natural language
- Stateless design verified (restart server → conversation resumes)
- Demo video possible in ≤90 seconds

This task list is exhaustive and sequential. Start implementation from T-301 onward.

Next immediate actions:
1. Save as speckit.tasks.md
2. Commit: `docs: add Phase III speckit.tasks – atomic implementation steps`
3. Start feeding Claude Code one task at a time (recommended: begin with T-301 database models)

Example prompt to Claude:
```
Implement task T-301 from @speckit.tasks: Create SQLModel classes for Conversation and Message.
Reference @speckit.specify §3 and constitution schema rules. Append to backend/models.py.
Show diff/changes first.
```

Tell me when tasks are saved — or which task number you want to start implementing first (I'll give you the exact Claude prompt for it).

Phase III is now fully spec'd and ready to build! 🚀

## Response snapshot

Generated comprehensive tasks.md with 58 atomic tasks organized into 7 phases aligned with user stories from spec.md. Tasks follow strict checklist format with IDs, parallel markers, story labels, and exact file paths. Dependency graph shows execution order with parallel opportunities identified. MVP scope defined as first 31 tasks (Phases 1-3: Setup + Foundational + Chat).

## Outcome

- ✅ Impact: Actionable task list created for Phase III implementation with clear execution order
- 🧪 Tests: Format validation passed - all 58 tasks follow checklist format with IDs, story labels, file paths
- 📁 Files: specs/003-ai-chatbot/tasks.md
- 🔁 Next prompts: Run /sp.implement to start executing tasks sequentially from T001, or delegate specific phases to specialized agents
- 🧠 Reflection: Tasks organized by user story enable independent implementation and testing - each story is an MVP increment

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Format validation PASS (58/58 tasks correctly formatted)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin implementation with /sp.implement starting from T001 (Setup phase)
