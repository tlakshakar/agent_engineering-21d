# What is RAG ?
RAG stands for Retrieval-Augmented Generation.

**RAG is a technique that allows an AI model to search for relevant information from external documents or knowledge sources before generating an answer.**

**Real-world example**

Imagine you join a company as a new employee.

```
You don't know the company's leave policy.

You ask an AI Assistant: "What is the company's annual leave policy?"

You ask an assistant who:
1. Searches your company's leave policy document.
2. Finds the relevant section.
3. Reads the information.
4. Gives you an answer based on that document
```

**Note: AI never sees the entire knowledge base. It sees only the relevant information.**

## How does RAG work?

Let's break it down into four simple steps.
1. Step 1: User asks a question
   
   Example: What is the maximum order quantity allowed?
2. Step 2: Retrieve relevant information from document
   
   RAG searches the available knowledge base, such as business rules, API documentation, requirements or user guides.
3. Step 3: Give information to the AI model (Chat GPT, Gemini, Groq, etc.,)
   
   The retrieved information is provided to the LLM along with the user's question.
4. Step 4: Generate an answer
   
   The LLM uses the retrieved information to generate an answer based on the available documents.

![How_RAG_Works](/assets/How_RAG_Works.png)

## Why do we use RAG?
The biggest reason is that an AI model doesn't automatically know your company's private or latest information.

For example, imagine your company has:
- 500 pages of API documentation.
- 100 business requirement documents.
- 50 user-flow documents.
- Thousands of Jira tickets.

You want AI to answer questions using this information.

RAG helps solve this problem.

## How is RAG used in QA Testing?
This is where RAG becomes very useful for a QA Architect.

Imagine you are testing an e-commerce application.

Your company has the following documents:
- Business requirements
- API documentation
- UI user flows
- Business rules
- Existing test cases
- Defect history
You want an AI-powered QA assistant that understands your application before generating test cases.

Without RAG, you may need to manually provide all relevant information in every conversation.

With RAG, the AI assistant can retrieve the relevant information automatically.

## Practical QA use cases

**1. Requirement Analysis**

- AI retrieves business rules and existing requirements to identify missing acceptance criteria, unclear requirements and edge cases.

**2. Test Case Generation**

- AI retrieves relevant user flows and business rules and generates positive, negative and boundary test cases.

**3. API Testing**

- AI retrieves API specifications and generates API test scenarios, including request validation, response validation and error handling.

**4. Automation Code Generation**

- AI retrieves existing framework guidelines, coding standards, selectors and reusable methods to generate code consistent with your framework.

**5. Defect Analysis**

- AI retrieves historical defects and known issues to identify similar problems and suggest possible investigation areas.

**6. Regression Test Selection**

- AI retrieves impacted functionality, existing test cases and defect history to recommend relevant regression tests.

---

# Embeddings and Semantic Search

Let's understand Embeddings and Semantic Search using a simple real-world example and then connect them to RAG and QA Testing.

These two concepts are important because they help RAG understand what information to retrieve from your knowledge base.

## What are Embeddings?
Embeddings are a way of converting text, images or other data into numbers so that AI can understand their meaning and compare them. **It is simply a list of numbers that represents the meaning of some text**

Let's understand with an example.

Imagine you have these three sentences:
1. "How can I reset my password?"
2. "I forgot my password. How do I change it?"
3. "What is the maximum order quantity?"

*A human can easily understand that sentences 1 and 2 have similar meanings, even though they use different words.*

**But computers need a way to represent and compare their meanings.** This is where **embeddings** help.

**Example: Converting text into embeddings**

```
Sentence 1: "How can I reset my password?"
Embedding (illustrative numbers): [0.82, 0.34, 0.91, 0.25, ...]

Sentence 2: "I forgot my password. How do I change it?"
Embedding (illustrative numbers): [0.80, 0.36, 0.89, 0.28, ...]

Sentence 3: "What is the maximum order quantity?"
Embedding (illustrative numbers): [0.12, 0.75, 0.21, 0.93, ...]
```

Imagine we could draw meanings on paper. It might look like this.

| Words / Concepts | Visualization |
|---|---|
| - Car<br>- Automobile<br>- Vehicle<br><br>- Python<br>- Programming<br>- Coding<br><br>- Pizza<br>- Restaurant<br>- Food | ![word_embeddings](/assets/word_embeddings.png) |

![Embeddings_in_RAG_ Complete_Flow](/assets/Embeddings_in_RAG_Complete_Flow.png)


# <span style="color: #eb2546;">How it fits into your workflow: Your overall flow stays the same (`Question → Search → Best Document`)—**only the search compares "meanings" instead of exact words**.</span>

## Why do we need Embedding Model

Because computers cannot natively understand raw text or "meaning"—they work with numbers—and simple keyword matching misses related ideas written with different words.

- An embedding model turns words, sentences, or documents into lists of numbers (vectors) so math and similarity checks can find what is relevant. 
- A user might ask for "coding language" while a document says "programming language." Exact keyword search can miss it, whereas embeddings place similar meanings close together.
- Related or associated concepts (like Doctor and Hospital, or remote work and work from home) sit closer in vector space than unrelated topics (like Pizza and Database).
- Before a chat model can answer a question using your data, the embedding model helps retrieve the most relevant chunks or documents quickly.

In short, the embedding model finds the right information by meaning, and the chat model uses that information to write the final answer.