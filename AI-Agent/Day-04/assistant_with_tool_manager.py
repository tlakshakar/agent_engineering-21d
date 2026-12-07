from openai import OpenAI
from tool_manager import execute_tool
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
    
    # Select tool (time,passcode,dice roller)
    result = execute_tool(question)
    if result:
        print("\nAI : ", result)
        continue
    
    # Add user input message to the list[]
    # Save the user message
    messages.append({
            "role":"user",
            "content":user_input
        });
    
    
    if question == "quit" or question == "bye":
        print("\nAI : Goodbye! Have a great day.")
        break
    
    
    # Sending the entire conversation to AI model not just 1
    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=messages
    )
    
    ai_reply = response.choices[0].message.content
    print("\nAI :", ai_reply)
    
    messages.append(
        {                                           # Store AI/Assistant response to list
            "role":"assistant",
            "content":ai_reply
        }
    );
