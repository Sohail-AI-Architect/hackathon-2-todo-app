# Research: Phase III AI Todo Chatbot

**Feature**: 003-ai-chatbot  
**Date**: 2026-03-23  
**Purpose**: Document technical decisions and best practices for Phase III implementation

## Overview

All technical decisions are pre-determined by the Phase III constitution. This research document confirms best practices and implementation patterns for the mandated technology stack.

---

## Decision 1: LLM Model Selection (OpenRouter Free Tier)

**Decision**: Use qwen/qwen3-coder:free or qwen/qwen3-next-80b-a3b-instruct:free as primary model

**Rationale**: 
- Constitution mandates OpenRouter free tier only
- Qwen models demonstrate excellent tool-calling and agentic capabilities
- Large context window (262K) supports long conversation histories
- Free tier ensures zero infrastructure costs for hackathon

**Alternatives Considered**:
- nvidia/nemotron-3-super-120b-a12b:free - Strong tool calling, good fallback
- deepseek/deepseek-r1:free - Good reasoning, may be slower
- openrouter/free router - Auto-selects, less control

**Best Practices**:
1. Implement fallback chain in code (primary → fallback → other)
2. Set temperature: 0.7 for balanced reasoning & creativity
3. Set max_tokens: 4000 for full conversation context + tool calls
4. Monitor rate limits and handle gracefully

---

## Decision 2: MCP Tools Architecture

**Decision**: Use official MCP Python SDK with exactly 5 tools

**Rationale**:
- Constitution mandates MCP tools only (no direct DB access by agent)
- Official SDK ensures compatibility with OpenAI Agents SDK
- Clean separation between AI logic and data access
- Enables tool auditing and validation

**Tool Signatures** (from constitution):
1. `add_task(user_id: str, title: str, description: str | None)`
2. `list_tasks(user_id: str, status: str | None = "all")`
3. `complete_task(user_id: str, task_id: int)`
4. `delete_task(user_id: str, task_id: int)`
5. `update_task(user_id: str, task_id: int, title: str | None, description: str | None)`

**Best Practices**:
1. Each tool validates user_id against authenticated user
2. Use existing SQLModel Task model from Phase II
3. Return exact dict format specified in constitution
4. Log tool calls for debugging (no sensitive data)
5. Handle exceptions gracefully with friendly messages

---

## Decision 3: Database Schema (Conversation & Message)

**Decision**: Add two new tables with exact schema from constitution

**Rationale**:
- Stateless architecture requires DB persistence for all conversations
- Constitution specifies exact schema - no deviations allowed
- Indexes ensure fast retrieval of conversation history

**Schema**:
```python
class Conversation(SQLModel, table=True):
    __tablename__ = "conversation"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class Message(SQLModel, table=True):
    __tablename__ = "message"
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversation.id", index=True)
    user_id: str = Field()  # Redundant copy for fast filtering
    role: str = Field()  # "user" or "assistant"
    content: str = Field(sa_column=Column(Text))
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

**Indexes**:
- `conversation.user_id` - Fast user lookup
- `message.conversation_id` - Fast conversation history retrieval
- `message.created_at` - Chronological ordering

**Best Practices**:
1. Use Alembic for migrations (don't drop production data)
2. Add indexes after table creation for performance
3. Use Text type for message content (long conversations)
4. Redundant user_id in Message for fast filtering without joins

---

## Decision 4: Chat API Endpoint Design

**Decision**: POST /api/{user_id}/chat with JWT authentication

**Rationale**:
- Constitution specifies exact endpoint pattern
- RESTful design with user_id in path for ownership verification
- JSON request/response for easy frontend integration

**Request**:
```json
{
  "conversation_id": int | null,
  "message": string
}
```

**Response**:
```json
{
  "conversation_id": int,
  "response": string,
  "tool_calls": array (optional)
}
```

**Flow**:
1. Authenticate & extract user_id from JWT
2. Load/create conversation from DB
3. Append user message to Message table
4. Build messages array (system prompt + history + new message)
5. Run OpenAI Agents SDK agent with MCP tools
6. Execute tool calls via MCP
7. Save assistant response to DB
8. Return response to frontend

**Best Practices**:
1. Reuse Phase II JWT verification middleware
2. Validate user_id matches token claims
3. Handle conversation not found gracefully
4. Truncate old messages if history exceeds token limits
5. Log errors without exposing API keys

---

## Decision 5: Frontend ChatKit Integration

**Decision**: Embed OpenAI ChatKit at /chat route with custom configuration

**Rationale**:
- Constitution mandates ChatKit for embeddable chat UI
- Domain allowlist required for production (Vercel URL)
- Quick replies reduce typing friction

**Configuration**:
```typescript
<ChatKit
  apiEndpoint="/api/[user_id]/chat"
  domainKey={process.env.NEXT_PUBLIC_OPENAI_DOMAIN_KEY}
  initialMessages={[welcomeMessage, examples]}
  quickReplies={["Add new task", "Show pending tasks", "Show all tasks", "Help"]}
  theme={{ primary: 'teal-600', rounded: true }}
