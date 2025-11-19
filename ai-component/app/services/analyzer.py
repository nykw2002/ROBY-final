"""
Main AI analysis service using Anthropic API.
Handles file analysis with tool calling.
"""
import os
import json
from typing import Dict, List, Any
import anthropic

from .tools import AnalysisTools


class AIAnalyzer:
    """Handles AI-powered file analysis using Anthropic API."""

    def __init__(self, api_key: str = None):
        """
        Initialize the AI Analyzer.

        Args:
            api_key: Anthropic API key (falls back to environment variable)
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not provided or not set in environment")

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def analyze(
        self,
        prompt: str,
        files: List[Dict[str, str]],
        element_name: str = None,
        file_type: str = None,
        formatting_instructions: str = None
    ) -> str:
        """
        Analyze files based on the provided prompt.

        Args:
            prompt: User's custom analysis prompt
            files: List of file dictionaries with 'filename' and 'content'
            element_name: Name of the template element (optional)
            file_type: Type of file being analyzed (optional)
            formatting_instructions: Instructions for formatting the answer (optional)

        Returns:
            AI analysis result as string
        """
        # Prepare files content dictionary for tools
        files_content = {f["filename"]: f["content"] for f in files}
        tools = AnalysisTools(files_content)

        # Build system message
        system_message = self._build_system_message(element_name, file_type, formatting_instructions)

        # Build user message with file context
        user_message = self._build_user_message(prompt, files)

        # Initialize conversation
        messages = [{"role": "user", "content": user_message}]

        try:
            # Make initial API call
            # Using Claude Sonnet 4 for best performance
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",  # Claude Sonnet 4
                max_tokens=8000,  # Increased for longer responses
                system=system_message,
                messages=messages,
                tools=tools.get_tool_definitions(),
                tool_choice={"type": "auto"}
            )

            # Handle tool calling loop
            final_response = self._handle_tool_loop(
                response,
                messages,
                system_message,
                tools
            )

            return final_response

        except Exception as e:
            raise Exception(f"AI analysis failed: {str(e)}")

    def _build_system_message(self, element_name: str = None, file_type: str = None, formatting_instructions: str = None) -> str:
        """Build the system message for the AI."""
        base_message = """You are a file analysis assistant with access to tools for examining uploaded files.
You can view file contents, search for patterns, and analyze data.

IMPORTANT: Always follow this systematic 4-step approach for thorough analysis:
1. FIRST: Use view_file to examine the file structure and understand the data format
2. SECOND: Use search_text to find relevant patterns and information
3. THIRD: Use additional searches or analyze_data to count and verify results
4. FOURTH: Provide detailed analysis with specific numbers and context

Make multiple tool calls to ensure accuracy. Never rely on a single search - always verify your findings through multiple approaches."""

        if element_name:
            base_message += f"\n\nTemplate Element: {element_name}"
        if file_type:
            base_message += f"\nFile Type: {file_type}"
        if formatting_instructions:
            base_message += f"\n\nFORMATTING INSTRUCTIONS:\n{formatting_instructions}"

        return base_message

    def _build_user_message(self, prompt: str, files: List[Dict[str, str]]) -> str:
        """Build the user message with file context."""
        # List uploaded files
        file_list = ", ".join([f["filename"] for f in files])

        # Provide preview of content
        file_previews = []
        for file_data in files:
            content = file_data["content"]
            preview = content[:1000] + "..." if len(content) > 1000 else content
            file_previews.append(f"File: {file_data['filename']}\nPreview:\n{preview}\n")

        message = f"""I've uploaded the following file(s): {file_list}

{chr(10).join(file_previews)}

Task: {prompt}

Please analyze these files using the available tools."""

        return message

    def _handle_tool_loop(
        self,
        response: Any,
        messages: List[Dict],
        system_message: str,
        tools: AnalysisTools
    ) -> str:
        """
        Handle the tool calling loop with the AI.

        Args:
            response: Initial API response
            messages: Conversation messages
            system_message: System message for the AI
            tools: AnalysisTools instance

        Returns:
            Final AI response text
        """
        final_response = ""

        while response.stop_reason == "tool_use":
            # Process tool calls
            tool_results = []
            for content_block in response.content:
                if content_block.type == "tool_use":
                    tool_result = tools.execute_tool(
                        content_block.name,
                        content_block.input
                    )
                    tool_results.append({
                        "tool_use_id": content_block.id,
                        "content": json.dumps(tool_result)
                    })

            # Add assistant's response to conversation
            messages.append({
                "role": "assistant",
                "content": response.content
            })

            # Add tool results
            messages.append({
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": result["tool_use_id"],
                        "content": result["content"]
                    } for result in tool_results
                ]
            })

            # Continue conversation
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",  # Claude Sonnet 4
                max_tokens=8000,  # Increased for longer responses
                system=system_message,
                messages=messages,
                tools=tools.get_tool_definitions(),
                tool_choice={"type": "auto"}
            )

        # Extract final response
        for content_block in response.content:
            if content_block.type == "text":
                final_response += content_block.text

        return final_response
