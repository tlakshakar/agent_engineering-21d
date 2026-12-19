from mcp_client import execute_tool
from typing import Any

async def execute_action(action: dict[str, Any], client, allowed_tools: set[str] | None = None):
    print(f"Executing tool: {action}")
    tool_name = action.get("tool_name")
    arguments = action.get("arguments") or {}
    
    if not tool_name:
        return (
            "Error: No tool_name provided in action."
            "No tool name was specified; answer the user directly using available information."
        )
        
    # Checking whether the action can be performed from allowed_tools    
    if allowed_tools is not None and tool_name not in allowed_tools:
        return (
            f"Tool '{tool_name}' is not available in the discovered tools. "
            "Do not retry this tool; note that this action could not be performed and answer any remaining parts directly."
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
