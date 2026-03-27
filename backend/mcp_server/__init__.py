"""
MCP Server Module for Phase III AI Todo Chatbot

This module provides the MCP (Model Context Protocol) server implementation
that exposes tools for the AI assistant to interact with the todo system.
"""

from .server import MCPServer
from .tools import TodoTools

__all__ = ["MCPServer", "TodoTools"]
__version__ = "1.0.0"
