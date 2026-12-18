# How This Agent Works

## Part 1: Setup (happens once)

1. You run `runner.py`. It is the start button.
2. `runner.py` uses `mcp_client.py` to connect to `server.py`, the toolbox.
3. It asks the server which tools it has and gets the list: `read_File`, `calculate`, `current_time`, `check_even_number`, `roll_dice` and `generate_password`.
4. Only now does it ask you for your question, for example "Generate a password and tell me the time".
5. `runner.py` passes your question, the tool list and the client connection to `loop.py` where agent loop starts until goal is achieved.
6. `loop.py` opens a blank notebook with `state.py`. The notebook has your request, an empty list of actions, an empty list of results, step 0 and no final answer. Basically it is like note down current state which contains:
    - user_request
    - current count of execution
    - action                                    - Stores the list of actions already performed by the agent
    - observations/results in the formm of list - Stores the observations/results returned after executing each action.
    - max_iteration/termination step            - at what step weh should terminate
    - Is the action finished?
    - final response/result

## Part 2: The loop (repeats)

The loop first checks whether it is allowed to continue, meaning it is not finished and is under 5 steps. Then it repeats these four moves:

1. **Plan:** `loop.py` gives the notebook and the tool list to `planner.py`. The planner asks the AI, "What is the next step?" The AI answers with one tool name, or `FINISH`.
2. **Act:** If the answer is a tool name, `loop.py` gives it to `executor.py`. The executor uses `mcp_client.py` to call `server.py`, and the result comes back as text.
3. **Note:** `loop.py` writes the tool name and its result into the notebook.
4. **Next:** The step counter goes up by 1 and the loop starts again. The planner now reads a notebook with one more result in it, so it picks the next tool.

## Part 3: The ending

1. At some point the planner sees that everything you asked for is done and says `FINISH`.
2. `loop.py` calls `format_answer` in `runner.py`. It asks the AI to turn the notebook into a friendly reply.
3. The reply is saved in the notebook as the final answer, and the loop stops.
4. `runner.py` prints the final answer, then disconnects from the server.

## One line to remember

> Connect → Get tools → Ask user → Open notebook → **Plan → Act → Note → Repeat** → FINISH → Final answer

## Who does what

| File | Role |
|---|---|
| `runner.py` | Start button |
| `loop.py` | Manager |
| `planner.py` | Thinks (brain) |
| `executor.py` | Does (hands) |
| `state.py` | Remembers (notebook) |
| `mcp_client.py` | Phone line to the server |
| `server.py` | Toolbox |


![Agent_Flowchart](/assets/agent_flowchart.png)
![Overview](/assets/agent_overview.png)
![Diagram](/assets/agent_sequence_diagram1.png)
![agent_sequence_diagram](/assets/agent_sequence_diagram.png)