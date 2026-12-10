# Embeddings in RAG:

## 1. Quick Key Takeaways

* **What an embedding is:** A list of numbers (a vector) that captures the meaning of text. Texts with similar meanings get similar lists of numbers, and you don't need to memorize the actual numbers.
* **Why use numbers:** Computers are great at comparing numbers, which lets them match **meaning** rather than just exact words (for example, matching `"coding language"` with `"programming language"` instead of saying "No Match").
* **Where embeddings come from:** You don't build embedding models from scratch—you pass text into a pre-trained embedding model and get back a list of numbers.
* **Dimensions:** Terms like `384-`, `768-`, or `1536-dimensional` embeddings simply mean how many numbers are in that list; focus on using them well rather than memorizing sizes.
* **How it fits into your workflow:** Your overall flow stays the same (**Question → Search → Best Document**)—only the search compares meanings instead of exact words.
* **Meaning vs. exact match:** Closely related or associated ideas (like *Car* and *Automobile*, *Teacher* and *Professor*, or *Doctor* and *Hospital*) sit closer together, while unrelated things (like *Pizza* and *Database*) stay far apart.

---

## 2. What Is an Embedding?
An **embedding** is just a list of numbers (called a **vector**) that represents the *meaning* of a piece of text.
* `"Python"` might turn into something like `[0.21, -0.55, 0.87, ...]`
* `"Programming Language"` might turn into something like `[0.24, -0.53, 0.84, ...]`

You never need to memorize these numbers. What matters is simple: **similar meanings produce similar lists of numbers.**

### Why Turn Words Into Numbers?
Computers are very good at doing math and comparing numbers, not "feeling" language the way humans do. Once text is converted into numbers, a computer can easily answer questions like:
* How similar are these two sentences?
* Which paragraph is closest to what the user asked?
* Which document is the best match for this search?

Without embeddings, a computer only looks for **matching words**. With embeddings, it compares **meanings**.

### Keyword Search vs. Embedding Search
* **Keyword Search (word matching):**
  * Question: `coding language`
  * Document: `programming language`
  * Result: **No Match** (because the exact words don't line up).
* **Embedding Search (meaning matching):**
  * Question meaning: `coding language`
  * Document meaning: `programming language`
  * Result: **Highly Similar** (because both refer to the same idea).

### Do You Build Embedding Models Yourself?
**No.** Just like you don't train a large language model from scratch for a normal app, you don't build your own embedding model. You use an existing **pre-trained embedding model**:

```text
Text  ──▶  [ Pre-trained Embedding Model ]  ──▶  Vector (List of Numbers)
```

## What is Cosine Similarity and why is it used in RAG?

The technique to compare embeddings are called **Cosine Similarity**. It produces a score that tells us how similar 2 vectors (embedding1, embedding2) are.

Cosine Similarity is a mathematical technique used to measure how similar two vectors are by comparing the angle between them. In RAG, embeddings of user questions are compared with document embeddings using cosine similarity to identify and retrieve relevant information.
to calculate cosine similarity use `NumPy`. Install it `pip install numpy`

Remember:
- Embeddings convert text into numbers (vectors).
- Cosine Similarity compares two vectors.
- It helps Semantic Search find information with similar meanings.

Remember this simple example:
- Embeddings = Creating coordinates for words.
- Cosine Similarity = Comparing the direction of those coordinates.
- Semantic Search = Finding the most relevant information.
- RAG = Giving that information to the AI model to answer the question.

# Day-06 - What we tried

- Loaded .txt files from Day-06/KNOWLEDGE into a dictionary ({filename: content}).
- Checked if a user's keyword or phrase appeared directly in the file name or text (question in content or question in filename).
- Returned the first matching file—which misses related words (like "coding" when the text says "programming") and doesn't rank multiple matching documents.

## We Tried Next (Embeddings & Cosine Similarity)
- Used the `nomic-embed-text` embedding model to turn sample sentences into numeric vectors (Python lists of floats) and checked their types, lengths, and exact equality across a dictionary of embeddings.
- Wrote a cosine_similarity function using NumPy to compare vector directions (dividing the dot product by vector magnitudes) so two texts can be scored by semantic similarity rather than exact wording or raw number size.
- Connect embedding generation and cosine_similarity across all candidate documents or chunks instead of comparing just one document.
- Rank the similarity scores to pick the best match(es) and pass that retrieved context along with the user's question to the chat model (client.chat.completions.create) so it answers from the provided context.

![DAY-06](/assets/DAY-06.png)

## Current Limitations
Only returns one document instead of handling answers spread across multiple files or ranking all matches cleanly.

Embeds whole files at once, which does not scale well for large documents (like 200-page files) and returns full documents instead of smaller, relevant paragraphs.

Recomputes embeddings every run instead of saving/caching them in a persistent vector store, and still relies on basic similarity without upgrades like chunking, top-k retrieval, reranking, metadata filtering, or hybrid search.