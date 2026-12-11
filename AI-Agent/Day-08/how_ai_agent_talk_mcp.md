## The workflow becomes:

`User → AI Agent → Planner → Weather Tool Needed → MCPClient → MCPServer → Weather Tool Execute → Current Weather → MCPClient → AI Agent → FinalAnswer`

**Notice that the user never sees the MCP Client or Server**.

## Step-by-Step
- Client request: The client asks the server, "What tools do you provide?"
- Server response: If the server exposes current_time, roll_dice, and generate_password, it returns their tool definitions and its execution results
- Result stored: The returned tool definitions and results are saved in the tools variable.

**Note - The MCP Client sends the request; the MCP Server actually executes the tool. The end user never sees the MCP Client or Server—they only see their question and the final answer**

![AI_TO_MCP1](/assets/AI_TO_MCP1.png)
![AI_TO_MCP2](/assets/AI_TO_MCP2.png)