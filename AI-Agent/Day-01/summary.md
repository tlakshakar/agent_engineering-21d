# <span style="color: #2563eb;">Day 01: Building an AI Assistant with Python & Ollama</span>

Today we learned what an **AI Assistant** is and how to build one using **Python**. 

Let's create an <span style="color: #2563eb;">**Interactive Conversation**</span> AI-Assistant. 

## <span style="color: #0d9488;">1. Initial Script (`hello_ai.py`)</span>
We created `hello_ai.py` to connect to a local **Ollama** model, send a prompt, and print the response.

> [!WARNING]
> **Key Limitation — No Memory:** Each API call is independent and stateless. The AI model receives only the current question and has **no memory of previous messages** or past turns. In the initial script, asking a new question meant manually editing the `content` field each time.

## <span style="color: #7c3aed;">2. Interactive Chat Loop</span>
To improve usability, we created a separate script that acts like a continuous chat loop—listening for user input and responding until the user types <span style="color: #dc2626;">`"quit"`</span>.

> [!NOTE]
> Even with an interactive loop keeping the program running, each message is still sent independently—meaning the model still does not retain conversation history across turns until we pass past messages back.



## <span style="color: #0d9488;">**AI-Assistant can answer questions**</span>