# Read/load all documents
# Create document embeddings

import os
from openai import OpenAI
from cosine_similarity import cosine_similarity
from retriever import load_document
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def create_embedding(content):
    embedding = client.embeddings.create(
            model="nomic-embed-text",
            input=content
        ).data[0].embedding
    return embedding

# ### DOCUMENT EMBEDDINGS ############################################################################################

# Read/load all documents and get dictionary of document having filename as key and file content as value
documents = load_document()
                            # {
                                #   "python.txt": "...",
                                #   "mysql.txt": "...",
                                #   "weather.txt": "..."
                                # 
                            # }


# print("Loaded docs:", len(documents), list(documents.keys()))

# Create document embeddings as a dictionary
document_embeddings={}
for filename, filecontent in documents.items():
    document_embeddings[filename] = create_embedding(filecontent) # {
                                                                    #   "python.txt": "[]",
                                                                    #   "mysql.txt": "[]",
                                                                    #   "weather.txt": "[]"
                                                                    #   "meeting_notes.txt": "[]"
                                                                  # }
# print("Embedded files:", (document_embeddings))
# print("Embedded files:", list(document_embeddings.keys()))

# ####################################################################################################################

print("=" * 40)
print("      My AI Assistant")
print("=" * 40)


while True:    

    user_input = input("\nYou: ").strip().lower()
    
    if user_input == 'quit' or user_input == 'exit' or user_input == 'bye':
        print("\nAI : Goodbye! Have a great day.")
        break;

    # ### USER INPUT EMBEDDINGS ####################
    
    # create user_input embedding
    question_embedding = create_embedding(user_input)
    
    # ###############################################
    
    best_score = -1
    best_document = None
    
    for filename, doc_embedding in document_embeddings.items():
        score = cosine_similarity(question_embedding, doc_embedding)
        if score > best_score:
            best_score = score
            best_document = filename
    
    # Which document is matching with user query
    print(f"Best Matched Document : {best_document}")
    
    # Load the content of the best matched document and its content into a variable called context.
    context = documents.get(best_document)
    
    # print(f"Document Content : {context}")
    
    prompt = f"""
                You are a precise assistant. Answer the question using only the following information. 
                                
                Context: {context}
                Question: {user_input}
            """

    # print(prompt)

    # Send the prompt to AI 
    response = client.chat.completions.create(
        model=(str)(os.getenv("MODEL")),
        messages=[
            {
                "role":"user",
                "content":prompt  
            }
        ]
    ).choices[0].message.content
    
    print(f"\nAI: {response}")
    
# ##################################################

# ========================================
#       My AI Assistant
# ========================================

# You: What is today's forecast?
# Best Matched Document : weather.txt

# AI: Today's forecast in Pune, Maharashtra, India on Friday, 25 December 2026, is **Very warm with sunshine and areas of high clouds**. The maximum temperature (High) is **32°C**, while the minimum (Low) is **16°C**. The weather is sunny throughout the day, with temperatures gradually increasing from 22°C at 10:00 AM to 32°C by 4:00 PM. A **1% chance of precipitation during the day** and **3% at night** is noted.

# You: bye

# AI : Goodbye! Have a great day.
# (.venv) PS C:\Tanuj\AI Agent Engineering\AI-Agent\Day-06>