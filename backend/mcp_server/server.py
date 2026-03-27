"""
MCP Server Implementation

This module implements the MCP server that provides tools for the AI assistant
to manage todo tasks via natural language commands.

Uses the official MCP Python SDK to expose tools for:
- add_task: Create a new task
- list_tasks: List tasks filtered by status
- complete_task: Mark a task as complete
- delete_task: Delete a task
- update_task: Update task details
"""

import logging
from typing import Any, Dict, List

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .tools import TodoTools

logger = logging.getLogger(__name__)


class MCPServer:
    """
    MCP Server for AI Todo Chatbot

    This server exposes tools for task management operations via the
    official MCP Python SDK. All tools enforce user ownership validation.
    """

    def __init__(self, name: str = "todo-mcp-server"):
        """
        Initialize MCP Server.

        Args:
            name: Server name for MCP protocol
        """
        self.server = Server(name)
        self.tools = TodoTools()
        self._setup_handlers()

    def _setup_handlers(self) -> None:
        """Set up MCP server request handlers for tools."""

        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """
            Return list of available MCP tools with metadata.

            Each tool includes:
            - name: Tool identifier
            - description: Human-readable description
            - inputSchema: JSON Schema for parameter validation
            """
            return [
                Tool(
                    name="add_task",
                    description="Create a new todo task for the authenticated user. Use this when the user wants to add a new task to their todo list.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "Authenticated user ID (from JWT token)"
                            },
                            "title": {
                                "type": "string",
                                "description": "Task title (1-200 characters, required)"
                            },
                            "description": {
                                "type": "string",
                                "description": "Optional task description (0-1000 characters)"
                            }
                        },
                        "required": ["user_id", "title"]
                    }
                ),
                Tool(
                    name="list_tasks",
                    description="List all tasks for a user, optionally filtered by status (all, pending, completed). Use this when the user wants to see their tasks.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "Authenticated user ID (from JWT token)"
                            },
                            "status": {
                                "type": "string",
                                "enum": ["all", "pending", "completed"],
                                "description": "Filter by task status. Default is 'all'"
                            }
                        },
                        "required": ["user_id"]
                    }
                ),
                Tool(
                    name="complete_task",
                    description="Mark a task as complete by its ID. Use this when the user wants to mark a task as done.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "Authenticated user ID (from JWT token) for authorization"
                            },
                            "task_id": {
                                "type": "integer",
                                "description": "Task ID to complete"
                            }
                        },
                        "required": ["user_id", "task_id"]
                    }
                ),
                Tool(
                    name="delete_task",
                    description="Delete a task by its ID. Use this when the user wants to permanently remove a task from their list.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "Authenticated user ID (from JWT token) for authorization"
                            },
                            "task_id": {
                                "type": "integer",
                                "description": "Task ID to delete"
                            }
                        },
                        "required": ["user_id", "task_id"]
                    }
                ),
                Tool(
                    name="update_task",
                    description="Update task details (title and/or description). Use this when the user wants to modify an existing task.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "Authenticated user ID (from JWT token) for authorization"
                            },
                            "task_id": {
                                "type": "integer",
                                "description": "Task ID to update"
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
                        "required": ["user_id", "task_id"]
                    }
                )
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """
            Handle tool calls from the AI assistant.

            Executes the requested tool with the provided arguments and
            returns the result as text content.

            Args:
                name: Tool name to call
                arguments: Tool arguments as dict

            Returns:
                List of TextContent with tool execution result
            """
            logger.info(f"Tool called: {name} with arguments: {arguments}")

            try:
                result = await self._execute_tool(name, arguments)
                return [
                    TextContent(
                        type="text",
                        text=str(result)
                    )
                ]
            except Exception as e:
                logger.error(f"Tool execution error: {str(e)}")
                return [
                    TextContent(
                        type="text",
                        text=f"Error executing tool '{name}': {str(e)}"
                    )
                ]

    async def _execute_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the requested tool with provided arguments.

        Args:
            name: Tool name to execute
            arguments: Tool arguments

        Returns:
            Tool execution result as dict

        Raises:
            ValueError: If unknown tool name is provided
        """
        # Extract user_id from arguments for validation
        user_id = arguments.get("user_id")
        if not user_id:
            raise ValueError("user_id is required for all tools")

        if name == "add_task":
            return await self.tools.add_task(
                user_id=user_id,
                title=arguments.get("title", ""),
                description=arguments.get("description")
            )
        elif name == "list_tasks":
            return await self.tools.list_tasks(
                user_id=user_id,
                status=arguments.get("status", "all")
            )
        elif name == "complete_task":
            task_id = arguments.get("task_id")
            if task_id is None:
                raise ValueError("task_id is required for complete_task")
            return await self.tools.complete_task(
                user_id=user_id,
                task_id=task_id
            )
        elif name == "delete_task":
            task_id = arguments.get("task_id")
            if task_id is None:
                raise ValueError("task_id is required for delete_task")
            return await self.tools.delete_task(
                user_id=user_id,
                task_id=task_id
            )
        elif name == "update_task":
            task_id = arguments.get("task_id")
            if task_id is None:
                raise ValueError("task_id is required for update_task")
            return await self.tools.update_task(
                user_id=user_id,
                task_id=task_id,
                title=arguments.get("title"),
                description=arguments.get("description")
            )
        else:
            raise ValueError(f"Unknown tool: {name}")

    async def run(self) -> None:
        """
        Run the MCP server using stdio transport.

        This is the main entry point for running the MCP server
        as a standalone process.
        """
        logger.info("Starting MCP server...")
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


# Entry point for running the MCP server
async def main():
    """Main entry point for MCP server."""
    server = MCPServer()
    await server.run()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
