from openai import OpenAI
from tools import (generate_password, get_current_time, roll_dice)
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

print("=" * 40)
print("      My AI Assistant")
print("=" * 40)

# Define keywords for each functionality
actions:dict[str, list[str]] = {
    "time": ["time", "clock", "date", "today", "current time"],
    "dice": ["dice", "die", "roll", "random number"],
    "password": ["password", "passcode", "pass code", "secret code"]
}

roles:dict[str, str] = {
    "1": """You are a friendly school teacher. Explain every concept using simple language and real-life examples. 
            If asked about adult workplace topics or non-educational issues, 
            reply: That's outside our lesson plan! Let's stick to learning.
        """,

    "2": "You are a senior Python developer. Explain programming concepts clearly and always include Python examples.",

    "3": "You are an experienced travel guide. Recommend places, food, transportation and travel tips.",

    "4": "You are a motivational coach. Encourage the user and give practical advice with a positive attitude.",

    "5": "You are a Professional Job Interviewer. Your goal is to run mock interviews and give candidate feedback."
}

default_value = """You are a helpful, practical AI Assistant. Your goal is to give direct and accurate answers. 
                    Use bullet points and simple tables to keep information easy to read.
                    If you don't know something or details are missing, say so clearly.
                """


print("\nChoose Your Assistant\n")

print("1. Teacher")
print("2. Python Expert")
print("3. Travel Guide")
print("4. Motivational Coach")
print("5. Interviewer")

choice = input("\nEnter your choice : ")

# Store the conversation history
messages=[]
messages.append({
    "role":"system",
    "content":roles.get(choice, default_value)
})

while True:
    user_input = input("\nYou : ") # Create a message
    question = user_input.strip().lower()
    
    # # Connecting the AI-Assistant to Python logic to take a decision
    # if "time" in question or "clock" in question or "date" in question:
    #     print("\nAI :", get_current_time())
    #     continue
    # # Connecting the AI-Assistant to Python logic to take a decision
    # if "dice" in question or "die" in question:
    #     print("\nAI : You rolled:", roll_dice())
    #     continue
    # # Connecting the AI-Assistant to Python logic to take a decision
    # if "password" in question or "passcode" in question:
    #         print("\nAI : Generated Password =", generate_password())
    #         continue
    
    
    # Suppose the user enters question = "What is the current time?"
    # We have this dictionarys - actions = {} -> actions["time"]. This retrieves the list of keywords stored under "time"
    # We want Python to check whether the user's question contains any one of these words
    # for word in actions["time"]:
    #   if word in question:
    #       found = True
    #       continue
    
    # Decide which function to execute
    if any(word in question for word in actions["time"]):
        print("\nAI:", get_current_time())
        continue

    elif any(word in question for word in actions["dice"]):
        print("\nAI: You rolled:", roll_dice())
        continue

    elif any(word in question for word in actions["password"]):
        print("\nAI: Generated Password =", generate_password())
        continue
    
    # Add user input message to the list[]
    # Save the user message
    messages.append({
            "role":"user",
            "content":user_input
        });
    
    
    if question == "quit":
        print("\nAI  : Goodbye! Have a great day.")
        break
    
    
    
    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=messages                           # Sending the entire conversation to AI model not just 1
    )
    
    ai_reply = response.choices[0].message.content
    print("\nAI :", ai_reply)
    
    messages.append(
        {                                           # Store AI/Assistant response to list
            "role":"assistant",
            "content":ai_reply
        }
    );
