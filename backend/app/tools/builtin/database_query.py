
import sqlite3
from typing import Any

from pydantic import BaseModel, Field, ConfigDict

from backend.app.tools.base import BaseTool


class DatabaseQueryArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(
        description=(
            "SQL SELECT query to retrieve information "
            "from the employees table."
        ),
        min_length=6,
        max_length=2000,
    )


class DatabaseQueryTool(BaseTool):
    name: str = "database_query"

    description: str = (
        "Query the mock enterprise employee database using SQL SELECT. "
        "Use this tool when the user asks about employee information, "
        "departments, designations, salaries, or employee statistics. "
        "Only the employees table is available."
    )

    args_schema: type[BaseModel] = DatabaseQueryArgs

    MAX_ROWS: int = 100

    def __init__(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.row_factory = sqlite3.Row

        self._initialize_database()

    def _initialize_database(self) -> None:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            CREATE TABLE employees (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                designation TEXT NOT NULL,
                salary INTEGER NOT NULL
            )
            """
        )

        employees = [
            (1, "Prateek", "AI", "AI Engineer", 85000),
            (2, "Ananya", "Engineering", "Backend Developer", 75000),
            (3, "Rahul", "AI", "Data Scientist", 95000),
            (4, "Sneha", "Engineering", "Frontend Developer", 72000),
            (5, "Amit", "HR", "HR Manager", 65000),
        ]

        cursor.executemany(
            """
            INSERT INTO employees
            (id, name, department, designation, salary)
            VALUES (?, ?, ?, ?, ?)
            """,
            employees,
        )

        self.connection.commit()

    def execute(self, arguments: DatabaseQueryArgs) -> dict[str, Any]:
        query = arguments.query.strip()

        # Basic query validation
        if not query.lower().startswith("select"):
            raise ValueError("Only SELECT queries are allowed")

        if ";" in query.rstrip(";"):
            raise ValueError("Multiple SQL statements are not allowed")

        # Restrict database operations to read-only query actions.
        allowed_actions = {
            sqlite3.SQLITE_SELECT,
            sqlite3.SQLITE_READ,
            sqlite3.SQLITE_FUNCTION,
        }

        def authorizer(action, arg1, arg2, database, trigger):
            if action in allowed_actions:
                return sqlite3.SQLITE_OK

            return sqlite3.SQLITE_DENY

        self.connection.set_authorizer(authorizer)

        try:
            cursor = self.connection.execute(query)

            rows = cursor.fetchmany(self.MAX_ROWS)

            results = [
                dict(row)
                for row in rows
            ]

            return {
                "query": query,
                "row_count": len(results),
                "results": results,
                "truncated": len(results) == self.MAX_ROWS,
            }

        except sqlite3.Error as exc:
            raise ValueError(f"Database query failed: {exc}") from exc

        finally:
            self.connection.set_authorizer(None)
