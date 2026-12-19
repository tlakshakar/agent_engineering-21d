# ================================================================================

# PURPOSE:
# --------
# This file implements the AI PLANNER component of the AI Agent. 
# Planner decides what to execute next (and when to stop).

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
import os, json

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def build_tool_descriptions(tools: list[Any]):

    descriptions = ""
    
    # [Tool(name='read_File', title='Read File', 
    # description='Read the contents of a text file from the data folder.\n
    # Args:\n    filename: Name of the file to read, including its extension.', 
    # input_schema={'type': 'object', 'additionalProperties': False, 
    # 'properties': {'filename': {'type': 'string'}}, 
    # 'required': ['filename']}, 
    # execution=None, 
    # output_schema=None, 
    # icons=None, 
    # annotations=None, 
    # meta={'fastmcp': {'tags': []}})]
    
    # print(f"\nBuilding tool description =>")
    # print(f"{tools}\n")

    # Iterate through every tool discovered from the MCP server.
    for tool in tools:
        
        # An Input Schema is simply the rulebook (or form) for what inputs a tool accepts before it runs.
        # It defines what arguments a function or tool expects before it can run: which parameter names are allowed, what data types they must be, and which ones are required.
        # If tool has input_schema: getattr(tool, "input_schema", None) returns tool.input_schema.
        # If tool does NOT have input_schema: Instead of crashing with an AttributeError, it safely returns None.
        #       Passing 'None' as the fallback keeps our code safe even if a tool object ever lacks an input_schema attribute.
        
        schema = getattr(tool, "input_schema", None)
        
        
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
                        
                        Input Schema:
                        {schema}

                        ----------------------------
                        """

    return descriptions

# --------------------------------------------------------------------------
# PROBLEM : Current Project (Day-09) will work successfully
# Planner keep on going to LLM because of loop which is a problem but for current project this will work
# Planner mainly thinks what is the next action. It is having an issue with larger goal but for current project this will work.
# --------------------------------------------------------------------------
def planner(state: dict[str, Any], tools: list[Any]) -> dict[str, Any]:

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
        2. Never repeat a tool call with the same tool_name and same arguments that has already been executed or marked as a duplicate in Previous Observations.
        3. Use Previous Observations to decide what information or tool output has already been gathered and what is still missing.
        4. Before setting "action" to "FINISH", check every part of the user's request against Available Tools. If any part can be supported by an available tool and has not yet been executed, select that tool next—even if another part of the request has no matching tool.
        5. Once all applicable available tools have been executed (or if no available tool matches the remaining part of the request), set "action" to "FINISH" and "tool_name" to null rather than re-running tools that already returned results.
        6. Match parameter names and types strictly to each tool's Input Schema.
        7. Return ONLY valid JSON without markdown fences or extra explanation.
        
        Response Instructions:
        Return ONLY valid JSON in one of these formats:

        To call a tool:
        {{
            "tool_name": "selected_tool_name",
            "arguments": {{ }},
            "action": "next_action"
        }}

        When finished:
        {{
            "tool_name": null,
            "arguments": {{}},
            "action": "FINISH",
            "unsupported_tasks": []
        }}
        "unsupported_tasks" lists every part of the User Request that no
        available tool can perform, in the user's own words. Use an empty
        list if there are none.

        Next Action:
    """

    toolName = [x.get("tool_name") for x in state["actions"] if x.get("tool_name")]
    print(f"\nCompleted Actions: {toolName}")
    print(f"Previous Observations: {state["observations"]}\n")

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
    
    raw_content: Any = response.choices[0].message.content
    print(f"Planner Output: {raw_content}") # For example, Planner Output: generate_password

    # Return the selected action to loop.py.
    # 'loop.py' will decide whether to execute the tool or finish.
   
    return json.loads(raw_content) # "json.loads(raw_content)" -> converts a JSON-formatted string into a native Python object—typically a dict