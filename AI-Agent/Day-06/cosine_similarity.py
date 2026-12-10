# Purpose of this document is to find the cosine similarity based on question and document.
# Job is - give any 2-embbeddings and it returns only single similarity score.


import numpy as np  # np is alias name

def cosine_similarity(question_embedding, document_embedding):

    # Convert inputs into NumPy arrays
    v1 = np.array(question_embedding)
    v2 = np.array(document_embedding)
    
    # Check vector lengths
    if v1.shape != v2.shape:
        raise ValueError("Embedding dimensions must match")
    
    # Calculate vector magnitudes because cosine similarity should compare the direction of two vectors, not how large their numerical values are
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)
    
    # Prevent division by zero
    if norm1 == 0 or norm2 == 0:
        raise ValueError("Zero vectors cannot be compared")
    
    # Calculate cosine similarity - product of 2 vectors (n1 x n2)/(norm1 * nomr2)
    similarity = np.dot(v1, v2) / (norm1 * norm2)

    return similarity


# Why is this useful in RAG?
# --------------------------
# Suppose you have:
# - User question: "How can I reset my password?"
# - Document 1: "Steps to reset your password."
# - Document 2: "How to configure application settings."
# The embedding model converts these texts into vectors.

# Cosine similarity compares the directions of the question vector and document vectors. Dividing by their magnitudes ensures that the comparison isn't simply influenced by the size of the vector values.


# How will you use this in your RAG project?
# ------------------------------------------
# Suppose your EventHub knowledge base contains 100 documents.
# The user asks => "What is the maximum number of tickets allowed?"

# Your system will:
#   1. Generate an embedding for the user's question.
#   2. Retrieve the stored embeddings of the 100 document chunks.
#   3. Calculate cosine similarity between the question embedding and each document embedding.
#   4. Sort the documents by similarity score.
#   5. Select the most relevant documents.
#   6. Send the retrieved content to the LLM.
# 
# The important improvement is that you should not compare just one document. You should compare the question against all relevant document embeddings.
