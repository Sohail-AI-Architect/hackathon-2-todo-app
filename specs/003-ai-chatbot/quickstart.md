# Quickstart: Phase III AI Todo Chatbot

**Feature**: 003-ai-chatbot  
**Date**: 2026-03-23  
**Time to Complete**: 20-30 minutes (including dependencies)

---

## Overview

This quickstart guide helps developers set up and run the Phase III AI Todo Chatbot locally. The chatbot integrates with the existing Phase II authentication and task management system.

---

## Prerequisites

Ensure you have the following installed:

- **Python 3.11+** (backend)
- **Node.js 18+** (frontend)
- **Git** (version control)
- **Docker** (optional, for containerized deployment)
- **OpenRouter API Key** (free tier - get from https://openrouter.ai/keys)

---

## Step 1: Clone Repository & Checkout Branch

```bash
cd /home/sohailnawaz/todo-app
git checkout 003-ai-chatbot
```

---

## Step 2: Backend Setup

### 2.1 Activate Virtual Environment

```bash
cd /home/sohailnawaz/todo-app/backend
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2.2 Install New Dependencies

```bash
pip install openai mcp  # OpenAI Agents SDK + Official MCP Python SDK
```

### 2.3 Configure Environment Variables

Create or update `/backend/.env`:

```bash
# Existing Phase II vars
DATABASE_URL=postgresql://neondb_owner:npg_iZKl84fUYBkg@ep-orange-flower-a7frlsz8-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require
BETTER_AUTH_SECRET=zUbHH0fuh2m7hK7AbMzblkaQzo26f7w3
BETTER_AUTH_URL=http://localhost:3000

# NEW: Phase III vars
OPENROUTER_API_KEY=sk-or-v1-YOUR_KEY_HERE
OPENAI_API_BASE=https://openrouter.ai/api/v1
```

**⚠️ Security Warning**: Never commit OPENROUTER_API_KEY to version control!

### 2.4 Run Database Migrations

```bash
# Apply new conversation/message tables
alembic upgrade head
```

This creates:
- `conversation` table
- `message` table
- Required indexes

### 2.5 Start Backend Server

```bash
uvicorn main:app --reload --port 8000
```

**Verify**: Open http://localhost:8000/docs to see FastAPI Swagger UI with new `/api/{user_id}/chat` endpoint.

---

## Step 3: Frontend Setup

### 3.1 Install New Dependencies

```bash
cd /home/sohailnawaz/todo-app/frontend
npm install openai @openai/chatkit
```

### 3.2 Configure Environment Variables

Create or update `/frontend/.env.local`:

```bash
# Existing Phase II vars
BETTER_AUTH_SECRET=zUbHH0fuh2m7hK7AbMzblkaQzo26f7w3
BETTER_AUTH_URL=http://localhost:3000
NEXT_PUBLIC_API_URL=http://localhost:8000

# NEW: Phase III vars
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-domain-key-from-openai
```

**Note**: Get domain key from OpenAI ChatKit dashboard after configuring domain allowlist.

### 3.2 Start Frontend Development Server

```bash
npm run dev
```

**Verify**: Open http://localhost:3000 to see the Next.js app.

---

## Step 4: Test the Chatbot

### 4.1 Login or Signup

1. Navigate to http://localhost:3000/login
2. Login with existing account or create new one

### 4.2 Navigate to Chat

1. Click "Chat" in navigation (or go to http://localhost:3000/chat)
2. You should see the ChatKit interface with welcome message

### 4.3 Test Natural Language Commands

Try these examples:

```
User: "add task buy groceries"
AI: "Added 'buy groceries' as task #12."

User: "show my pending tasks"
AI: "You have 3 pending tasks:
      - Buy groceries (#12)
      - Call doctor (#5)
      - Finish report (#3)"

User: "complete task 5"
AI: "Task #5 marked as complete. Great job!"

User: "delete task 3"
AI: "Task #3 deleted successfully."

User: "change task 12 to buy milk and eggs"
AI: "Updated task #12 to 'buy milk and eggs'."
```

### 4.4 Verify Sidebar Updates

1. Look at the right sidebar
2. It should show pending task count
3. After adding/completing tasks, sidebar should update within 3 seconds

### 4.5 Test Conversation Persistence

1. Have a conversation
2. Refresh the page
3. All previous messages should reappear
4. Continue conversation - AI should remember context

---

## Troubleshooting

### Backend won't start

**Error**: `ModuleNotFoundError: No module named 'mcp'`
- **Solution**: Ensure MCP SDK is installed: `pip install mcp`

**Error**: `OPENROUTER_API_KEY environment variable is not set`
- **Solution**: Check .env file has correct key

**Error**: `Table 'conversation' doesn't exist`
- **Solution**: Run migrations: `alembic upgrade head`

### Frontend won't start

**Error**: `Cannot find module '@openai/chatkit'`
- **Solution**: Install ChatKit: `npm install @openai/chatkit`

**Error**: `Domain not allowed` in ChatKit
- **Solution**: Configure domain allowlist in OpenAI ChatKit dashboard

### Chat not responding

**Error**: `401 Unauthorized`
- **Solution**: Ensure you're logged in and JWT token is valid

**Error**: `Conversation not found`
- **Solution**: Start a new conversation (don't provide conversation_id)

**Error**: `Rate limit exceeded`
- **Solution**: Wait a moment and retry (OpenRouter free tier limits)

---

## Development Workflow

### Hot Reload

Both servers support hot reload:
- Backend: `uvicorn --reload` detects Python file changes
- Frontend: `npm run dev` detects React/TypeScript changes

### Testing MCP Tools

```bash
# Test individual MCP tools
cd backend
pytest tests/mcp_tools/
```

### Database Inspection

Use Neon's web console or connect with psql:

```bash
psql "$DATABASE_URL"

# View conversations
SELECT * FROM conversation WHERE user_id = 'your-user-id';

# View messages
SELECT * FROM message WHERE conversation_id = 1 ORDER BY created_at;
```

---

## Next Steps

1. **Customize System Prompt**: Edit agent configuration in `backend/routes/chat.py`
2. **Test Error Scenarios**: Invalid task IDs, network errors, authentication failures
3. **Record Demo Video**: Show full flow in under 90 seconds
4. **Deploy to Production**:
   - Frontend: Vercel (configure domain allowlist)
   - Backend: Render/DigitalOcean
   - Database: Neon (already configured)

---

## References

- **Specification**: [spec.md](./spec.md)
- **Data Model**: [data-model.md](./data-model.md)
- **Research**: [research.md](./research.md)
- **Constitution**: [.specify/memory/constitution.md](../../.specify/memory/constitution.md)

---

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review specification and API contracts
3. Consult constitution for Phase III requirements
