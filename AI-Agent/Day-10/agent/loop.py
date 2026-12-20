# Task Decomposer breaks a large task to smaller goals/tasks
# Those tasks are stored in agent's state
# The planner looks the tasks, previous actions and observations, and decides what should happen next but it will not execute any tool
# Executor executes the tool
# Post execution, saves results, observations and action (keeps a history list of which actions/tools the agent has run so far)
# The state is updated and repeats the loop until all tasks are DONE

# ==============================================================================
# AGENT FLOW, STEP BY STEP (what this file does)
#
# SETUP (happens once)
# 1.  The AI breaks the user input into tasks.
#     decompose_task() returns a short list. The loop counts the tasks and sets
#     max_steps = number of tasks + 1 (5 if the AI returned no tasks).
# 2.  The notebook is opened with the initial values.
#     create_state() builds it with the user request and max_steps.
#     Then add_task() adds every task with the status "pending".
#
#     {
#         "user_request": user_request,   # The original request typed by the user
#         "tasks": [],                    # The to-do list. Each item: task + status
#         "current_task": None,           # The task being worked on right now
#         "current_step": 0,              # Loop rounds done so far, starting at 0
#         "max_steps": max_steps,         # The step limit (number of tasks + 1)
#         "actions": [],                  # The list of tools that were run
#         "observations": [],             # Record of each result: step, action, result
#         "results": [],                  # Plain result texts, plus notes from the loop
#         "finished": False,              # True once the final answer is written
#         "final_answer": "",             # The reply for the user, empty until the end
#         "unsupported_tasks": []         # Tasks that no tool can do
#     }
#
# THE LOOP (repeats)
# 3.  The loop starts and first checks can_continue().
#     It needs finished == False and current_step < max_steps.
#     If not, jump to step 14.
# 4.  It checks whether all tasks are completed: all_tasks_completed() in state.py.
#     - True only if EVERY task has the status "completed".
#     - "unsupported" does NOT count as completed.
#     - If True, the planner is skipped and the loop jumps to step 14.
# 5.  If tasks are still open, the loop asks the AI (planner) what to do next.
#     It sends the notebook and the tool list.
# 6.  The AI replies in one of three forms:
#       - TASK + TOOL (and ARGS if needed)
#       - UNSUPPORTED: <task>
#       - FINISH
#     If the reply cannot be read, the loop saves "Invalid planner decision." in
#     results, adds 1 to the step, and asks again.
# 7.  The loop reads the reply. FINISH goes to step 14, UNSUPPORTED goes to
#     step 8, and a tool goes to step 9. The AI decides whether a tool exists;
#     the loop only reads that reply.
# 8.  Unsupported path:
#     - The task is added to unsupported_tasks.
#     - A note is saved in observations and results.
#     - The task status becomes "unsupported".
#     - current_step goes up by 1.
#     - No tool runs, so actions does not change.
#     - Go back to step 3.
# 9.  Tool path, run the tool: current_task is set, then execute_action() calls
#     the tool on the server. The result comes back as text.
# 10. Save the history:
#     - add_action        stores the tool name.
#     - record_observation stores the step number, action and result.
#     - add_result        stores the result text.
# 11. Mark the task as completed: complete_task() runs only if the result does
#     not start with "error". If it does, the task stays "pending" and a hint
#     is added to results.
# 12. Go to the next step: current_step goes up by 1.
# 13. Repeat from step 3.
#
# FINISH
# 14. The AI writes the final answer: format_answer() reads the whole notebook.
#     This happens when all tasks are done, the planner said FINISH, or the step
#     limit was reached (the fallback after the loop).
# 15. finish() saves it: the reply goes into final_answer and finished = True.
# 16. The loop returns the state. runner.py prints final_answer.
# ==============================================================================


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
    max_steps = len(planned_tasks) + 2 if planned_tasks else 5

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

    print("\nStoring Decomposed Tasks in State.....")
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

        if not observation.lower().startswith("error") or "not exist" in observation.lower():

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