from openai import OpenAI
from dotenv import load_dotenv
import os

# These are required to contact o Ollama LLM

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# #############################################

print("=" * 40)
print("      My AI Assistant")
print("=" * 40)

while True:
    user_input = input("\nYou : ")
    
    if user_input.strip().lower() == "quit":
        print("\nAI  : Goodbye! Have a great day.")
        break
    
    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=[{
            "role":"user",
            "content":user_input
        }]
    )
    
    print("\nAI :", response.choices[0].message.content)
    
# Here, AI model receives only the current question. It has no memory of previous messages.
# Keep in mind: Each message is sent independently, so the AI won't remember past turns.
#
# Limitation: The AI model does not retain conversation history between turns
# 
# We need to maintain converstation memory which will be a growing list of messages.
# 
# Every time someone speaks:
# 1. Create a message
# 2. Add it to the list[]
# 3. Never delete previous messages
# 4. Send the complete list to the AI model