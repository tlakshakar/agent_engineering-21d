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


def decompose_task(user_request) -> list[Any]:
    
    # Build the planning prompt instructing the LLM to split the user's request
    # into concise, ordered, unnumbered sub-tasks with no extra commentary

    prompt = f"""
            You are an AI task planner.

            Break the user's request into smaller tasks.

            Rules:

            1. Create only necessary tasks.
            2. Put tasks in execution order.
            3. Each task should be a short action.
            4. Return one task per line.
            5. Do not number the tasks.
            6. Do not explain anything.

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

        if line:
            tasks.append(line)

    return tasks