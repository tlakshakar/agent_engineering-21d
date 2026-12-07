from openai import OpenAI           # Imports Library that allows Python to communicate with an AI model
from dotenv import load_dotenv      # This allows Python to read values from .env file
import os                           # Python OS packages

# Load configuration from the .env file
load_dotenv()

# OpenAI Python client to communicate with ollama. Ollama provides an OpenAI-compatible API interface.
# Python program → OpenAI client library → Ollama local API → Qwen model
# 
# Ollama → runs the model locally
# Qwen3:4b → actual AI model
# OpenAI Python client → communicates with Ollama

# Create a client that communicates with Ollama
client = OpenAI (
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# This will create connection to AI model. now Python knows where to send request (user's questions)
# Send question to AI model and storing the response into a variable called response
response = client.chat.completions.create(  # chat.completions - specific chat screen where you send and receive messages
    model=(str)(os.getenv("MODEL")),        # Name of MODEL
    messages=[                              # This tells to AI model that "What is Artifical Intelligence" is coming from person whose role is user
        {
            "role":"user",
            "content":"Explain AI to a 5 year old boy"
        }
    ]
)

# Display the response
print("\nAI :", response.choices[0].message.content)

# Note: Each API call is independent. To send a new prompt, update the "content" field (e.g., "Who is the first Prime Minister of India?").
# The user must manually enter new text on every turn.