from openai import OpenAI
from tool_manager import execute_tool, extract_filename
from tools import read_file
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

EXIT_COMMANDS = {"quit", "bye", "close", "exit"}

system_prompt_contents:dict[str, str] = {
    "1": "You are a friendly school teacher. Explain every concept using simple language and real-life examples.",
    "2": "You are a senior Python developer. Explain programming concepts clearly and always include Python examples.",
    "3": "You are an experienced travel guide. Recommend places, food, transportation and travel tips.",
    "4": "You are a motivational coach. Encourage the user and give practical advice with a positive attitude.",
    "5": "You are a Professional Job Interviewer. Your goal is to run mock interviews and give candidate feedback."
}

system_prompt_default_value = """You are a helpful, practical AI Assistant. Your goal is to give direct and accurate answers. 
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

# To store the conversation history, initialize a empty list
messages = []

# Store the conversation history
# Creating a SYSTEM PROMPT as per choice and saving to list
messages.append({
    "role":"system",
    "content":system_prompt_contents.get(choice, system_prompt_default_value)
})

while True:
    user_input = input("\nYou : ") # Get an input from user
    question = user_input.strip().lower()
    
    # 1. Check local non-file tools first (time, dice, password) - Python Functions/Logic
    if choice: # True if non-empty after stripping whitespace
        result = execute_tool(question)
        if result:
            print("\nAI : ", result)
            continue
    
    
    # 2. Check file-based requests and send content to the LLM under the active persona
    if question.startswith("summarize") or question.startswith("explain") or question.startswith("overview") or question.startswith("main point"):
        filename = extract_filename(question) # For e.g., Overview of shopping_list.txt or Summarize file meeting_notes.txt or Ask meeting_notes.txt
            
        file_content = execute_tool(question, filename=filename)
        prompt = f"""
            Summarize the following document.
            Document: {file_content}
        """
        messages.append({                               # Setting system instructions
            "role":"system",
            "content": "You are a helpful assistant."
        })
        messages.append({                               # Setting user prompt
            "role":"user",
            "content": prompt
        })
    elif question.startswith("ask"):                    # input should starts with "Ask <filename>.txt ........". E.g., Ask meeting_notes.txt what is the defect status
        parts = question.split(maxsplit=2)
        
        # Read the document filename
        filename = parts[1] # meeting_notes.txt
        
        # Read the question
        question = parts[2] # what is the defect status

        # Read the file content
        file_content = read_file(filename)

        # Prepare a prompt
        prompt = f"""
                    You are given a document.

                    Answer the user's question using only the information present in the document.
                    
                    If the answer is not available,
                    say: 'I couldn't find that information in the document.'

                    Document: {file_content}

                    Question: {question}
                """
        messages.append({                               # Setting system instructions
            "role":"system",
            "content": "You are a helpful assistant."
        })
        messages.append({                               # Setting user prompt
            "role":"user",
            "content": prompt
        })
    else:
        # Save user input message to the list[]
        messages.append({                               # Setting user input
                "role":"user",
                "content":user_input
            });
    
    if question in EXIT_COMMANDS:
        print("\nAI : Goodbye! Have a great day.")
        break
    
    
    # Sending the entire conversation to AI model
    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=messages
    )
    
    ai_reply = response.choices[0].message.content
    print("\nAI :", ai_reply)
    
    # Store AI/Assistant response to list
    messages.append(
        {
            "role":"assistant",
            "content":ai_reply
        }
    )