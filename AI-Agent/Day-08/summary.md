Our AI Agent will perform 6 steps:

1. Connect to MCP server
2. Discover all available tools
3. Give the tool descriptions to Ollama -> Planner return a desired tool name from list of all available tools as per user's request
4. Let Ollama choose the best tool ------> Planner return a desired tool name from list of all available tools as per user's request
5. Execute the selected tool
6. Generate a natural language response

## The Big Idea

Imagine you have a helpful assistant, and you give it a box of everyday tools—like a clock, a dice roller, and a password maker. Having tools is great, but the assistant is only truly helpful when it knows **which tool to grab** for a user's request and **how to talk to that tool** without you having to write custom wiring code for every single one.   

Normally, if we add new tools over time, we have to keep writing `if / else` rules in our code for each tool. That works for 2 or 3 tools, but becomes a tangled mess as you add dozens, hundreds, or thousands.

**What we are trying to achieve here is two things:**

- **Let the AI choose the right tool on its own** instead of hardcoding `if / else` rules for every question.   
- **Use a shared rulebook ("common language")** so a helper program can discover tools automatically and ask another program to run them—even when new tools are added later.

## How Your 3-Code Files Work Together

In simple words, imagine:
- MCP Server (server.py): A place where tools are available.
- MCP Client: A program that wants to use those tools.
- connect(): Establishes communication.
- discover_tools(): Finds out which tools are available.
- execute_tool(): Executes a selected tool.
- disconnect(): Closes the connection.

- `server.py` **(Tool Box)**: Holds the actual functions/logic that do real work—telling the current date and time, rolling a six-sided dice, and making a random password. It waits for requests to run one of these tools and sends back the result.
- `mcp_client.py` **(The Messenger)**: Connects to `server.py`, asks "**What tools do you have?**", tells the server which tool to run, and brings the result back. It doesn't think or chat with the user—it just carries messages back and forth cleanly.
- `agent.py` **(The Coordinator)**: Runs the main conversation. It takes what you type, asks your local AI model (Ollama) to pick the best tool, tells the messenger to run it, and then asks the AI model to turn the raw answer into a normal, friendly sentence.

## What Happens Step by Step

Suppose you run agent.py and type: "**What is the current time?**"   
1. **Opening the line:** `agent.py` asks `mcp_client.py` to connect to `server.py`. A connection starts in the background so they can talk.   
2. **Checking what's available**: The messenger asks `server.py` for its list of tools. `server.py` replies with `current_time`, `roll_dice`, and `generate_password`, along with what each one does.   
3. **You ask your question:** The program pauses and waits for you to type something—like **"What is the current time?"**   
4. **First AI check — Picking the tool (`planner`)**: `agent.py` hands your question and the list of available tools to your local AI model. Notice that right here, the AI is not answering you yet. Its only job is to match your question to the right tool name and reply with just that name (`current_time`).   
5. **Running the tool**: `agent.py` passes `current_time` to `mcp_client.py`, which tells `server.py` to run that tool. `server.py` checks the clock on your computer and gets a timestamp like `11-12-2026 11:23:00`.   
6. **Second AI check** — **Writing a natural reply (`generate_response`)**: `server.py` sends that raw timestamp back through the messenger to `agent.py`. Then `agent.py` asks the AI model again—this time to turn "`11-12-2026 11:23:00`" into a smooth, natural answer for you (without talking about tools or behind-the-scenes steps), like: "`The current time is 11-12-2026 11:23:00.`"   
7. **Closing the line:** Once your answer is shown, `agent.py` tells the messenger to disconnect cleanly and close the server connection.
