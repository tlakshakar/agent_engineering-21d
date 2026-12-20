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
            1. Pick ONE pending task. Copy its wording EXACTLY from Pending Tasks.
            2. If a tool can do it, reply:
                TASK:<exact pending task>
                TOOL:<exact tool name>
                ARGS:<valid JSON object with double quotes, or omit>
               Use a tool only if it performs the action the task asks for. A tool that merely
               accepts the same input as the task (for example the same name or value) is not enough.
            3. If no tool can do it, reply:
                UNSUPPORTED: <exact pending task>
                Use the exact prefix "UNSUPPORTED:" (no underscores, no extra spaces).
                
            4. A failure on one task does not affect other tasks. Judge each task on its own.
            5. If there are no pending tasks, return ONLY the word:FINISH
            6. No explanations or extra text.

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