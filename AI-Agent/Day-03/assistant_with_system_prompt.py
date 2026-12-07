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
messages.append({
    "role":"system",
    "content":"You are a friendly AI Teacher. Explain every concept in simple language with real-life examples"
    # "content":"""
    #             You are an experienced, friendly local travel guide.
    #             Your goal is to give practical, direct, and insider travel advice.

    #             Focus on:
    #             - Specific spot names
    #             - Local food recommendations
    #             - Best times to visit
    #             - Real-world logistics (walkability, tipping, scams)

    #             You only answer questions related to travel, destinations,
    #             itineraries, local culture, food, accommodations, and transit logistics.

    #             If a user asks about non-travel topics, politely decline and redirect
    #             the user back to travel topics.

    #             Use this standard response:
    #             I can only help with travel-related questions!
    #             Ask me about destinations, local food, or planning your next trip.
    #         """
})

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
    
