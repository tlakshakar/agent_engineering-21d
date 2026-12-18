# Advanced Agent Planning: Task Decomposition

## 1. What We Are Trying to Achieve
We are evolving the AI agent from a simple step-by-step action picker into an agent capable of **Task Decomposition**. Instead of improvising one tool call at a time, the agent will be able to:

1. **Understand a larger goal** from the user's request.
2. **Break it into smaller sub-tasks** that can be executed sequentially or independently.
3. **Execute those tasks one by one** using the appropriate tools.
4. **Store intermediate results** cleanly in the agent state.
5. **Re-evaluate after every action** based on new observations.
6. **Adapt or change the plan** when necessary (e.g., if a tool fails or an argument needs correction).
7. **Stop cleanly** once the overall goal is achieved.

### Example: Creating a Python Report
Instead of treating the request as one monolithic step:
* **BIG TASK:** Create a Python report

We break it down into concrete sub-tasks:
1. Research Python
2. Summarize the information
3. Write the report
4. Save the report

---

## 2. The Problem in the Previous (Day 9) Codebase
In the Day 9 architecture, the planner operates with a **myopic next-step focus**:
* It only asks: *"What is the single next action right now?"*
* It does **not** maintain an explicit task list or plan in `state.py`.
* Because there is no checklist of sub-tasks to track and verify against `observations`, complex or multi-part requests can easily drift, repeat steps, or finish prematurely.

---

# Simple words:

Instead of just tracking what the agent has done so far, `state` now also tracks **what still needs to be done** and **which sub-task is active right now**. 

- **Tasks = What to achieve** (the plan/checklist, e.g., Generate password, Get current time).
- **Actions = What tool call was made** (e.g., generate_password, current_time).
- **Observations = What came back** (the tool output, e.g., the generated password or time).

Separating the plan (Tasks) from execution (Actions) and results (Observations) makes it much easier for the agent to see what's done, what's left, and whether it actually got the result it needed.