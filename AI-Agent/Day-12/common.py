"""Small helpers used by coverage.py and regression.py."""
from pathlib import Path

from embeddings import embed_chunks
from generator import client, MODEL


def load_test_cases(folder):
    """Read every .txt file and cut it into one piece per test case."""
    test_cases = []

    for file in Path(folder).glob("*.txt"):
        text = file.read_text(encoding="utf-8")
        text = text.replace("—", "")          # remove the separator lines
        parts = text.split("TC ID:")          # one part per test case

        for part in parts[1:]:                # part 0 is only the file heading
            test_cases.append({
                "text": "TC ID: " + part.strip(),
                "source": file.name,
                "chunk_id": len(test_cases),
            })

    print("Test cases found:", len(test_cases))
    return embed_chunks(test_cases)           # add an embedding to each one


def ask_model(question):
    """Send a question to the model and return its answer as text."""
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[{"role": "user", "content": question}],
    )
    answer = response.choices[0].message.content
    answer = answer.split("</think>")[-1]     # drop the model's "thinking" part
    return answer.strip()
