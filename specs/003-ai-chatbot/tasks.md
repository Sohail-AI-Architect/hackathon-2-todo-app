# Tasks: Phase III AI Todo Chatbot

**Branch**: `003-ai-chatbot` | **Date**: 2026-03-23 | **Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

**Tests**: Tests are OPTIONAL - not explicitly requested in specification. Manual integration testing will be performed.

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

**Purpose**: Project initialization, dependency installation, environment configuration

- [ ] T001 Install backend dependencies: openai, mcp (MCP Python SDK, OpenAI Agents SDK)
- [ ] T002 Install frontend dependencies: @openai/chatkit or compatible chat UI library
- [ ] T003 [P] Add environment variables to backend/.env: OPENROUTER_API_KEY, OPENAI_API_BASE
- [ ] T004 [P] Add environment variables to frontend/.env.local: NEXT_PUBLIC_OPENAI_DOMAIN_KEY
- [ ] T005 Update .gitignore to exclude .env files and API keys
- [ ] T006 [P] Create backend/mcp_server/ directory structure
- [ ] T007 [P] Create frontend/components/chat/ directory structure
- [ ] T008 Update specs/003-ai-chatbot/ with any new specification details

**Checkpoint**: Dependencies installed, environment configured, directory structure ready

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Database layer and conversation management - MUST complete before user stories

### Database Layer

- [ ] T009 [P] [DB] Add Conversation SQLModel class to `backend/models.py`
  - Fields: id (PK int), user_id (str FK), created_at (datetime), updated_at (datetime)
  - Table name: "conversation"
  - Add relationship to Message

- [ ] T010 [P] [DB] Add Message SQLModel class to `backend/models.py`
  - Fields: id (PK int), conversation_id (int FK), user_id (str), role (str), content (Text), created_at (datetime)
  - Table name: "message"
  - Add relationship to Conversation

- [ ] T011 [DB] Create Alembic migration for conversation and message tables
  - File: `backend/migrations/versions/XXXX_add_conversation_message.py`
  - Add both tables with foreign keys
  - Add indexes: conversation.user_id, message.conversation_id, message.created_at
  - Add composite index: message(conversation_id, created_at)

- [ ] T012 [DB] Implement get_or_create_conversation utility function
  - File: `backend/utils/conversation.py`
  - Signature: `get_or_create_conversation(user_id: str, conversation_id: int | None) -> Conversation`
  - Load existing or create new conversation
  - Validate user ownership

- [ ] T013 [DB] Implement append_message utility function
  - File: `backend/utils/conversation.py`
  - Signature: `append_message(conversation_id: int, user_id: str, role: str, content: str) -> Message`
  - Save message to database
  - Update conversation's updated_at timestamp

- [ ] T014 [DB] Implement get_conversation_history utility function
  - File: `backend/utils/conversation.py`
  - Signature: `get_conversation_history(conversation_id: int) -> list[dict]`
  - Return list of {"role": str, "content": str} in chronological order

**Checkpoint**: Database models, migrations, and conversation utilities complete

---

## Phase 3: User Story 1 - Chat with AI to Manage Tasks (Priority: P1) 🎯 MVP

**Goal**: Users can chat with AI assistant to manage tasks via natural language

**Independent Test**: Navigate to /chat, send messages like "add task buy milk" and "show my tasks", verify AI responds appropriately and tasks are created/listed correctly.

### MCP Tools Layer

- [ ] T015 [P] [US1] Set up MCP server structure
  - File: `backend/mcp_server/server.py`
  - Import official MCP Python SDK
  - Create MCP app/router
  - Integrate with FastAPI or run separately

- [ ] T016 [P] [US1] Implement add_task MCP tool
  - File: `backend/mcp_server/tools.py`
  - Signature: `add_task(user_id: str, title: str, description: str | None)`
  - Validate user_id matches authenticated user
  - Create new Task using Phase II logic
  - Return: `{"task_id": int, "status": "created", "title": str}`

- [ ] T017 [P] [US1] Implement list_tasks MCP tool
  - File: `backend/mcp_server/tools.py`
  - Signature: `list_tasks(user_id: str, status: str | None = "all")`
  - Filter tasks by user_id and status
  - Return list of task dicts

- [ ] T018 [P] [US1] Implement complete_task MCP tool
  - File: `backend/mcp_server/tools.py`
  - Signature: `complete_task(user_id: str, task_id: int)`
  - Find task, set completed=True
  - Return: `{"task_id": int, "status": "completed", "title": str}`

- [ ] T019 [P] [US1] Implement delete_task MCP tool
  - File: `backend/mcp_server/tools.py`
  - Signature: `delete_task(user_id: str, task_id: int)`
  - Delete task if belongs to user
  - Return: `{"task_id": int, "status": "deleted", "title": str}`

