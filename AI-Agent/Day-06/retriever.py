# Keyword-Based Retrieval System => Searches for exact words or phrases in documents.
# 
# This is one of the simplest ways to retrieve information from a Knowledge Base before learning Semantic Search and RAG.
# 
# Purpose of this file is to just finding the relevant document.
# Your overall flow is (`Question → Search → Best Document`)—**search exact words**.
# This is not RAG. This is just a RETRIEVAL Part (Part-1).
# 
#   QUESTION
#       |
#   KEYWORD SEARCH
#       |
#   FIRST MATCH 
# 

from pathlib import Path

# Load all files into dictionary with key as filename and value as file content
def load_document(folder_name="KNOWLEDGE"):
    documents = {}    # Get an empty dictionary where each key will be a file_name and it's value should be file data
    
    # folder = Path("Day-06/KNOWLEDGE")  # Get the folder name
    
    # __file__ means this current Python file (retriever.py).
    # .resolve() turns its path into the full, exact path on your computer (like C:\Tanuj\AI Agent Engineering\AI-Agent\Day-06\retriever.py).
    # .parent steps up one level to get the folder containing this script (C:\Tanuj\AI Agent Engineering\AI-Agent\Day-06).
    base_dir = Path(__file__).resolve().parent
    folder = base_dir / folder_name
    
    for x in folder.glob("*.txt"):
        with open(x, "r", encoding="utf-8") as file:
            documents[x.name] = file.read()
    
    return documents # Example:
                                # {
                                #   "python.txt": "...",
                                #   "mysql.txt": "...",
                                #   "weather.txt": "..."
                                # }
                                
# value=load_document()
# for key,value in value.items():
#     print("-"*40)
#     print(f"{key} - {value}")




# The purpose of this retrieve() method is to search for relevant information from the available documents based on the user's question and return the matching document.
# Checks exact text matching. Cannot understand similar sentences.
# No embeddings. No vector database.
# 
# question = "programming"                      # Works
def retrieve(question):
    documents = load_document()         # Load all files
    
    for filename, content in documents.items():
        if question in content or question in filename:
            return filename, content    # Return filename and content
    return None, None




# keyword = "defect status"                    # Works - meeting_notes.txt and its content
# keyword = "Python"                           # Works - python.txt and its content
# keyword = "database"                         # Works - mysql.txt and its content
# keyword = "programming"                      # Works - python.txt and its content
# keyword = "wind"                             # Works - weather.txt and its content
# keyword = "data"                             # Works - machine_learning.txt and its content
# keyword = "Artificial"                       # Works - machine_learning.txt and its content
# keyword = "coding"                           # Won't Work

# key,value=retrieve(keyword)
# status = None
# if key is not None:
#     print(key)
# if value is not None:
#     print(value)
# if key is None or value is None:
#     status = f"{keyword} Not exist"
#     print(status)



# But the above code has a problem. If 2 documents mention databases then the code will pick first match. It doesn't know which one is better.
# This retriever program currently matches the word (word matching) and retrieve the document details. It doesn't go by meaning instead is goes by word-matching.
# We should search content by meaning not by word.