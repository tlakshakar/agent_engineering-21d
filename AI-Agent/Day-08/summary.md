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

Suppose you run `agent.py` and enter the following question:

**"What is the current time?"**
1. **Establishing the connection:**
   `agent.py` asks `mcp_client.py` to connect to `server.py`. The connection is established in the background, allowing the client and server to communicate with each other.
2. **Discovering available tools:**
   `mcp_client.py` requests the list of available tools from `server.py`. The server responds with the available tools, such as `current_time`, `roll_dice`, and `generate_password`, along with their descriptions.
3. **Taking user input:**
   `agent.py` waits for the user to enter a question. In our example, the user enters: **"What is the current time?"**
4. **First AI interaction – Selecting the right tool** (`planner`):
   `agent.py` sends the user's question and the list of available tools to the AI model. At this stage, the AI does not generate the final answer. Its responsibility is to understand the user's request, identify the appropriate tool, and return its name: `current_time`.
5. **Executing the selected tool:**
   `agent.py` passes the selected tool name (`current_time`) to `mcp_client.py`. The MCP client sends a request to `server.py` to execute that tool. The server runs the function, retrieves the current system time, and returns the result, for example: `11-12-2026 11:23:00`.
6. **Second AI interaction – Generating a natural-language response** (`generate_response`):
   The result from `server.py` travels back through `mcp_client.py` to `agent.py`. Now, `agent.py` sends the tool result to the AI model again. This time, the AI's responsibility is to convert the raw result into a clear, natural-language response that the user can easily understand.
   
   For example, instead of displaying only:
   `11-12-2026 11:23:00`
   
   The AI generates:
   **"The current time is 11-12-2026 11:23:00."**
7. **Closing the connection:**
   After displaying the final response, `agent.py` asks `mcp_client.py` to disconnect from `server.py`. The connection is closed cleanly, and the associated resources are released.


# **Day 08**
```
User Input
   |
   v
Planner
   |
   v
1 Action    --> Planner chooses exactly 1 action/tool
   |
   v
Answer
```

# Problem -
Agent is unable to do multi action.