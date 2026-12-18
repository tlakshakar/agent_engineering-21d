# ================================================================================

# PURPOSE:
# --------
# This file implements the AI PLANNER component of the AI Agent.

# The Planner is responsible for deciding WHAT SHOULD HAPPEN NEXT.

# It receives:
# 1. User's original request.
# 2. Actions that have already been completed.
# 3. Observations/results received from previous actions.
# 4. Tools currently available through the MCP server.

# It sends this information to an LLM and asks it to select the
# single most appropriate next action.

# RESPONSIBILITY:
# ---------------
# This file acts as the DECISION-MAKING COMPONENT of the AI Agent.

# It does NOT execute any tools.
# It only decides which tool should be executed next.

# The actual execution is handled by executor.py.

# WORKING FLOW:
# -------------
# 1. Receive current agent state and available tools.
# 2. Prepare descriptions of all available tools.
# 3. Build a prompt containing the user's request and execution history.
# 4. Send the prompt to the LLM.
# 5. LLM analyzes the information.
# 6. LLM selects one tool or returns FINISH.
# 7. Return the selected action to loop.py.

# OUTPUT:
# -------
# Returns a string containing either:
# - A tool name, such as "search_events".
# - FINISH, when the LLM believes the task is completed.

# ================================================================================

from typing import Any
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def build_tool_descriptions(tools: list[Any]):

    descriptions = ""

    # Iterate through every tool discovered from the MCP server.
    for tool in tools:
        # Append the tool name and description.
        #
        # Example:
        #
        # Tool:
        # search_events
        #
        # Description:
        # Searches for available events.
        #
        # This information helps the LLM understand the purpose
        # of each available tool.
        descriptions += f"""
                        Tool:
                        {tool.name}

                        Description:
                        {tool.description}

                        ----------------------------
                        """

    return descriptions

# Planner keep on going to LLM because of loop which is a problem but for current project this will work
def planner(state: dict[str, Any], tools: list[Any]):

    # --------------------------------------------------------------------------
    # STEP : PREPARE AVAILABLE TOOL INFORMATION
    # --------------------------------------------------------------------------

    # Convert all discovered MCP tools into readable descriptions.
    #
    # The LLM will use these descriptions to understand:
    # - Which operations are available.
    # - What each tool is capable of doing.
    #
    # Example:
    # search_events -> Searches events.
    # get_event     -> Retrieves event details.
    #
    # Actual tools depend on your MCP server.
    tool_descriptions = build_tool_descriptions(tools)

    # --------------------------------------------------------------------------
    # STEP : BUILD THE PLANNING PROMPT
    # --------------------------------------------------------------------------

    # Prepare a prompt containing all the information required
    # by the LLM to make its next decision.
    #
    # The prompt contains four important sections:
    #
    # 1. User Request
    #    What does the user actually want?
    #
    # 2. Completed Actions
    #    What has already been executed?
    #
    # 3. Previous Observations
    #    What results were received from previous executions?
    #
    # 4. Available Tools
    #    What operations can the agent perform?
    #
    # The LLM analyzes these sections and selects ONE next action
    prompt = f"""
        You are an AI Planner.

        Your job is to decide ONLY the next action.

        User Request:
        {state["user_request"]}

        Completed Actions:
        {state["actions"]}

        Previous Observations:
        {state["observations"]}

        Available Tools:
        {tool_descriptions}

        Rules:

        1. Choose only ONE next action.
        2. Never repeat an action that has already been completed.
        3. Use the observations to decide what is still required.
        4. If the user's request has been completely satisfied, return FINISH.
        5. Return ONLY the tool name or FINISH.
        6. Do not explain your answer.

        Next Action:
    """

    # The LLM analyzes this information and decides the next action.
    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=[
            {
                "role": "system",
                "content": "You are an AI planner."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    
    print(f"Planner Output: {response.choices[0].message.content}") # For example, Planner Output: generate_password

    # Return the selected action to loop.py.
    # 'loop.py' will decide whether to execute the tool or finish.
    return (str)(response.choices[0].message.content).strip()