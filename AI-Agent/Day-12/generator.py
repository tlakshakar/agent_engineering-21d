# Purpose: Builds a strict context-only prompt from retrieved chunks and generates an answer via Ollama.

from openai import OpenAI  # Import OpenAI client library (used with local Ollama).


client = OpenAI(  # Create a client connected to the local Ollama server.
    base_url="http://localhost:11434/v1",  # Local Ollama OpenAI-compatible API URL.
    api_key="ollama",  # Placeholder API key for local Ollama.
)


MODEL = "qwen3:1.7b"  # Local Ollama chat model used to generate the final answer.


def generate_answer(  # Define a function to generate an answer from retrieved results for a query.
    query,  # User's question.
    results,  # List of top retrieved/re-ranked chunk dictionaries.
):
    NOT_FOUND = "This information is not available in the documents."

    context = "\n\n".join(  # Combine all retrieved chunk texts into one context block separated by blank lines.
        result["text"]  # Extract the text from each result dictionary.
        for result in results  # Loop through each item in 'results'.
    )

    prompt = f"""
            Answer the user's question using
            only the provided context.
            If the context does not clearly contain the answer, reply with exactly:
            {NOT_FOUND}
            Do not guess and do not use outside knowledge.

            Context:
            {context}

            Question:
            {query}

            Rules:

            1. Use only the provided context.
            2. Do not invent information.
            3. If the answer is not present,
            say that the information is
            not available.
            4. Give a clear and concise answer.
            """  # Construct the prompt with the retrieved context, user question, and grounding rules.

    response = client.chat.completions.create(  # Send the prompt to the Ollama chat model.
        model=MODEL,  # Specify the model to generate the response.
        messages=[  # Provide the messages list.
            {
                "role": "user",  # Send as a user message.
                "content": prompt,  # The assembled prompt string.
            }
        ],
        temperature=0
    )

    return (  # Return the model's answer text with surrounding whitespace removed.
        response  # Chat completion response object.
        .choices[0]  # First response choice.
        .message  # Message object.
        .content  # Generated text content.
        .strip()  # Trim leading/trailing spaces and newlines.
    )