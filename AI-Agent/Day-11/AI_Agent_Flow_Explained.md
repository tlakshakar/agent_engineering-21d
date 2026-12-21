# How the AI Agent Works: Step by Step

A small agent that takes a request, splits it into tasks, uses tools through MCP, remembers useful facts about you, and writes one final answer.

## The players

| Part | File | Job | Uses AI? |
|---|---|---|---|
| Runner | `runner.py` | Starts everything, reads your input, prints the answer | No |
| Loop | `loop.py` | The boss. Runs the steps in order | No |
| Task splitter | `task_decomposition_planner.py` | Turns the request into a to-do list | Yes |
| Planner | `planner.py` | Picks the next task and the tool for it | Yes |
| Executor + MCP client | `executor.py`, `mcp_client.py` | Calls the tool on the server | No |
| Tools server | `server.py` | Does the real work (6 tools) | No |
| State | `state.py` | The notebook that holds everything for one run | No |
| Memory | `memory.py` | Saves and finds long-term facts in `memory.db` | Embeddings only |
| Answer writer | `answer.py` | Writes the final reply | Yes |
| Memory extractor | `memory_extractor.py` | Decides what is worth remembering | Yes |

The AI only writes text. The code decides what to do with that text.

## Step 0: Start up (`runner.py`)

1. `create_database()` makes the `memories` table in `memory.db` if missing.
2. `connect()` starts `server.py` as an MCP server over stdio.
3. `discover_tools()` lists the 6 tools: `read_File`, `calculate`, `current_time`, `check_even_number`, `roll_dice`, `generate_password`.
4. You type a request. `run_agent_loop()` takes over.

## Step 1: Split the request into tasks (AI)

`decompose_task()` asks the AI for a short, ordered list, one task per line.

- "Read a.txt, calculate 10 plus 20" gives two tasks.
- Greetings, personal facts, memory questions and general questions ("What is Playwright?") return `NONE`, so there are **no tasks**.
- Numbering is stripped and `NONE` is dropped.

Rules the splitter follows (in your current prompt):

- **Text work is not a task.** Summarizing, explaining, rewriting and comparing are left to the final answer. So "What database should I use?" inside a longer request gets no task, and "Read a.txt and summarize" gives one task, the read.
- **Fetch first.** If a job needs a value a tool can give (like the time for an email), that lookup is its own task, placed before the job that uses it.
- **Details stay together.** Recipient, attachment, format and destination stay inside one action's task, not split into extra tasks.
- **Never skip an action** just because no tool may exist. The planner decides later.

`max_steps` = number of tasks + 2. With no tasks it is 5. The extra 2 leave room for a wasted round.

## Step 2: Create the state (notebook)

`create_state()` builds one dictionary:

| Key | Meaning |
|---|---|
| `user_request` | What you typed |
| `tasks` | To-do list, each with a status |
| `current_task` | Task being worked on |
| `current_step` / `max_steps` | Rounds used / allowed |
| `actions` | Tools that were run |
| `observations` | Step, tool and result for each run |
| `results` | Result texts plus notes from the loop |
| `memories` | Older facts found for this request |
| `unsupported_tasks` | Tasks no tool can do |
| `finished` / `final_answer` | Set at the end |

Each task is added with `add_task()` as `pending`.

## Step 3: Recall memories

`search_semantic_memories(request, top_k=3)`:

1. Turns the request into an embedding with `nomic-embed-text` on local Ollama.
2. Compares it with every saved fact using cosine similarity.
3. Keeps the best 3 with a score of 0.20 or more.
4. `add_memory()` copies them into `state["memories"]`.

The threshold of 0.20 is loose for this embedding model, so unrelated facts can come back. That is why the answer step only uses them in limited cases (Step 5).

## Step 4: The loop

The loop runs while `can_continue()` is true: not finished and `current_step < max_steps`. Each round:

### 4a. Is everything done?
`all_tasks_completed()` is true when nothing is `pending`. Completed, failed and unsupported all count as done. An empty task list also counts, so chat-style requests jump straight to Step 5. If true, the planner is skipped.

