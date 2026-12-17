# The Agent / Orchestrator script (main script): 
#       Takes the user's input, asks the planner to pick a tool, triggers tool execution through the MCP client, and turns the raw output into a friendly reply.

# The MCP Client wrapper (mcp_client.py): 
#       Uses fastmcp.Client to connect to server.py, list available tools, and call a tool by name.

# The MCP Server (server.py): 
#       Uses FastMCP("Time Server") and @mcp.tool() decorators to expose current_time(), roll_dice(), and generate_password().


# ================================================================
# MCP ARCHITECTURE - SIMPLE EXPLANATION
# ================================================================
#
# Component          | Simple Explanation
# ---------------------------------------------------------------
# MCP Server         | A place where tools are created and made
#                    | available for other programs to use.
#
# MCP Client         | A program that connects to the MCP Server
#                    | and wants to use its available tools.
#
# connect()          | Establishes communication between the
#                    | MCP Client and MCP Server.
#
# discover_tools()   | Finds out which tools are available on
#                    | the MCP Server.
#
# execute_tool()     | Executes the selected tool by sending
#                    | the tool name and required arguments.
#
# disconnect()       | Closes the communication between the
#                    | MCP Client and MCP Server.
#
# ================================================================

import asyncio
import json
from mcp_client import (
    connect,
    disconnect,
    discover_tools,
    execute_tool
)
from openai import OpenAI
from dotenv import load_dotenv
import os

# Load configuration
load_dotenv()

# Create AI client
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


# Build Tool Descriptions
def build_tool_descriptions(tools):

    descriptions = ""
    for tool in tools:
        descriptions += f"""
                        Tool:
                        {tool.name}

                        Description:
                        {tool.description}
                        ----------------------------
                        """
    return descriptions

# The planner acts as a tool router / decision-maker, not a general chat assistant and not the tool executor.
def planner(user_request, tools) -> (dict | None):

    tool_descriptions = build_tool_descriptions(tools)
    # print(tool_descriptions)

    ###Then create a prompt by combining user input and Tool Description.  and Give this prompt to Ollama. ###

    prompt = f"""
                You are an AI Planner.
                Your responsibility is to select the most appropriate
                tool based on the user's request.

                Instructions:
                1. Select the best tool from the available tools.
                2. Reply ONLY with the exact tool name.
                3. Do not explain your selection.
                4. Do not execute the tool yourself.

                Available Tools

                {tool_descriptions}

                Instructions

                1. Select the best tool.
                2. Reply ONLY with the tool name.
                3. Do not explain.
                4. Use the exact argument names defined by the tool.
                5. Provide argument values using the correct data types.
                6. If the tool requires no arguments, return an empty dictionary.
                7. Do not invent argument names or values.
                8. If required information is missing, ask the user for clarification.

                User Request

                {user_request}
                
                Response Instructions:
                Return ONLY valid JSON in the following format:

                {{
                    "tool_name": "selected_tool_name",
                    "arguments": {{ }}
                }}

                If the selected tool does not require arguments, return an empty
                arguments object.

                If no suitable tool is available, return:

                {{
                    "tool_name": null,
                    "arguments": {{}}
                }}
            """
    
    # Give this prompt to ollama
    response = client.chat.completions.create (
        model=(str)(os.getenv("MODEL")),
        messages=[
            {
                "role": "system",
                "content": prompt
            }
        ]
    )

    # Ollama returns the tool name
    tool_name = response.choices[0].message.content
    if tool_name:
        return json.loads(tool_name.strip())
    else:
        return None

