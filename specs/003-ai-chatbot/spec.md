# Feature Specification: Phase III AI Todo Chatbot

**Feature Branch**: `003-ai-chatbot`
**Created**: 2026-03-23
**Status**: Draft
**Input**: Phase III AI Todo Chatbot - Natural language interface for task management via MCP tools and OpenAI Agents SDK

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Chat with AI to Manage Tasks (Priority: P1)

As an authenticated user, I want to navigate to a chat interface and converse naturally with an AI assistant to manage my todo list, so that I can add, view, complete, update, and delete tasks without manually filling forms or clicking buttons.

**Why this priority**: This is the core value proposition of Phase III - replacing manual UI interactions with natural language commands. Without this, there is no AI chatbot feature.

**Independent Test**: Can be fully tested by navigating to /chat, sending messages like "add task buy milk" and "show my tasks", and verifying the AI responds appropriately and tasks are created/listed correctly.

**Acceptance Scenarios**:

1. **Given** I am logged in, **When** I navigate to /chat, **Then** I see a chat interface with a welcome message and quick reply suggestions
2. **Given** I am in the chat, **When** I type "add task buy groceries", **Then** the AI confirms "Added 'buy groceries' as task #X" and the task appears in my list
3. **Given** I have tasks, **When** I ask "show my pending tasks", **Then** the AI displays a formatted list of my pending tasks
4. **Given** I have task #5, **When** I say "complete task 5", **Then** the AI confirms completion and the task is marked done in the database

---

### User Story 2 - Conversation History Persists (Priority: P2)

As a user, I want my conversation history to be saved and restored when I refresh the page or return later, so that I can continue where I left off without losing context.

**Why this priority**: Conversation persistence is essential for a usable chatbot experience. Users expect to see their previous interactions and for the AI to remember context.

**Independent Test**: Can be fully tested by having a conversation, refreshing the page, and verifying the conversation history reappears and the AI can reference previous messages.

**Acceptance Scenarios**:

1. **Given** I have had a conversation, **When** I refresh the page, **Then** all previous messages (user and assistant) are displayed in the chat
2. **Given** I have an existing conversation, **When** I send a new message referencing a previous task, **Then** the AI understands the context and responds appropriately
3. **Given** I start a new conversation, **When** I don't provide a conversation_id, **Then** a new conversation is automatically created

---

### User Story 3 - Live Task Preview Sidebar (Priority: P3)

As a user, I want to see a live preview of my tasks alongside the chat, so that I can visually confirm the AI's actions and see my current task list without asking.

**Why this priority**: The sidebar provides visual confirmation and reduces the need to ask "show my tasks" repeatedly. It enhances the UX but is not core to the chatbot functionality.

**Independent Test**: Can be fully tested by verifying the sidebar shows task counts and recent tasks, and updates after chat actions.

**Acceptance Scenarios**:

1. **Given** I am in the chat, **When** I look at the sidebar, **Then** I see pending task count and a list of recent tasks
2. **Given** I add a task via chat, **When** the action completes, **Then** the sidebar updates to show the new task
3. **Given** the sidebar is open, **When** I complete a task via chat, **Then** the task shows as completed in the sidebar

---

### User Story 4 - Friendly Error Handling (Priority: P4)

As a user, I want to receive friendly, helpful error messages when something goes wrong, so that I understand what happened and how to fix it without seeing technical jargon.

**Why this priority**: Good error handling improves user trust and reduces frustration. While important for UX, it's not core functionality.

**Independent Test**: Can be fully tested by triggering various error conditions (invalid task ID, network error, authentication failure) and verifying friendly messages are shown.

**Acceptance Scenarios**:

1. **Given** I reference a non-existent task, **When** I ask to complete it, **Then** the AI says "I couldn't find task #X in your list" instead of a technical error
2. **Given** my session expires, **When** I send a message, **Then** I am redirected to login without seeing authentication errors
3. **Given** the AI is unavailable, **When** I send a message, **Then** I see a friendly "I'm having trouble right now, please try again in a moment" message

