"""
OpenRouter LLM Client.

This module provides the OpenRouter API client configuration for the AI chatbot.
OpenRouter provides access to multiple LLM models through a unified API.
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class OpenRouterClient:
    """
    OpenRouter LLM Client for AI Chatbot.

    Configures the OpenAI SDK to use OpenRouter's API endpoint
    with the preferred model for todo assistant tasks.

    Attributes:
        client: OpenAI client configured for OpenRouter
        model: The preferred model for chat completions
        temperature: Model temperature for response generation
        max_tokens: Maximum tokens in response
    """

    def __init__(self):
        """
        Initialize OpenRouter client with configuration from environment.

        Environment Variables:
            OPENROUTER_API_KEY: API key for OpenRouter (required)
            OPENAI_API_BASE: Base URL for OpenRouter API (optional, uses default)
        """
        api_key = os.getenv("OPENROUTER_API_KEY")
        base_url = os.getenv("OPENAI_API_BASE", "https://openrouter.ai/api/v1")

        if not api_key:
            raise ValueError("OPENROUTER_API_KEY environment variable is not set")

        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
        )

        # Model configuration - using OpenRouter's free router
        # 'openrouter/free' automatically selects available free models that support tool calling
        # This ensures we always have access to a working free model with function calling support
        self.model = "openrouter/free"
        self.temperature = 0.7  # Balanced creativity/consistency
        self.max_tokens = 4000  # Maximum response length

    def create_completion(
        self,
        messages: list[dict],
        temperature: float | None = None,
        max_tokens: int | None = None,
        model: str | None = None,
        **kwargs
    ) -> str:
        """
        Create a chat completion using OpenRouter.

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Override default temperature (0.0-2.0)
            max_tokens: Override default max tokens
            model: Override default model
            **kwargs: Additional arguments to pass to OpenAI API

        Returns:
            str: The assistant's response content

        Raises:
            openai.APIError: On API communication errors
            openai.AuthenticationError: On invalid API key
            openai.RateLimitError: On rate limit exceeded
        """
        response = self.client.chat.completions.create(
            model=model or self.model,
            messages=messages,
            temperature=temperature or self.temperature,
            max_tokens=max_tokens or self.max_tokens,
            **kwargs
        )

        return response.choices[0].message.content

    def create_completion_with_tools(
        self,
        messages: list[dict],
        tools: list[dict],
        temperature: float | None = None,
        max_tokens: int | None = None,
        model: str | None = None,
        **kwargs
    ) -> dict:
        """
        Create a chat completion with tool calling support.

        Args:
            messages: List of message dicts with 'role' and 'content'
            tools: List of tool definitions in OpenAI function format
            temperature: Override default temperature
            max_tokens: Override default max tokens
            model: Override default model
            **kwargs: Additional arguments to pass to OpenAI API

        Returns:
            dict: Contains 'content' (str) and 'tool_calls' (list or None)
        """
        response = self.client.chat.completions.create(
            model=model or self.model,
            messages=messages,
            temperature=temperature or self.temperature,
            max_tokens=max_tokens or self.max_tokens,
            tools=tools,
            **kwargs
        )

        choice = response.choices[0].message

        return {
            "content": choice.content or "",
            "tool_calls": choice.tool_calls,
        }


# Global client instance for reuse
_openrouter_client: OpenRouterClient | None = None


def get_openrouter_client() -> OpenRouterClient:
    """
    Get or create the global OpenRouter client instance.

    Returns:
        OpenRouterClient: Configured client instance
    """
    global _openrouter_client
    if _openrouter_client is None:
        _openrouter_client = OpenRouterClient()
    return _openrouter_client