/>
```

**Layout**:
- Header: "AI Todo Assistant" + logout
- Main (80% width): ChatKit conversation window
- Right sidebar (collapsible): Live task preview

**Best Practices**:
1. Protect /chat route (redirect if not authenticated)
2. Configure domain allowlist early (Vercel URL)
3. Use Tailwind-compatible theme
4. Implement onMessage callback for sidebar refresh
5. Add ARIA labels for accessibility

---

## Decision 6: Live Task Sidebar

**Decision**: Polling every 5 seconds + refresh on chat action

**Rationale**:
- Constitution requires sidebar to update after actions
- Polling ensures sidebar stays in sync even if user asks AI to show tasks
- Simple implementation (no WebSockets needed)

**Implementation**:
```typescript
// Poll every 5 seconds
useEffect(() => {
  const interval = setInterval(() => {
    fetchTasks();
  }, 5000);
  return () => clearInterval(interval);
}, []);

// Also refresh after chat action
const handleChatMessage = async () => {
  await sendMessage(message);
  await fetchTasks(); // Refresh sidebar
};
```

**Display**:
- Pending count
- Recent 5 tasks (title + checkbox status)
- Collapsible on mobile

**Best Practices**:
1. Debounce rapid refreshes
2. Show loading indicator during refresh
3. Handle errors gracefully (don't break chat)
4. Make sidebar collapsible for mobile

---

## Decision 7: System Prompt Design

**Decision**: Define agent role, tool usage, and polite confirmations

**Rationale**:
- Constitution requires polite confirmation messages
- Agent must use tools correctly
- Consistent personality across interactions

**Template**:
```
You are a helpful Todo AI assistant. You help users manage their tasks through natural conversation.

Guidelines:
- Use the available tools to add, list, complete, delete, or update tasks
- Always confirm actions politely: "Added 'buy milk' as task #12."
- If a task is not found, say "I couldn't find task #X in your list."
- Never expose technical details, task IDs, or internal errors unless asked
- Use Markdown formatting: **bold** for actions, bullet lists for tasks
- Be friendly, natural, and helpful

Available tools:
- add_task: Create a new task
- list_tasks: Show user's tasks (filter by status)
- complete_task: Mark a task as done
- delete_task: Remove a task
- update_task: Change task title or description

Example responses:
- "Added 'Buy groceries' as task #8."
- "You have 3 pending tasks:
  - Buy groceries (#8)
  - Call doctor (#5)
  - Finish report (#3)"
- "Task #5 marked as complete. Great job!"
```

**Best Practices**:
1. Keep prompt concise but comprehensive
2. Include example responses
3. Define tool usage clearly
4. Specify tone and personality
5. Test with various inputs

---

## Summary of Resolved Clarifications

All technical decisions were pre-determined by the Phase III constitution. No NEEDS CLARIFICATION markers remain.

| Topic | Decision | Source |
|-------|----------|--------|
| LLM Provider | OpenRouter free tier | Constitution |
| Primary Model | qwen/qwen3-coder:free | Research |
| MCP Tools | Exactly 5 (constitution) | Constitution |
| Database | Neon PostgreSQL + new tables | Constitution |
| Frontend | Next.js + ChatKit | Constitution |
| Auth | Better Auth JWT (Phase II) | Constitution |
| Sidebar Updates | Polling every 5s + on action | Research |

---

## Next Steps

Proceed to Phase 1: Design & Contracts
1. Create data-model.md with SQLModel entities
2. Generate API contracts (OpenAPI schema)
3. Write quickstart.md for developer onboarding
4. Update agent context with technology stack
