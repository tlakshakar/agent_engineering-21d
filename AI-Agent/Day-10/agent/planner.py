import os, json
from typing import Any
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def build_tool_descriptions(tools):

    descriptions = ""
    
    for tool in tools:
        input_schema = getattr(tool, "input_schema", None)
        descriptions += f"""
                        Tool:
                        {tool.name}

                        Description:
                        {tool.description}
                        
                        Input Schema:
                        {input_schema}

                        ----------------------------
                        """

    return descriptions


# Asking AI for the next step (Asks AI what to do Next)
# Output will be:
# TASK: ____
# TOOL: ____
def planner(state, tools) -> str:

    tool_descriptions = build_tool_descriptions(tools)
    # print(f"\nTool Descriptions\n")
    # print(tool_descriptions)

    prompt = f"""
            You are an AI planner.

            Your job is to select the next unfinished task
            and the best tool to complete it.

            User Request:

            {state["user_request"]}

            Tasks:

            {state["tasks"]}

            Pending Tasks:

            {[
                item["task"]
                for item in state["tasks"]
                if item["status"] == "pending"
            ]}

            Completed Actions:

            {state["actions"]}

            Observations:

            {state["observations"]}

            Intermediate Results:

            {state["results"]}

            Available Tools:

            {tool_descriptions}
            
            Unsupported Tasks:

            {state.get("unsupported_tasks", [])}

            
            Rules:
            1. Select only ONE pending task at a time.
            2. Copy the task wording EXACTLY from Pending Tasks. Do not rephrase or invent tasks. Never write labels like "TASK 2" or "TASK 3".
            3. Do not select a task that is already completed or already marked unsupported.
            4. If a pending task CAN be fulfilled by one of the Available Tools, return EXACTLY two or three lines:
            TASK: <exact pending task>
            TOOL: <exact_tool_name>
            ARGS: <JSON object of arguments matching input_schema, or omit if no arguments are needed>
            5. If NO available tool can perform a pending task, do NOT guess or force a tool. Instead, return EXACTLY one line:
            UNSUPPORTED: <exact pending task>
            Use the exact prefix "UNSUPPORTED:" (no underscores, no extra spaces).
            6. Prioritize executable tool tasks first whenever possible, or handle unsupported tasks cleanly without looping on them.
            7. Use previous observations and intermediate results. If a tool action failed, reconsider whether another available tool can do it; if not, mark it UNSUPPORTED.
            8. When there are no actionable pending tasks left to run, return ONLY the word:
            FINISH
            9. Do not include explanations, markdown fences, or extra text.

            Next Decision:
            """

    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=[
            {
                "role": "system",
                "content": "You are an AI planner."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    
    raw_content: Any = response.choices[0].message.content
    
    # Returns:
    # --------
    # TASK: Get current time: 14:30:45
    # TOOL: current_time
    # print("Raw Content:\n",raw_content)   

    return raw_content.strip() if raw_content else ""