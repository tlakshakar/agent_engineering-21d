from mcp_client import execute_tool


async def execute_action(action, client):
    print(f"Executing tool: {action}")
    result = await execute_tool(
        client,
        action
    )

    if hasattr(result, "content"):

        if result.content:

            return result.content[0].text

    return str(result)
