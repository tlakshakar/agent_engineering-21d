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


"""
HOW THIS AGENT WORKS
====================

Part 1: Setup (happens once)

1. You run `runner.py`. It is the start button.
2. `runner.py` uses `mcp_client.py` to connect to `server.py`, the toolbox.
3. It asks the server which tools it has and gets the list: `read_File`, `calculate`,
   `current_time`, `check_even_number`, `roll_dice` and `generate_password`.
4. Only now does it ask you for your question,
   for example "Generate a password and tell me the time".
5. `runner.py` passes your question, the tool list and the client connection to `loop.py`.
6. `loop.py` opens a blank notebook with `state.py`. The notebook has your request,
   an empty list of actions, an empty list of results, step 0 and no final answer.

Part 2: The loop (repeats)

The loop first checks whether it is allowed to continue, meaning it is not finished
and is under 5 steps. Then it repeats these four moves:

1. Plan: `loop.py` gives the notebook and the tool list to `planner.py`.
   The planner asks the AI, "What is the next step?"
   The AI answers with one tool name, or `FINISH`.
2. Act: If the answer is a tool name, `loop.py` gives it to `executor.py`.
   The executor uses `mcp_client.py` to call `server.py`, and the result comes back as text.
3. Note: `loop.py` writes the tool name and its result into the notebook.
4. Next: The step counter goes up by 1 and the loop starts again.
   The planner now reads a notebook with one more result in it, so it picks the next tool.

Part 3: The ending

1. At some point the planner sees that everything you asked for is done and says `FINISH`.
2. `loop.py` calls `format_answer` in `runner.py`.
   It asks the AI to turn the notebook into a friendly reply.
3. The reply is saved in the notebook as the final answer, and the loop stops.
4. `runner.py` prints the final answer, then disconnects from the server.

One line to remember:
Connect -> Get tools -> Ask user -> Open notebook -> Plan -> Act -> Note -> Repeat -> FINISH -> Final answer
"""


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
            Write a clear, complete response answering every part of the user's request.
            - Include every result from the observations to address the corresponding part of the user's request.
            - Keep exact values accurate.
            - If a part of the request has no valid tool observation because the tool was unavailable, answer that part directly if you can rather than leaving a gap or mentioning tool failures.
            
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
    # - read_File
    # - calculate
    # - check_even_number
    # - roll_dice
    # - generate_password
    # - current_time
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
# 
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
# State: {
#           'user_request': 'Generate a password for me and tell me the current time', 
#           'current_step': 0, 
#           'max_steps': 5, 
#           'actions': [], 
#           'observations': [], 
#           'finished': False, 
#           'final_answer': ''
#        }
# Planner Output: generate_password
# Planner Selected: generate_password
# Executing tool: generate_password
# Recording the generate_password action that was just executed to state
# Storing the result/Observation returned by the Executor
# State: {
#           'user_request': 'Generate a password for me and tell me the current time', 
#           'current_step': 1, 
#           'max_steps': 5, 
#           'actions': ['generate_password'], 
#           'observations': [
#                               {'step': 0, 'action': 'generate_password', 'observation': 'GS:rzf%cbY?+'}
#                           ], 
#           'finished': False, 
#           'final_answer': ''
#        }
# Planner Output: current_time
# Planner Selected: current_time
# Executing tool: current_time
# Recording the current_time action that was just executed to state
# Storing the result/Observation returned by the Executor
# State: {
#           'user_request': 'Generate a password for me and tell me the current time', 
#           'current_step': 2, 
#           'max_steps': 5, 
#           'actions': ['generate_password', 'current_time'], 
#           'observations': [
#                               {'step': 0, 'action': 'generate_password', 'observation': 'GS:rzf%cbY?+'}, 
#                               {'step': 1, 'action': 'current_time',      'observation': '18-12-2026 18:51:47'}
#                           ], 
#           'finished': False, 
#           'final_answer': ''
#        }
# Planner Output: FINISH
# Planner Selected: FINISH
# 
# Final Answer:
# Here's your password: **GS:rzf%cbY?+**  
# The current time is **18-12-2026 18:51:47**. Let me know if you need further assistance!
# (.venv) PS C:\Tanuj\AI Agent Engineering\AI-Agent\Day-09\agent>