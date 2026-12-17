# The overall purpose of this Python code is to understand how an Embedding Model converts text into numerical vectors and 
# how Cosine Similarity compares those vectors to identify semantically similar sentences.
# It is essentially a basic implementation of the Semantic Search foundation used in RAG (Retrieval-Augmented Generation).

# Imagine we have 4 sentences:
# 1. Python is a programming language.
# 2. Python is used for Software Development.
# 3. Python is widely used for Artificial Intelligence, Machine Learning, Data Science.
# 4. MySQL is a DB.
# 
# We want to identify:
# - Which sentences are related to each other?
# - Which sentences have similar meanings?
# - Which sentences are completely different?

# Purpose of this - 
#   How text/user_input question is converted into numerical embeddings, 
#   How embeddings are compared, and 
#   How cosine similarity helps identify how semantically similar two sentences are.

import os
from openai import OpenAI
from dotenv import load_dotenv
from cosine_similarity import cosine_similarity

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# We are not talking to AI model, instead, we are talking to embedding model
response1 = client.embeddings.create(
    model="nomic-embed-text",        # Converts each sentence into a numerical vector.
    input="Python is a programming language"
)

response2 = client.embeddings.create(
    model="nomic-embed-text",        # Converts each sentence into a numerical vector.
    input="Python is used for Sofftware Development"
)

response3 = client.embeddings.create(
    model="nomic-embed-text",        # Converts each sentence into a numerical vector.
    input="Python is widely used for Artificial Intelligence, Machine Learning, Data Science,"
)

response4 = client.embeddings.create(
    model="nomic-embed-text",        # Converts each sentence into a numerical vector.
    input="MySQL is a DB"
)

print("-"*80)

# #######################################################

# The input text ("Python is a programming language") will be converted to list of numbers called VECTOR and stored in embedding variable
embedding1=response1.data[0].embedding

# print(embedding1)     # List of numbers (VECTOR)
print(type(embedding1)) # List - The embedding is stored as a Python List
print(len(embedding1))  # Length of List
print("-"*80)

# #######################################################

# The input text ("Python is used for Sofftware Development") will be converted to list of numbers called VECTOR and stored in embedding variable
embedding2=response2.data[0].embedding

# print(embedding2)     # List of numbers (VECTOR)
print(type(embedding2)) # List - The embedding is stored as a Python List
print(len(embedding2))  # Length of List
print("-"*80)

# ########################################################

# The input text ("Python is widely used for Artificial Intelligence, Machine Learning, Data Science,") will be converted to list of numbers called VECTOR and stored in embedding variable
embedding3=response3.data[0].embedding

# print(embedding3)     # List of numbers (VECTOR)
print(type(embedding3)) # List - The embedding is stored as a Python List
print(len(embedding3))  # Length of List
print("-"*80)
# ########################################################

# The input text ("MySQL is a DB") will be converted to list of numbers called VECTOR and stored in embedding variable
embedding4=response4.data[0].embedding

# print(embedding4)     # List of numbers (VECTOR)
print(type(embedding4)) # List - The embedding is stored as a Python List
print(len(embedding4))  # Length of List
print("-"*80)
# ########################################################

lists = {
    "embedding1": embedding1,
    "embedding2": embedding2,
    "embedding3": embedding3,
    "embedding4": embedding4
}

reference_list = lists["embedding1"]  # embedding1

# Comparing multiple lists stored inside a dictionary to check whether they contain exactly the same elements as a reference list
# lists[1:]  # [embedding2, embedding3, embedding4]
# start=2 => This tells enumerate() to start numbering from 2 instead of 0 means start counting from 2
# list(lists.items()) => This means we are converting dictionary to list
for index, (name, lst) in enumerate(list(lists.items())[1:], start=2):
    if lst != reference_list:
        print(f"{name} (List {index}) is different from embedding1")
    else:
        print(f"{name} (List {index}) is identical to embedding1")


score1 = cosine_similarity(embedding1, embedding2)
print(f"score: {score1}")
score2 = cosine_similarity(embedding4, embedding3)
print(f"score: {score2}")



# Once similarity search finds the best match (like machine_learning.txt), 
# you grab its text (context), put it into a prompt alongside the user's question, and 
# tell the AI to answer only from that context instead of dumping your whole knowledge base into the prompt.

# Right now, this basic setup only pulls one full document, embeds whole files (slow for 200-page docs), and 
# recomputes embeddings every time the script runs.

# It still has LIMITATIONS:
    # Only retrieves a single document: It returns just one matching document, even when the answer is split across multiple files.
    # Embeds whole documents at once: It converts entire files into vectors, which doesn't scale well for long materials like a 200-page document.
    # Recomputes embeddings every run: It rebuilds embeddings each time the program starts instead of saving or caching them.
    # Returns full documents instead of specific sections: It hands over entire documents rather than pulling only the relevant paragraphs or passages.
    

def create_embedding(content):
    embedding = client.embeddings.create(
            model="nomic-embed-text",
            input=content
        ).data[0].embedding
    return embedding