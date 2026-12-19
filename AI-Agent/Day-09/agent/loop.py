# ================================================================================
# FILE NAME: loop.py

# PURPOSE:
# --------
# This file implements the main execution loop of the AI Agent.

# It manages the complete Agentic Workflow:

#     Planning -> Execution -> Observation -> State Update -> Repeat

# The loop continues until:
# 1. The Planner decides that the task is completed (FINISH).
# 2. The maximum allowed execution steps are reached.
# 3. The can_continue() function determines that execution must stop.

# RESPONSIBILITY:
# ---------------
# This file acts as the ORCHESTRATOR of the Agent.

# It does not independently decide how to perform an action.
# It delegates responsibilities to other components:

# - state.py       -> Maintains the agent's execution state.
# - planner.py     -> Decides the next action.
# - executor.py    -> Executes the selected action.
# - main.py        -> Provides the initial request and required components.

# INPUT:
# ------
# - user_request  : Request entered by the user.
# - planner       : Function that decides the next action.
# - execute_action: Function that executes the selected action.
# - format_answer : Function that generates the final response.
# - tools         : Available tools discovered from the MCP server.
# - client        : Active MCP client connection.

# OUTPUT:
# -------
# Returns the final state containing:
# - Original user request
# - Actions performed
# - Observations collected
# - Final answer
# ================================================================================





# These functions help create and maintain the agent's execution state.

from state import (
    create_state,          # Creates the initial state for a user request.
    add_action,            # Stores an executed action in the state.
    record_observation,    # Stores the result of an executed action.
    next_step,             # Increments the execution step counter.
    can_continue,          # Checks whether the agent can continue execution.
    finish                 # Marks execution as completed and stores final answer.
)

MAX_INVALID_TOOL_RETRIES = 1


# ==============================================================================
# MAIN AGENT EXECUTION LOOP
# ==============================================================================

async def run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
):
    
    # --------------------------------------------------------------------------
    # STEP 1: CREATE INITIAL AGENT STATE
    # --------------------------------------------------------------------------

    # Create a new state for the current user request.
    #
    # The state acts as the agent's working memory during execution.
    #
    # It typically stores:
    # - User request
    # - Current execution step
    # - Actions performed
    # - Observations received
    # - Final answer
    #
    # Example:
    # User request = "Generate password and tell me current time"
    #
    # The state is initialized with this request and empty execution history.

    state = create_state(user_request, 10)
    
    # --------------------------------------------------------------------------
    # STEP 2: START THE AGENT EXECUTION LOOP
    # --------------------------------------------------------------------------

    # This is the heart of the Agentic Workflow.
    #
    # can_continue() checks whether the agent is allowed to continue.
    #
    # For example:
    # - Continue if the task is not finished.
    # - Stop if the maximum execution steps are reached.
    #
    # The exact stopping conditions are defined in state.py.

    # While can_continue: "This is the heart of our agent.“
    
    
    allowed_tools = {tool.name for tool in tools}
    invalid_tool_retries = 0

    while can_continue(state):
        print(f"State: {state}")
    
        # ----------------------------------------------------------------------
        # STEP 3: PLANNING - DECIDE WHAT TO DO NEXT
        # ----------------------------------------------------------------------

        # Send the current state and available tools to the Planner.
        #
        # The Planner analyzes:
        # - Original user request
        # - Previously performed actions
        # - Previous observations
        # - Available tools
        #
        # Based on this information, it decides the next action.
        #
        # Example:
        # User request = "Generate password and tell me current time"
        #
        # Planner might select:
        # "call_login_api"
        #
        # Or it might return:
        # "FINISH" when no further action is required.
        # The planner decides what to do next.

        action = planner(state, tools)

        print("Planner Selected:", action)
        
        # ----------------------------------------------------------------------
        # STEP 4: CHECK WHETHER THE AGENT SHOULD FINISH
        # ----------------------------------------------------------------------

        # If the Planner returns FINISH, it means that it believes
        # the requested task has been completed.
        #
        # In this case, there is no need to execute another tool.


        if action.get("action") == "FINISH":
            
            # "unsupported_tasks" lists every part of the User Request that no
                    # available tool can perform, in the user's own words. Use an empty
                    # list if there are none.
            
            state["unsupported_tasks"] = action.get("unsupported_tasks", []) # gets the value of unsupported_tasks from the action dictionary and stores it in the state dictionary
                                                                             # If the key does not exist, it returns the default value [] (an empty list).

            # Generate the final response using the accumulated information.
            #
            # format_answer() takes:
            # - User request
            # - Actions performed
            # - Observations collected
            #
            # It asks the LLM to convert this information into a natural-language response.
            
            answer = format_answer(state)

            # Mark the agent execution as completed.
            # finish() updates the state and stores the final answer.
            
            finish(state, answer)

            break

        # If no tool_name is provided on a non-FINISH step, record feedback instead of silently breaking.
        # Example: User Input - Send an email to Tanuj.
        if not action.get("tool_name") or action.get("tool_name") is None:
            invalid_tool_retries += 1
            print("Retrying Tool Name...\n")
            
            add_action(state, action)
            record_observation(
                state,
                action,
                "No tool_name provided in action. Select a valid tool or set action to FINISH.",
            )
            next_step(state)
            if invalid_tool_retries > MAX_INVALID_TOOL_RETRIES:
                break
            continue
        
        # ----------------------------------------------------------------------
        # STEP 5: EXECUTION - PERFORM THE SELECTED ACTION
        # ----------------------------------------------------------------------

        # If the selected action is not FINISH, pass it to the Executor.
        #
        # The Executor communicates with the MCP server to execute
        # the requested operation.
        #
        # Example:
        # If the Planner selected "call_login_api",
        # the Executor invokes the corresponding MCP tool.
        #
        # Since execute_action() is asynchronous, we use await.
        #
        # The returned result is called an OBSERVATION.
        
        observation = await execute_action(
            action,
            client,
            allowed_tools
        )

        
        # ----------------------------------------------------------------------
        # STEP 6: UPDATE STATE - STORE THE EXECUTED ACTION
        # ----------------------------------------------------------------------

        # Record the action that was just executed.
        #
        # Example:
        # state["actions"] = [
        #     "generate_password"
        # ]
        #
        # This allows the Planner to know what has already been performed in subsequent iterations
        
        print(f"Update state by recording the {action} action that was just executed")
        add_action(
            state,
            action
        )


        # ----------------------------------------------------------------------
        # STEP 7: UPDATE STATE - STORE THE OBSERVATION
        # ----------------------------------------------------------------------

        # Store the result returned by the Executor.
        #
        # Example:
        # Action:
        # Call generate_password
        #
        # Observation:
        # generate_password returned FsE6o\\I$RO"z.
        #
        # This information becomes available to the Planner
        # during the next iteration.
        #
        # The Planner can use this result to decide what to do next.

        print("Storing the result/Observation returned by the Executor\n")
        record_observation(
            state,
            action,
            observation
        )


        # ----------------------------------------------------------------------
        # STEP 8: MOVE TO THE NEXT EXECUTION STEP
        # ----------------------------------------------------------------------

        # Increment the execution step counter.
        #
        # This helps the agent track how many iterations have been performed.
        #
        # It can also help enforce a maximum execution limit
        # through can_continue().     

        next_step(state)


    # ==============================================================================
    # STEP 9: RETURN FINAL AGENT STATE
    # ==============================================================================

    # Once the loop exits, return the updated state to main.py.
    #
    # main.py can then access:
    # - state["actions"]
    # - state["observations"]
    # - state["final_answer"]
    #
    # This completes the execution lifecycle.
    
    return state
