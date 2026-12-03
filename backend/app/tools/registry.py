
from pydantic import BaseModel

from backend.app.tools.base import BaseTool


class ToolAlreadyRegisteredError(Exception):
    """Raised when a tool name is already registered."""


class ToolNotFoundError(Exception):
    """Raised when a requested tool does not exist."""


class ToolRegistry:

    def __init__(self):
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """
        Register a tool in the registry.
        """

        name = tool.name

        if not name or not name.strip():
            raise ValueError("Tool name cannot be empty")

        if name in self._tools:
            raise ToolAlreadyRegisteredError(
                f"Tool '{name}' is already registered"
            )

        if not isinstance(tool.args_schema, type) or not issubclass(
            tool.args_schema, BaseModel
        ):
            raise TypeError(
                f"Tool '{name}' must have a Pydantic BaseModel args_schema"
            )

        self._tools[name] = tool

    def get_tool(self, name: str) -> BaseTool:
        """
        Retrieve a registered tool by name.
        """

        tool = self._tools.get(name)

        if tool is None:
            raise ToolNotFoundError(
                f"Tool '{name}' is not registered"
            )

        return tool

    def list_tools(self) -> list[BaseTool]:
        """
        Return all registered tools.
        """

        return list(self._tools.values())

    def get_tool_definitions(self) -> list[dict]:
        """
        Return tool metadata and JSON schemas
        in a provider-neutral format.
        """

        definitions = []

        for tool in self._tools.values():
            definitions.append(
                {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.args_schema.model_json_schema(),
                }
            )

        return definitions

    def has_tool(self, name: str) -> bool:
        """
        Check whether a tool is registered.
        """

        return name in self._tools

    def count(self) -> int:
        """
        Return the number of registered tools.
        """

        return len(self._tools)
