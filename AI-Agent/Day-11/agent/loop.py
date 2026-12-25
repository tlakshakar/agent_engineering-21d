

import ast
import json
import re
from state import (
    create_state,
    add_task,
    add_action,
    record_observation,
    add_result,
    complete_task,
    all_tasks_completed,
    next_step,
    add_memory,
    can_continue,
    finish
)
from memory import (
    search_semantic_memories,
    save_semantic_memory,
    save_memory
)
from task_decomposition_planner import decompose_task
from memory_extractor import extract_memory

def persist_relevant_memory(user_request, answer):
    try:
        fact = extract_memory(user_request, answer)
        if fact and fact.strip().upper() != "NONE":
            print("--- Saving semantic memory ---")
            save_semantic_memory(fact.strip())
            
    except Exception as exc:
        print(f"Could not save memory: {exc}")

def parse_decision(decision):
    """
    Extract task, tool name, and optional JSON arguments from a planner response.

    Expected format:
        TASK: <task description>
        TOOL: <tool name>
        ARGS: <optional JSON dict>
    """
    
    print("Parsing Planner decision to extract targeted task, tool name, and optional JSON arguments")
    task = None
    tool = None
    args = {}

    # Handle the normal two-line format. Scan the planner output line by line for TASK:, TOOL:, ARGS: labels.
    for line in decision.splitlines():

        line = line.strip()

        if line.startswith("TASK:"):

            task = line[5:].strip()

        elif line.startswith("TOOL:"):

            tool = line[5:].strip()
        
        elif line.startswith("ARGS:"):

            raw_args = line[5:].strip()     # cuts off "ARGS:" and trims extra spaces

            if raw_args and raw_args.lower() != "none": # skips blank values and "none".

                # Searches the text for the first {...through the last...}, in case there is extra text before or after the curly braces.
                # If a {...} part was found, it uses just that matched piece (match.group(0)); 
                # if no {...} was found, it falls back to using the whole raw_args string as-is
                
                match = re.search(r"\{.*\}", raw_args) 
                candidate = match.group(0) if match else raw_args

                try:
                    args = json.loads(candidate) # parses standard JSON (double quotes).
                except json.JSONDecodeError:
                    try:
                        args = ast.literal_eval(candidate)
                    except (ValueError, SyntaxError):
                        args = {}

    # Handle the case where the LLM puts
    # TASK and TOOL on the same line.
    #   Suppose the LLM returns:
    #       TASK: Search for weather
    #       TOOL: weather_tool
    # But due to formatting issues, it might return => TASK: Search for weather TOOL: weather_tool
    
    if task and "TOOL:" in task:
        task, extracted_tool = task.split("TOOL:", 1) # This line splits the text into two parts wherever it finds "TOOL:".
        task = task.strip()
        tool = tool or extracted_tool.strip()   # Removes unnecessary spaces.

    return task, tool, args




