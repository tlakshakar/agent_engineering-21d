import os
from dotenv import load_dotenv
from openai import OpenAI
from planner import choose_tool
from tools import (generate_password, get_current_time, read_text_file, roll_dice, calculator, extract_filename)

# These are required to contact o Ollama LLM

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
    
    # Choose tool
    tool = choose_tool(user_input)
    
    if tool == "get_current_time":

        result = get_current_time()

    elif tool == "roll_dice":

        result = roll_dice()

    elif tool == "generate_password":

        result = generate_password()
    
    elif tool == "read_file":
        
        question = user_input.strip()       # Summarize meeting_notes.txt in 3 bullet points
        
        # Pass the requested filename (or extract it from user_input)
        
        filename = extract_filename(question)
        file_content = read_text_file(filename)
        
        # Ask LLM to pull data from relevant file
        prompt=f"""
                    You are given a document.
                    
                    Answer the user's question using only the information present in the document.
                    
                    If the answer is not available, say: 
                    'I couldn't find that information in the document.'

                    Document: {file_content}

                    Question: {question}
                """
       
        resp=client.chat.completions.create(
            model=(str)(os.getenv("MODEL")),
            messages=[
                {
                    "role":"system",
                    "content":prompt
                },
            ]
        )
        
        if resp.choices[0].message.content is not None:
            result = resp.choices[0].message.content.strip()
        else:
            result = f"Error: Unexpected format '{resp.choices[0].message.content}'."
        
        
    elif tool == "calculator":
        
        # What is 10  minus 20
        # What is 10 divide by 20000000
        
        # Ask LLM to extract numbers and operation to perform using calculator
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