- [ ] T020 [P] [US1] Implement update_task MCP tool
  - File: `backend/mcp_server/tools.py`
  - Signature: `update_task(user_id: str, task_id: int, title: str | None, description: str | None)`
  - Update only provided fields
  - Return: `{"task_id": int, "status": "updated", "title": str}`

- [ ] T021 [US1] Register all 5 tools with MCP SDK
  - File: `backend/mcp_server/server.py`
  - Expose tools for agent discovery
  - Add metadata (descriptions, parameter schemas)

### Chat API Layer

- [ ] T022 [P] [US1] Add JWT verification middleware for chat endpoint
  - File: `backend/middleware/jwt.py` or extend existing
  - Extract user_id from token
  - Compare with path user_id
  - Return 401/403 on failure

- [ ] T023 [P] [US1] Create POST /api/{user_id}/chat endpoint skeleton
  - File: `backend/routes/chat.py`
  - Parse body: conversation_id (optional), message (required)
  - Validate authentication

- [ ] T024 [US1] Implement chat endpoint logic
  - File: `backend/routes/chat.py`
  - Load/create conversation using utilities
  - Save user message to database
  - Build messages array (system prompt + history + new message)

- [ ] T025 [US1] Initialize OpenRouter LLM client
  - File: `backend/llm/openrouter_client.py`
  - Configure: `base_url="https://openrouter.ai/api/v1"`, `api_key` from env
  - Set preferred model: qwen/qwen3-coder:free
  - Set temperature: 0.7, max_tokens: 4000

- [ ] T026 [US1] Define system prompt for Todo agent
  - File: `backend/prompts/system.py`
  - Role: Helpful Todo assistant
  - Instructions: Use only 5 MCP tools, confirm actions politely, friendly errors
  - Include example responses

- [ ] T027 [US1] Integrate OpenAI Agents SDK runner
  - File: `backend/routes/chat.py`
  - Create agent with model + MCP tools
  - Run agent → get response + tool_calls
  - Execute tool_calls via MCP if any
  - Save assistant response to database

- [ ] T028 [US1] Return chat response JSON
  - File: `backend/routes/chat.py`
  - Format: `{"conversation_id": int, "response": str, "tool_calls": array}`
  - Handle errors gracefully

### Frontend Chat Interface

- [ ] T029 [P] [US1] Create protected /chat page
  - File: `frontend/app/chat/page.tsx`
  - Redirect to login if not authenticated
  - Fetch user_id from session/auth
  - Basic layout with header

- [ ] T030 [P] [US1] Embed ChatKit component
  - File: `frontend/components/chat/ChatInterface.tsx`
  - Pass apiEndpoint: `/api/${userId}/chat`
  - Pass domainKey from env
  - Configure quickReplies: ["Add task", "Show pending", "Show all", "Help"]
  - Configure initialMessages: welcome + examples
  - Set theme: Tailwind-compatible (teal-600 primary)

- [ ] T031 [US1] Connect ChatKit to backend endpoint
  - File: `frontend/components/chat/ChatInterface.tsx`
  - Handle message send/receive
  - Display AI responses
  - Show loading/typing indicators

**Checkpoint**: At this point, User Story 1 should be fully functional - users can chat with AI to manage tasks

---

## Phase 4: User Story 2 - Conversation History Persists (Priority: P2)

**Goal**: Conversation history is saved and restored across page refreshes

**Independent Test**: Have a conversation, refresh the page, verify conversation history reappears and AI can reference previous messages.

### Backend Persistence

- [ ] T032 [P] [US2] Ensure user messages are saved to database
  - File: `backend/routes/chat.py`
  - Call append_message() after receiving user message
  - Include user_id, role="user", content

- [ ] T033 [P] [US2] Ensure assistant responses are saved to database
  - File: `backend/routes/chat.py`
  - Call append_message() after agent response
  - Include user_id, role="assistant", content

- [ ] T034 [US2] Update conversation's updated_at timestamp
  - File: `backend/utils/conversation.py`
  - Touch conversation after each new message
  - Ensure chronological ordering works

### Frontend History Loading

- [ ] T035 [P] [US2] Load conversation history on chat page mount
  - File: `frontend/app/chat/page.tsx`
  - Fetch messages from backend
  - Display in ChatKit component

- [ ] T036 [US2] Handle new conversation creation
  - File: `frontend/app/chat/page.tsx`
  - If no conversation_id, start fresh
  - Backend auto-creates conversation on first message

- [ ] T037 [US2] Maintain conversation context across messages
  - File: `frontend/components/chat/ChatInterface.tsx`
  - Pass conversation_id in subsequent requests
  - Verify AI remembers previous messages

**Checkpoint**: At this point, User Stories 1 AND 2 should both work - chat works and history persists

---

## Phase 5: User Story 3 - Live Task Preview Sidebar (Priority: P3)

