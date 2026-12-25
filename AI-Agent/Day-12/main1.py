from pathlib import Path
from advanced_rag import *
from generator import *

# Get all files path
DOCUMENT_DIR = Path("Documents")

def main():

    for file_path in DOCUMENT_DIR.glob(pattern="*.txt"):
        file_content = file_path.read_text(encoding="utf-8")
        print(f"Indexing: {file_path.name}")
        build_rag(file_path.name, file_content)
        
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
        

if __name__ == "__main__":
    main()