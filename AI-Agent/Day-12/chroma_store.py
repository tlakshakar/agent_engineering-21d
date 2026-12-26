# Purpose: Stores document, chunks and embeddings persistently in ChromaDB and queries matching chunks.
# Manually scanning and sorting huge numbers of vectors in Python becomes inefficient at scale (such as 100,000 vectors). 
# ChromaDB provides indexed vector search, collections, metadata, and on-disk persistence in a clean developer API.

import chromadb  # Import the ChromaDB vector database library.


client = chromadb.PersistentClient(  # Create a persistent ChromaDB client that saves data to disk.
    path="./chroma_db"  # Folder path where the ChromaDB database files are stored.
)


collection = (  # Get an existing collection or create a new one if it does not exist yet.
    client.get_or_create_collection(name="documents")  # Name of the collection used to store document chunks.
)


def add_chunks(embedded_chunks):  # Define a function to insert or update chunks in ChromaDB.

    documents = []  # List to hold the text of each chunk.
    embeddings = []  # List to hold the embedding vector of each chunk.
    ids = []  # List to hold a unique ID string for each chunk.
    metadatas = []  # List to hold metadata dictionaries (source and chunk_id) for each chunk.

    for chunk in embedded_chunks:  # Loop over every chunk in 'chunks'.

        documents.append(  # Add the chunk's text to the documents list.
            chunk["text"]  # Chunk text value.
        )

        embeddings.append(  # Add the chunk's vector to the embeddings list.
            chunk["embedding"]  # Chunk embedding value.
        )

        ids.append(  # Build a unique ID like "python.txt_0" and add it to the ids list.
            f'{chunk["source"]}_'  # Source document name followed by an underscore.
            f'{chunk["chunk_id"]}'  # Chunk ID number.
        )

        metadatas.append({  # Add metadata for filtering and tracking to the metadatas list.
            "source": chunk["source"],  # Store the source file name.
            "chunk_id": chunk["chunk_id"],  # Store the chunk ID.
        })



        # {
        #     "ids": ["python.txt_0", "python.txt_1", "python.txt_2", "python.txt_3", ...],
        #     "embeddings": [
        #         [0.012, -0.045, 0.078, ...],
        #         [-0.021, 0.033, 0.064, ...],
        #     ],
        #     "documents": [
        #         "Python is a high-level programming language. ...",
        #         "Popular Python libraries include NumPy, Pandas, ...",
        #     ],
        #     "metadatas": [
        #         {"source": "python.txt", "chunk_id": 0},
        #         {"source": "python.txt", "chunk_id": 1},
        #     ],
        # }
    
    
    
    # Why we do it - So search is fast and data survives a restart.
    collection.upsert(  # Insert new records or update existing ones with matching IDs in ChromaDB.
        ids=ids,  # Pass all chunk IDs.
        documents=documents,  # Pass all chunk texts.
        embeddings=embeddings,  # Pass all chunk embedding vectors.
        metadatas=metadatas,  # Pass all chunk metadata dictionaries.
    )

# find and retrieve the top_k stored document chunks in ChromaDB whose embedding vectors are closest (most similar) to a user's query embedding vector
def search(  # Define a function to search ChromaDB using a query embedding vector.
    query_embedding,  # Embedding vector of the user's query.
    top_k=5,  # Number of closest matching chunks to return (default 5).
):

    x = collection.query(  # Query the ChromaDB collection for similar vectors and return the result.
        query_embeddings=[  # Wrap the single query embedding in a list as expected by ChromaDB.
            query_embedding  # The query's embedding vector.
        ],
        n_results=top_k,  # Ask ChromaDB for the top 'top_k' matches.
    )
    
    # {
    #     "ids": [
    #         [
    #           "python.txt_0",
    #           "python.txt_1",
    #           "python.txt_14",
    #           "python.txt_2",
    #           "python.txt_13"
    #         ]
    #     ],
    #     "documents": [
    #         [
    #         "Python Programming Language Introduction to Python Python is a high-level, general-purpose programming language known for its simple syntax and readability. It was created by Guido van Rossum and first released in 1991. Python is widely used in software development, automation, data analysis, artificial intelligence, machine learning, web development, testing, and education. It is an interpreted language that uses indentation to define code blocks. Its simple syntax makes it easy to learn and maintain.",
    #         "Features of Python Python has simple and readable syntax, supports procedural, object-oriented, and functional programming, and provides a large standard library. It supports third-party packages through pip and works across Windows, Linux, and macOS. Python is widely used in AI and machine learning because of its extensive library support.",
    #         "Python for AI Development Python provides powerful libraries for AI and machine learning. NumPy supports numerical computing, Pandas handles data analysis, Matplotlib provides visualization, Scikit-learn supports machine learning, and PyTorch and TensorFlow support deep learning. Libraries such as NLTK, spaCy, and Transformers are used for natural language processing. Python is also widely used for Generative AI and RAG applications.",
    #         "Python Variables and Data Types A variable is a name that refers to a value. Python automatically determines the data type when a value is assigned. Common data types include integers, floats, strings, Booleans, lists, tuples, sets, and dictionaries. Lists are ordered and mutable, tuples are ordered and immutable, sets store unique values, and dictionaries store key-value pairs.",
    #         "Python in Software Development Python is used to build websites, APIs, and applications. Django and Flask are popular web frameworks, while FastAPI is used for building modern APIs. Python supports database connectivity with PostgreSQL and MySQL and can provide backend APIs for JavaScript-based frontend applications. Python is a versatile language for automation, software development, data science, and AI."
    #         ]
    #     ],
    #     "metadatas": [
    #         [
    #           {
    #             "source": "python.txt",
    #             "chunk_id": 0
    #           },
    #           {
    #             "chunk_id": 1,
    #             "source": "python.txt"
    #           },
    #           {
    #             "source": "python.txt",
    #             "chunk_id": 14
    #           },
    #           {
    #             "chunk_id": 2,
    #             "source": "python.txt"
    #           },
    #           {
    #             "chunk_id": 13,
    #             "source": "python.txt"
    #           }
    #         ]
    #     ],
    #     "distances": [
    #         [
    #           0.48257020115852356,
    #           0.5545171499252319,
    #           0.6299151182174683,
    #           0.6408882147216797,
    #           0.6490368247032166
    #         ]
    #     ]
    # }
    
    return x