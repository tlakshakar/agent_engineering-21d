from mcp_client import execute_tool
from typing import Any

async def execute_action(
    action: dict[str, Any],
    client
):
    
    if not action:
        return (
            "Status: No capability or tool available for this step.\n"
            "Guidance: Do not claim any external action was performed; answer using existing context or general knowledge if applicable."
        )

    tool_name = action.get("tool_name")
    arguments = action.get("arguments") or {}
    
    if not tool_name:
        return "Error: No tool name specified."

    try:
        result = await execute_tool(
            client,
            tool_name,
            arguments
        )
    except Exception as exc:
        return (
                    f"Error executing '{tool_name}': {exc}\n"
                    f"Do not retry '{tool_name}'; answer this part directly if possible using existing context or general knowledge."
                )

    if hasattr(result, "content"):

        if result.content:
            return result.content[0].text

    return str(result)