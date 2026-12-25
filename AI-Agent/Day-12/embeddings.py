# Purpose: Converts text strings and text chunks into embedding vectors using a local Ollama model.

from openai import OpenAI  # Import the OpenAI client library (used here with a local Ollama endpoint).


client = OpenAI(  # Create a client connected to the local Ollama server.
    base_url="http://localhost:11434/v1",  # Local Ollama OpenAI-compatible API URL.
    api_key="ollama",  # Dummy API key required by the client when talking to local Ollama.
)


MODEL = "nomic-embed-text"  # Name of the Ollama embedding model used to create vectors.


def create_embedding(text):  # Define a function that turns a single text string into a vector.

    response = client.embeddings.create(  # Call the embeddings API with the text.
        model=MODEL,  # Specify the embedding model to use.
        input=text,  # Pass the text string to embed.
    )

    return response.data[0].embedding  # Return the numerical embedding vector for the first (and only) item.


def embed_chunks(chunks):  # Define a function that adds embedding vectors to a list of chunks.

    embedded_chunks = []  # Create an empty list to hold chunks that now include embeddings.

    for chunk in chunks:  # Loop through each chunk dictionary in 'chunks'.

        embedding = create_embedding(  # Generate an embedding vector for this chunk's text.
            chunk["text"]  # Pass the chunk's text string.
        )

        embedded_chunks.append({  # Append a new dictionary containing the original fields plus the embedding.
            "text": chunk["text"],  # Copy the chunk text.
            "source": chunk["source"],  # Copy the source document name.
            "chunk_id": chunk["chunk_id"],  # Copy the chunk ID.
            "embedding": embedding,  # Attach the newly created embedding vector.
        })

    return embedded_chunks  # Return the list of chunks with their embeddings attached. ==> [{"text": "...", "source": "python.txt", "chunk_id": 0, "embedding": [0.012, ...]}, ...]