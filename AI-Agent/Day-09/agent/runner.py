# ================================================================================
# FILE NAME: runner.py

# PURPOSE:
# --------
# This is the main entry point of the AI Agent application.

# It coordinates the complete execution flow:
# 1. Loads environment variables.
# 2. Initializes the LLM client.
# 3. Connects to the MCP server.
# 4. Discovers tools exposed by the MCP server.
# 5. Accepts a request from the user.
# 6. Starts the AI Agent execution loop.
# 7. Generates a final human-readable response.
# 8. Displays the response to the user.
# 9. Disconnects from the MCP server.

# RESPONSIBILITY:
# ---------------
# This file acts as the MAIN COORDINATOR of the application.

# It does not perform the actual planning or tool execution itself.
# Instead, it delegates those responsibilities to other modules:

# - planner.py       -> Decides what actions need to be performed.
# - executor.py      -> Executes the selected actions.
# - loop.py          -> Manages the agent execution cycle.
# - mcp_client.py    -> Connects to MCP and discovers available tools.

# ================================================================================





from openai import OpenAI
from dotenv import load_dotenv
import os
import asyncio

# Import functions responsible for MCP communication.
from mcp_client import (
    connect,           # Establishes connection with the MCP server.
    disconnect,        # Closes the MCP connection.
    discover_tools     # Retrieves the tools available from the MCP server.
)

from planner import planner             # Planner analyzes the user's request and decides what actions are required.
from executor import execute_action     # Executor performs the actions decided by the Planner.
from loop import run_agent_loop         # Manages the repeated planning, execution, and observation cycle.


load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# ==============================================================================
# STEP : FORMAT THE FINAL RESPONSE
# ==============================================================================


def format_answer(state):

    prompt = f"""
            The user asked:

            {state["user_request"]}

            Actions performed:

            {state["actions"]}

            Observations:

            {state["observations"]}

            Answer the user naturally.

            Do not mention internal planning.
            Do not mention state.
            Do not mention tools.
            """

    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return (str)(response.choices[0].message.content).strip()


async def main():

    # --------------------------------------------------------------------------
    # STEP : CONNECT TO THE MCP SERVER
    # --------------------------------------------------------------------------

    # Establish a connection with the MCP server.
    #
    # MCP server exposes external capabilities such as:
    # - API operations
    # - Browser automation
    # - File operations
    # - Database operations
    #
    # The actual available capabilities depend on the MCP server.
    client = await connect()

    # --------------------------------------------------------------------------
    # STEP : DISCOVER AVAILABLE MCP TOOLS
    # --------------------------------------------------------------------------

    # Ask the MCP server which tools are available.
    #
    # Example:
    # - search_products
    # - create_order
    # - get_user_details
    #
    # These are illustrative examples. Actual tools depend on the server.
    tools = await discover_tools(client)
    
    # --------------------------------------------------------------------------
    # STEP : DISPLAY AVAILABLE TOOLS
    # --------------------------------------------------------------------------

    # Display the discovered tools in the terminal.
    # This is mainly useful for debugging and understanding
    # what capabilities are available to the agent.

    print()
    print("Available Tools")
    print("----------------")

    for tool in tools:
        print(tool.name)

    user_request = input("\nUser : ")
    
    # --------------------------------------------------------------------------
    # STEP : START THE AI AGENT EXECUTION LOOP
    # --------------------------------------------------------------------------

    # This is the most important step in this file.
    #
    # The Agent Loop receives all the required components and coordinates
    # the execution of the user's request.
    #
    # PARAMETERS:
    #
    # user_request:
    # The original request entered by the user.
    #
    # planner:
    # Analyzes the request and decides what action should be performed.
    #
    # execute_action:
    # Executes the action selected by the Planner.
    #
    # format_answer:
    # Generates the final human-readable response.
    #
    # tools:
    # List of tools discovered from the MCP server.
    #
    # client:
    # Active MCP client connection.
    #
    # The Agent Loop may repeat the planning and execution process
    # until the task is completed or its stopping condition is reached.

    state = await run_agent_loop(
        user_request,
        planner,
        execute_action,
        format_answer,
        tools,
        client
    )

    print()
    print("Final Answer:")
    print(state["final_answer"])

    await disconnect(client)


if __name__ == "__main__":
    asyncio.run(main())



# OUTPUT:
# ========
# (.venv) PS C:\Tanuj\AI Agent Engineering\AI-Agent\Day-09\agent> python runner.py
# Connected to MCP Server.

# Available Tools
# ----------------
# read_File
# calculate
# current_time
# check_even_number
# roll_dice
# generate_password
# 
# User : Generate a password for me and tell me the current time
# Planner Selected: generate_password
# Planner Selected: current_time
# Planner Selected: FINISH
# 
# Final Answer:
# Here's the password and the current time:  
# **Password:** Gsx_uu8:&q"A  
# **Time:** 17-12-2026 20:29:21