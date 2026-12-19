# Agent Loop

An Agent Loop is a continuous cycle in which an AI Agent thinks about what needs to be done, takes an action, checks the result, and decides what to do next until the task is completed.

In simple words:

`Think → Act → Observe → Decide → Repeat`

**Real Example**

Imagine you ask an AI Agent: *"Book a flight ticket from Pune to Bangalore for tomorrow."*

The Agent Loop might work like this:
1. **Think** - I need to find flights from Pune to Bangalore.
2. **Act** - Search available flights using a flight-search API.
3. **Observe** - I received 5 available flights.
4. **Decide** - I need to compare prices and timings.
5. **Act again** - Filter flights based on the user's preferences.
6. **Observe again** - I found the best matching flight.
7. **Complete** - Present the flight details and ask for confirmation before booking.

Notice that the Agent performs multiple actions before completing the task. This continuous process is called an Agent Loop.

# Agent State

Agent State is the information an AI Agent maintains about its current task, progress, previous actions, and results. It is simply a dictionary containing everything that agent needs while solving the current task (All of these are temporary just to keep memory).

| Field | Description |
|---|---|
| `user_request` | Original user query |
| `current_step` | Current iteration number |
| `max_steps` | Maximum iterations allowed |
| `actions` | List of actions already executed |
| `observations` | Results returned by those actions |
| `finished` | Indicates whether execution has completed (Boolean) |
| `final_answer` | Final response returned to the user |

In simple words:

Think of Agent State as the memory or notebook of an AI Agent, where it keeps track of:
- What task it is performing.
- What steps it has completed.
- What information it has collected.
- What actions it has performed.
- What it needs to do next.
- Whether the task is completed or not.

![Agent_Loop_Agent_State](/assets/image.png)
![agent_loop_from_input](/assets/agent_loop_from_input.png)

# Here, we'll build an Agent State and an Autonomous Agent Loop and Test it

sequenceDiagram
    autonumber
    actor User
    participant Runner as runner.py
    participant Client as mcp_client.py
    participant Server as server.py (MCP)
    participant Loop as loop.py
    participant State as state.py
    participant Planner as planner.py (LLM)
    participant Executor as executor.py

    Runner->>Client: connect()
    Client->>Server: Open Client("server.py") session
    Server-->>Client: Session ready
    Client-->>Runner: Connected client

    Runner->>Client: discover_tools(client)
    Client->>Server: list_tools()
    Server-->>Client: List of available tools
    Client-->>Runner: tools

    User->>Runner: Enter user_request
    Runner->>Loop: run_agent_loop(user_request, planner, execute_action, format_answer, tools, client)
    Loop->>State: create_state(user_request)
    State-->>Loop: Initial state (step=0, finished=False)

    loop While can_continue(state) is True
        Loop->>State: can_continue(state)
        State-->>Loop: True (step < max_steps and not finished)

        Loop->>Planner: planner(state, tools)
        Planner-->>Loop: Next action (tool_name or "FINISH")

        alt action == "FINISH"
            Loop->>Runner: format_answer(state)
            Runner-->>Loop: Natural final_answer
            Loop->>State: finish(state, answer)
            Loop-->>Loop: break loop
        else action is a tool name
            Loop->>Executor: execute_action(action, client)
            Executor->>Client: execute_tool(client, action)
            Client->>Server: call_tool(action, {})
            Server-->>Client: Tool output
            Client-->>Executor: Result object
            Executor-->>Loop: Extracted text observation

            Loop->>State: add_action(state, action)
            Loop->>State: record_observation(state, action, observation)
            Loop->>State: next_step(state)
        end
    end

    Loop-->>Runner: Final state
    Runner->>User: Print state["final_answer"]
    Runner->>Client: disconnect(client)
    Client->>Server: Close session


### How to Read This Like a Layman

1. **Setup (`runner.py` + `mcp_client.py` + `server.py`):** Before taking your request, the program turns on the tool server (`server.py`), connects to it, and checks what gadgets/tools are on the table.
2. **Opening the Notebook (`state.py`):** It creates a blank logbook containing your question, `current_step = 0`, a `max_steps` cap (default `5`), empty lists for actions and observations, and `finished = False`.
3. **The Loop (`loop.py`):** As long as the assistant hasn't hit `max_steps` and isn't marked `finished`, it repeats a simple cycle:
   * **Think (`planner.py`):** Looks at what you asked, what it already did, and what it learned so far, then picks **one** tool—or says `FINISH` if it already has everything needed.
   * **Act (`executor.py` -> `mcp_client.py` -> `server.py`):** Actually runs that tool and grabs the output.
   * **Remember (`state.py`):** Saves the action and observation into the notebook and bumps `current_step` up by `1`.
4. **Wrapping Up (`runner.py`):** Once `FINISH` is chosen (or steps run out), `format_answer` turns the raw observations into a polite, natural answer without talking about internal steps or tools, prints it out, and cleanly closes the connection to the server.


## Real Issues Observed in Day-09 Test Runs
These limitations showed up directly in the multi-tool test runs:

* **Skipped sub-tasks on long prompts:** When asked to perform 6 tasks at once, the planner moved through them without a structured plan and once skipped `roll_dice` before returning `FINISH`.

```
Telling the LLM "don't finish until everything is done" is just a polite suggestion in the prompt, not a hard rule. Instead of trusting the LLM's word, your Python code should track each task as pending or completed and double-check that nothing is left pending before letting the agent stop.
```

* **Hitting `max_steps` on self-correction:** Without a plan or buffer, correcting a wrong argument (e.g., `generate_password` with `length: 12` instead of `16`) pushed the loop to `max_steps` before `format_answer` could run.

* **Hallucinated tool names:** When asked to summarize `meeting_notes.txt` and multiply `15 * 5`, the planner read the file and then tried to invent a non-existent `summarize_file` tool instead of recognizing summarization as a reasoning step over the text already gathered.

```
Reading a file and summarizing it are two different steps: read_File fetches the text, and the LLM can summarize it on its own without needing a special tool. The LLM made up summarize_file because prompts alone can't force an LLM to never hallucinate. Before running any tool, your Python code should check that the tool name actually exists in your list of real tools—and if it doesn't, push back and tell the LLM to pick a real one.
```


---

## Next Step: Moving to Advanced Planning
By storing an explicit **plan (list of sub-tasks)** in `state.py` and updating the planner to track progress against it, the agent can systematically check off each requirement before choosing `FINISH`.

