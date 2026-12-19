# Purpose: Store chat memories in SQLite with embeddings from Ollama and retrieve relevant past exchanges via cosine similarity.

import json  # Import json module to serialize and deserialize embedding vectors
import sqlite3  # Import sqlite3 module for local SQLite database operations

import numpy as np  # Import numpy for vector math and similarity calculations
from openai import OpenAI  # Import OpenAI client class for embeddings API calls


DATABASE = "memory.db"  # Define the filename for the SQLite database


embedding_client = OpenAI(  # Create an OpenAI client instance
    base_url="http://localhost:11434/v1",  # Point the client to the local Ollama endpoint
    api_key="ollama"  # Provide a dummy API key required by the client
)


def create_database():  # Define function to initialize the database schema
    connection = sqlite3.connect(DATABASE)  # Connect to the SQLite database file
    cursor = connection.cursor()  # Create a cursor to execute SQL queries

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT,
            assistant_message TEXT,
            embedding TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)  # Execute SQL statement to create the memories table if it does not already exist

    connection.commit()  # Commit the transaction to save schema changes
    connection.close()  # Close the database connection


def create_embedding(text):  # Define function to generate an embedding for given text
    response = embedding_client.embeddings.create(  # Request an embedding from the API
        model="nomic-embed-text",  # Specify the embedding model name
        input=text  # Pass the input text to embed
    )
    
    return response.data[0].embedding  # Return the resulting embedding vector


def cosine_similarity(vector1, vector2):  # Define function to calculate cosine similarity between two vectors
    v1 = np.array(vector1)  # Convert first vector to a NumPy array
    v2 = np.array(vector2)  # Convert second vector to a NumPy array

    return np.dot(v1, v2) / (  # Compute dot product divided by the product of vector norms
        np.linalg.norm(v1) *  # Compute Euclidean norm of the first vector
        np.linalg.norm(v2)  # Compute Euclidean norm of the second vector
    )


def save_memory(user_message, assistant_message):  # Define function to save a user-assistant exchange
    text = user_message + "\n" + assistant_message  # Combine user and assistant messages with a newline

    embedding = create_embedding(text)  # Generate embedding vector for the combined text
    

    connection = sqlite3.connect(DATABASE)  # Connect to the SQLite database
    cursor = connection.cursor()  # Create a cursor to execute SQL queries

    cursor.execute(  # Execute parameterized INSERT statement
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
            user_message,  # Value for user_message column
            assistant_message,  # Value for assistant_message column
            json.dumps(embedding)  # Serialize embedding list to JSON string for storage
        )
    )

    connection.commit()  # Commit the transaction to persist the new row
    connection.close()  # Close the database connection


def search_semantic_memories(  # Define function to search memories by semantic similarity
    query,  # Query text to search for
    top_k=3,  # Maximum number of top results to return
    threshold=0.20  # Minimum cosine similarity score threshold
):
    query_embedding = create_embedding(query)  # Generate embedding vector for the search query

    connection = sqlite3.connect(DATABASE)  # Connect to the SQLite database
    cursor = connection.cursor()  # Create a cursor to execute SQL queries

    cursor.execute("""
        SELECT
            user_message,
            assistant_message,
            embedding,
            created_at
        FROM memories
    """)  # Execute SELECT query to fetch stored memories

    rows = cursor.fetchall()  # Retrieve all fetched rows from the cursor

    connection.close()  # Close the database connection

    results = []  # Initialize list to collect matching memories

    for (  # Unpack fields from each row in rows
        user_message,  # User message text
        assistant_message,  # Assistant message text
        embedding_json,  # JSON-encoded embedding string
        created_at  # Timestamp when the memory was created
    ) in rows:

        memory_embedding = json.loads(  # Parse JSON string back into a list of numbers
            embedding_json
        )

        score = cosine_similarity(  # Calculate similarity score between query and stored memory
            query_embedding,
            memory_embedding
        )
        
        if score >= threshold:  # Check if similarity score meets or exceeds threshold
            results.append({  # Add matching memory dictionary to results
                "user_message": user_message,  # Store user_message
                "assistant_message": assistant_message,  # Store assistant_message
                "created_at": created_at,  # Store created_at timestamp
                "score": score  # Store calculated similarity score
            })

    results.sort(  # Sort results list in place
        key=lambda item: item["score"],  # Sort by similarity score
        reverse=True  # Sort in descending order so highest scores come first
    )

    #print(results)  # Commented-out debug print statement

    return results[:top_k]  # Return up to top_k highest-scoring results