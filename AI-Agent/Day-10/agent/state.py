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