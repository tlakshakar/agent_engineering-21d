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

# Writes the reply to the user
def format_answer(state):

    prompt = f"""
            The user asked:

            {state["user_request"]}

            Actions performed:

            {state["actions"]}

            Observations:

            {state["observations"]}
            
            Parts of the request that no available capability could perform:

            {state.get("unsupported_tasks", [])}

            
            Answer the user naturally and accurately.
            - Address each part of the request in order.
            - For each part, give the result from the Observations, or say
              clearly that it could not be done and why
            - Only state facts, values, and actions as "done" if they actually show up in the recorded results (Observations)
            - Never claim or imply that any external or side-effect action was completed unless an observation confirms it.
            - If a requested action could not be completed because no matching capability or tool is available, state clearly that you could not perform that action, while still providing the results you did obtain (and answering general knowledge questions if asked).
            - Keep exact values accurate (times, numbers, passwords, etc.,).
            
            
            
            Do not mention internal planning.
            Do not mention state.
            Do not mention tools.
            You may name a missing capability when explaining what could not be done.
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

# ###################################################################################################################

# SAMPLE USER INPUTS:
# - Read shopping_list.txt, calculate 10 plus 20, tell me the current date and time, check whether 10 is even or odd, roll a dice, and generate a 16-character password
# - Generate a password for me and tell me the current time
# - Summarize meeting_notes.txt and tell me the defect status
# - Send an email to Priya with the current time and check if 42 is an even number.
# - Read non_existent_notes.txt and explain in simple terms what a regression test is
# - Send an email to Priya with the current time


# ###################################################################################################################3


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



# (.venv) PS C:\Tanuj\AI Agent Engineering\AI-Agent\Day-09\agent>
# Connected to MCP Server.

# Available Tools
# ----------------
# read_File
# calculate
# current_time
# check_even_number
# roll_dice
# generate_password

# User : Summarize meeting_notes.txt and tell me the defect status

# Creating an initial state for an AI Agent in a notebook to notedown information about execution progress.

# State: {'user_request': 'Summarize meeting_notes.txt and tell me the defect status', 'current_step': 0, 'max_steps': 10, 'actions': [], 'observations': [], 'finished': False, 'final_answer': ''}

# Completed Actions: []
# Previous Observations: []

# Planner Output: {
#     "tool_name": "read_File",
#     "arguments": {
#         "filename": "meeting_notes.txt"
#     },
#     "action": "next_action"
# }
# Planner Selected: {'tool_name': 'read_File', 'arguments': {'filename': 'meeting_notes.txt'}, 'action': 'next_action'}
# Executing tool: {'tool_name': 'read_File', 'arguments': {'filename': 'meeting_notes.txt'}, 'action': 'next_action'}
# Update state by recording the {'tool_name': 'read_File', 'arguments': {'filename': 'meeting_notes.txt'}, 'action': 'next_action'} action that was just executed
# Storing the result/Observation returned by the Executor

# State: {'user_request': 'Summarize meeting_notes.txt and tell me the defect status', 'current_step': 1, 'max_steps': 10, 'actions': [{'tool_name': 'read_File', 'arguments': {'filename': 'meeting_notes.txt'}, 'action': 'next_action'}], 'observations': [{'step': 0, 'action': {'tool_name': 'read_File', 'arguments': {'filename': 'meeting_notes.txt'}, 'action': 'next_action'}, 'observation': 'COMPANY PROJECT MEETING NOTES\n========================================\n\nMeeting Title: E-Commerce Application - Weekly Project Status Meeting\n\nMeeting Date: 07 December 2026\nMeeting Time: 10:00 AM - 11:30 AM\nMeeting Location: Conference Room 2 / Microsoft Teams\n\nPROJECT INFORMATION\n========================================\n\nProject Name: E-Commerce Web Application\nProject Manager: John Smith\nQA Lead: Sarah Wilson\nDevelopment Lead: David Brown\nBusiness Analyst: Alex Johnson\n\nATTENDEES\n========================================\n\n1. John Smith - Project Manager\n2. Sarah Wilson - QA Lead\n3. David Brown - Development Lead\n4. Alex Johnson - Business Analyst\n5. Michael Clark - Senior Developer\n6. Emily Davis - QA Engineer\n7. Robert Wilson - Automation Engineer\n8. Jennifer Taylor - Product Owner\n\nMEETING OBJECTIVES\n========================================\n\nThe purpose of this meeting was to review the current project progress, discuss completed development activities, evaluate testing status, identify pending tasks, and plan activities for the upcoming week.\n\nAGENDA\n========================================\n\n1. Review overall project progress.\n2. Discuss recently completed development activities.\n3. Review functional and API testing progress.\n4. Discuss open defects and their priorities.\n5. Review automation testing coverage.\n6. Identify project risks and dependencies.\n7. Discuss upcoming release timelines.\n8. Assign responsibilities for pending activities.\n\nPROJECT PROGRESS\n========================================\n\nThe development team confirmed that approximately 75% of the planned development activities have been completed.\n\nThe user registration and login functionalities have been implemented successfully. The product listing page is also available for testing.\n\nThe shopping cart functionality is currently under development. The payment integration team is working on connecting the application with the payment gateway.\n\nThe business analyst confirmed that the requirements for the order management module have been reviewed and approved by the product owner.\n\nTESTING STATUS\n========================================\n\nThe QA team has completed functional testing for the login and registration modules.\n\nAPI testing is currently in progress. The team has executed approximately 120 API test scenarios, out of which 105 have passed and 15 have failed.\n\nRegression testing has been completed for the user registration module. Testing for the product listing module is scheduled to begin tomorrow.\n\nThe automation team has automated 65% of the identified critical user journeys using Playwright.\n\nThe team also discussed improving test coverage for negative scenarios, boundary conditions, and error handling.\n\nDEFECT STATUS\n========================================\n\nA total of 18 defects have been reported during the current testing cycle.\n\n- 10 defects have been fixed and verified.\n- 5 defects are currently under investigation.\n- 2 defects are pending developer fixes.\n- 1 defect has been deferred to the next release.\n\nThe QA Lead highlighted that two high-priority defects related to the shopping cart calculation need immediate attention.\n\nThe development team agreed to investigate these issues and provide an update by the end of the day.\n\nAUTOMATION TESTING\n========================================\n\nThe automation team shared the current Playwright automation progress.\n\nThe team has completed automation for the following scenarios:\n\n1. User registration.\n2. User login.\n3. Invalid login attempts.\n4. Product search.\n5. Product details validation.\n6. User logout.\n\nThe team plans to automate shopping cart and checkout scenarios in the next sprint.\n\nThe automation engineer also recommended executing critical regression tests in parallel to reduce overall execution time.\n\nRISKS AND CHALLENGES\n========================================\n\n1. Payment gateway integration is taking longer than expected.\n2. Some API responses are inconsistent across different environments.\n3. Test data availability is affecting execution of certain scenarios.\n4. Two high-priority shopping cart defects may impact the planned release.\n5. Automation coverage for checkout functionality is currently incomplete.\n\nThe project manager requested all team members to highlight potential release risks as early as possible.\n\nDECISIONS TAKEN\n========================================\n\n1. High-priority defects must be resolved before the next regression cycle.\n2. API regression testing will be completed before Friday.\n3. The automation team will prioritize critical business workflows.\n4. The development team will investigate inconsistent API responses.\n5. The QA team will prepare a release readiness report.\n6. The product owner will review the pending payment integration requirements.\n\nACTION ITEMS\n========================================\n\nAction Item 1:\nTask: Investigate shopping cart calculation defects.\nOwner: Michael Clark\nPriority: High\nDue Date: 08 December 2026\nStatus: In Progress\n\nAction Item 2:\nTask: Complete API regression testing.\nOwner: Sarah Wilson\nPriority: High\nDue Date: 09 December 2026\nStatus: Not Started\n\nAction Item 3:\nTask: Automate shopping cart test scenarios.\nOwner: Robert Wilson\nPriority: Medium\nDue Date: 11 December 2026\nStatus: Not Started\n\nAction Item 4:\nTask: Review payment gateway integration requirements.\nOwner: Alex Johnson\nPriority: High\nDue Date: 08 December 2026\nStatus: In Progress\n\nAction Item 5:\nTask: Prepare the release readiness report.\nOwner: Emily Davis\nPriority: High\nDue Date: 11 December 2026\nStatus: Not Started\n\nNEXT MEETING\n========================================\n\nMeeting Date: 10 December 2026\nMeeting Time: 10:00 AM\nMeeting Agenda: Review defect resolution, API testing progress, automation coverage, and release readiness.\n\nMEETING CONCLUSION\n========================================\n\nThe meeting concluded with agreement on the pending activities and their respective owners.\n\nThe project is progressing as planned, although payment integration and shopping cart defects require additional attention.\n\nAll team members agreed to complete their assigned activities within the defined timelines and provide status updates during the next project meeting.\n\nMeeting Status: Completed\n\nNotes Prepared By: Sarah Wilson\nLast Updated: 07 December 2026'}], 'finished': False, 'final_answer': ''}

# Completed Actions: ['read_File']
# Previous Observations: [{'step': 0, 'action': {'tool_name': 'read_File', 'arguments': {'filename': 'meeting_notes.txt'}, 'action': 'next_action'}, 'observation': 'COMPANY PROJECT MEETING NOTES\n========================================\n\nMeeting Title: E-Commerce Application - Weekly Project Status Meeting\n\nMeeting Date: 07 December 2026\nMeeting Time: 10:00 AM - 11:30 AM\nMeeting Location: Conference Room 2 / Microsoft Teams\n\nPROJECT INFORMATION\n========================================\n\nProject Name: E-Commerce Web Application\nProject Manager: John Smith\nQA Lead: Sarah Wilson\nDevelopment Lead: David Brown\nBusiness Analyst: Alex Johnson\n\nATTENDEES\n========================================\n\n1. John Smith - Project Manager\n2. Sarah Wilson - QA Lead\n3. David Brown - Development Lead\n4. Alex Johnson - Business Analyst\n5. Michael Clark - Senior Developer\n6. Emily Davis - QA Engineer\n7. Robert Wilson - Automation Engineer\n8. Jennifer Taylor - Product Owner\n\nMEETING OBJECTIVES\n========================================\n\nThe purpose of this meeting was to review the current project progress, discuss completed development activities, evaluate testing status, identify pending tasks, and plan activities for the upcoming week.\n\nAGENDA\n========================================\n\n1. Review overall project progress.\n2. Discuss recently completed development activities.\n3. Review functional and API testing progress.\n4. Discuss open defects and their priorities.\n5. Review automation testing coverage.\n6. Identify project risks and dependencies.\n7. Discuss upcoming release timelines.\n8. Assign responsibilities for pending activities.\n\nPROJECT PROGRESS\n========================================\n\nThe development team confirmed that approximately 75% of the planned development activities have been completed.\n\nThe user registration and login functionalities have been implemented successfully. The product listing page is also available for testing.\n\nThe shopping cart functionality is currently under development. The payment integration team is working on connecting the application with the payment gateway.\n\nThe business analyst confirmed that the requirements for the order management module have been reviewed and approved by the product owner.\n\nTESTING STATUS\n========================================\n\nThe QA team has completed functional testing for the login and registration modules.\n\nAPI testing is currently in progress. The team has executed approximately 120 API test scenarios, out of which 105 have passed and 15 have failed.\n\nRegression testing has been completed for the user registration module. Testing for the product listing module is scheduled to begin tomorrow.\n\nThe automation team has automated 65% of the identified critical user journeys using Playwright.\n\nThe team also discussed improving test coverage for negative scenarios, boundary conditions, and error handling.\n\nDEFECT STATUS\n========================================\n\nA total of 18 defects have been reported during the current testing cycle.\n\n- 10 defects have been fixed and verified.\n- 5 defects are currently under investigation.\n- 2 defects are pending developer fixes.\n- 1 defect has been deferred to the next release.\n\nThe QA Lead highlighted that two high-priority defects related to the shopping cart calculation need immediate attention.\n\nThe development team agreed to investigate these issues and provide an update by the end of the day.\n\nAUTOMATION TESTING\n========================================\n\nThe automation team shared the current Playwright automation progress.\n\nThe team has completed automation for the following scenarios:\n\n1. User registration.\n2. User login.\n3. Invalid login attempts.\n4. Product search.\n5. Product details validation.\n6. User logout.\n\nThe team plans to automate shopping cart and checkout scenarios in the next sprint.\n\nThe automation engineer also recommended executing critical regression tests in parallel to reduce overall execution time.\n\nRISKS AND CHALLENGES\n========================================\n\n1. Payment gateway integration is taking longer than expected.\n2. Some API responses are inconsistent across different environments.\n3. Test data availability is affecting execution of certain scenarios.\n4. Two high-priority shopping cart defects may impact the planned release.\n5. Automation coverage for checkout functionality is currently incomplete.\n\nThe project manager requested all team members to highlight potential release risks as early as possible.\n\nDECISIONS TAKEN\n========================================\n\n1. High-priority defects must be resolved before the next regression cycle.\n2. API regression testing will be completed before Friday.\n3. The automation team will prioritize critical business workflows.\n4. The development team will investigate inconsistent API responses.\n5. The QA team will prepare a release readiness report.\n6. The product owner will review the pending payment integration requirements.\n\nACTION ITEMS\n========================================\n\nAction Item 1:\nTask: Investigate shopping cart calculation defects.\nOwner: Michael Clark\nPriority: High\nDue Date: 08 December 2026\nStatus: In Progress\n\nAction Item 2:\nTask: Complete API regression testing.\nOwner: Sarah Wilson\nPriority: High\nDue Date: 09 December 2026\nStatus: Not Started\n\nAction Item 3:\nTask: Automate shopping cart test scenarios.\nOwner: Robert Wilson\nPriority: Medium\nDue Date: 11 December 2026\nStatus: Not Started\n\nAction Item 4:\nTask: Review payment gateway integration requirements.\nOwner: Alex Johnson\nPriority: High\nDue Date: 08 December 2026\nStatus: In Progress\n\nAction Item 5:\nTask: Prepare the release readiness report.\nOwner: Emily Davis\nPriority: High\nDue Date: 11 December 2026\nStatus: Not Started\n\nNEXT MEETING\n========================================\n\nMeeting Date: 10 December 2026\nMeeting Time: 10:00 AM\nMeeting Agenda: Review defect resolution, API testing progress, automation coverage, and release readiness.\n\nMEETING CONCLUSION\n========================================\n\nThe meeting concluded with agreement on the pending activities and their respective owners.\n\nThe project is progressing as planned, although payment integration and shopping cart defects require additional attention.\n\nAll team members agreed to complete their assigned activities within the defined timelines and provide status updates during the next project meeting.\n\nMeeting Status: Completed\n\nNotes Prepared By: Sarah Wilson\nLast Updated: 07 December 2026'}]

# Planner Output: {
#     "tool_name": null,
#     "arguments": {},
#     "action": "FINISH"
# }
# Planner Selected: {'tool_name': None, 'arguments': {}, 'action': 'FINISH'}

# Final Answer:
# The meeting notes summarize the progress, testing status, and action items for the E-Commerce Web Application project. Here's a clear breakdown:  

# ### **Summary of Meeting Notes**  
# - **Meeting Details**:  
#   - **Date**: 07 December 2026  
#   - **Time**: 10:00 AM – 11:30 AM  
#   - **Location**: Conference Room 2 / Microsoft Teams  
#   - **Attendees**: Project Manager (John Smith), QA Lead (Sarah Wilson), Development Lead (David Brown), Business Analyst (Alex Johnson), Senior Developer (Michael Clark), QA Engineer (Emily Davis), Automation Engineer (Robert Wilson), Product Owner (Jennifer Taylor).  

# - **Project Progress**:  
#   - **75% of development tasks** were completed.  
#   - **User registration and login** are functional.  
#   - **Shopping cart functionality** is under development.  
#   - **Order management module** requirements were approved by the product owner.  

# - **Testing Status**:  
#   - **Functional testing** completed for login/registration.  
#   - **API testing** (120 scenarios) has 105 passed, 15 failed.  
#   - **Regression testing** for user registration completed.  
#   - **Automation testing** covers 65% of critical user journeys using Playwright.  

# - **Defect Status**:  
#   - **Total defects reported**: 18.  
#   - **Fixed**: 10 (verified).  
#   - **Under investigation**: 5.  
#   - **Pending developer fixes**: 2.  
#   - **Deferred to next release**: 1.  
#   - **High-priority defects** (shopping cart calculation) remain unresolved.  

# - **Action Items**:  
#   - **Investigate shopping cart defects** (Michael Clark, High Priority, In Progress).  
#   - **Complete API regression testing** (Sarah Wilson, High Priority, Not Started).  
#   - **Automate shopping cart scenarios** (Robert Wilson, Medium Priority, Not Started).  
#   - **Review payment gateway requirements** (Alex Johnson, High Priority, In Progress).  
#   - **Prepare release readiness report** (Emily Davis, High Priority, Not Started).  

# ### **Defect Status Summary**  
# - **Fixed defects**: 10 (verified).  
# - **Pending fixes**: 2 (under investigation).  
# - **Deferred defect**: 1 (to next release).  
# - **High-priority unresolved defects**: 2 (shopping cart calculation).  

# The project is progressing as planned, but payment integration and shopping cart defects require immediate attention. All team members are assigned timelines to complete their tasks. The meeting concluded with agreement on pending activities and their owners.  

# **Meeting Status**: Completed.
# (.venv) PS C:\Tanuj\AI Agent Engineering\AI-Agent\Day-09\agent> 