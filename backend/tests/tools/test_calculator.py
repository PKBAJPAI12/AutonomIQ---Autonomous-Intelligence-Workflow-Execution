
import pytest

from backend.app.tools.builtin.calculator import (
    CalculatorTool,
    CalculatorArgs,
)


@pytest.fixture
def calculator():
    return CalculatorTool()


def test_add(calculator):
    args = CalculatorArgs(operation="add", a=10, b=5)
    result = calculator.execute(args)

    assert result["result"] == 15


def test_subtract(calculator):
    args = CalculatorArgs(operation="subtract", a=10, b=5)
    result = calculator.execute(args)

    assert result["result"] == 5


def test_multiply(calculator):
    args = CalculatorArgs(operation="multiply", a=10, b=5)
    result = calculator.execute(args)

    assert result["result"] == 50


def test_divide(calculator):
    args = CalculatorArgs(operation="divide", a=10, b=5)
    result = calculator.execute(args)

    assert result["result"] == 2


def test_divide_by_zero(calculator):
    args = CalculatorArgs(operation="divide", a=10, b=0)

    with pytest.raises(ValueError, match="Division by zero"):
        calculator.execute(args)


def test_unsupported_operation(calculator):
    args = CalculatorArgs(operation="power", a=2, b=3)

    with pytest.raises(ValueError, match="Unsupported operation"):
        calculator.execute(args)


def test_invalid_arguments(calculator):
    with pytest.raises(Exception):
        calculator.validate_arguments(
            {"operation": "add", "a": "invalid", "b": 5}
        )
