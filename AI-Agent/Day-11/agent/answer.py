import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def format_answer(state):
    
    # Memories are background for chat-style requests only (no tasks)
    memories = state["memories"] if not state["actions"] else []

    prompt = f"""
        The user asked:
        {state["user_request"]}

        Background memories (use only if directly needed for this request):
        {memories}

        Tasks:
        {state["tasks"]}

        Actions:
        {state["actions"]}

        Observations:
        {state["observations"]}

        Intermediate Results:
        {state["results"]}
        
        Parts of the request that had no matching tool:
        {state.get("unsupported_tasks", [])}

        Write a clear answer to the user's request, following these rules:
        1. Answer every part of the request, in order.
        2. Use the results for facts about what was done or retrieved, and show the actual content retrieved.
        3. If a task failed, say so briefly and why. Mention it once only.
        4. If part of the request has no matching tool, do it yourself using the information you have.
            Do not mention that a tool was missing. Say it could not be done only if it needs an outside action.
        5. Never claim an action happened unless the results confirm it.
        6. If the user asks what to choose, recommend one clearly and give the reason.
        7. Keep exact values accurate and the answer concise. Use short headings or bullets only
           when there are several parts.
        8. Do not mention internal details such as tasks, status, tools or steps.
        9. Use a background fact only if the user's message needs it. Never mention that you have stored facts.
        10. A result belongs only to the part it was run for. A value that was only a helper for
            another part (for example a time looked up for an email) does not mean that other part was done.


        Do not mention:
        - planner
        - agent loop
        - MCP
        - internal state
        - tools
        - observations
        - internal reasoning
        """

    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    content = response.choices[0].message.content
    return content.strip() if content else ""

