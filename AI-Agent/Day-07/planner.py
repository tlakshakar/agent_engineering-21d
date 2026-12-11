# Here we are not asking AI to answer the question.
# We are asking Planner to decide which TOOL I should use for user question/request

import os
from dotenv import load_dotenv
from openai import OpenAI

# These are required to contact o Ollama LLM

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# #############################################

# Take the user request and return the tool name required to answer the user's request
#   User
#   ↓
#   Planner AI            -->   # LLM [RolE]
#   ↓
#   Choose Tool           -->   # Pick the right tool for what the user asked and return it

def choose_tool(user_request):
    planner_prompt=f"""
                        You are an AI planner.

                        Available tools:

                        1. get_current_time
                        Use when the user asks for the current date or time.

                        2. roll_dice
                        Use when the user asks to roll a dice.

                        3. generate_password
                        Use when the user wants a secure password.
                        
                        4. calculator
                        Calculate the result of adding, subtracting, multiplying, or dividing two numbers.
                        
                        5. read_text_file
                        Read file

                        If no tool is required, return None

                        Return ONLY the tool name.

                        User Request:

                        {user_request}
                    """

    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=[{
                    "role":"system",
                    "content":"You are an AI planner."
                },
                {
                    "role":"user",
                    "content":planner_prompt
                }
            ]
    )
    
    if response.choices[0].message.content is not None:
        return response.choices[0].message.content.strip()
    else:
        return None
    

# a = choose_tool("What time is it?")
# b = choose_tool("Generate a password")
# c = choose_tool("Roll a dice")
# d = choose_tool("Explain Python")

# print(a)    # get_current_time
# print(b)    # generate_password
# print(c)    # roll_dice
# print(d)    # None