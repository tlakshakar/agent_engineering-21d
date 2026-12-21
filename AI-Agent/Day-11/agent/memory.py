# Purpose: Store chat memories in SQLite with embeddings from Ollama and retrieve relevant past exchanges via cosine similarity.

# Provides persistent semantic memory storage and retrieval for a chat assistant
# using SQLite for storage, a local Ollama OpenAI-compatible endpoint for generating
# text embeddings, and NumPy for cosine similarity search.

# ##############################################################################################################################

import json
import sqlite3

import numpy as np
from openai import OpenAI

# ##############################################################################################################################

embedding_client = OpenAI(                  # Create an OpenAI client instance
    base_url="http://localhost:11434/v1",   # Point the client to the local Ollama endpoint
    api_key="ollama"                        # Provide a dummy API key required by the client
)

# ##############################################################################################################################

# Define the filename for the SQLite database
DATABASE = "memory.db"

# ##############################################################################################################################

# Define function to initialize the database schema
def create_database():
    connection = sqlite3.connect(DATABASE)  # Connect to the SQLite database file
    cursor = connection.cursor()            # Create a cursor to execute SQL queries


    # Execute SQL statement to create the memories table if it does not already exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT,
            assistant_message TEXT,
            embedding TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()  # Commit the transaction to save schema changes
    connection.close()   # Close the database connection

# ##############################################################################################################################

# Define function to generate an embedding for given text
def create_embedding(text):
    response = embedding_client.embeddings.create(  # Request an embedding from the API
        model="nomic-embed-text",                   # Specify the embedding model name
        input=text                                  # Pass the input text to embed
    )
    
    return response.data[0].embedding  # Return the resulting embedding vector


# Define function to calculate cosine similarity between two vectors
def cosine_similarity(vector1, vector2):
    v1 = np.array(vector1)  # Convert first vector to a NumPy array
    v2 = np.array(vector2)  # Convert second vector to a NumPy array

    # Compute dot product divided by the product of vector norms
    return np.dot(v1, v2) / (   
        np.linalg.norm(v1) *  np.linalg.norm(v2)      
    )

# ##############################################################################################################################

# Define function to save a user-assistant exchange
# It stores the user's question and the full answer, in two columns. Basically it saves everything
def save_memory(user_message, assistant_message):
    text = user_message + "\n" + assistant_message  # Combine user and assistant messages with a newline

    embedding = create_embedding(text)  # Generate embedding vector for the combined text
    

    connection = sqlite3.connect(DATABASE)  # Connect to the SQLite database
    cursor = connection.cursor()            # Create a cursor to execute SQL queries
    
    print("Saving Memories to DB...")

    # Execute parameterized INSERT statement
    cursor.execute(
        """
        INSERT INTO memories
        (
            user_message,
            assistant_message,
            embedding
        )
        VALUES (?, ?, ?)
        """,  # SQL query inserting into memories table
        (
            user_message,           # Value for user_message column
            assistant_message,      # Value for assistant_message column
            json.dumps(embedding)   # Serialize embedding list to JSON string for storage
        )
    )

    connection.commit()  # Commit the transaction to persist the new row
    connection.close()   # Close the database connection

# ##############################################################################################################################

# Define function to search memories by semantic similarity
# It finds old saved facts that are related in meaning to what the user just typed. It is the agent's "do I remember anything about this?" step.
# This method compares meaning, so those two sentences count as related.
def search_semantic_memories(
    query,          # Query text to search for
    top_k=3,        # Maximum number of top results to return
    threshold=0.20  # Minimum cosine similarity score threshold
):
    query_embedding = create_embedding(query)  # Generate embedding vector for the search query

    connection = sqlite3.connect(DATABASE)  # Connect to the SQLite database
    cursor = connection.cursor()            # Create a cursor to execute SQL queries
    
    # Execute SELECT query to fetch stored memories
    cursor.execute("""
        SELECT
            user_message,
            assistant_message,
            embedding,
            created_at
        FROM memories
    """)

    rows = cursor.fetchall()  # Retrieve all fetched rows from the cursor

    connection.close()  # Close the database connection

    results = []  # Initialize list to collect matching memories

    # Iterate all rows
    for (
        user_message,       # User message text
        assistant_message,  # Assistant message text
        embedding_json,     # JSON-encoded embedding string
        created_at          # Timestamp when the memory was created
    ) in rows:

        memory_embedding = json.loads(  # Parse JSON string back into a list of numbers
            embedding_json
        )

        # Calculate similarity score between query and stored memory
        # Cosine similarity measures how close two lists of numbers point in the same direction. The result is a score, where higher means more similar in meaning.
        score = cosine_similarity(
            query_embedding,
            memory_embedding
        )
        
        # Check if similarity score meets or exceeds threshold
        if score >= threshold:
            results.append({                                # Add matching memory dictionary to results
                "user_message": user_message,               # Store user_message
                "assistant_message": assistant_message,     # Store assistant_message
                "created_at": created_at,                   # Store created_at timestamp
                "score": score                              # Store calculated similarity score
            })

    # Sort results list in place
    results.sort(  
        key=lambda item: item["score"],     # Sort by similarity score
        reverse=True                        # Sort in descending order so highest scores come first
    )

    # print(results)  # Commented-out debug print statement

    return results[:top_k]  # Return up to top_k highest-scoring results

# ##############################################################################################################################

def save_semantic_memory(fact):
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    embedding = create_embedding(fact)

    cursor.execute(
        """
        INSERT INTO memories
        (
            user_message,
            assistant_message,
            embedding
        )
        VALUES (?, ?, ?)
        """,
        (fact, "", json.dumps(embedding))
    )

    connection.commit()
    connection.close()

# ##############################################################################################################################