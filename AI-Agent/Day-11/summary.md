# Memory Engineering for AI Agents (Day 11)

## 1. The Problem: Why Do AI Agents Need Memory?
Previously, we built an autonomous agent capable of breaking a goal into multiple tasks and replanning. However, it had one big limitation: **when you stop the program, it forgets everything**.

Here is what happens without memory:
1. The agent starts and you give it information.
2. Its **State** stores that information while it works.
3. The program stops and the State disappears.
4. When you restart the program, a brand-new State is created, and all previous information is gone.

---

## 2. What Is Memory Engineering?
**Memory Engineering** is the process of designing how an AI agent:
* Stores information
* Retrieves information
* Decides what is useful
* Uses previous information
* Keeps information across multiple program runs (executions)

In short, it is the difference between remembering something *during* one run versus remembering it *across* runs.

---

## 3. State vs. Memory
It is easy to confuse **State** and **Memory**, but they serve very different purposes:

| Feature | State | Memory |
| :--- | :--- | :--- |
| **Lifetime** | Temporary (disappears when the program stops) | Persistent (survives program restarts) |
| **Scope** | Current execution only | Previous executions |
| **Stores** | Current task, current step, actions, observations | Previous conversations, useful facts, stored experience |
| **Example** | *Current Task: Get weather \| Step: 2 \| Observation: 25°C* | *"My name is Pankaj. I am learning AI Agent Development."* |

> **Simple Rule:** **State** tells us what is happening *now*. **Memory** tells us what happened *before*.

---

## 4. The New Architecture
Before adding memory, the agent's workflow was simple:
`USER` → `STATE` → `PLANNER` → `MCP` → `ANSWER`

With Memory Engineering (using SQLite for persistent storage), we add two new steps—**retrieving** past memories at the start and **saving** the conversation at the end:
`USER` → `MEMORY RETRIEVAL` → `STATE` → `PLANNER` → `MCP` → `ANSWER` → `SAVE MEMORY`

---

## 5. Step-by-Step Implementation Guide

Just having a memory database isn't enough—the agent needs to actually use it. Here are the 8 steps to integrate persistent memory into the agent:

### Step 1: Update `state.py`
Add a `"memories"` list to your agent's state so it can carry retrieved long-term memories during the current run.

```python
def create_state(user_request, max_steps=5):
  return {
      "user_request": user_request,
      "tasks": [],
      "current_task": None,
      "current_step": 0,
      "max_steps": max_steps,
      "actions": [],
      "results": [],
      "observations": [],
      "memories": [],  # Added this line
      "finished": False,
      "final_answer": "",
  }


def add_memory(state, memory):
  state["memories"].append(memory)
```

### Step 2: Retrieve Memories in `loop.py`
At the very beginning of the agent loop, search for relevant past memories and load them into the state.

```python
from agent.state import (
    add_action,
    add_memory,  # Newly imported
    add_result,
    add_task,
    can_continue,
    complete_task,
    create_state,
    finish,
    next_step,
    record_observation,
)
from memory import search_semantic_memories

# Inside the loop, right after state = create_state(user_request)
memories = search_semantic_memories(user_request, top_k=3)
for memory in memories:
  add_memory(state, memory)
```

### Step 3: Give Memory to the Planner (`planner.py`)
Update the planner prompt so it can see the retrieved memories when deciding the next step.

* Add this section to the prompt:
  ```text
  Relevant Previous Memories:
  {state["memories"]}