from openai import OpenAI
from dotenv import load_dotenv
import os
import asyncio

from mcp_client import (
    connect,
    disconnect,
    discover_tools
)

from planner import planner
from executor import execute_action
from loop import run_agent_loop


load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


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

    client = await connect()

    tools = await discover_tools(client)

    print()
    print("Available Tools")
    print("----------------")

    for tool in tools:
        print(tool.name)

    user_request = input("\nUser : ")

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