# Purpose: Implements vector cosine similarity, semantic search, keyword scoring, and hybrid search.
# ==============================================================================
# Purpose:
#   Provides in-memory vector similarity, semantic search, exact-word keyword
#   scoring, and weighted hybrid search over a list of pre-embedded chunks.
#
# How It Works:
#   1. cosine_similarity(vector1, vector2):
#        Computes the cosine similarity between two embedding vectors using
#        NumPy dot product divided by the product of their L2 norms.
#   2. semantic_search(query, chunks, top_k=5):
#        Embeds `query` via `create_embedding`, scores each chunk dictionary's
#        stored `"embedding"` against `query_embedding`, sorts descending by
#        `semantic_score`, and returns the top `top_k` results.
#   3. keyword_score(query, text):
#        Lowercases and splits `query` and `text` into unique word sets, computes
#        their intersection (`query_words & text_words`), and returns
#        `len(matches) / len(query_words)` (or `0.0` if `query_words` is empty).
#   4. hybrid_search(query, chunks, top_k=5, semantic_weight=0.7, keyword_weight=0.3):
#        Calculates both semantic similarity and keyword score per chunk, blends
#        them using `semantic * semantic_weight + keyword * keyword_weight`,
#        sorts descending by `combined_score`, and returns the top `top_k` items.
#
# Role & Design Rationale:
#   - Semantic search captures conceptual/paraphrased matches even when exact
#     words differ, while keyword scoring catches exact terms, codes, or IDs.
#   - Combining them (`0.7` semantic + `0.3` keyword by default) balances meaning
#     with literal word overlap before downstream re-ranking or generation.
#   - Operates on in-memory `chunks` dictionaries that already include `"text"`,
#     `"source"`, `"chunk_id"`, and `"embedding"` (generated with the same
#     embedding model as the query).
# ==============================================================================



import numpy as np  # Import NumPy for vector math operations.

from embeddings import create_embedding  # Import create_embedding to embed search queries.


def cosine_similarity(  # Define a function to calculate cosine similarity between two vectors.
    vector1,  # First vector (list or array of numbers).
    vector2,  # Second vector (list or array of numbers).
):

    v1 = np.array(vector1)  # Convert vector1 into a NumPy array.
    v2 = np.array(vector2)  # Convert vector2 into a NumPy array.

    return np.dot(v1, v2) / (  # Divide the dot product of v1 and v2 by the product of their lengths (norms).
        np.linalg.norm(v1)  # Length (L2 norm) of vector v1.
        *  # Multiply the two vector lengths.
        np.linalg.norm(v2)  # Length (L2 norm) of vector v2.
    )


def semantic_search(  # Define a function to rank chunks purely by semantic vector similarity.
    query,  # User's search query string.
    chunks,  # List of chunk dictionaries that already contain an "embedding" key.
    top_k=5,  # Maximum number of top chunks to return (default 5).
):
    """Find chunks by meaning only, checking every chunk in memory.

    Returns the top_k chunks with 'semantic_score'.
    """

    query_embedding = create_embedding(  # Convert the query string into an embedding vector.
        query  # The user query.
    )

    results = []  # List to collect scored chunk results.

    for chunk in chunks:  # Loop through each chunk in 'chunks'.

        score = cosine_similarity(  # Compute similarity between the query vector and chunk vector.
            query_embedding,  # Query embedding vector.
            chunk["embedding"],  # Stored chunk embedding vector.
        )

        results.append({  # Save the chunk details along with its semantic similarity score.
            "text": chunk["text"],  # Chunk text.
            "source": chunk["source"],  # Source document name.
            "chunk_id": chunk["chunk_id"],  # Chunk ID.
            "semantic_score": score,  # Computed cosine similarity score.
        })

    results.sort(  # Sort the results list in place.
        key=lambda item:  # Sort using each item's 'semantic_score'.
        item["semantic_score"],  # Key value to sort by.
        reverse=True,  # Put highest scores first.
    )

    return results[:top_k]  # Return only the top 'top_k' chunks.

