# Purpose: Orchestrates building the RAG store and running hybrid retrieval followed by re-ranking.

from typing import Any
from chunker import create_chunks  # Import text chunking function.
from embeddings import (  # Import embedding functions.
    embed_chunks,  # Embeds a list of chunks.
    create_embedding,  # Embeds a single text string (such as a query).
)

from chroma_store import (  # Import ChromaDB storage and search functions.
    add_chunks,  # Saves embedded chunks to ChromaDB.
    search as chroma_search,  # Searches ChromaDB vectors (aliased as chroma_search).
    get_all_chunks
)

from retriever import keyword_score, hybrid_search, semantic_search
from reranker import rerank  # Import LLM re-ranking function.

# Define a function to chunk, embed, and store a document's text.
def build_rag(
    text,  # Raw text content of the document.
    source,  # Name or identifier of the document.
):
    # Split the document text into overlapping chunks.
    chunks = create_chunks(
        text,  # Input text.
        source=source,  # Document source name.
        chunk_size=200,  # 200 words per chunk.
        overlap=50,  # 50 words of overlap between chunks.
    )

    # Generate embedding vectors for every chunk.
    embedded_chunks = embed_chunks(chunks) # --> [{"text": "...", "source": "python.txt", "chunk_id": 0, "embedding": [0.012, ...]}, ...]

    # Store the embedded chunks in ChromaDB.
    add_chunks(embedded_chunks)

    return embedded_chunks  # Return the list of embedded chunks.



# =======================================================
# SEMANTIC & KEYWORD SEARCH
# RE-RANK BY LLM
# =======================================================

# User query --> Create Query Embedding --> Compare against chunks using semantic + keyword scores  --> Calculate combined scores and rank results --> Top 5 results
def retrieve1(query, top_k=5):
    """Find the best chunks with hybrid search, then re-rank them."""
    chunks = get_all_chunks()
    hybrid_search_candidates = hybrid_search(query, chunks, top_k=top_k)
    semantic_search_candidates = semantic_search(query, chunks, top_k=top_k)
    
    candidates = hybrid_search_candidates
    # candidates = semantic_search_candidates

    print("\nRetrieved Sources Candidates:")
    for candidate in candidates:
        print(f"- {candidate['source']} (chunk {candidate['chunk_id']})")

    return rerank(query, candidates, top_k=3)


# =======================================================
# SEMANTIC & KEYWORD SEARCH
# RE-RANK BY LLM
# =======================================================


