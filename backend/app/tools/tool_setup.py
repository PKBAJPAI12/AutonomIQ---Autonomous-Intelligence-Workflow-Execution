
from backend.app.tools.registry import ToolRegistry

from backend.app.tools.builtin.calculator import CalculatorTool
from backend.app.tools.builtin.weather import WeatherTool
from backend.app.tools.builtin.database_query import DatabaseQueryTool


def create_tool_registry() -> ToolRegistry:
    registry = ToolRegistry()

    registry.register(CalculatorTool())
    registry.register(WeatherTool())
    registry.register(DatabaseQueryTool())

    return registry
