# Day 05: Document Reading & Intro to RAG

## Overview
On Day 05, we built Python logic to read local file contents dynamically and feed them into an AI model for context-aware processing (such as summarization).

---

## The Workflow Process
1. **Retrieve the Data:** Read target files (e.g., `.txt`) using Python file operations.
2. **Prepare a Good Prompt:** Inject the file content into an engineered prompt template.
3. **Reason Over Data:** Pass the context and user query to the AI model.
4. **Present the Result:** Output the AI-generated answer or summary back to the user.

## <span style="color: #0d9488;">**AI-Assistant knows how to read files using Python logic**</span>

---

## Key Limitations of Direct File Reading

While passing entire files works well for small documents, it breaks down at scale:

* **Context Window Limits:** Large Language Models (LLMs) have maximum token/context limits. A 750-page file (e.g., `python_book.txt`) simply cannot fit into a single API request.
* **Cost & Speed:** Even when large context windows are supported, sending hundreds of pages per query is extremely slow and expensive.
* **Information Retrieval at Scale:** In real-world enterprise setups with thousands of files (e.g., 2,000 PDFs, 5,000 Word docs, 20,000 meeting notes), an AI cannot read everything to answer a simple targeted question like *"What did we decide about the cloud migration project?"*.

---

## Solution: Retrieval-Augmented Generation (RAG)

To overcome LLM context limits, high API costs, and massive data volumes, modern AI architecture uses **RAG (Retrieval-Augmented Generation)**. 

Instead of feeding entire document libraries to the model, RAG enables the system to:
1. Search and retrieve *only* the specific relevant pages or paragraphs.
2. Inject just those relevant chunks into the prompt for the AI to reason over.