# Generate a response in natural way
def generate_response(user_request, tool_result):

    prompt = f"""
            The user asked:

            {user_request}

            The tool returned:

            {tool_result}

            Respond directly to the user in a natural, conversational way.

            Use the tool result as the factual source.
            Transform raw tool output into a human-friendly answer.
            Do not simply copy raw values when a natural sentence would be better.
            Do not add information that is not needed to answer the request.
            Do not mention tools, internal processing, planning, or reasoning.
            Keep the response concise.
            """

    response = client.chat.completions.create (
        model=(str)(os.getenv("MODEL")),
        messages=[
            {
                # Defines how the Response Generator Agent should behave.
                "role": "system", # Because here I am defining how the AI must behave when generating the final response.
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content

# Step-by-Step: What Happens When the User Asks "What is the current time?"
# 
# Connect & Discover: 
#       main() calls connect() to open the connection to server.py, then 
#       calls discover_tools and return the list of tools received from the MCP Server - (current_time, roll_dice, generate_password).

# User Input: 
#       The program waits for user input and receives "What is the current time?" from the user.

# Planner Selects Tool: 
#       planner() sends the tool list and the user's question to the Ollama model. 
#       The model sees current_time ("Return the current date and time.") and replies with current_time.

# MCP Client Sends Execution Request: 
#       main() prints Planner Selected: current_time, and 
#       calls await execute_tool(client, "current_time") to run the selected tool. 
#       Since arguments defaults to None, it becomes {} and calls await client.call_tool("current_time", {}).

# MCP Server Executes Tool: 
#       The MCP server runs current_time(), formats datetime.now() as "DD-MM-YYYY HH:MM:SS", and 
#       sends that string back through the MCP client.

# Final Natural Response: 
#       generate_response(user_request, tool_result) passes both the question and the timestamp string to the model with instructions to give a concise, conversational answer without mentioning tools or internal steps—for example: "The current time is 11-12-2026 10:51:00."

# Disconnect: await disconnect(client) closes the MCP client session cleanly.

async def main():
    
    ############### Step 1: Connect to the MCP Server. ###################################################################################################
    
    client = await connect()

    ############### Step 2: Discover all available tools from server. ####################################################################################
    
    tools = await discover_tools(client)
    print()
    print("Available Tools")
    print("----------------")

    for tool in tools:
        print(tool.name)
    print() 

    ############### Step 3,4 : Planner: Take the User Input (Question). #################################################################################
    #                       Create Tool Descriptions for each tool. 
    #                       Then, create a prompt by combining user input and Tool Description and 
    #                       Give this prompt to Ollama. ###
    
    # ================================================================
    # MCP AGENT - SAMPLE USER REQUESTS FOR TESTING
    # ================================================================

    # 1. FILE READING TOOL (read_File)
    # ------------------------------------------------
    # Read notes.txt
    # Read shopping_list.txt
    # Show me the contents of notes.txt


    # 2. CALCULATOR TOOL (calculate)
    # ------------------------------------------------
    # What is 10 plus 20?
    # Calculate 100 minus 25.
    # What is 15 multiplied by 5?
    # Divide 100 by 10.
    # What is 50 * 20?


    # 3. CURRENT DATE AND TIME TOOL (current_time)
    # ------------------------------------------------
    # Tell me the current date and time.
    # What time is it right now?
    # Show me today's date and current time.


    # 4. EVEN OR ODD TOOL (check_even_number)
    # ------------------------------------------------
    # Check whether 10 is even or odd.
    # Is 25 an even number?
    # Tell me whether 100 is even or odd.
    # Check the number 37.


    # 5. DICE ROLL TOOL (roll_dice)
    # ------------------------------------------------
    # Roll a dice.
    # Can you roll a six-sided dice?
    # Generate a random dice number.


    # 6. PASSWORD GENERATION TOOL (generate_password)
    # ------------------------------------------------
    # Generate a password.
    # Generate a password of 16 characters.
    # Create a secure password of 20 characters.
    # Generate a random password of 8 characters.


    # ================================================================
    # END OF SAMPLE USER REQUESTS
    # ================================================================

    user_request = input("User : ")
    tool_selection = planner(user_request, tools)

    if tool_selection:
        tool_name = tool_selection["tool_name"]
        arguments = tool_selection["arguments"]

        print("\nPlanner Selected:", tool_name)
        print("Arguments:", arguments)
    
    ############### Step 5. Execute the selected tool. ###################################################################################################
    
        tool_result = await execute_tool(client, tool_name, arguments)
    
    ############### Step 6. Generate a natural language response. ########################################################################################

        final_answer = generate_response(user_request, tool_result)

        print()
        print(final_answer)
    else:
                print("Planner could not identify a suitable tool.")
    

    await disconnect(client)

if __name__ == "__main__":

    asyncio.run(main())