---

### Edge Cases

- What happens when the user sends an empty message? → AI politely asks for valid input
- What happens when the user sends gibberish or unclear input? → AI asks for clarification politely
- What happens when the LLM service is down or rate-limited? → AI shows friendly error with retry suggestion
- What happens when the user references a task that belongs to another user? → AI says "I couldn't find that task" (security by obscurity)
- What happens when the conversation history is very long? → System truncates oldest messages while keeping context
- How does the system handle special characters or very long task titles? → Validates and truncates with friendly message

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a chat interface accessible at /chat route for authenticated users
- **FR-002**: System MUST accept natural language input for all 5 basic task operations (add, list, complete, delete, update)
- **FR-003**: System MUST persist all conversation messages (user and assistant) in the database with timestamps
- **FR-004**: System MUST restore conversation history when user returns to chat with existing conversation_id
- **FR-005**: System MUST auto-create new conversation if no conversation_id is provided
- **FR-006**: System MUST display a live task preview sidebar showing pending count and recent tasks
- **FR-007**: System MUST update the task sidebar after each chat action completes
- **FR-008**: System MUST provide quick reply suggestions to reduce typing friction
- **FR-009**: System MUST respond with polite confirmations for all successful actions
- **FR-010**: System MUST display friendly, non-technical error messages for all failure scenarios
- **FR-011**: System MUST validate JWT token and verify user_id matches for all operations
- **FR-012**: System MUST return 401 Unauthorized for missing/invalid tokens
- **FR-013**: System MUST return 403 Forbidden for user_id mismatch
- **FR-014**: System MUST use exactly 5 MCP tools for all task operations (no direct database access)
- **FR-015**: System MUST route all LLM calls through OpenRouter free tier endpoint

### Key Entities *(include if data involves data)*

- **Conversation**: Represents a chat session between a user and the AI assistant. Contains user reference, creation timestamp, and last update timestamp.
- **Message**: Represents a single message in a conversation. Contains reference to conversation, user ID, role (user or assistant), message content, and creation timestamp.
- **Task**: (Existing from Phase II) Represents a todo item. Accessed only through MCP tools.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can complete all 5 basic task operations (add, list, complete, delete, update) via natural language chat in under 30 seconds
- **SC-002**: 95% of user messages receive appropriate AI responses within 5 seconds
- **SC-003**: Conversation history loads and displays within 2 seconds of page load
- **SC-004**: 100% of task operations performed via chat are correctly persisted in the database
- **SC-005**: Users can successfully resume conversations after page refresh with 100% message history intact
- **SC-006**: Error messages are displayed in friendly, non-technical language for 100% of failure scenarios
- **SC-007**: Task sidebar updates within 3 seconds after any chat action completes
- **SC-008**: System correctly rejects unauthorized access attempts with appropriate HTTP status codes (401/403)
- **SC-009**: Full end-to-end demo (signup → chat → add task → complete → delete) can be completed in under 90 seconds
- **SC-010**: User satisfaction rating of 80% or higher for chatbot interactions (measured via usability testing)

### Assumptions

- Users have existing authenticated accounts from Phase II
- OpenRouter free tier API is available and accessible
- Users have modern browsers with JavaScript enabled
- Users understand basic natural language commands for task management

### Dependencies

- Phase II authentication system (Better Auth + JWT)
- Phase II task CRUD REST API (for MCP tools to use)
- OpenRouter API service (external dependency)
- OpenAI ChatKit or compatible frontend chat UI library
- Official MCP Python SDK
- OpenAI Agents SDK

## Notes

- This specification intentionally excludes Phase IV/V features (recurring tasks, due dates, priorities, tags, search/sort, reminders)
- All LLM calls must use OpenRouter free tier models to minimize costs
- The existing Phase II web UI remains functional and unchanged
- MCP tools must validate user_id against authenticated user for security
- Conversation history should be truncated if it exceeds token limits (implementation detail)