# checks what fraction of the unique words from your question also show up in a text chunk, ignoring uppercase/lowercase differences...
# For example,
#   print(query)   # Who developed python, and when was it first released?
#   print(text)    # Python Programming Language Introduction to Python Python is a high-level, general-purpose programming language .....
# 
# 
def keyword_score(  # Define a function that measures how many query words appear in the chunk text.
    query,  # User's search query string.
    text,  # Chunk text string to check against.
):
    """Find chunks by meaning (70%) and shared words (30%).

    Checks every chunk, so an exact word match is not missed just because
    its meaning score was low. Suits small sets and experiments.
    Returns the top_k chunks with all scores.
    """
    # For example,
       
    # print(query)   # Who developed python, and when was it first released?
    # print(text)    # Python Programming Language Introduction to Python Python is a high-level, general-purpose programming language .....

    query_words = set(  # Convert lowercased query words into a unique set.
        query.lower().split()  # Lowercase the query and split into words.
    )

    text_words = set(  # Convert lowercased chunk text words into a unique set.
        text.lower().split()  # Lowercase the text and split into words.
    )

    if not query_words:  # If the query has no words (for example, an empty string).
        return 0.0  # Return a score of 0.0 to avoid dividing by zero.

    # finds the common (overlapping) words that appear in both query_words and text_words, and stores that new set of matching words in matches
    matches = (  # Find the set of words present in both the query and the chunk text.
        query_words  # Set of query words.
        &  # Set intersection operator.
        text_words  # Set of text words.
    )

    # Quick Example:
    # 
    # Query: "Who created Python?" --> len(query_words) = 3 ({"who", "created", "python"}).   
    # Chunk A has "created" and "python" --> 2 / 3 = 0.67.
    # Chunk B only has "python" --> 1 / 3 = 0.33
    return len(matches) / len(query_words)


def hybrid_search(  # Define a function that combines semantic similarity and keyword matching scores.
    query,  # User's search query string.
    chunks,  # List of chunk dictionaries containing "text", "source", "chunk_id", and "embedding".
    top_k=5,  # Maximum number of top chunks to return (default 5).
    semantic_weight=0.7,  # Weight given to the semantic similarity score (default 0.7).
    keyword_weight=0.3,  # Weight given to the keyword score (default 0.3).
):

    query_embedding = create_embedding(  # Convert the query string into an embedding vector.
        query  # The user query.
    )

    results = []  # List to hold scored candidate chunks.

    for chunk in chunks:  # Loop through every chunk in 'chunks'.

        semantic = cosine_similarity(  # Compute semantic similarity between query and chunk.
            query_embedding,  # Query embedding vector.
            chunk["embedding"],  # Chunk embedding vector.
        )

        keyword = keyword_score(  # Compute exact word overlap score between query and chunk text.
            query,  # User query.
            chunk["text"],  # Chunk text.
        )

        combined = (  # Calculate the weighted hybrid score for this chunk.
            semantic * semantic_weight  # Weighted semantic contribution.
            +  # Add the two weighted components together.
            keyword * keyword_weight  # Weighted keyword contribution.
        )

        results.append({  # Store the chunk with individual and combined scores.
            "text": chunk["text"],  # Chunk text.
            "source": chunk["source"],  # Source document name.
            "chunk_id": chunk["chunk_id"],  # Chunk ID.
            "semantic_score": semantic,  # Semantic similarity score.
            "keyword_score": keyword,  # Keyword overlap score.
            "combined_score": combined,  # Weighted hybrid score.
        })

    results.sort(  # Sort results in place.
        key=lambda item:  # Sort using 'combined_score'.
        item["combined_score"],  # Combined score value.
        reverse=True,  # Order from highest score to lowest.
    )

    return results[:top_k]  # Return the top 'top_k' candidates.