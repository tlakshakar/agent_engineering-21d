# <span style="color: #2563eb;">Day 03: System Prompts & Shaping AI Behavior</span>

On **Day 03**, we were introduced to the **system prompt**—a set of foundational instructions that shapes how an AI assistant behaves across a conversation.

Update AI Assistant with:
- <span style="color: #2563eb;">**Multiple Personalities**</span>
- <span style="color: #2563eb;">**Configurable Memory**</span>

## <span style="color: #0d9488;">1. System Prompt vs. User Messages</span>
Unlike **user messages**, which ask a specific question or request in a given moment, a **system prompt** defines the AI's broader **role**, **tone**, **audience**, and **behavioral boundaries**.

* **Role & Persona:** Shapes whether the AI acts like a teacher, travel expert, or coach.
* **Communication Style:** Guides how the AI structures answers, uses tone, or matches the reader's level.
* **Boundaries:** Clarifies what the AI should focus on and what it should avoid.

> [!TIP]
> **Mental Model:** Think of a system prompt like a **job description** or an **actor stepping into a role** before the scene begins—it sets the expectations before any user questions arrive.

## <span style="color: #d97706;">2. One Model, Many Roles</span>
Because the underlying model stays the same, **changing the system prompt lets the exact same AI model perform many different roles** without retraining or switching models:

* **<span style="color: #0d9488;">Teacher:</span>** Explains concepts simply using real-world analogies, steps, and quick comprehension checks.
* **<span style="color: #d97706;">Motivational Coach:</span>** Encourages a growth mindset, actionable steps, and accountability with an energetic tone.
* **<span style="color: #2563eb;">Python Expert:</span>** Writes clean, idiomatic Python with type hints, edge-case handling, and practical architecture advice.
* **<span style="color: #7c3aed;">Travel Guide:</span>** Gives realistic itineraries, local spots, budget tips, and practical travel guidance.

## <span style="color: #7c3aed;">3. What Are We Trying to Achieve?</span>
The goal is to design an AI assistant's behavior **intentionally** rather than leaving its style to chance. A clear system prompt helps make responses more **consistent**, **reliable**, and **tailored** to a specific task or audience by defining:

1. **Who** the AI should act as
2. **How** it should respond
3. **What** it should focus on (and avoid)

> [!NOTE]
> **Key Takeaway:** Pairing a strong system prompt with conversation history (from Day 02) lets your assistant keep both its assigned persona/rules and the ongoing chat context across turns.


## <span style="color: #0d9488;">**AI-Assistant can behave like different experts**</span>