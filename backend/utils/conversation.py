"""
Conversation utility functions.

This module provides helper functions for managing conversations and messages
in the Phase III AI Chatbot system.

Functions:
    get_or_create_conversation: Load existing or create new conversation
    append_message: Save a message to the database
    get_conversation_history: Retrieve all messages for a conversation
    touch_conversation: Update conversation's updated_at timestamp
"""

from sqlmodel import Session, select
from datetime import datetime
from typing import List, Dict, Optional

from models import Conversation, Message
from fastapi import HTTPException


def get_or_create_conversation(
    session: Session,
    user_id: str,
    conversation_id: Optional[int] = None
) -> Conversation:
    """
    Load existing conversation or create a new one.

    Args:
        session: Database session
        user_id: The authenticated user's ID from Better Auth
        conversation_id: Optional existing conversation ID. If None, creates new.

    Returns:
        Conversation: The loaded or newly created conversation

    Raises:
        HTTPException: 404 if conversation_id provided but not found or not owned by user
    """
    if conversation_id is not None:
        # Load existing conversation
        conversation = session.get(Conversation, conversation_id)
        
        if not conversation:
            raise HTTPException(
                status_code=404,
                detail=f"Conversation {conversation_id} not found"
            )
        
        # Verify ownership
        if conversation.user_id != user_id:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this conversation"
            )
        
        return conversation
    else:
        # Create new conversation
        conversation = Conversation(user_id=user_id)
        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        return conversation


def append_message(
    session: Session,
    conversation_id: int,
    user_id: str,
    role: str,
    content: str
) -> Message:
    """
    Save a message to the database and update conversation timestamp.

    Args:
        session: Database session
        conversation_id: The parent conversation ID
        user_id: The user's ID (must match conversation owner)
        role: Message sender role ("user" or "assistant")
        content: The message content

    Returns:
        Message: The newly created message

    Raises:
        HTTPException: 404 if conversation not found
        HTTPException: 403 if user doesn't own the conversation
        ValueError: If role is not "user" or "assistant"
    """
    # Validate role
    if role not in ("user", "assistant"):
        raise ValueError(f"Invalid role: {role}. Must be 'user' or 'assistant'")

    # Verify conversation exists and user owns it
    conversation = session.get(Conversation, conversation_id)
    
    if not conversation:
        raise HTTPException(
            status_code=404,
            detail=f"Conversation {conversation_id} not found"
        )
    
    if conversation.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this conversation"
        )

    # Create and save message
    message = Message(
        conversation_id=conversation_id,
        user_id=user_id,
        role=role,
        content=content
    )
    session.add(message)
    session.commit()
    session.refresh(message)

    # Update conversation's updated_at timestamp
    conversation.updated_at = datetime.utcnow()
    session.commit()

    return message


def get_conversation_history(
    session: Session,
    conversation_id: int
) -> List[Dict[str, str]]:
    """
    Retrieve all messages for a conversation in chronological order.

    Args:
        session: Database session
        conversation_id: The conversation ID to retrieve history for

    Returns:
        List of dictionaries with "role" and "content" keys, ordered by created_at

    Raises:
        HTTPException: 404 if conversation not found
    """
    # Verify conversation exists
    conversation = session.get(Conversation, conversation_id)
    
    if not conversation:
        raise HTTPException(
            status_code=404,
            detail=f"Conversation {conversation_id} not found"
        )

    # Query messages ordered by creation time
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
    messages = session.exec(statement).all()

    # Convert to list of dicts for LLM context
    return [
        {"role": msg.role, "content": msg.content}
        for msg in messages
    ]


def touch_conversation(session: Session, conversation_id: int) -> None:
    """
    Update the conversation's updated_at timestamp.

    Called after each new message to track the last activity time.

    Args:
        session: Database session
        conversation_id: The conversation ID to update

    Raises:
        HTTPException: 404 if conversation not found
    """
    conversation = session.get(Conversation, conversation_id)
    
    if not conversation:
        raise HTTPException(
            status_code=404,
            detail=f"Conversation {conversation_id} not found"
        )
    
    conversation.updated_at = datetime.utcnow()
    session.commit()


def delete_conversation(
    session: Session,
    conversation_id: int,
    user_id: str
) -> None:
    """
    Delete a conversation and all its messages.

    Args:
        session: Database session
        conversation_id: The conversation ID to delete
        user_id: The authenticated user's ID for ownership verification

    Raises:
        HTTPException: 404 if conversation not found
        HTTPException: 403 if user doesn't own the conversation
    """
    conversation = session.get(Conversation, conversation_id)
    
    if not conversation:
        raise HTTPException(
            status_code=404,
            detail=f"Conversation {conversation_id} not found"
        )
    
    if conversation.user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this conversation"
        )
    
    session.delete(conversation)
    session.commit()


def list_user_conversations(
    session: Session,
    user_id: str
) -> List[Conversation]:
    """
    List all conversations for a user, ordered by updated_at (most recent first).

    Args:
        session: Database session
        user_id: The user's ID

    Returns:
        List of Conversation objects owned by the user
    """
    statement = (
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
    )
    return session.exec(statement).all()
