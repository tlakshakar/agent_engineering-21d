# Day-10

## What We Are Trying to Achieve
We are evolving the AI agent from a simple step-by-step action picker into an agent capable of Task Decomposition. Instead of improvising one tool call at a time, the agent will be able to:

1. **Understand a larger goal** from the user's request.
2. **Break it into smaller sub-tasks** that can be executed sequentially or independently.
3. **Save them to state**
4. **Execute those tasks one by one** using the appropriate tools.
5. **Store intermediate results** cleanly in the agent state.
6. **Re-evaluate after every action** based on new observations.
7. **Adapt or change the plan** when necessary (e.g., if a tool fails or an argument needs correction).
8. **Stop cleanly** once the overall goal is achieved.

# Complete Agent Loop (`agent/loop.py`)

## Overview
- Upgrades the Day 9 `while` loop (`plan -> execute -> observe -> next step`) by adding upfront task decomposition, task tracking, and error-aware state updates.
- Coordinates `state`, `decompose_task`, `planner`, `execute_action`, and `format_answer` inside `run_agent_loop`.

## Key Workflow Changes
- **Task decomposition upfront:** Calls `decompose_task(user_request)` after `create_state(user_request)` and registers each planned task into `state["tasks"]` via `add_task`.
- **Decision parsing & validation:** Queries `planner(state, tools)` each step; if the decision is `"FINISH"`, formats the final response via `format_answer(state)` and calls `finish(state, answer)`. Otherwise, parses `(task, tool)` with `parse_decision(decision)` and records an invalid-decision result if missing.
- **Execution & task status handling:** Tracks `state["current_task"]`, runs `await execute_action(tool, client)` (with `state`), records actions/observations/results, marks the task complete via `complete_task(state, task)` when the observation does not start with `"error"`, or adds a reconsideration message if it fails.

![Advanced_Agent_Planning_1](/assets/Advanced_Agent_Planning_1.png)
![Advanced_Agent_Planning_2](/assets/Advanced_Agent_Planning_2.png)