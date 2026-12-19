# ==============================================================================
# FILE NAME: state.py
#
# PURPOSE:
# --------
# This file is the agent's NOTEBOOK (working memory).
# It only STORES and UPDATES data. It never calls the AI and never runs a tool.
#
# HOW THE FUNCTIONS ARE USED, IN SEQUENCE:
# ----------------------------------------
# 1. create_state(user_request, max_steps)
#    - Called once at the start. Builds an empty notebook.
#    - loop.py passes max_steps = number of tasks + 1 (default is 5).
#    - Fields created:
#        user_request       : the original text typed by the user
#        tasks              : empty list (the to-do list)
#        current_task       : None
#        current_step       : 0
#        max_steps          : the step limit
#        actions            : empty list (tool names that were run)
#        observations       : empty list (step-wise log of results)
#        results            : empty list (plain result texts and notes)
#        finished           : False
#        final_answer       : "" (empty until the end)
#        unsupported_tasks  : empty list (tasks no tool can do)
#
# 2. add_task(state, task)
#    - Called once for each task the AI wrote.
#    - Adds {"task": "<text>", "status": "pending"} to tasks.
#
# 3. can_continue(state)
#    - Checked at the top of every loop round.
#    - True only if finished is False AND current_step < max_steps.
#    - If False, the loop stops.
#
# 4. all_tasks_completed(state)
#    - Checked right after can_continue().
#    - False if the task list is empty.
#    - True only if EVERY task has status "completed".
#    - A task with status "unsupported" does NOT count as completed, so the
#      planner is called once more and is expected to return FINISH.
#
# 5. get_pending_tasks(state)
#    - Returns the names of tasks whose status is still "pending".
#    - Not used right now (planner.py builds its own pending list).
#
# 6. Recording a tool run (after the executor finishes)
#    - add_action(state, action)
#        adds the tool name to actions (only the name, not the arguments).
#    - record_observation(state, action, observation)
#        adds a log entry to observations: step number, action, result.
#    - add_result(state, result)
#        adds the plain result text to results.
#
# 7. complete_task(state, task)
#    - Finds the matching task and sets its status to "completed".
#    - Matching ignores spaces at the ends, capital letters, and underscores
#      (an underscore is treated like a space).
#    - Returns True if a match was found, False if not.
#    - loop.py calls it only when the result does not start with "error".
#
# 8. Recording an UNSUPPORTED task (done directly inside loop.py)
#    - loop.py appends the task to state["unsupported_tasks"].
#    - It uses record_observation() and add_result() to save a note.
#    - It sets the task status to "unsupported" itself, because state.py
#      has no function for that.
#
# 9. next_step(state)
#    - Adds 1 to current_step at the end of every round that ran a tool or
#      marked a task unsupported.
#    - It is NOT called when the planner returns FINISH.
#
# 10. finish(state, answer)
#    - Called last, after answer.py writes the reply.
#    - Saves the reply in final_answer and sets finished = True.
#    - After this, can_continue() returns False.
#
# NOTE:
# -----
# current_task is set by loop.py (not by this file), and only when a tool is
# run. After an unsupported round it still shows the previous task.
# ==============================================================================



def create_state(user_request, max_steps=5):
    """Create and return the agent's initial working memory ("notebook") for one request."""
    
    return {
        "user_request": user_request,   # The original prompt/request typed by the user
        "tasks": [],                    # The to-do list. Each item has a task and a status (pending or completed)
        "current_task": None,           # The task the agent is working on right now
        "current_step": 0,              # How many loop rounds have been done, starting at 0
        "max_steps": max_steps,         # The step limit. The default is 5
        "actions": [],                  # The list of tools that were run
        "observations": [],             # The structured record of each result: step number, action and result
        "results": [],                  # A simple list of result texts, plus extra notes from the loop
        "finished": False,              # True once the final answer is written
        "final_answer": "",             # The reply for the user, empty until the end
        "unsupported_tasks": []
    }

# Adding tasks to state
def add_task(state, task):
    """Add a new sub-task to the to-do list with its starting status set to 'pending'."""
    
    # tasks = [
    #           Generate a password: pending,
    #           Get the current time: pending
    #         ]
    
    state["tasks"].append({             # Append a new task dictionary to the tasks list in state
        "task": task,                   # Store the task description text
        "status": "pending"             # Mark the task as not done yet
    })


def complete_task(state, task):
    """Find a matching task in state['tasks'], mark it 'completed', and return True (or False if not found)."""

    # Normalize the task received from the planner.
    # This makes the comparison tolerant of:
    # "Generate password"
    # "generate password"
    # "generate_password"

    normalized_task = (                 # Clean up the incoming task string for fair matching
        task
        .strip()                        # Remove leading and trailing spaces
        .lower()                        # Convert all letters to lowercase
        .replace("_", " ")              # Turn underscores into spaces so snake_case matches words
    )

    # Example: state["tasks"]
    # [
    #     {"task":"Generate a 16-character password","status":"completed"},
    #     {"task":"Roll a dice","status":"completed"}
    # ]
    for item in state["tasks"]:         # Loop through every task dictionary currently stored in state

        normalized_existing_task = (    # Clean up the stored task name the exact same way
            item["task"]
            .strip()
            .lower()
            .replace("_", " ")
        )

        if normalized_existing_task == normalized_task:  # Check if both cleaned task names match

            item["status"] = "completed"                 # Update that task's status to completed

            return True                 # Let the caller know a matching task was found and updated

    return False                        # Return False if no task in state matched the given task


def add_action(state, action):
    """Record a tool or action that was executed in the agent's action history."""
    # keeps a history list of which actions/tools the agent has run so far
    state["actions"].append(action)     # Append the action to state["actions"]


def record_observation(
    state,
    action,
    observation
):
    """Save a detailed log entry of which action ran on which step and what it returned."""
    
    state["observations"].append({      # Append a structured dictionary to state["observations"]
        "step": state["current_step"],  # Record the loop step number when this happened
        "action": action,               # Record the action/tool that was executed
        "observation": observation      # Record the output or error message returned
    })


def add_result(state, result):
    """Append a plain text result or status note to state['results']."""
    
    state["results"].append(result)     # Add the result/note to the results list


def get_pending_tasks(state):
    """Return a list of task names that still have status 'pending'."""
    
    return [                            # Build a new list using list comprehension
        item["task"]                    # Take the task name
        for item in state["tasks"]        # Go through each task item in state["tasks"]
        if item["status"] == "pending"  # Keep only tasks that are still pending
    ]


def all_tasks_completed(state):
    """Return True only if there is at least one task and every task is 'completed' or 'unsupported'."""
    
    # If the tasks list is empty, there are no completed tasks to satisfy the goal
    if not state["tasks"]:
        return False


    # Returns True when state["tasks"] has at least 1 task and every task's status is either "completed" or "unsupported"
    return all(
        item["status"] == "completed" or item["status"] == "unsupported" 
        for item in state["tasks"]
    )


def next_step(state):
    """Move to the next loop iteration by increasing current_step by 1."""
    
    state["current_step"] += 1        # Increment the step counter by 1


def can_continue(state):
    """Check whether the loop is allowed to run another step (not finished and under max_steps)."""
    
    return (
        not state["finished"]           # Must not already be marked finished
        and state["current_step"] < state["max_steps"]  # Must still have steps remaining under the limit
    )


def finish(state, answer):
    """Save the final response text and mark the agent run as finished."""
    
    state["final_answer"] = answer      # Store the final user-facing reply
    state["finished"] = True            # Flip finished to True so the loop stops