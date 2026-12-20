import asyncio

from mcp_client import (
    connect,
    disconnect,
    discover_tools
)
from memory import *
from planner import planner
from executor import execute_action
from loop import run_agent_loop
from answer import format_answer


async def main():
    create_database()
    client = await connect()                # Connect to LLM
    tools = await discover_tools(client)    # Discover tools from Server (server.py) 

    print("\nAvailable Tools")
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

    print("\nFinal Answer")
    print("------------")

    print(
        state["final_answer"]
    )

    await disconnect(client)


if __name__ == "__main__":
    asyncio.run(main())



# SAMPLE USER INPUTS:
# - Read shopping_list.txt, calculate 10 plus 20, tell me the current date and time, check whether 10 is even or odd, roll a dice, and generate a 16-character password
# - Generate a password for me and tell me the current time
# - Summarize meeting_notes.txt and tell me the defect status
# - Read shopping_list.txt, calculate 10 plus 20, tell me the current date and time, What database should I use for a small local Python app?, check whether 10 is even or odd, roll a dice, send email to Tanuj and generate a 16-character password
# - Send an email to Priya with the current time
# - send an email to priya with current time and pdf attachment
# - Explain what a regression test is
# - Read payments_meeting_notes.txt and summarize
# - Send an email to Priya with the current time and check if 42 is an even number.
# - Read non_existent_notes.txt, sample_numbers.txt and summarize both files and explain what database should I use for a small local Python app?
# - Read non_existent_notes.txt and explain what database should I use for a small local Python app?
# - Read non_existent_notes.txt and explain in simple terms what a regression test is
# - Read non_existent_notes.txt & payments_meeting_notes.txt and summarize both files, calculate 10 plus 20, tell me the current date and time, check whether 189 is even or odd, roll a dice, explain in simple terms what a regression test is, what database should I use for a small local Python app?, What is Playwright, send email to Tanuj and generate a 16-character password