async def run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
):
    
    allowed_tools = [x.name for x in tools]

    # --------------------------------
    # Step 1: Decompose the goal via LLM
    # The AI splits your request into tasks
    # --------------------------------

    planned_tasks = decompose_task(
        user_request                # Generate a password
                                    # Get the current time
    )

    # Set max_steps based on decomposed tasks + buffer of 2 (fallback to 2 if empty)
    max_steps = len(planned_tasks) + 2 if planned_tasks else 5

    # builds the empty notebook
    state = create_state(user_request, max_steps)

    print("\nInitial state:")
    print(state)
    
    
    
    # Retrieve the top-3 older memories
    memories = search_semantic_memories(
        user_request,
        top_k=3
    )
    print(f"\nRetrieve the top-3 older memories: {memories}")
    
    if memories:
        # Adding memories to state
        print("\nAdding memories to state...")
        for memory in memories:
            add_memory(state, memory)
    

    if planned_tasks:
        print(f"\nAdding tasks to state...")
        for task in planned_tasks:
            
            # Adding tasks to state/notebook
            # tasks = [Generate a password: pending,  Get the current time: pending]
            
            add_task(state, task)


    # The notebook now holds our request, the tasks, the memories and max_steps
    print("\nUpdated state")
    print("-------------")
    print(f"{state}")
    
    # -------------------------------
    # Print - Debugging
    # -------------------------------
    if state["tasks"]:
        print("\nTask Plan")
        print("---------")
        for item in state["tasks"]:
            print("-", item["task"])

    # --------------------------------
    # Step 2: Autonomous loop
    # --------------------------------

    while can_continue(state):

        # --------------------------------
        # Check whether all tasks are done
        # --------------------------------

        if all_tasks_completed(state):
            print("\n--- Step "
                f"{state['current_step'] + 1} ---"
            )
            print("All tasks: FINISHED")
            
            # The actual issue is that the LLM decided the task was complete even though one requested action remained.
            # Our current implementation relies on the LLM to decide whether all requested tasks have been completed. The instruction to finish only after completing everything is a prompt instruction, not a guaranteed programmatic constraint.
            # For a more reliable implementation, we should explicitly track the requested tasks and their completion status.

            # For example:

            # read_file: completed
            # calculate: completed
            # current_time: completed
            # check_even_number: completed
            # roll_dice: pending
            # generate_password: completed

            # Before accepting FINISH, the application should verify that no required task remains pending.

            answer = format_answer(state)

            finish(state, answer)
            
            # save_memory(user_request, answer) # saves everything. stores the complete conversation, including the user's question and the assistant's answer.
            
            # Save the relevant memory. stores only an important fact extracted from that conversation.
            persist_relevant_memory(user_request, answer)
            
            # In this program, we have not implemented duplicate checking. So repeating the same conversation may create additional entries.
            
            print("\nLast State")
            print("-"*10)
            print(f"{state}")

            break

        print(
            f"\n--- Step "
            f"{state['current_step'] + 1} ---"
        )

        # --------------------------------
        # Ask planner for next task
        # sends the notebook and the tool list to the AI
        # --------------------------------
        # Returns:
        #   TASK: Generate a password
        #   TOOL: generate_password
        
        print("Asking AI/Planner what to do Next (AI Model)")
        decision = planner(state, tools)

        print("Planner Decision:")
        print(decision)
        
        # --------------------------------
        # Check FINISH
        # --------------------------------

        decision_upper = decision.strip().upper()
        # print(f"{decision_upper}")
        if decision_upper.startswith("FINISH") or decision_upper == "FINISH":
            
            print("=" * 50)

            answer = format_answer(state)       # Output
            finish(state, answer)               # Save the final response text and mark the agent run as finished
            persist_relevant_memory(user_request, answer)

            break
        
        if decision_upper.startswith("UNSUPPORTED:"):
            for line in decision.strip().splitlines():      # original casing
                line = line.strip()
                if line.upper().startswith("UNSUPPORTED:"):
                    name = line[len("UNSUPPORTED:"):].strip()
                    
                    x = complete_task(state, name, "unsupported")   # Set the status of the task as "unsupported"
                    if x: # True
                        state["unsupported_tasks"].append(name)
                        add_result(state, f"No tool is available for '{name}'.")
                    else:
                        add_result(state, f"Invalid planner decision: no task named '{name}'.")

            next_step(state)
            continue

        # --------------------------------
        # Extract task, tool and Args
        # --------------------------------

        task, tool, args = parse_decision(decision)

        # print(f"   TASK => {task}")
        # print(f"   TOOL => {tool}")
        # print(f"   ARGS => {args}")

        if not task or not tool:
            add_result(state, "Invalid planner decision.")
            next_step(state)
            continue # Increments state["current_step"] by 1 so the loop still counts

            # Immediately skips the rest of the current loop iteration (so execute_action and complete_task are not called with missing data) 
            # and jumps back to the top of while can_continue(state): to ask the planner again

        state["current_task"] = task
        

        # --------------------------------
        # Execute tool
        # --------------------------------

        print(f"Execute tool '{tool}' with args {args}")
        action = {"tool_name": tool, "arguments": args}
        observation = await execute_action(
            action,
            client
        )

        print("Observation:")
        print("-"*12)
        print(observation)

        # --------------------------------
        # Update state
        # add_action(generate_password) saves the tool name
        # --------------------------------

        add_action(
            state,
            tool
        )
        
        # --------------------------------
        # Record Observation
        # --------------------------------

        record_observation(
            state,
            tool,
            observation
        )
        
        # --------------------------------
        # Add/append result to state
        # --------------------------------

        add_result( # -> results = [X#8Lm@4P]
            state,
            observation
        )

        # --------------------------------
        # Mark task complete
        # --------------------------------

        if observation.lower().startswith("error"):
            complete_task(state, task, "failed")
            add_result(state, f"Task '{task}' failed. Do not retry it.")
        else:
            complete_task(state, task)

        print("\nLatest state")
        print("-------------")
        print(f"{state}")

        next_step(state)

    if not state["finished"]:
        print("\n--- I am out of the while-loop ---")
        answer = format_answer(state)
        finish(state, answer)
        persist_relevant_memory(user_request, answer)

    return state