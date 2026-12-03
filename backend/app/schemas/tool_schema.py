from typing import Any
from pydantic import BaseModel, Field

class ToolCall(BaseModel):
    id: str = Field(..., description="The unique identifier of the tool call.")
    name: str = Field(..., description="The name of the tool being called.")
    arguments: dict[str, Any] = Field(
        default_factory=dict,
        description="The arguments provided to the tool call."
    )

class LLMResponse(BaseModel):
    content: str = Field(..., description="The content of the LLM response.")
    tool_calls: list[ToolCall] = Field(
        default_factory=list,
        description="A list of tool calls made by the LLM."
    )
    finish_reason: str = Field(..., description="The reason for finishing the LLM response.")

class ToolResult(BaseModel):
    tool_name: str
    success: bool
    data: Any = None
    error: str | None = None
