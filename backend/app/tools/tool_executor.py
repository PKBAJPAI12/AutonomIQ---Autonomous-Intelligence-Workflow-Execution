
from typing import Any

from backend.app.schema.tool_schema import ToolResult


class ToolExecutor:
    def __init__(self, tool_registry):
        self.tool_registry = tool_registry

    def execute_tool(
        self,
        tool_name: str,
        raw_arguments: dict[str, Any],
    ) -> ToolResult:

        tool = self.tool_registry.get_tool(tool_name)

        if tool is None:
            return ToolResult(
                tool_name=tool_name,
                success=False,
                error=f"Tool not found: {tool_name}",
            )

        try:
            # Step 1: Validate arguments
            validated_arguments = tool.validate_arguments(raw_arguments)

            # Step 2: Execute tool with validated arguments
            result = tool.execute(validated_arguments)

            # Step 3: Return successful result
            return ToolResult(
                tool_name=tool_name,
                success=True,
                data=result,
            )

        except Exception as exc:
            return ToolResult(
                tool_name=tool_name,
                success=False,
                error=str(exc),
            )
