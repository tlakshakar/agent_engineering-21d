# <span style="color: #2563eb;">Day 04: Expanding AI Assistants with Software Tools</span>

On **Day 04**, we learned how to upgrade our AI assistant by connecting it to external **software tools**. While many modern AI frameworks support automatic tool calling, we built the underlying execution logic ourselves using standard Python.

## <span style="color: #0d9488;">1. Direct Rule-Based Tool Execution</span>
In this step, we wrote straightforward Python logic to route user requests:
* *Example:* If the user asks for the current time, our Python code detects the intent and calls a `get_current_time()` function directly. 
* **Key Concept:** The decision to trigger the function is managed by our custom code, paving the way for full model-driven tool selection later.

<span style="color: #0d9488;">*Python code will decide when to call individual function based on user's request. Meaning, if user asks - What is the current time? then this request will not be sent to AI model because at present AI model doesn't have any capability/tool to check current time, instead python code detects the intent and call appropriate function.*</span>

*Later we'll replace manual decision-making with true AI tools selection, where LLM itself chooses the appropriate tool.*

> [!TIP]
> **Why Combine AI & Tools?** Combining the **reasoning ability** of an AI model with the **predictable accuracy** of a software tool transforms a conversational chatbot into a reliable, action-oriented system.

## <span style="color: #d97706;">2. What We Covered Today</span>
* **What tools are:** External scripts, APIs, or functions that perform specific actions.
* **Why AI needs tools:** Models cannot fetch real-time data (e.g., current time, weather) or execute precise logic on their own.
* **When to use tools vs. reasoning:** Use tools for real-time facts, calculations, and external systems; rely on reasoning for language synthesis and context understanding.
* **Writing utility functions:** Creating simple Python functions to handle specific tasks.
* **Connecting functions:** Wiring your Python functions directly into the assistant's execution workflow.

> [!NOTE]
> **Key Takeaway:** AI handles the natural language understanding, while software tools handle exact data and execution.

Today AI-Assistant learnt that:
- Some tasks can be handled by Python Logic/Tools
- Some tasks should be handled by AI model
- The application decide which path to follow


## <span style="color: #0d9488;">**AI-Assistant knows how to use tools using Python logic**</span>