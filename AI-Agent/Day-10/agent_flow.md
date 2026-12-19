# Agent flow: step by step

This is how the agent handles one user request, from input to final answer.
The files involved are `runner.py`, `loop.py`, `state.py`, `task_decomposition_planner.py`,
`planner.py`, `executor.py`, `mcp_client.py`, `server.py` and `answer.py`.

## Setup (happens once)

1. **The AI breaks the user input into tasks.** `decompose_task()` returns a short list.
   The loop counts the tasks and sets `max_steps = number of tasks + 1`
   (5 if the AI returned no tasks).
2. **The notebook is opened with the initial values.** `create_state()` builds it with the
   user request and `max_steps`. Then `add_task()` adds every task with the status `pending`.

```python
{
    "user_request": user_request,   # The original prompt/request typed by the user
    "tasks": [],                    # The to-do list. Each item has a task and a status
    "current_task": None,           # The task the agent is working on right now
    "current_step": 0,              # How many loop rounds have been done, starting at 0
    "max_steps": max_steps,         # The step limit (number of tasks + 1)
    "actions": [],                  # The list of tools that were run
    "observations": [],             # The structured record of each result: step, action, result
    "results": [],                  # Plain result texts, plus extra notes from the loop
    "finished": False,              # True once the final answer is written
    "final_answer": "",             # The reply for the user, empty until the end
    "unsupported_tasks": []         # Tasks that no tool can do
}
```

## The loop (repeats)

3. **The loop starts and first checks `can_continue()`.** It needs `finished` to be `False`
   and `current_step < max_steps`. If not, jump to step 14.
4. **It checks whether all tasks are completed** with `all_tasks_completed()` in `state.py`.
   - It is `True` only if every task has the status `completed`.
   - `unsupported` does **not** count as completed.
   - If it is `True`, the planner is skipped and the loop jumps to step 14.
5. **If tasks are still open, the loop asks the AI (planner) what to do next.**
   It sends the notebook and the tool list.
6. **The AI replies in one of three forms:**
   - `TASK` + `TOOL` (and `ARGS` if needed)
   - `UNSUPPORTED: <task>`
   - `FINISH`
   
   If the reply cannot be read, the loop saves "Invalid planner decision." in `results`,
   adds 1 to the step, and asks again.
7. **The loop reads the reply.** `FINISH` goes to step 14, `UNSUPPORTED` goes to step 8,
   and a tool goes to step 9. The AI decides whether a tool exists; the loop only reads
   that reply.
8. **Unsupported path.**
   - The task is added to `unsupported_tasks`.
   - A note is saved in `observations` and `results`.
   - The task status becomes `unsupported`.
   - `current_step` goes up by 1.
   - No tool runs, so `actions` does not change.
   - Go back to step 3.
9. **Tool path: run the tool.** `current_task` is set, then `execute_action()` calls the
   tool on the server. The result comes back as text.
10. **Save the history.**
    - `add_action` stores the tool name.
    - `record_observation` stores the step number, action and result.
    - `add_result` stores the result text.
11. **Mark the task as completed.** `complete_task()` runs only if the result does not start
    with "error". If it does, the task stays `pending` and a hint is added to `results`.
12. **Go to the next step.** `current_step` goes up by 1.
13. **Repeat from step 3.**

## Finish

14. **The AI writes the final answer.** `format_answer()` reads the whole notebook.
    This happens when all tasks are done, the planner said `FINISH`, or the step limit
    was reached (the fallback after the loop).
15. **`finish()` saves it.** The reply goes into `final_answer` and `finished` becomes `True`.
16. **The loop returns the state.** `runner.py` prints `final_answer`.

## Example: "Get the current time and send an email to Priya"

| Round | Planner replies | What happens |
|---|---|---|
| 1 | `TASK` + `TOOL: current_time` | Tool runs, result saved, task becomes `completed`, step 0 to 1 |
| 2 | `UNSUPPORTED: Send an email ...` | Note saved, task becomes `unsupported`, no tool runs, step 1 to 2 |
| 3 | `FINISH` | `all_tasks_completed()` is still `False`, so the planner is called once more and returns `FINISH`; the final answer is written |

(The exact task split and planner replies are written by the AI, so they can differ per run.)
