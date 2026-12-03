
import pytest

from backend.app.tools.registry import (
    ToolRegistry,
    ToolAlreadyRegisteredError,
    ToolNotFoundError,
)
from backend.app.tools.builtin.calculator import CalculatorTool


@pytest.fixture
def registry():
    registry = ToolRegistry()
    registry.register(CalculatorTool())
    return registry


def test_register_tool(registry):
    assert registry.has_tool("calculator")
    assert registry.count() == 1


def test_get_tool(registry):
    tool = registry.get_tool("calculator")

    assert tool.name == "calculator"


def test_duplicate_tool_registration(registry):
    with pytest.raises(ToolAlreadyRegisteredError):
        registry.register(CalculatorTool())


def test_unknown_tool(registry):
    with pytest.raises(ToolNotFoundError):
        registry.get_tool("unknown_tool")


def test_list_tools(registry):
    tools = registry.list_tools()

    assert len(tools) == 1
    assert tools[0].name == "calculator"


def test_get_tool_definitions(registry):
    definitions = registry.get_tool_definitions()

    assert len(definitions) == 1

    calculator = definitions[0]

    assert calculator["name"] == "calculator"
    assert calculator["description"]
    assert calculator["parameters"]["type"] == "object"
