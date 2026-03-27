"""
Chat API Routes.

This module provides the chat endpoint for the AI Todo Assistant.
Users can interact with the AI via natural language to manage their tasks.

Endpoints:
    POST /api/{user_id}/chat - Send a message and get AI response
"""

import logging
from fastapi import APIRouter, HTTPException, Depends, status
from sqlmodel import Session
from typing import Optional, List, Any
from pydantic import BaseModel

from db import get_db
from middleware.auth import verify_chat_jwt, validate_user_id_match
from utils.conversation import (
    get_or_create_conversation,
    append_message,
    get_conversation_history,
)
from llm.openrouter_client import get_openrouter_client
from prompts.system_prompt import get_system_message
from mcp_server.tools import TodoTools

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Chat"])


class ChatRequest(BaseModel):
    """
    Chat request schema.

    Attributes:
        message: The user's message (required)
        conversation_id: Optional existing conversation ID
    """
    message: str
    conversation_id: Optional[int] = None


class ToolCallResult(BaseModel):
    """
    Tool call result schema.

    Attributes:
        tool_name: Name of the tool that was called
        arguments: Arguments passed to the tool
        result: The tool's result
    """
    tool_name: str
    arguments: dict
    result: Any


class ChatResponse(BaseModel):
    """
    Chat response schema.

    Attributes:
        conversation_id: The conversation ID for future requests
        response: The AI assistant's response text
        tool_calls: List of tool calls that were executed
    """
    conversation_id: int
    response: str
    tool_calls: List[ToolCallResult] = []


# MCP Tool definitions for OpenAI function calling format
MCP_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Create a new task with a title and optional description",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Task title (1-200 characters)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional task description (0-1000 characters)"
                    }
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "List tasks filtered by status",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "enum": ["all", "pending", "completed"],
                        "description": "Filter by status (default: all)"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a task as complete by ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to complete"
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete a task by ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to delete"
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update a task's title or description",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to update"
                    },
                    "title": {
                        "type": "string",
                        "description": "New task title (optional)"
                    },
                    "description": {
                        "type": "string",
                        "description": "New task description (optional)"
                    }
                },
                "required": ["task_id"]
            }
        }
    }
]


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat(
    user_id: str,
    request: ChatRequest,
    db: Session = Depends(get_db),
    token_user_id: str = Depends(verify_chat_jwt),
):
    """
    Chat with the AI Todo Assistant.

    This endpoint:
    1. Validates JWT authentication
    2. Verifies user_id matches token
    3. Loads or creates conversation
    4. Saves user message to database
    5. Builds message history with system prompt
    6. Calls LLM with MCP tools
    7. Executes any tool calls
    8. Saves assistant response
    9. Returns response with conversation_id

    Args:
        user_id: User ID from path (must match JWT token)
        request: Chat request with message and optional conversation_id
        db: Database session
        token_user_id: User ID extracted from JWT token

    Returns:
        ChatResponse: Contains conversation_id, response text, and tool_calls

    Raises:
        HTTPException: 401 on missing/invalid token
        HTTPException: 403 on user_id mismatch
        HTTPException: 400 on empty message
        HTTPException: 500 on LLM service errors
    """
    # Validate user_id matches token (security check)
    validate_user_id_match(token_user_id, user_id)

    # Validate message is not empty
    if not request.message or not request.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty. Please provide a valid message.",
        )

    try:
        # Load or create conversation
        conversation = get_or_create_conversation(
            session=db,
            user_id=user_id,
            conversation_id=request.conversation_id
        )

        # Save user message to database
        append_message(
            session=db,
            conversation_id=conversation.id,
            user_id=user_id,
            role="user",
            content=request.message
        )

        # Get conversation history
        history = get_conversation_history(
            session=db,
            conversation_id=conversation.id
        )

        # Build messages array with system prompt
        messages = [get_system_message()] + history

        # Get OpenRouter client
        client = get_openrouter_client()

        # Call LLM with tools
        llm_response = client.create_completion_with_tools(
            messages=messages,
            tools=MCP_TOOLS
        )

        # Initialize tool calls tracking
        tool_call_results: List[ToolCallResult] = []
        assistant_response = llm_response["content"]

        # Execute tool calls if any
        if llm_response.get("tool_calls"):
            tools = TodoTools()

            for tool_call in llm_response["tool_calls"]:
                function = tool_call.function
                tool_name = function.name
                arguments = function.arguments or {}

                # Parse arguments (they come as JSON string)
                import json
                try:
                    args = json.loads(arguments) if isinstance(arguments, str) else arguments
                except json.JSONDecodeError:
                    args = {}

                # Add user_id to arguments (required for all tools)
                args["user_id"] = user_id

                try:
                    # Execute the tool
                    if tool_name == "add_task":
                        result = await tools.add_task(
                            user_id=args["user_id"],
                            title=args.get("title", ""),
                            description=args.get("description")
                        )
                    elif tool_name == "list_tasks":
                        result = await tools.list_tasks(
                            user_id=args["user_id"],
                            status=args.get("status", "all")
                        )
                    elif tool_name == "complete_task":
                        result = await tools.complete_task(
                            user_id=args["user_id"],
                            task_id=args.get("task_id", 0)
                        )
                    elif tool_name == "delete_task":
                        result = await tools.delete_task(
                            user_id=args["user_id"],
                            task_id=args.get("task_id", 0)
                        )
                    elif tool_name == "update_task":
                        result = await tools.update_task(
                            user_id=args["user_id"],
                            task_id=args.get("task_id", 0),
                            title=args.get("title"),
                            description=args.get("description")
                        )
                    else:
                        result = {"error": f"Unknown tool: {tool_name}"}

                    # Track tool call
                    tool_call_results.append(ToolCallResult(
                        tool_name=tool_name,
                        arguments=args,
                        result=result
                    ))

                    # Format tool result for LLM context
                    tool_result_message = f"Tool '{tool_name}' executed successfully. Result: {result}"

                    # Add tool result to messages for LLM context
                    messages.append({
                        "role": "assistant",
                        "content": f"[Calling {tool_name} with {args}]"
                    })
                    messages.append({
                        "role": "user",
                        "content": tool_result_message
                    })

                except Exception as e:
                    logger.error(f"Tool execution error for {tool_name}: {str(e)}")
                    tool_call_results.append(ToolCallResult(
                        tool_name=tool_name,
                        arguments=args,
                        result={"error": str(e)}
                    ))

            # Get final response from LLM after tool execution
            if tool_call_results:
                final_response = client.create_completion(
                    messages=messages,
                    temperature=0.7
                )
                assistant_response = final_response

        # Save assistant response to database
        append_message(
            session=db,
            conversation_id=conversation.id,
            user_id=user_id,
            role="assistant",
            content=assistant_response
        )

        # Return response
        return ChatResponse(
            conversation_id=conversation.id,
            response=assistant_response,
            tool_calls=tool_call_results
        )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Chat endpoint error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="I'm having trouble right now, please try again in a moment.",
        )
