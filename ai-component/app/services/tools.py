"""
Tools available to the AI for file analysis.
Separated from the main analyzer for better maintainability.
"""
import re
import subprocess
from typing import Dict, Any, List


class AnalysisTools:
    """Provides tools for AI-powered file analysis."""

    def __init__(self, files_content: Dict[str, str]):
        """
        Initialize tools with file contents.

        Args:
            files_content: Dictionary mapping filename to content
        """
        self.files_content = files_content

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """
        Get the tool definitions for the AI.

        Returns:
            List of tool definition dictionaries
        """
        return [
            {
                "name": "view_file",
                "description": "Read and view the contents of an uploaded file",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "filename": {
                            "type": "string",
                            "description": "Name of the file to view"
                        },
                        "line_range": {
                            "type": "array",
                            "items": {"type": "integer"},
                            "description": "Optional line range [start, end] to view specific lines"
                        }
                    },
                    "required": ["filename"]
                }
            },
            {
                "name": "search_text",
                "description": "Search for text patterns in uploaded files using grep-like functionality",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "filename": {
                            "type": "string",
                            "description": "Name of the file to search in"
                        },
                        "pattern": {
                            "type": "string",
                            "description": "Text pattern to search for (supports regex)"
                        },
                        "case_sensitive": {
                            "type": "boolean",
                            "description": "Whether the search should be case sensitive",
                            "default": False
                        },
                        "count_only": {
                            "type": "boolean",
                            "description": "If true, return only the count of matches",
                            "default": False
                        }
                    },
                    "required": ["filename", "pattern"]
                }
            },
            {
                "name": "analyze_data",
                "description": "Perform statistical analysis on found data patterns",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "data_type": {
                            "type": "string",
                            "enum": ["count", "frequency", "summary"],
                            "description": "Type of analysis to perform"
                        },
                        "data": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Data to analyze"
                        }
                    },
                    "required": ["data_type", "data"]
                }
            }
        ]

    def execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool and return the result.

        Args:
            tool_name: Name of the tool to execute
            tool_input: Input parameters for the tool

        Returns:
            Tool execution result
        """
        try:
            if tool_name == "view_file":
                return self._view_file(tool_input)
            elif tool_name == "search_text":
                return self._search_text(tool_input)
            elif tool_name == "analyze_data":
                return self._analyze_data(tool_input)
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            return {"error": f"Tool execution failed: {str(e)}"}

    def _view_file(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """View file contents."""
        filename = tool_input["filename"]
        line_range = tool_input.get("line_range")

        if filename not in self.files_content:
            return {"error": f"File not found: {filename}"}

        content = self.files_content[filename]
        lines = content.split('\n')

        if line_range:
            start, end = line_range
            start = max(1, start) - 1  # Convert to 0-based indexing
            end = min(len(lines), end)
            lines = lines[start:end]
            content = '\n'.join(f"{i+start+1:5d}\t{line}" for i, line in enumerate(lines))
        else:
            # For large files, show first and last parts
            if len(lines) > 100:
                first_50 = lines[:50]
                last_50 = lines[-50:]
                content = '\n'.join(f"{i+1:5d}\t{line}" for i, line in enumerate(first_50))
                content += f"\n... [truncated {len(lines)-100} lines] ...\n"
                content += '\n'.join(f"{len(lines)-50+i+1:5d}\t{line}" for i, line in enumerate(last_50))
            else:
                content = '\n'.join(f"{i+1:5d}\t{line}" for i, line in enumerate(lines))

        return {
            "content": content,
            "total_lines": len(self.files_content[filename].split('\n')),
            "file_size": len(self.files_content[filename])
        }

    def _search_text(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Search for text patterns in files."""
        filename = tool_input["filename"]
        pattern = tool_input["pattern"]
        case_sensitive = tool_input.get("case_sensitive", False)
        count_only = tool_input.get("count_only", False)

        if filename not in self.files_content:
            return {"error": f"File not found: {filename}"}

        content = self.files_content[filename]
        flags = 0 if case_sensitive else re.IGNORECASE

        try:
            matches = re.findall(pattern, content, flags)

            if count_only:
                return {"count": len(matches)}

            # Find lines containing matches
            lines = content.split('\n')
            matching_lines = []
            for i, line in enumerate(lines):
                if re.search(pattern, line, flags):
                    matching_lines.append(f"Line {i+1}: {line.strip()}")

            return {
                "matches": matches,
                "matching_lines": matching_lines,
                "count": len(matches),
                "line_count": len(matching_lines)
            }
        except re.error as e:
            return {"error": f"Invalid regex pattern: {str(e)}"}

    def _analyze_data(self, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Perform statistical analysis on data."""
        data_type = tool_input["data_type"]
        data = tool_input["data"]

        if data_type == "count":
            return {"count": len(data), "unique_count": len(set(data))}
        elif data_type == "frequency":
            freq = {}
            for item in data:
                freq[item] = freq.get(item, 0) + 1
            return {"frequency": freq, "total": len(data)}
        elif data_type == "summary":
            return {
                "total_items": len(data),
                "unique_items": len(set(data)),
                "sample": data[:5] if len(data) > 5 else data
            }
        else:
            return {"error": f"Unknown analysis type: {data_type}"}
