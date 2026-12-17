import os
from dotenv import load_dotenv
from openai import OpenAI
from planner import choose_tool
from tools import (generate_password, get_current_time, read_text_file, roll_dice, calculator)

# These are required to contact to Ollama LLM

# We'll give the AI:
#   1. The user's request.
#   2. A list of available tools.
#   3. A single instruction.

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# #############################################

EXIT_COMMANDS = ["quit","exit","bye","close"]

print("=" * 40)
print("      My AI Assistant")
print("=" * 40)

while True:
    user_input = input("\nYou : ")
    
    if user_input.strip().lower() in EXIT_COMMANDS:
        print("\nAI : Goodbye! Have a great day.")
        break
    
    
    # User
    #   ↓
    # Planner AI            -->   # LLM [RolE] - Decide what to do
    #   ↓
    # Choose Tool           -->   # Pick the right tool for what the user asked and return it
    #   ↓
    # Python Executes Tool  -->   # Python Code
    #   ↓
    # Tool Result
    #   ↓
    # Assistant AI          -->   # LLM [Role] - Explain the result
    #   ↓
    # Final Response
    
    
    # Call Planner - Take the user request and return the tool name required to answer the user's request
    tool = choose_tool(user_input)
    print(f"\tPlanner gave me {tool} as a tool name")
    print(f"\tRunning tool - {tool}")
    
    if tool == "get_current_time":
        
        # User Input: Tell me the current time
        # User Input: What time is it right now?
        
        result = get_current_time()

    elif tool == "roll_dice":
        
        # User Input: Generate a random dice number
        # User Input: Roll a dice for me

        result = roll_dice()

    elif tool == "generate_password":
        
        # User Input: Generate a strong password for me.
        # User Input: Create a random 6-character password

        result = generate_password()
    
    elif tool == "read_text_file":
        
        # User Input: Summarize meeting_notes.txt in 3 bullet points
        # User Input: Read requirements.txt and explain the key points.
        
        result = read_text_file(user_input.strip())        
        
    elif tool == "calculator":
        
        # User Input: What is 10  minus 20
        # User Input: What is 10 divide by 20000000
        # User Input: Calculate 25 multiplied by 4.
        # User Input: What is 500 plus 250?
                
        # Ask LLM to extract numbers and operation needed for tool => calculator
        resp=client.chat.completions.create(
            model=(str)(os.getenv("MODEL")),
            messages=[
                {
                    "role":"system",
                    "content":f"""
                                    Extract two numbers and the operation from user's request.
                                    Reply ONLY in this exact format with no extra text, spaces, markdown:
                                    number1|number2|operation

                                    Allowed operations: add, subtract, multiply, divide

                                    Request: {user_input}
                                """
                }
            ]
        )
        
        if resp.choices[0].message.content is not None:
            raw = resp.choices[0].message.content.strip()
            parts = list(raw.split("|")) # Convert array to List
            result = calculator(float(parts[0]), float(parts[1]), parts[2])
        else:
            result = f"Error: Unexpected format '{resp.choices[0].message.content}'."

    else:

        result = None
    
    # print("-"*80)
    # print("Result: ", result)
    # print("-"*80)
    
    # Create a prompt to AI
    prompt = f"""
                The user asked:
                {user_input}
                The tool returned:
                {result}
                Answer the user naturally. Don't add anything from your side in the answer. if tool is none, then answer it from LLM model.
            """
    
    
    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=[{
            "role":"user",
            "content":prompt
        }]
    )
    
    print("\nAI :", response.choices[0].message.content)