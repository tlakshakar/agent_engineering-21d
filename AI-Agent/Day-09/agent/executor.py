from mcp_client import execute_tool
from typing import Any

async def execute_action(action: dict[str, Any], client):
    print(f"Executing tool: {action}")
    tool_name = action.get("tool_name")
    arguments = action.get("arguments") or {}
    
    if not tool_name:
        return (
            "Error: No tool_name provided in action."
            "No tool name was specified; answer the user directly using available information."
        )
    
    try:
        result = await execute_tool(
            client,
            tool_name,
            arguments
        )
    except Exception:
        return (
            f"Tool {tool_name} is not available"
            f"Do not retry '{tool_name}'; answer this part directly if possible using existing context or general knowledge."
        )

    if hasattr(result, "content"):

        if result.content:

            return result.content[0].text

    return str(result)
