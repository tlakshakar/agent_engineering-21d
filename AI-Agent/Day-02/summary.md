# <span style="color: #2563eb;">Day 02: Adding Conversation Memory to an AI Assistant</span>

On **Day 02**, we learned how to give our AI assistant **conversation memory** so it remembers earlier messages during a session.

Update AI Assistant by adding memory - <span style="color: #2563eb;">**Conversation Memory**</span>. 

## <span style="color: #0d9488;">1. How Memory Works with a Python `list`</span>
Instead of sending only the latest question each time, we store every message in a Python `list` (`[]`) as the conversation history:

1. Append each `"user"` message to the `messages` list.
2. Send the **entire `messages` list** in the API request so the model has full context.
3. Append the model's `"assistant"` reply back into the same `messages` list before the next turn.

> [!TIP]
> **Why This Works:** Large language models are stateless between API calls. Passing the full `messages` list each turn lets the model read earlier questions and answers and respond with context.

## <span style="color: #7c3aed;">2. Example Conversation Flow</span>
When you ask a follow-up question, the assistant now connects it to what was discussed earlier rather than treating it as a brand-new topic. You can keep chatting until you type <span style="color: #dc2626;">`"quit"`</span>.

> [!NOTE]
> **Things to Watch Out For:** As a chat gets longer, the `messages` list grows bigger—which increases token usage and can slow down responses or hit model context limits if left unbounded.


## <span style="color: #0d9488;">**AI-Assistant can remember previous conversations**</span>