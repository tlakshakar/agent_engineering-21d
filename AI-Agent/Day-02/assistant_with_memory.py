from openai import OpenAI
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

# Store the conversation history
messages = []

while True:
    user_input = input("\nYou : ") # Create a message
    
    # Add user input message to the list[]
    # Save the user message
    messages.append({
            "role":"user",
            "content":user_input
        });
    
    if user_input.strip().lower() == "quit":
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
    
    #   Just for DEBUGGING
    # print("\n---------- Conversation History ----------")
    # for message in messages:
    #     print(f"{message.get("role").title()}: {message.get("content")}")          # Getting the data from dictionaries
    # print("------------------------------------------")
    
# This program also has limitations as we cannot store all messages to list[] otherwise the application becomes slow and unresponsive
# This problem will be solved using:
#   1. Conversation Summarization
#   2. Sliding Windows
#   3. Vector Memory
#   4. Long-term memory
#   5. Knowledge Retrieval