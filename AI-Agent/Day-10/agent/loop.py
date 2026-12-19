from state import (
    create_state,
    add_task,
    add_action,
    record_observation,
    add_result,
    complete_task,
    all_tasks_completed,
    next_step,
    can_continue,
    finish
)
import json

from task_decomposition_planner import (
    decompose_task
)


def parse_decision(decision):
    """
    Extract task, tool name, and optional JSON arguments from a planner response.

    Expected format:
        TASK: <task description>
        TOOL: <tool name>
        ARGS: <optional JSON dict>
    """
    
    print("Extracting the target task and tool name from a planner's text response")
    task = None
    tool = None
    args = {}

    # Handle the normal two-line format. Scan the planner output line by line for TASK: and TOOL: labels.
    for line in decision.splitlines():

        line = line.strip()

        if line.startswith("TASK:"):

            task = line[5:].strip()

        elif line.startswith("TOOL:"):

            tool = line[5:].strip()
        
        elif line.startswith("ARGS:"):
            raw_args = line[5:].strip()
            if raw_args and raw_args.lower() != "none":
                try:
                    parsed = json.loads(raw_args)
                    if isinstance(parsed, dict):
                        args = parsed
                except json.JSONDecodeError:
                    args = {}

    # Handle the case where the LLM puts
    # TASK and TOOL on the same line.
    if task and "TOOL:" in task:

        parts = task.split("TOOL:", 1)
        task = parts[0].strip()

        if not tool:
            tool = parts[1].strip()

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
    max_steps = len(planned_tasks) + 1 if planned_tasks else 5

    # builds the empty notebook
    state = create_state(
        user_request, max_steps     #   {
                                            # user_request: "Generate a password and tell me the current time",
                                            # tasks: [],
                                            # current_step: 0,
                                            # max_steps: len(planned_tasks) + 2,
                                            # actions: [], observations: [], results: [],
                                            # finished: false,
                                            # final_answer: ""
                                    #   }
    )

    print("\nInitial state:")
    print(state)

    print("\nAdding tasks to state post task decomposition.....")
    for task in planned_tasks:
        # Adding tasks to state/notebook
        # tasks = [Generate a password: pending,
        #          Get the current time: pending]
        
        add_task(
            state,
            task
        )


    # The notebook now holds our request, the tasks and max_steps
    print("Updated state")
    print("-------------")
    print(f"{state}")
    
    # -------------------------------
    # Print - Debugging
    # -------------------------------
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
            print("All tasks done\n")
            print(
                "\n--- Step "
                f"{state['current_step'] + 1} ---"
            )

            print("Planner Decision:")
            print("TASK: FINISH")

            answer = format_answer(state)

            finish(state, answer)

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
        decision = planner(
            state,
            tools
        )

        print("Planner Decision:")
        print(decision)
        
        # --------------------------------
        # Check FINISH
        # --------------------------------

        stripped = decision.strip()
        
        if stripped.upper() == "FINISH":

            answer = format_answer(state)

            finish(state, answer)

            break
        
        if stripped.startswith("UNSUPPORTED:"):
            print("\n=== Adding a note to both observations and results that explicitly says - Capability unavailable. Answer directly if possible ===")
            
            unsupported_task = stripped[len("UNSUPPORTED:"):].strip() # slices off text "UNSUPPORTED:" and keeps everything after it.
            
            state["unsupported_tasks"].append(unsupported_task)
            
            normalized = unsupported_task.strip().lower().replace("_", " ")
            
            # When a task is marked "unsupported", appends a note to both observations and results that explicitly says
            note = (
                f"Could not perform '{unsupported_task}' because no matching capability/tool is available. "
                f"If this is a general knowledge question or can be answered from already-gathered information, answer it directly."
            )
            
            record_observation(state, "UNSUPPORTED", note)
            add_result(
                state,
                note
            )
            # Mark handled so the planner won't pick it again
            for item in state["tasks"]:
                if item["task"].strip().lower().replace("_", " ") == normalized:
                    item["status"] = "unsupported"
            
            next_step(state)
            
            continue

        # --------------------------------
        # Extract task, tool and Args
        # --------------------------------

        task, tool, args = parse_decision(decision)

        if not task or not tool:
            add_result(state, "Invalid planner decision.")
            next_step(state)
            continue # Increments state["current_step"] by 1 so the loop still counts

            # Immediately skips the rest of the current loop iteration (so execute_action and complete_task are not called with missing data) 
            # and jumps back to the top of while can_continue(state): to ask the planner again
           
            continue 

        state["current_task"] = task
        print(f"Current Task: {state["current_task"]}")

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

        if not observation.lower().startswith("error"):

            complete_task(  # Generate a password = completed
                state,
                task
            )

            print(task, "- Completed")

        else:

            add_result(
                state,
                "The previous action could not be completed. "
                "Do not retry; use existing context or general knowledge in the final answer if appropriate."
            )

        print("\nLatest state")
        print("-------------")
        print(f"{state}")

        next_step(state)

    # Ensure a final answer is formatted even if the loop stops due to max_steps
    if not state["finished"]:
        answer = format_answer(state)
        finish(state, answer)
    
    return state