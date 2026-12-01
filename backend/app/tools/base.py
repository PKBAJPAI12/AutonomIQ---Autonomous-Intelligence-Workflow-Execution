from pydantic import BaseModel, ValidationError

class BaseTool(BaseModel):
    name: str = ""
    description: str = ""
    args_schema: type[BaseModel]

    def get_schema(self) -> dict[str, any]:
        """Returns the schema of the tool, including its name, description, and parameters."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.args_schema.model_json_schema(),
        }

    def validate_args(self, args: dict[str, any]) -> BaseModel:
        """
        Validate raw arguments against the tool's Pydantic schema.
        Returns a validated Pydantic model.
        """
        try:
            return self.args_schema.model_validate(arguments)

        except ValidationError:
            raise

    def execute(self, args: dict[str, any]) -> any:
        """Executes the tool with the provided arguments. This method should be overridden by subclasses."""
        raise NotImplementedError("The execute method must be implemented by subclasses.")