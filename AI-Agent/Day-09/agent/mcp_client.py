from fastmcp import Client  # Import the async Client class from fastmcp to talk to an MCP server.
from pathlib import Path    # Import Path to represent file paths cleanly across operating systems.

# Function           | Responsibility             | Meaning
# ------------------ | -------------------------- | ----------------------------
# connect()          | Establish connection       | Connect to MCP Server
# disconnect()       | Close connection           | Disconnect from MCP Server
# discover_tools()   | Retrieve tool definitions  | Find available tools
# execute_tool()     | Execute a server tool      | Run the selected tool

# Function / Method Used in Each Function:
#
# Function         | Methods / Calls Used Inside
# ---------------- | -------------------------------------------------
# connect()        | Client(...), client.__aenter__(), print(...)
# disconnect()     | client.__aexit__(None, None, None)
# discover_tools() | client.list_tools()
# execute_tool()   | client.call_tool(tool_name, arguments)

async def connect():  # Define an async function to open a connection to the MCP server.
    """Connect to the MCP Server."""

    client = Client(Path("server.py"))  # Instantiate Client pointing to server.py (runs the script over stdio).

    await client.__aenter__()  # Enter the async context manually to initialize and open the connection.

    print("Connected to MCP Server.")  # Log confirmation once the connection is active.

    return client  # Return the connected Client instance to the caller.


async def disconnect(client):  # Define an async function to close an existing MCP client connection.
    """
    Close the MCP connection.
    """

    await client.__aexit__(  # Exit the async context to shut down the session and clean up resources.
        None,  # Pass None for exception type (indicates normal exit without an unhandled exception).
        None,  # Pass None for exception instance/value.
        None   # Pass None for traceback.
    )


async def discover_tools(client):  # Define an async function to query available tools from the server.
    """
    Retrieve all tools from the server.
    """

    tools = await client.list_tools()  # Request and await the catalog of tools registered on the MCP server.

    return tools  # Return the retrieved list of tool definitions to the caller.


async def execute_tool(  # Define an async function to call a specific tool on the MCP server.
    client,              # Positional/keyword arg: the connected fastmcp Client instance.
    tool_name,           # Positional/keyword arg: exact name of the server tool to run.
    arguments=None       # Optional arg: dictionary of tool input parameters, defaulting to None.
):  
    """
    Execute a tool.
    """

    if arguments is None:  # Check if the caller omitted tool arguments.

        arguments = {}  # Default to an empty dict so call_tool receives a valid argument mapping.

    # Sends tool_name and arguments to the server and waits until tool execution finishes and a response comes back.
    result = await client.call_tool(  # Invoke the tool remotely/via transport and await its execution result.
        tool_name,  # Pass the target tool name as the first argument to call_tool.
        arguments   # Pass the tool arguments dictionary as the second argument.
    )

    return result  # Return the result object returned by the MCP server.