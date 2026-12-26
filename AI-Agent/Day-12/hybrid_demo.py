import re
from pathlib import Path

from embeddings import embed_chunks
from retriever import semantic_search, hybrid_search

chunks = []
for path in sorted((Path(__file__).parent / "Documents").glob("*.txt")):
    text = path.read_text(encoding="utf-8").replace("—", "")
    for part in re.split(r"(?=TC ID:)", text):
        if part.startswith("TC ID:"):
            chunks.append({"text": part.strip(), "source": path.name,
                           "chunk_id": len(chunks)})

print(f"Embedding {len(chunks)} test cases...")
chunks = embed_chunks(chunks)

questions = [
    "What is the expected result for CART-014?",
    "What happens if someone signs up with an email that is already used?",
    "What happens if Open a product using an invalid product URL?",
    "Can a user see account pages after signing out?",
    "What is the refund policy?",
    "What does ERR-4012 mean?",
    'Can a user see account pages after signing out?'
]

for question in questions:
    print(f"\nQ: {question}")
    for name, search in [("Semantic", semantic_search), ("Hybrid", hybrid_search)]:
        results = search(question, chunks, top_k=3)
        ids = [r["text"].splitlines()[0].replace("TC ID: ", "") for r in results]
        print(f"  {name:8}: {ids}")