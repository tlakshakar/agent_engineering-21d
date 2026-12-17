from fastmcp import Client  # Import the async Client class from fastmcp to talk to an MCP server.
from pathlib import Path    # Import Path to represent file paths cleanly across operating systems.

# Function           | Responsibility             | Meaning
# ------------------ | -------------------------- | ----------------------------
# connect()          | Establish connection       | Connect to MCP Server
# disconnect()       | Close connection           | Disconnect from MCP Server
# discover_tools()   | Retrieve tool definitions  | Find available tools
# execute_tool()     | Execute a server tool      | Run the selected tool

async def connect():  # Define an async function to open a connection to the MCP server.
    """Connect to the MCP Server."""

    client = Client(Path("server.py"))  # Instantiate Client pointing to server.py (runs the script over stdio).

    await client.__aenter__()  # Enter the async context manually to initialize and open the connection.

    print("Connected to MCP Server.")  # Log confirmation once the connection is active.

    return client  # Return the connected Client instance to the caller.


async def disconnect(client):  # Define an async function to close an existing MCP client connection.
    """
    Close the MCP connection.
    """  # Docstring describing what disconnect() does.

    await client.__aexit__(  # Exit the async context to shut down the session and clean up resources.
        None,  # Pass None for exception type (indicates normal exit without an unhandled exception).
        None,  # Pass None for exception instance/value.
        None   # Pass None for traceback.
    )  # End of __aexit__ call.


# helper program  # Section comment marking helper functions for interacting with server tools.
async def discover_tools(client):  # Define an async function to query available tools from the server.
    """
    Retrieve all tools from the server.
    """  # Docstring describing what discover_tools() does.

    tools = await client.list_tools()  # Request and await the catalog of tools registered on the MCP server.

    return tools  # Return the retrieved list of tool definitions to the caller.


async def execute_tool(  # Define an async function to call a specific tool on the MCP server.
    client,              # Positional/keyword arg: the connected fastmcp Client instance.
    tool_name,           # Positional/keyword arg: exact name of the server tool to run.
    arguments=None       # Optional arg: dictionary of tool input parameters, defaulting to None.
):  # End of execute_tool function signature.
    """
    Execute a tool.
    """  # Docstring describing what execute_tool() does.

    if arguments is None:  # Check if the caller omitted tool arguments.

        arguments = {}  # Default to an empty dict so call_tool receives a valid argument mapping.

    result = await client.call_tool(  # Invoke the tool remotely/via transport and await its execution result.
        tool_name,  # Pass the target tool name as the first argument to call_tool.
        arguments   # Pass the tool arguments dictionary as the second argument.
    )  # End of call_tool call.

    return result  # Return the result object returned by the MCP server.