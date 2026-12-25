# Purpose: Runs the CLI application that loads a document, builds the RAG store, and answers questions.

from pathlib import Path
from advanced_rag import (
    build_rag,
    retrieve,
)

from generator import (
    generate_answer,
)


DOCUMENT_PATH = (  # Define the path to the source text file.
    Path("documents")  # 'documents' subdirectory.
    / "python.txt"  # File named 'python.txt' inside 'documents'.
)


def main():  # Define the main entry-point function for the CLI app.

    text = DOCUMENT_PATH.read_text(  # Read the entire text content of 'documents/python.txt'.
        encoding="utf-8"             # Decode the file using UTF-8 encoding.
    )

    print("Building RAG knowledge base...")  # Inform the user that indexing/building has started.

    # kicks off chunking, embedding, and persistent storage before the interactive chat loop begins.
    build_rag(  # Chunk, embed, and store the document text in ChromaDB.
        text,  # Document text content (Original Text Content).
        DOCUMENT_PATH.name,  # Pass the file name ("python.txt") as the source identifier.
    )

    print("\nAdvanced RAG is ready.")

    while True: 

        query = input("\nYou : ").strip()

        if query.lower() in {"exit", "quit"}:
            break

        results = retrieve(  # Retrieve and re-rank top chunks matching the user's query.
            query,  # User question.
            top_k=5,  # Retrieve top 5 initial candidates.
        )

        print(  # Print a heading for the final re-ranked sources.
            "\nRetrieved Sources Ranking:"  # Heading text.
        )

        for result in results:  # Loop through each final retrieved chunk.

            print(  # Print the chunk's source file and chunk ID.
                f"- "  # Bullet prefix.
                f"{result['source']} "  # Source document name.
                f"(chunk "  # Opening text for chunk ID.
                f"{result['chunk_id']})"  # Chunk ID and closing parenthesis.
            )

        answer = generate_answer(  # Generate a grounded answer using the retrieved chunks.
            query,  # User question.
            results,  # Top retrieved chunks passed as context.
        )

        print(  # Print a label before displaying the RAG answer.
            "\nRAG :"  # Output label.
        )

        print(answer)  # Print the generated answer to the console.


if __name__ == "__main__":  # Run main() only when this file is executed directly.
    main()  # Call the main function.
    
# ============================================================================
# SAMPLE INPUT
# Who developed Python, and when was it first released?
# what is __init__ used for in Python classes?
# What is the difference between PyTorch and TensorFlow?
# ============================================================================
