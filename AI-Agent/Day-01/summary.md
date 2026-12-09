# <span style="color: #2563eb;">Day 01: Building an AI Assistant with Python & Ollama</span>

An AI Model (Artificial Intelligence Model) is a computer program that has learned patterns from data and uses that learning to answer questions, make predictions, or perform tasks. An AI model is a computer program that learns patterns from training data. Once trained, it can use that knowledge to perform tasks such as answering questions, generating content, recognizing images, or making predictions

Let's understand it with a simple example.

**Real-world example**
Imagine you want to teach a child to identify cats and dogs.
1. You show the child 1,000 pictures of cats and dogs.
2. The child observes their features, such as ears, eyes, face, and body shape.
3. After seeing enough examples, the child learns to recognize the difference.
4. Now, when you show a new picture, the child can identify whether it is a cat or a dog.

**Examples of AI models**
| AI Model | What it does |
| :--- | :--- |
| GPT | Understands questions and generates text |
| Gemini | Understands and generates text, images and more |
| Claude | Understands and generates text |
| YOLO | Detects objects in images |
| BERT | Understands relationships between words in text |

**What is an AI model in QA testing?**
Let's take an example.

You provide a requirement:

`As a user, I should be able to log in using my email and password.`

An AI model can analyze this requirement and generate:
- Positive test cases – Login with valid credentials.
- Negative test cases – Login with an incorrect password.
- Boundary test cases – Password with minimum and maximum allowed length.
- Edge cases – Login with an empty email or password.
Here, the AI model uses patterns learned during training to understand your requirement and generate relevant test cases.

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