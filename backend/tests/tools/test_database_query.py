
import pytest
import sqlite3

from pydantic import ValidationError

from backend.app.tools.builtin.database_query import (
    DatabaseQueryTool,
    DatabaseQueryArgs,
)


@pytest.fixture
def database_tool():
    """Create a fresh database tool for every test."""
    tool = DatabaseQueryTool()

    yield tool

    tool.connection.close()


# --------------------------------------------------
# 1. Database initialization tests
# --------------------------------------------------

def test_database_initialization(database_tool):
    cursor = database_tool.connection.execute(
        "SELECT COUNT(*) FROM employees"
    )

    count = cursor.fetchone()[0]

    assert count == 5


def test_database_tool_name(database_tool):
    assert database_tool.name == "database_query"


def test_database_tool_max_rows(database_tool):
    assert database_tool.MAX_ROWS == 100


# --------------------------------------------------
# 2. Argument validation tests
# --------------------------------------------------

def test_valid_query_arguments():
    arguments = DatabaseQueryArgs(
        query="SELECT * FROM employees"
    )

    assert arguments.query == "SELECT * FROM employees"


def test_query_minimum_length_validation():
    with pytest.raises(ValidationError):
        DatabaseQueryArgs(query="abc")


def test_query_maximum_length_validation():
    with pytest.raises(ValidationError):
        DatabaseQueryArgs(query="SELECT " + "a" * 2000)


# --------------------------------------------------
# 3. Successful SQL query tests
# --------------------------------------------------

def test_get_all_employees(database_tool):
    arguments = DatabaseQueryArgs(
        query="SELECT * FROM employees"
    )

    result = database_tool.execute(arguments)

    assert result["row_count"] == 5
    assert len(result["results"]) == 5
    assert result["truncated"] is False


def test_get_employee_by_name(database_tool):
    arguments = DatabaseQueryArgs(
        query="SELECT * FROM employees WHERE name = 'Prateek'"
    )

    result = database_tool.execute(arguments)

    assert result["row_count"] == 1
    assert result["results"][0]["name"] == "Prateek"
    assert result["results"][0]["department"] == "AI"


def test_filter_employees_by_department(database_tool):
    arguments = DatabaseQueryArgs(
        query="SELECT * FROM employees WHERE department = 'AI'"
    )

    result = database_tool.execute(arguments)

    assert result["row_count"] == 2

    names = [
        employee["name"]
        for employee in result["results"]
    ]

    assert "Prateek" in names
    assert "Rahul" in names


def test_employee_salary_query(database_tool):
    arguments = DatabaseQueryArgs(
        query="SELECT AVG(salary) AS average_salary FROM employees"
    )

    result = database_tool.execute(arguments)

    assert result["row_count"] == 1
    assert result["results"][0]["average_salary"] == 78000


def test_employee_count_by_department(database_tool):
    arguments = DatabaseQueryArgs(
        query=(
            "SELECT department, COUNT(*) AS total "
            "FROM employees GROUP BY department"
        )
    )

    result = database_tool.execute(arguments)

    assert result["row_count"] == 3

    department_counts = {
        row["department"]: row["total"]
        for row in result["results"]
    }

    assert department_counts["AI"] == 2
    assert department_counts["Engineering"] == 2
    assert department_counts["HR"] == 1


# --------------------------------------------------
# 4. SQL security tests
# --------------------------------------------------

def test_reject_insert_query(database_tool):
    arguments = DatabaseQueryArgs(
        query="INSERT INTO employees VALUES (6, 'Test', 'IT', 'Developer', 50000)"
    )

    with pytest.raises(ValueError, match="Only SELECT"):
        database_tool.execute(arguments)


def test_reject_update_query(database_tool):
    arguments = DatabaseQueryArgs(
        query="UPDATE employees SET salary = 100000"
    )

    with pytest.raises(ValueError, match="Only SELECT"):
        database_tool.execute(arguments)


def test_reject_delete_query(database_tool):
    arguments = DatabaseQueryArgs(
        query="DELETE FROM employees"
    )

    with pytest.raises(ValueError, match="Only SELECT"):
        database_tool.execute(arguments)


def test_reject_drop_table_query(database_tool):
    arguments = DatabaseQueryArgs(
        query="DROP TABLE employees"
    )

    with pytest.raises(ValueError, match="Only SELECT"):
        database_tool.execute(arguments)


def test_reject_multiple_sql_statements(database_tool):
    arguments = DatabaseQueryArgs(
        query="SELECT * FROM employees; SELECT * FROM employees"
    )

    with pytest.raises(
        ValueError,
        match="Multiple SQL statements"
    ):
        database_tool.execute(arguments)


def test_reject_access_to_unavailable_table(database_tool):
    arguments = DatabaseQueryArgs(
        query="SELECT * FROM users"
    )

    with pytest.raises(ValueError, match="Database query failed"):
        database_tool.execute(arguments)


# --------------------------------------------------
# 5. Result structure tests
# --------------------------------------------------

def test_result_contains_expected_keys(database_tool):
    arguments = DatabaseQueryArgs(
        query="SELECT * FROM employees"
    )

    result = database_tool.execute(arguments)

    assert "query" in result
    assert "row_count" in result
    assert "results" in result
    assert "truncated" in result


def test_query_result_contains_expected_employee_fields(
    database_tool,
):
    arguments = DatabaseQueryArgs(
        query="SELECT * FROM employees LIMIT 1"
    )

    result = database_tool.execute(arguments)

    employee = result["results"][0]

    assert set(employee.keys()) == {
        "id",
        "name",
        "department",
        "designation",
        "salary",
    }


# --------------------------------------------------
# 6. Row limit tests
# --------------------------------------------------

def test_query_respects_maximum_row_limit(database_tool):
    database_tool.MAX_ROWS = 2

    arguments = DatabaseQueryArgs(
        query="SELECT * FROM employees"
    )

    result = database_tool.execute(arguments)

    assert result["row_count"] == 2
    assert len(result["results"]) == 2
    assert result["truncated"] is True


def test_query_exactly_max_rows_is_marked_truncated(
    database_tool,
):
    database_tool.MAX_ROWS = 5

    arguments = DatabaseQueryArgs(
        query="SELECT * FROM employees"
    )

    result = database_tool.execute(arguments)

    assert result["row_count"] == 5
    assert result["truncated"] is True


# --------------------------------------------------
# 7. Authorizer reset tests
# --------------------------------------------------

def test_authorizer_is_reset_after_success(database_tool):
    arguments = DatabaseQueryArgs(
        query="SELECT * FROM employees"
    )

    database_tool.execute(arguments)

    # If the authorizer was reset, a normal write should be
    # permitted by SQLite. Roll back so test data stays unchanged.
    try:
        database_tool.connection.execute(
            "INSERT INTO employees VALUES (6, 'Test', 'IT', 'Developer', 50000)"
        )
        database_tool.connection.rollback()
    except sqlite3.Error:
        pytest.fail("SQLite authorizer was not reset after query")


def test_authorizer_is_reset_after_failure(database_tool):
    arguments = DatabaseQueryArgs(
        query="SELECT * FROM invalid_table"
    )

    with pytest.raises(ValueError):
        database_tool.execute(arguments)

    # Authorizer should also be reset after an SQL execution error.
    try:
        database_tool.connection.execute(
            "INSERT INTO employees VALUES (6, 'Test', 'IT', 'Developer', 50000)"
        )
        database_tool.connection.rollback()
    except sqlite3.Error:
        pytest.fail("SQLite authorizer was not reset after failure")
