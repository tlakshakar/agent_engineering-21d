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