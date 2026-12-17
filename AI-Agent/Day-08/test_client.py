import asyncio
from mcp_client import *

# Purpose of this is just to check whether we are able to connect with MCP server or not and 
# server is responding us back the results

async def main():

    client = await connect()                # Connect to Client

    tools = await discover_tools(client)    # Discover Tools

    print()

    print("Available Tools")

    print("----------------")

    for tool in tools:
        print(tool.name)

    print()
    
    print("----------------")

    result = await execute_tool(client, "roll_dice")    # Execute Tool
    print("Dice Result:", result.content[0].text)
    result = await execute_tool(client, "calculate", arguments={"a": 10, "b": 3, "operation": "minus"},)    # Execute Tool
    print("Calculator Result:", result.content[0].text)

    await disconnect(client)                # Disconnect tool


asyncio.run(main())

# Output:

# Connected to MCP Server.
# 
# Available Tools
# ----------------
# current_time
# calculate
# roll_dice
# generate_password

# Dice Result: 6