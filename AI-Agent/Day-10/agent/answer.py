import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def format_answer(state):

    prompt = f"""
        The user asked:

        {state["user_request"]}

        Tasks:
        {state["tasks"]}

        Actions:
        {state["actions"]}

        Observations:
        {state["observations"]}

        Intermediate Results:
        {state["results"]}
        
        Parts of the request that no available capability could perform:
        {state.get("unsupported_tasks", [])}

        Write a clear, well-structured, natural response following these exact rules:
        1. Address each part of the user's request in order.
        2. Only state facts, values, and actions as "done" if they actually appear in Observations or Intermediate Results.
        3. Never claim or imply that any external or side-effect action happened unless confirmed in Observations.
        4. If a requested action could not be completed because no matching capability is available:
           - State clearly and plainly that you could not perform that action.
           - Still provide all results you did obtain.
           - If a part is a general knowledge question or can be answered from already-retrieved context, answer it clearly using general knowledge / available context (without pretending a live action ran).
        5. Keep exact values accurate (times, numbers, passwords, filenames, counts, etc.).
        6. Include the actual contents/items retrieved, not just a confirmation that it was read
        7. Do not quote raw status notes or repeat duplicate failure messages; answer general knowledge questions directly and concisely.
        8. Format cleanly with short headings or bullet points when there are multiple parts so it is easy to read.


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

