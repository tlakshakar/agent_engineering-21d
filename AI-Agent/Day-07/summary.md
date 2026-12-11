# Day-by-Day Recap
**Day 1** — Basic Q&A Assistant: You created an AI assistant capable of answering user questions.

**Day 2** — Conversation Memory: You added memory so the assistant could keep track of earlier messages in a conversation.

**Day 3** — Personality / Role: You shaped how it behaves—such as acting like a teacher, interviewer, travel guide, or Python expert.

**Day 4** — Action Tools: You gave it helper functions/tools (like checking time, rolling dice, or generating passwords) to carry out tasks.

**Day 5**— Document Reading: You enabled it to read files, summarize them, explain content, and answer questions from them.

**Day 6** — RAG System: You built a Retrieval-Augmented Generation setup so it could pull relevant knowledge before answering.

## The Big Shift: AI Assistant vs. AI Agent

Even with *memory, personality, tools, file reading, and RAG* in place, **your code is still the brain** **choosing what happens next**—using hardcoded rules like `if "time" in question: or if "password" in question:` to trigger tools or retrieval. That makes it a reactive AI Assistant, not yet a true AI Agent.   
- **AI Assistant (Reactive)**: Follows fixed instructions, uses tools only when told by your code, runs predefined workflows, and responds to prompts.
- **AI Agent (Goal-Oriented)**: Makes decisions on its own, picks which tools to call by itself, and plans workflows dynamically to reach a goal.

## We'll build **Decision-Making** AI Agent
```
User
↓
Planner AI            -->   # LLM [RolE] - Decide what to do
↓
Choose Tool           -->   # Pick the right tool for what the user asked and return it
↓
Python Executes Tool  -->   # Python Code
↓
Tool Result
↓
Assistant AI          -->   # LLM [Role] - Explain the result
↓
Final Response
```

For example, Our simple planner can do this:
```
User
↓
Ollama/LLM Planner
↓
"Use current_time"
↓
Python function
↓
current_time()
↓
Result
↓
Assistant AI          -->   # LLM [Role] - Explain the result
↓
Final Response
```

# Problem

Adding a new tool right now means manually importing it and adding another if tool == "..." branch to call it. That works fine for just a few tools (like clock, calculator, password generator, and file reader), but breaks down as the number of tools grows to hundreds or thousands.

## Why Adding Hundreds or Thousands of Tools Becomes a Problem

- **Massive manual wiring:** You can't realistically write custom import and if/elif integration code yourself for 100, 500, or 5,000 tools.
- **Third-party / external tools:** In real setups, different developers build different capabilities (such as weather, stock market, calendar, or email tools), and you want your agent to use tools built by others.
- **Integration nightmare:** If every AI app has to write bespoke glue code for every single tool or external capability, maintaining it becomes unmanageable.

That's where **MCP (Model Context Protocol)** comes in.

![WhyNeedMCP](/assets/WhyNeedMCP.jpeg)