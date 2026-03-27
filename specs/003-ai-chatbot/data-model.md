# Data Model: Phase III AI Chatbot

**Feature**: 003-ai-chatbot  
**Date**: 2026-03-23  
**Database**: Neon PostgreSQL

## Overview

This document defines the new database entities for Phase III conversation management. The existing Phase II Task model is retained and accessed exclusively through MCP tools.

---

## Entity Relationship Diagram

```
┌─────────────┐         ┌─────────────┐         ┌─────────────┐
│    User     │         │ Conversation│         │   Message   │
├─────────────┤         ├─────────────┤         ├─────────────┤
│ id (PK)     │◄────────│ user_id (FK)│◄────────│ user_id     │
│ email       │    1:N  │ id (PK)     │    1:N  │ id (PK)     │
│ hashed_pw   │         │ created_at  │         │ conv_id (FK)│
│ created_at  │         │ updated_at  │         │ role        │
└─────────────┘         └─────────────┘         │ content     │
                                                │ created_at  │
                                                └─────────────┘
```

**Relationships**:
- One User → Many Conversations (1:N)
- One Conversation → Many Messages (1:N)
- Messages reference both Conversation and User (redundant for performance)

---

## Entity: Conversation

**Description**: Represents a chat session between a user and the AI assistant.

**Table Name**: `conversation`

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | int | PK, AUTO INCREMENT | Unique conversation identifier |
| user_id | str | FK → users.id, INDEX, NOT NULL | Owner's user ID from Better Auth |
| created_at | datetime | NOT NULL, DEFAULT now() | Conversation creation timestamp |
| updated_at | datetime | NOT NULL, DEFAULT now() | Last message timestamp |

### SQLModel Definition

```python
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, List

class Conversation(SQLModel, table=True):
    __tablename__ = "conversation"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(
        foreign_key="users.id",
        index=True,
        nullable=False,
        description="Owner's user ID from Better Auth"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationship to messages
    messages: List["Message"] = Relationship(back_populates="conversation")
```

### Validation Rules

- **user_id**: Must reference valid user from Better Auth users table
- **created_at**: Auto-generated on conversation creation
- **updated_at**: Auto-updated on each new message

### Indexes

```sql
-- Primary index (auto-created by PK)
CREATE UNIQUE INDEX idx_conversation_id ON conversation(id);

-- User lookup index (required for filtering by user)
CREATE INDEX idx_conversation_user_id ON conversation(user_id);
```

---

## Entity: Message

**Description**: Represents a single message in a conversation (either user or assistant).

**Table Name**: `message`

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | int | PK, AUTO INCREMENT | Unique message identifier |
| conversation_id | int | FK → conversation.id, INDEX, NOT NULL | Parent conversation |
| user_id | str | NOT NULL | Redundant copy for fast filtering |
| role | str | NOT NULL, CHECK IN ('user', 'assistant') | Message sender |
| content | str | TEXT type, NOT NULL | Message content |
| created_at | datetime | NOT NULL, DEFAULT now() | Message timestamp |

### SQLModel Definition

```python
class Message(SQLModel, table=True):
    __tablename__ = "message"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(
        foreign_key="conversation.id",
        index=True,
        nullable=False,
        description="Parent conversation"
    )
    user_id: str = Field(
        nullable=False,
        description="Redundant copy for fast filtering"
    )
    role: str = Field(
        nullable=False,
        description="Message sender: 'user' or 'assistant'"
    )
    content: str = Field(
        sa_column=Column(Text),
        nullable=False,
        description="Message content"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationship to conversation
    conversation: Optional[Conversation] = Relationship(back_populates="messages")
```

### Validation Rules

- **conversation_id**: Must reference valid conversation
- **user_id**: Must match conversation's user_id (enforced in code)
- **role**: Must be exactly "user" or "assistant" (case-sensitive)
- **content**: Can be long text (use Text column type)
- **created_at**: Auto-generated on message save

### Indexes

```sql
-- Primary index (auto-created by PK)
CREATE UNIQUE INDEX idx_message_id ON message(id);

-- Conversation lookup index (required for history retrieval)
CREATE INDEX idx_message_conversation_id ON message(conversation_id);

-- Created at index (required for chronological ordering)
CREATE INDEX idx_message_created_at ON message(created_at);

-- Composite index (optimal for history queries)
CREATE INDEX idx_message_conv_created ON message(conversation_id, created_at);
```

---

## Entity: Task (Existing from Phase II)

