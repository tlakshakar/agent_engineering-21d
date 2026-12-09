# Purpose of this file is to just finding the relevant document.
# Your overall flow is (`Question → Search → Best Document`)—**search exact words**.
# This is not RAG. This is just a RETRIEVAL Part.

from pathlib import Path

# Load all files into dictionary with key as filename and value as file content
def load_document():
    documents = {}                     # Get an empty dictionary where each key will be a file_name and it's value should be file data
    
    folder = Path("Day-06/KNOWLEDGE")  # Get the folder name
    
    for x in folder.glob("*.txt"):
        with open(x, "r") as file:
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


def retrieve(question):
    documents = load_document()         # Load all files
    
    for filename, content in documents.items():
        if question in content or question in filename:
            return filename, content    # Return filename and content
    return None, None
 
# inputStr = "Python"                           # Works
# inputStr = "database"                         # Works
# inputStr = "programming"                      # Works
# inputStr = "wind"                             # Works
# inputStr = "data"                             # Works
# inputStr = "Artificial"                       # Works
# inputStr = "coding"                           # Won't Work

# key,value=retrieve(inputStr)
# status = None
# if key is not None:
#     print(key)
# if value is not None:
#     print(value)
# if key is None or value is None:
#     status = f"{inputStr} Not exist"
#     print(status)



# But the above code has a problem. If 2 documents mention databases then the code will pick first match. It doesn't know which one is better.
# This retriever currently matches the word and retrieve the document details. It doesn't go by meaning instead is goes by word-matching.
# We should search content by meaning not by word.