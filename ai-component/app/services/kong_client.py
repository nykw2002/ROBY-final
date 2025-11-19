"""
AIGA Proxy Client for Claude Sonnet 4.

This client uses the AIGA Proxy LLM service which handles Kong Gateway
authentication and provides an OpenAI-compatible API interface.
"""

import os
import logging
from typing import Optional, List, Dict, Any
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class KongGatewayClient:
    """Client for calling Claude Sonnet 4 via AIGA Proxy LLM."""

    def __init__(
        self,
        proxy_base_url: Optional[str] = None,
        model: str = "claude-sonnet-4"
    ):
        """
        Initialize AIGA Proxy client.

        Args:
            proxy_base_url: AIGA Proxy LLM endpoint (defaults to PROXY_BASE_URL env var or http://localhost:8000/v1)
            model: Claude model to use (default: claude-sonnet-4)
        """
        self.proxy_base_url = proxy_base_url or os.getenv("PROXY_BASE_URL", "http://localhost:8000/v1")
        self.model = model

        # Initialize OpenAI client pointing to AIGA Proxy
        self.client = OpenAI(
            base_url=self.proxy_base_url,
            api_key="sk-1234"  # Dummy key - proxy handles real authentication
        )

        logger.info(f"KongGatewayClient initialized via AIGA Proxy (model={self.model}, proxy={self.proxy_base_url})")

    def call_with_tools(
        self,
        system: str,
        messages: List[Dict[str, Any]],
        tools: List[Dict[str, Any]],
        max_tokens: int = 8000,
        temperature: Optional[float] = None,
        model: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Call Claude with tool support for multi-turn interactions.

        Args:
            system: System message/instructions
            messages: List of message dicts with 'role' and 'content'
            tools: List of tool definitions
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0.0-1.0), None for default
            model: Model identifier (uses instance model if None)

        Returns:
            Full API response as dict (converted from OpenAI format to Claude-like format)
        """
        # Convert messages to OpenAI format (add system message as first message)
        openai_messages = []
        if system:
            openai_messages.append({"role": "system", "content": system})
        openai_messages.extend(messages)

        # Build request parameters
        request_params = {
            "model": model or self.model,
            "messages": openai_messages,
            "max_tokens": max_tokens,
            "tools": tools
        }

        # Add temperature if specified
        if temperature is not None:
            request_params["temperature"] = temperature

        try:
            logger.info(f"Calling Claude API via proxy with {len(tools)} tools")
            response = self.client.chat.completions.create(**request_params)

            # Convert OpenAI response to Claude-like format for compatibility
            result = {
                "id": response.id,
                "model": response.model,
                "stop_reason": response.choices[0].finish_reason,
                "content": []
            }

            # Extract message content
            message = response.choices[0].message

            # Handle text content
            if message.content:
                result["content"].append({
                    "type": "text",
                    "text": message.content
                })

            # Handle tool calls
            if message.tool_calls:
                for tool_call in message.tool_calls:
                    result["content"].append({
                        "type": "tool_use",
                        "id": tool_call.id,
                        "name": tool_call.function.name,
                        "input": eval(tool_call.function.arguments)  # Convert JSON string to dict
                    })
                result["stop_reason"] = "tool_use"

            logger.info(f"API call successful, stop_reason: {result.get('stop_reason')}")
            return result

        except Exception as e:
            logger.error(f"API call failed: {e}")
            raise

    def call(
        self,
        prompt: str,
        max_tokens: int = 1000,
        temperature: float = 0.7,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None
    ) -> str:
        """
        Call Claude with a simple prompt (no tools).

        Args:
            prompt: The user prompt/question
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0.0-1.0)
            system_prompt: Optional system instruction
            model: Model identifier (uses instance model if None)

        Returns:
            Claude's text response
        """
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        try:
            logger.info("Calling Claude API via proxy (simple prompt)")
            response = self.client.chat.completions.create(
                model=model or self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"API call failed: {e}")
            raise