**Note**: Task model is retained from Phase II and accessed ONLY through MCP tools.

**Table Name**: `tasks`

### Fields (Reference)

| Field | Type | Constraints |
|-------|------|-------------|
| id | int | PK, AUTO INCREMENT |
| user_id | str | FK → users.id, INDEX |
| title | str | 1-200 chars, NOT NULL |
| description | str | 0-1000 chars, NULLABLE |
| completed | bool | DEFAULT False |
| created_at | datetime | AUTO |
| updated_at | datetime | AUTO |

**Access Pattern**: All task operations MUST go through MCP tools (no direct SQL queries from agent).

---

## Query Patterns

### Get or Create Conversation

```python
def get_or_create_conversation(user_id: str, conversation_id: Optional[int] = None) -> Conversation:
    """
    Load existing conversation or create new one.
    """
    if conversation_id:
        # Load existing
        conversation = session.get(Conversation, conversation_id)
        if not conversation or conversation.user_id != user_id:
            raise HTTPException(404, "Conversation not found")
        return conversation
    else:
        # Create new
        conversation = Conversation(user_id=user_id)
        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        return conversation
```

### Append Message

```python
def append_message(
    conversation_id: int,
    user_id: str,
    role: str,
    content: str
) -> Message:
    """
    Save a message to the database.
    """
    message = Message(
        conversation_id=conversation_id,
        user_id=user_id,
        role=role,
        content=content
    )
    session.add(message)
    session.commit()
    session.refresh(message)
    
    # Update conversation's updated_at
    conversation = session.get(Conversation, conversation_id)
    conversation.updated_at = datetime.utcnow()
    session.commit()
    
    return message
```

### Get Conversation History

```python
def get_conversation_history(conversation_id: int) -> List[dict]:
    """
    Retrieve all messages for a conversation in chronological order.
    Returns list of {"role": str, "content": str} for LLM context.
    """
    messages = session.exec(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    ).all()
    
    return [
        {"role": msg.role, "content": msg.content}
        for msg in messages
    ]
```

### Update Conversation Timestamp

```python
def touch_conversation(conversation_id: int) -> None:
    """
    Update the conversation's updated_at timestamp.
    Called after each new message.
    """
    conversation = session.get(Conversation, conversation_id)
    if conversation:
        conversation.updated_at = datetime.utcnow()
        session.commit()
```

---

## Migration Script

```python
"""Add conversation and message tables

Revision ID: phase-iii-add-conversation-message
Revises: phase-ii-task-crud-auth
Create Date: 2026-03-23

"""
from alembic import op
import sqlalchemy as sa
import sqlmodel

# revision identifiers
revision = 'phase-iii-add-conversation-message'
down_revision = 'phase-ii-task-crud-auth'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create conversation table
    op.create_table(
        'conversation',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_conversation_user_id', 'conversation', ['user_id'], unique=False)
    
    # Create message table
    op.create_table(
        'message',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('role', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversation.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_message_conversation_id', 'message', ['conversation_id'], unique=False)
    op.create_index('idx_message_created_at', 'message', ['created_at'], unique=False)
    op.create_index('idx_message_conv_created', 'message', ['conversation_id', 'created_at'], unique=False)


def downgrade() -> None:
    # Drop indexes
    op.drop_index('idx_message_conv_created', table_name='message')
    op.drop_index('idx_message_created_at', table_name='message')
    op.drop_index('idx_message_conversation_id', table_name='message')
    op.drop_index('idx_conversation_user_id', table_name='conversation')
    
    # Drop tables
    op.drop_table('message')
    op.drop_table('conversation')
```

---

## Data Retention

- Conversations are retained indefinitely until user deletes account
- Deleting a user cascades to delete all their conversations and messages
- No automatic cleanup in Phase III (save for later phases)
- Message content stored as TEXT (no length limit)

---

## Security Considerations

1. **User Isolation**: Every query filters by user_id
2. **Foreign Keys**: Ensure conversation always belongs to valid user
3. **Cascade Delete**: Prevents orphaned messages when conversation deleted
4. **No Direct Access**: Frontend never queries messages directly (only through chat endpoint)
5. **Role Validation**: Enforced in code (must be "user" or "assistant")

---

## References

- [SQLModel Documentation](https://sqlmodel.tiangolo.com/)
- [Neon PostgreSQL](https://neon.tech/docs)
- Specification: [spec.md](./spec.md) - Key Entities section
- Constitution: [.specify/memory/constitution.md](../../.specify/memory/constitution.md) - Database Schema Rules