# User query --> Create Query Embedding --> ChromaDB searches similar embeddings  --> Top 5 results
def retrieve2(  # Define a function to retrieve candidates from ChromaDB, score them, and re-rank.
    query,  # User's search query.
    top_k=5,  # Number of semantic results to fetch and candidates to keep (default 5).
):

    query_embedding = create_embedding(  # Convert the query into an embedding vector.
        query  # User query string.
    )
    
    # =======================================================
    # SEMANTIC SEARCH
    # =======================================================

    # chroma_search() - that step is doing semantic search.
    # 
    # find and retrieve the top_k stored document chunks in ChromaDB whose embedding vectors are closest (most similar) 
    #   to a user's query embedding vector
    # Query ChromaDB for nearest matching chunks.
    
    semantic_results: Any = chroma_search(
        query_embedding,    # Query vector.
        top_k=top_k,        # Number of results to retrieve from ChromaDB.
    )
    
    # {
        #     "ids": [
        #         ["python.txt_0", "python.txt_1", "python.txt_14", .....]
        #     ],
        #     "documents": [
        #         [
        #           "Python Programming Language Introduction to Python Python is a high-level, .....",
        #           "Features of Python Python has simple and readable syntax, supports procedural, object-oriented, and ......",
        #           "Python for AI Development Python provides powerful libraries .....",
        #           "Python Variables and Data Types A variable is a name that refers to a value. Python automatically .....",
        #           "Python in Software Development Python is used to build websites, APIs, and applications. Django and Flask are popular ....."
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

    candidates = []  # List to hold candidate chunks with computed scores.

    # Extract document texts for the first (and only) query from ChromaDB's nested list.
    documents = (semantic_results["documents"][0])  # List of matched chunk texts.

    # Extract metadata dictionaries for the first query.
    metadatas = (semantic_results["metadatas"][0])  # List of metadata dicts containing source and chunk_id.

    # Extract distance values for the first query.
    distances = (semantic_results["distances"][0])  # List of distances from the query vector.

    for i in range(len(documents)):  # Loop through each retrieved candidate by index.

        text = documents[i]  # Get the chunk text at index i.
        metadata = metadatas[i]  # Get the chunk metadata at index i.
        distance = distances[i]  # Get the distance value at index i.

        # Convert distance into a similarity score between 0 and 1 (smaller distance = higher score).
        semantic = 1 / (1 + distance)  # Denominator is 1 plus the distance.
        
        # =======================================================
        # KEYWORD SEARCH
        # =======================================================

        keyword = keyword_score(  # Compute keyword overlap score between the query and chunk text.
            query,  # User query.
            text,  # Chunk text.
        )

        combined = (  # Compute a weighted hybrid score combining semantic and keyword scores.
            0.7 * semantic  # 70% weight on semantic score.
                +           # Add the two weighted scores.
            0.3 * keyword   # 30% weight on keyword score.
        ) #  -->  0.5943215222111153
        
        candidates.append({  # Add candidate chunk and all its scores to the candidates list.
            "text": text,  # Chunk text.
            "source": metadata["source"],  # Source document name from metadata.
            "chunk_id": metadata["chunk_id"],  # Chunk ID from metadata.
            "semantic_score": semantic,  # Converted semantic score.
            "keyword_score": keyword,  # Keyword score.
            "combined_score": combined,  # Combined hybrid score.
        })

    candidates.sort(  # Sort candidates in place.
        key=lambda item:  # Sort using each candidate's 'combined_score'.
        item["combined_score"],  # Combined score value.
        reverse=True,  # Highest combined score first.
    )

    candidates = candidates[:top_k]  # Keep at most 'top_k' candidates.
    print("\nRetrieved Sources Candidates:")
    
    # [
    #     {
    #         'text': 'Python is a high-level, general-purpose programming language known for its ....',
    #         'source': 'python.txt',
    #         'chunk_id': 0,
    #         'semantic_score': 0.6585545555396887,
    #         'keyword_score': 0.4444444444444444,
    #         'combined_score': 0.5943215222111153
    #     },
    #     {
    #         'text': 'Python in Software Development: Python is used to build websites, APIs, and ....',
    #         'source': 'python.txt',
    #         'chunk_id': 13,
    #         'semantic_score': 0.6233165385181961,
    #         'keyword_score': 0.3333333333333333,
    #         'combined_score': 0.5363215769627373
    #     },
    #     {
    #         'text': 'Features of Python: Python has simple syntax, supports procedural, object-oriented, ....',
    #         'source': 'python.txt',
    #         'chunk_id': 1,
    #         'semantic_score': 0.6208406074338498,
    #         'keyword_score': 0.3333333333333333,
    #         'combined_score': 0.5345884252036949
    #     },
    #     {
    #         'text': 'Python for AI Development: Python provides libraries for data processing, machine learning, deep ....',
    #         'source': 'python.txt',
    #         'chunk_id': 14,
    #         'semantic_score': 0.6113000030642944,
    #         'keyword_score': 0.2222222222222222,
    #         'combined_score': 0.4945766688116727
    #     },
    #     {
    #         'text': 'Python Variables and Data Types: A variable is a name that refers to a .....',
    #         'source': 'python.txt',
    #         'chunk_id': 2,
    #         'semantic_score': 0.5879883417400179,
    #         'keyword_score': 0.1111111111111111,
    #         'combined_score': 0.44492517255134584
    #     }
    # ]
    # print(candidates)

    for candidate in candidates:  # Loop through each candidate in 'candidates'.

        print(  # Print the candidate's source file and chunk ID.
            f"- "  # Bullet prefix.
            f"{candidate['source']} "  # Source document name.
            f"(chunk "  # Opening text for chunk ID.
            f"{candidate['chunk_id']})"  # Chunk ID and closing parenthesis.
        )

    return rerank(  # Re-rank the candidates using the LLM reranker and return the top 3.
        query,  # User query.
        candidates,  # Candidate chunks to re-rank.
        top_k=3,  # Return the top 3 re-ranked chunks.
    )