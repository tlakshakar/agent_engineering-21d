# Purpose: Uses a local Ollama LLM to score candidate chunks from 0 to 100 and return the top matches.

from openai import OpenAI  # Import the OpenAI client library (used with local Ollama).


client = OpenAI(  # Initialize client pointing to the local Ollama server.
    base_url="http://localhost:11434/v1",  # Local Ollama OpenAI-compatible endpoint.
    api_key="ollama",  # Placeholder API key for local Ollama.
)


MODEL = "qwen3:1.7b"  # Local Ollama model used to judge chunk relevance.


def rerank(  # Define a function to score and re-order candidate chunks for a query.
    query,  # User's question/query.
    candidates,  # List of candidate chunk dictionaries from retrieval.
    top_k=3,  # Number of top-ranked chunks to return (default 3).
):

    scored = []  # List to store candidates after adding their 'rerank_score'.

    for candidate in candidates:  # Evaluate each candidate chunk one by one.

        prompt = f"""
            You are a document relevance evaluator.

            User Query:
            {query}

            Document:
            {candidate["text"]}

            Give a relevance score from 0 to 100.

            100 = directly answers the query
            0 = completely irrelevant

            Return ONLY the number.
        """  # Build a prompt asking the model to return only a numeric relevance score from 0 to 100.

        response = client.chat.completions.create(  # Send the evaluation prompt to the chat model.
            model=MODEL,  # Use the configured model.
            messages=[  # Pass the conversation messages.
                {
                    "role": "user",  # Message sent as the user role.
                    "content": prompt,  # The relevance-scoring prompt.
                }
            ],
            temperature=0,  # Set temperature to 0 for more deterministic scoring.
        )

        score_text = (  # Extract and clean the model's text response.
            response  # API response object.
            .choices[0]  # First completion choice.
            .message  # Message object.
            .content  # Text content of the reply.
            .strip()  # Remove leading and trailing whitespace.
        )

        try:  # Try converting the returned text into a float score.
            score = float(score_text)  # Parse numeric score.
        except ValueError:  # If the model returned non-numeric text that cannot be parsed as a float.
            score = 0  # Fall back to a score of 0.

        scored.append({  # Create a new dictionary with all existing candidate fields plus 'rerank_score'.
            **candidate,  # Copy all key-value pairs from 'candidate'.
            "rerank_score": score,  # Add the parsed relevance score.
        })

    scored.sort(  # Sort the scored candidates in place.
        key=lambda item:  # Sort using each item's 'rerank_score'.
        item["rerank_score"],  # Rerank score value.
        reverse=True,  # Put highest relevance scores first.
    )

    return scored[:top_k]  # Return only the top 'top_k' chunks.