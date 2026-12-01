import json
import logging
import typing from Any
from backend.app.schemas.tool_schema import LLMResponse, ToolCall

logger = logging.getLogger(__name__)


class ToolExecutionLoop:
    def __init__(self, tool_registry, llm, max_iterations: int = 5):
        self.tool_registry = tool_registry
        self.llm = llm
        self.max_iterations = max_iterations

    def execute_tool_call(self, tool_call: ToolCall) -> dict[str, Any]:
        """Executes a single tool call and returns the result."""
        try:
            tool = self.tool_registry.get_tool(tool_call.name)
            validated_args = tool.args_schema.model_validate(tool_call.arguments)
            result = tool.execute(validated_args.dict())
            return {
                "tool_call_id": tool_call.id,
                "tool_name": tool_call.name,
                "status": "success",
                "result": result
            }
        except Exception as e:
            logger.error(f"Error executing tool '{tool_call.name}': {e}")
            return {
                "tool_call_id": tool_call.id,
                "tool_name": tool_call.name,
                "status": "error",
                "error": str(e)
            }

    def run(self, user_input: str) -> list[dict[str, typing.Any]]:
        """Runs the execution loop, processing LLM responses and executing tool calls."""
        messages = [
            {
                "role": "system",
                "content": ("You are NexusAI, an intelligent assistant. "
                    "Use available tools when necessary. "
                    "Never fabricate tool results. "
                    "If a tool fails, explain the failure accurately."
                )
            },
            {
                "role": "user",
                "content": user_input
            }
        ]
        current_input = user_input
        all_results = []

        for iteration in range(self.max_iterations):
            logger.info(f"Iteration {iteration + 1}/{self.max_iterations}")
            llm_response: LLMResponse = self.llm.generate(
                messages=messages,
                tools=self.tool_registry.get_tool_definitions()
            )
            if not llm_response.tool_calls:
                logger.info("No tool calls in LLM response. Ending loop.")
                return response.content or "No response generated."

            messages.append({
                "role": "assistant",
                "content": llm_response.content,
                "tool_calls": [tool_call.dict() for tool_call in llm_response.tool_calls]
            })

            for tool_call in llm_response.tool_calls:
                result = self.execute_tool_call(tool_call)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "tool_name": tool_call.name,
                    "content": json.dumps(result)
                })
        logger.info("Max iterations reached. Ending loop.")

        return (
            "I reached the maximum number of tool execution iterations "
            "without completing the request. Please simplify your request "
            "or try again."
        )
