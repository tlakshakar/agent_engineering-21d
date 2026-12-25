# ================================================================================
# FILE NAME: decomposer.py (Task Decomposer)
#
# PURPOSE:
# --------
# This module implements the Task Decomposition component of the AI Agent.
#
# Instead of picking only a single next tool call at a time, it analyzes a
# user's larger request and breaks it down into smaller, ordered sub-tasks
# that can be executed sequentially or independently.
#
# RESPONSIBILITY:
# ---------------
# - Accepts a user request string.
# - Prompts an LLM to split the request into concise, unnumbered sub-tasks
#   in execution order.
# - Parses the line-by-line LLM output into a clean Python list of task strings.
#
# This module does NOT execute tools, maintain agent state, or decide which
# specific tool or arguments to call next.
# ================================================================================

import os, re

from dotenv import load_dotenv
from openai import OpenAI
from typing import Any

load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# ==================================================================================
# CHALLENGE:
# 
# MCP server only exposes few tools (current_time, roll_dice, and generate_password, read_file, calculate, etc.,), and decompose_task does not see the available tool list. 
# So when you ask it to "send an email with a PDF attachment or read and summarize a notes.txt file", the LLM breaks down actions that have no matching tool, and prompt tweaks alone cannot make a small local model (qwen3:1.7b) handle that reliably every time.
# To handle any arbitrary user prompt cleanly in a production agent, move the guardrails from prompts into Python:

# Step 1: Pass the available tool names and short descriptions into decompose_task so it knows what capabilities actually exist.

# Step 2: Separate every task into one of three explicit modes in the planner: a valid tool call (for example, getting the current time), a direct LLM task (such as summarizing text or answering general knowledge), or an unsupported action (such as sending an email when no email tool exists).

# Step 3: Validate every tool name in Python before executing it, and track task status as pending, completed, failed, or unsupported. Never mark an unsupported action as completed, and never let the agent claim it sent an email or read a file it could not access.

# Step 4: Before finalizing the answer, check task statuses in Python so the final response clearly separates what was completed from what could not be performed due to missing tools.

# The key takeaway in agent engineering is simple: let the LLM propose tasks and tool choices, but let your Python code validate tools, track real status, and enforce completion rules.
# ==================================================================================
def decompose_task(user_request) -> list[Any]:
    
    # Build the planning prompt instructing the LLM to split the user's request
    # into concise, ordered, unnumbered sub-tasks with no extra commentary

    prompt = f"""
            You are a task decomposer for an AI agent.
            Break the user's request into a minimal, ordered list of atomic tasks.
            

            Rules:
            1. Create only necessary tasks; do not invent extra steps or do not create duplicate tasks or separate internal analysis from stating the result.
            2. One task = ONE single action, lookup, or output requirement.
            3. Make one task for each job. If one task already does something, don't add another task just to do it first.
            4. Put tasks in execution order (prerequisites first, final actions last). 
                A task that needs the result of another task must come after it.
                Keep tasks that belong together next to each other.
            5. Keep each task self-contained and phrased as a short, clear imperative sentence.
            6. Do NOT skip actions just because you aren't sure whether a tool exists—decompose the user's full intent accurately so the planner can evaluate each step individually.
            7. Output ONLY one task per line, with no numbering, bullets, explanations, or extra commentary.
            8. Keep the user's own wording and intent for each task. Do not turn a question into a different question.
            9. Split compound requests into separate tasks only when they combine distinct lookups, calculations, tool actions, or external side effects
            10. Do not create tasks for work the AI can do on its own from information it already has or will get
                from a tool (summarizing, explaining, rewriting, comparing). The final answer does that.
            11. When a job needs a piece of information that a tool can supply, make fetching that information
                its own task, placed before the job that uses it.
                Details that belong to one action (recipient, attachment, format, destination) stay in that action's
                task. Do not split them into separate tasks.
            
            CRITICAL RULE:

            Return NO tasks (or "NONE") if the user request belongs to any of the following categories:
                1. Greetings, Social or casual conversation (e.g., "hi", "hello", "how are you?")
                2. Introductions or personal details (e.g., "my name is Pankaj", "I live in Delhi")
                3. Memory questions about past interactions (e.g., "what is my name?", "what did we discuss earlier?")
                4. General knowledge/Q&A questions that can be answered directly without tools (e.g., "what is Machine Learning?", "explain gravity")

            User Request:

            {user_request}
        """

    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=[
            {
                "role": "system",
                "content": "You are an AI task planner."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    result = (str)(response.choices[0].message.content).strip()
    
    print("\nDecomposed Tasks:")
    print("-"*17)
    print(result)

    tasks = []

    for line in result.splitlines():

        # Add regular expression so numbered lines like `1. Read meeting_notes.txt` are cleaned before being added to tasks
        line = re.sub(r"^\d+[\).\s-]+", "", line.strip()).strip()

        if line and line.upper() != "NONE":
            tasks.append(line)

    return tasks