### 4b. Ask the planner (AI)
The planner sees the notebook and the tool list, and replies in one of three ways:

| Reply | Meaning |
|---|---|
| `TASK: ...` `TOOL: ...` `ARGS: {...}` | Run this tool for this task |
| `UNSUPPORTED: <task>` | No tool can do it |
| `FINISH` | Nothing is pending |

### 4c. If it is TASK / TOOL / ARGS
1. `parse_decision()` reads the three labels. It also copes with single quotes, extra text around the JSON, and TASK and TOOL on one line.
2. If task or tool is missing, `"Invalid planner decision."` is saved and the step is used up.
3. `execute_action()` calls the tool through MCP. If the tool crashes, it returns an error text that says not to retry.
4. The loop saves `add_action`, `record_observation` and `add_result`.
5. If the result starts with `Error`, the task is marked **failed** and a "do not retry" note is added. Otherwise it is marked **completed**.
6. `next_step()` adds 1 to `current_step`.

### 4d. If it is UNSUPPORTED
1. The task is marked `unsupported` and added to `unsupported_tasks`.
2. A note "No tool is available for ..." goes into `results`.
3. No tool runs. `next_step()` adds 1.

### 4e. If it is FINISH
The loop writes the final answer and stops.

## Step 5: Write the final answer (AI)

`format_answer()` sends the notebook to the AI with these rules:

- Answer every part, in order, using real results.
- Mention a failure once, briefly.
- For unsupported tasks, answer from the AI's own knowledge unless an outside action is needed.
- Never claim an action happened unless the results confirm it.
- A result belongs only to the task it was run for. A value that was only a helper (a time looked up for an email) does not mean the email was sent.
- **Memories are passed in only when no tool ran** (`state["actions"]` is empty). That covers chat-style requests, and requests where nothing could be run.
- Memories are background context only. The reply must not read them out.

If the loop ends because the step limit was hit, the code after the loop still calls `format_answer()`.

## Step 6: Remember what matters (AI)

`persist_relevant_memory()` calls `extract_memory(request, answer)`. The AI returns one lasting fact about you, or `NONE`.

Important: in the current code the extractor is given the answer as well as your request, and the only check is that the reply is not exactly `NONE`. In your memory database this has let through file contents, bare values and facts ending in `NONE`. The reliable fix is to give the extractor only your own message and to check the reply in code before saving.

- Saved: preferences, interests, goals, skills, projects.
- Never saved: times, calculations, one-off requests, tool results, passwords, bulky file contents.

A fact is embedded and inserted by `save_semantic_memory()`. A failure here is printed but never crashes the run.

## Step 7: Finish

`runner.py` prints `final_answer` and calls `disconnect()`.

## Example run

Request: `send an email to priya with current time and pdf attachment`

| Step | What happens |
|---|---|
| Split | Task 1: "Get the current time". Task 2: "Send an email to priya with the current time and pdf attachment". `max_steps` = 4 |
| State | 2 pending tasks created |
| Recall | Related memories, if any, are copied in |
| Round 1 | Planner picks `current_time`. Result: the time. Task 1 is **completed** |
| Round 2 | No tool sends email, so `UNSUPPORTED`. Task 2 is **unsupported** |
| Round 3 | Nothing pending, so the planner is skipped |
| Answer | Shows the time, says the email was not sent because it needs an outside action. Memories are left out because a tool ran |
| Remember | One-off request, so `NONE`. Nothing should be saved |

Pass check: the final answer must not say the email was sent. The time is only a helper value for that task.

Second example: `Read missing_notes.txt, calculate 10 plus 20 and send an email to Priya`. The read fails (`Error: ... not exist.`) and is marked **failed**, the calculation gives 30 and is **completed**, and the email is **unsupported**. The answer reports each part once.

## Quick rules to remember

- AI picks and writes. Code runs and records.
- Every round uses exactly one task, so the step limit protects against endless loops.
- A failed task is never retried.
- Unsupported does not mean unanswerable. The AI may still answer from its own knowledge.
- Memory is read at the start and written at the end.
- Text work (summaries, explanations, recommendations) is done by the final answer, not by tasks.