**Goal**: Visual task preview alongside chat for confirmation and quick reference

**Independent Test**: Verify sidebar shows task counts and recent tasks, and updates after chat actions.

### Sidebar Component

- [ ] T038 [P] [US3] Create TaskPreviewSidebar component
  - File: `frontend/components/chat/TaskPreviewSidebar.tsx`
  - Collapsible design (desktop right, mobile bottom sheet)
  - Display pending task count
  - List recent 5 tasks (title + checkbox status)

- [ ] T039 [P] [US3] Fetch tasks for sidebar
  - File: `frontend/components/chat/TaskPreviewSidebar.tsx`
  - Call existing /api/{user_id}/tasks endpoint
  - Filter by status=pending for count
  - Get recent tasks for list

- [ ] T040 [US3] Implement auto-refresh mechanism
  - File: `frontend/components/chat/TaskPreviewSidebar.tsx`
  - Poll every 5 seconds using setInterval
  - Cleanup interval on unmount
  - Handle errors gracefully (don't break chat)

- [ ] T041 [US3] Trigger refresh after chat action
  - File: `frontend/components/chat/ChatInterface.tsx`
  - Call sidebar refresh in onMessage callback
  - Ensure sidebar updates within 3 seconds

### Layout Integration

- [ ] T042 [P] [US3] Add sidebar to chat page layout
  - File: `frontend/app/chat/page.tsx`
  - Main (80% width): ChatKit
  - Right sidebar (20% width): TaskPreviewSidebar
  - Responsive design (collapsible on mobile)

- [ ] T043 [US3] Add responsive design
  - File: `frontend/app/chat/page.tsx`
  - Desktop: Sidebar on right
  - Mobile: Sidebar as bottom sheet or hidden drawer
  - Use Tailwind responsive classes (sm:, md:, lg:)

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work - chat, persistence, and live sidebar

---

## Phase 6: User Story 4 - Friendly Error Handling (Priority: P4)

**Goal**: Friendly, non-technical error messages for all failure scenarios

**Independent Test**: Trigger various error conditions (invalid task ID, network error, auth failure) and verify friendly messages are shown.

### Backend Error Handling

- [ ] T044 [P] [US4] Handle task not found errors
  - File: `backend/mcp_server/tools.py`
  - Return friendly message: "I couldn't find task #X in your list."
  - Don't expose technical details

- [ ] T045 [P] [US4] Handle authentication errors
  - File: `backend/middleware/jwt.py`
  - Return 401/403 with friendly JSON message
  - Redirect to login on frontend

- [ ] T046 [US4] Handle LLM service unavailable
  - File: `backend/routes/chat.py`
  - Catch timeouts and errors
  - Return: "I'm having trouble right now, please try again in a moment."
  - Suggest retry

- [ ] T047 [US4] Handle invalid user input
  - File: `backend/routes/chat.py`
  - Empty message → politely ask for valid input
  - Gibberish → ask for clarification
  - Rate limit → friendly message with retry suggestion

### Frontend Error Display

- [ ] T048 [P] [US4] Display error messages in chat
  - File: `frontend/components/chat/ChatInterface.tsx`
  - Show AI error responses as messages
  - Style differently from normal messages

- [ ] T049 [US4] Handle network errors gracefully
  - File: `frontend/components/chat/ChatInterface.tsx`
  - Show "Connection error, please try again" message
  - Add retry button

- [ ] T050 [US4] Redirect on authentication failure
  - File: `frontend/app/chat/page.tsx`
  - Detect 401/403 responses
  - Redirect to /login without showing technical errors

**Checkpoint**: All user stories should now be independently functional with friendly error handling

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final validation, documentation, demo preparation

- [ ] T051 [P] Write integration test for /chat endpoint
  - File: `backend/tests/test_chat.py`
  - Mock agent → verify history saved & response returned
  - Test all 5 MCP tools via chat

- [ ] T052 [P] Create manual demo flow document
  - File: `docs/demo-flow-phase3.md`
  - 5-7 natural language examples covering all tools
  - Verify sidebar updates & confirmations
  - Target: ≤90 second demo video

- [ ] T053 [P] Update README.md with Phase III instructions
  - Add setup steps for new dependencies
  - Add OpenRouter configuration notes
  - Add /chat page usage instructions

- [ ] T054 [P] Test responsive design on mobile
  - Verify chat interface works on mobile viewports
  - Test sidebar as bottom sheet or drawer
  - Ensure input bar is accessible

- [ ] T055 [P] Add accessibility features
  - ARIA labels on interactive elements
  - Keyboard navigation support
  - High contrast mode compatibility

- [ ] T056 [P] Record demo video
  - Show full flow: login → chat → add task → complete → delete
  - Keep under 90 seconds
  - Upload to YouTube (unlisted) or similar

- [ ] T057 [P] Final code cleanup
  - Remove unused imports
  - Fix linting errors
  - Add type hints where missing
  - Ensure consistent code style

- [ ] T058 [P] Security review
  - Verify no API keys in logs
  - Confirm JWT validation on all endpoints
  - Test user isolation (User A can't access User B's data)

**Checkpoint**: ✅ Application ready for hackathon submission - documented, tested, and demo-ready

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - User stories can proceed in parallel (if staffed) after Phase 2
  - Sequential execution recommended: P1 → P2 → P3 → P4
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after US1 - Builds on chat functionality
- **User Story 3 (P3)**: Can start after US1 - Independent sidebar component
- **User Story 4 (P4)**: Can start after US1 - Error handling across all features

### Within Each User Story

- Backend API before frontend integration
- Models/utilities before endpoints
- Core implementation before error handling
- Story complete before moving to next priority

### Parallel Opportunities

**Phase 1 (Setup)**:
- T003, T004, T006, T007 can run in parallel (different files/directories)

**Phase 2 (Foundational)**:
- T009, T010 (SQLModel classes) can run in parallel
- T012, T013, T014 (utility functions) can run in parallel after models

**Phase 3 (US1)**:
- T015-T020 (MCP tools) can run in parallel (different tools, same file coordination needed)
- T029, T030 (frontend components) can run in parallel

**Phase 5 (US3)**:
- T038, T039 (sidebar component + fetch) can run in parallel
- T042, T043 (layout + responsive) can run in parallel

**Phase 7 (Polish)**:
- T051-T058 (all polish tasks) can run in parallel (different files)

---

## Parallel Execution Examples

### Example 1: MCP Tools (Phase 3)

```bash
# Launch all 5 MCP tool implementations together (different functions, same file):
Task: "Implement add_task MCP tool in backend/mcp_server/tools.py"
Task: "Implement list_tasks MCP tool in backend/mcp_server/tools.py"
Task: "Implement complete_task MCP tool in backend/mcp_server/tools.py"
Task: "Implement delete_task MCP tool in backend/mcp_server/tools.py"
Task: "Implement update_task MCP tool in backend/mcp_server/tools.py"

# Then register them:
Task: "Register all 5 tools with MCP SDK in backend/mcp_server/server.py"
```

### Example 2: Frontend Chat Interface (Phase 3)

```bash
# Launch frontend tasks together:
Task: "Create protected /chat page in frontend/app/chat/page.tsx"
Task: "Embed ChatKit component in frontend/components/chat/ChatInterface.tsx"

# Then connect them:
Task: "Connect ChatKit to backend endpoint in frontend/components/chat/ChatInterface.tsx"
```

### Example 3: Polish Phase (Phase 7)

```bash
# All polish tasks can run in parallel:
Task: "Write integration test for /chat endpoint"
Task: "Create manual demo flow document"
Task: "Update README.md with Phase III instructions"
Task: "Test responsive design on mobile"
Task: "Add accessibility features"
Task: "Record demo video"
Task: "Final code cleanup"
Task: "Security review"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Chat with AI)
4. **STOP and VALIDATE**: Test basic chat functionality
   - Can user send "add task buy milk"?
   - Does AI confirm and create task?
   - Can user ask "show my tasks"?
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (Chat) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (Persistence) → Test independently → Deploy/Demo
4. Add User Story 3 (Sidebar) → Test independently → Deploy/Demo
5. Add User Story 4 (Error Handling) → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (MCP tools + chat API)
   - Developer B: User Story 1 (Frontend ChatKit)
   - Developer C: User Story 3 (Sidebar component)
3. After US1 complete:
   - Developer A: User Story 2 (Persistence)
   - Developer B: User Story 4 (Error handling)
4. Stories complete and integrate independently

---

## Task Summary

| Phase | Description | Task Count |
|-------|-------------|------------|
| Phase 1 | Setup | 8 tasks |
| Phase 2 | Foundational (Database) | 6 tasks |
| Phase 3 | User Story 1 (Chat) | 17 tasks |
| Phase 4 | User Story 2 (Persistence) | 6 tasks |
| Phase 5 | User Story 3 (Sidebar) | 6 tasks |
| Phase 6 | User Story 4 (Errors) | 7 tasks |
| Phase 7 | Polish | 8 tasks |
| **Total** | **All phases** | **58 tasks** |

**MVP Scope** (User Story 1 only): 31 tasks (Phases 1-3)
**Full Implementation**: 58 tasks (all phases)

---

## Notes

- [P] tasks = different files, no dependencies, can run in parallel
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at checkpoints to validate story independently
- Use Qwen Code agents and skills from `.qwen/agents/` and `.qwen/skills/`
- Reference constitution for Phase III requirements (no deviations allowed)
- **IMPORTANT**: Mark tasks as [x] when completed in tasks.md file
