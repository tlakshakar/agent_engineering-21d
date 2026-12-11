
from fastmcp import Client  # Import Client from FastMCP. It helps our Python application connect to an MCP Server.
from pathlib import Path    # Import Path to work with file and folder paths.


async def connect():  # Define an asynchronous function to establish a connection with the MCP Server.

    """
    Connect to the MCP Server.
    """

    client = Client(Path("server.py"))  # Create an MCP Client object and provide the path of the MCP Server file (server.py).

    await client.__aenter__()  # Start the MCP Client connection. 'await' waits until the connection is established.

    print("Connected to MCP Server.")

    return client  # Return the connected client so other functions can use it.


async def disconnect(client):  # Define an asynchronous function to close the MCP connection. It accepts the connected client as an argument.

    """
    Close the MCP connection.
    """

    await client.__aexit__(  # Close the MCP Client connection and release the resources used by it.

        None,  # No exception type is provided because we are closing the connection normally.

        None,  # No exception value is provided.

        None   # No exception traceback is provided.

    )

# helper program
async def discover_tools(client):  # Define an asynchronous function to discover the tools available on the MCP Server.

    """
    Retrieve all tools from the server.
    """

    tools = await client.list_tools()  # Ask the MCP Server for its available tools and wait for the response.

    return tools  # Return the list of tools received from the MCP Server.

async def execute_tool( # Define an asynchronous function to execute a tool available on the MCP Server.
    client,             # The connected MCP Client used to communicate with the server.
    tool_name,          # The name of the tool we want to execute, such as 'roll_dice'.
    arguments=None):    # The input parameters required by the tool. Defaults to None if no arguments are provided.

    """
    Execute a tool.
    """

    if arguments is None:  # Check whether the caller has provided any arguments.

        arguments = {}  # If no arguments were provided, create an empty dictionary.

    result = await client.call_tool(  # Ask the MCP Server to execute the requested tool and wait for its result.

        tool_name,  # Pass the name of the tool that needs to be executed.

        arguments   # Pass the input parameters required by that tool.

    )

    return result  # Return the execution result received from the MCP Server.
