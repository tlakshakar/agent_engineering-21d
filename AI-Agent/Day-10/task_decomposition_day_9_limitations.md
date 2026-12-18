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

## 3. Real Issues Observed in Recent Test Runs
These limitations showed up directly in the multi-tool test runs:

* **Skipped sub-tasks on long prompts:** When asked to perform 6 tasks at once, the planner moved through them without a structured plan and once skipped `roll_dice` before returning `FINISH`.
* **Hitting `max_steps` on self-correction:** Without a plan or buffer, correcting a wrong argument (e.g., `generate_password` with `length: 12` instead of `16`) pushed the loop to `max_steps` before `format_answer` could run.
* **Hallucinated tool names:** When asked to summarize `meeting_notes.txt` and multiply `15 * 5`, the planner read the file and then tried to invent a non-existent `summarize_file` tool instead of recognizing summarization as a reasoning step over the text already gathered.

---

## 4. Next Step: Moving to v4 / Advanced Planning
By storing an explicit **plan (list of sub-tasks)** in `state.py` and updating the planner to track progress against it, the agent can systematically check off each requirement before choosing `FINISH`.