from pathlib import Path

from advanced_rag import build_rag, retrieve
from retriever import hybrid_search
from evaluation import evaluate_retrieval

all_chunks = []
for path in sorted((Path(__file__).parent / "Documents").glob("*.txt")):
    all_chunks += build_rag(path.read_text(encoding="utf-8"), path.name)

# (question, file, chunk that holds the answer): edit to match your files
tests = [
    ("Who created Python?", "python.txt", 0),
]

for question, source, chunk_id in tests:
    for name, results in [
        ("app retrieve", retrieve(question)),
        ("hybrid_search", hybrid_search(question, all_chunks, top_k=3)),
    ]:
        passed = evaluate_retrieval(results, chunk_id, source)
        print(f"{name}: {'PASS' if passed else 'FAIL'} - {question}")