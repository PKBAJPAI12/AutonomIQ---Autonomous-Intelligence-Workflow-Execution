
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

from backend.app.tools.base import BaseTool


class CalculatorArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: Literal["add", "subtract", "multiply", "divide"] = Field(
        description="Operation to perform: add, subtract, multiply, divide"
    )
    a: float = Field(description="First numeric operand")
    b: float = Field(description="Second numeric operand")


class CalculatorTool(BaseTool):
    name: str = "calculator"
    description: str = (
        "Perform basic arithmetic calculations. "
        "Use this tool when the user requests mathematical calculations."
    )
    args_schema: type[BaseModel] = CalculatorArgs

    def execute(self, arguments: CalculatorArgs) -> dict:
        a = arguments.a
        b = arguments.b

        if arguments.operation == "add":
            result = a + b

        elif arguments.operation == "subtract":
            result = a - b

        elif arguments.operation == "multiply":
            result = a * b

        elif arguments.operation == "divide":
            if b == 0:
                raise ValueError("Division by zero is not allowed")
            result = a / b

        else:
            raise ValueError(
                f"Unsupported operation: {arguments.operation}"
            )

        return {
            "operation": arguments.operation,
            "a": a,
            "b": b,
            "result": result,
        }
