# Purpose: Splits raw text into smaller overlapping word chunks with source and chunk ID metadata.


def create_chunks(  # Define a function to split text into chunks.
    text,  # The full input text to split.
    source,  # The name or label of the document the text came from.
    chunk_size=200,  # How many words each chunk should contain by default.
    overlap=50,  # How many words overlap between one chunk and the next.
):

    words = text.split()  # Break the text into a list of words separated by whitespace.

    chunks = []  # Create an empty list to store the finished chunk dictionaries.

    start = 0  # Start reading words from index 0.
    chunk_id = 0  # Start numbering chunks from 0.

    while start < len(words):  # Keep looping while there are still words left from 'start'.

        end = start + chunk_size  # Calculate the end index for the current chunk slice.

        chunk_text = " ".join(words[start:end])

        chunks.append({  # Add a dictionary for this chunk to the chunks list.
            "text": chunk_text,  # Store the chunk's text content.
            "source": source,  # Store which document this chunk came from.
            "chunk_id": chunk_id,  # Store the sequential ID number of this chunk.
        })

        chunk_id += 1  # Increase the chunk ID by 1 for the next chunk.

        start += chunk_size - overlap  # Move 'start' forward, stepping back by 'overlap' words to keep context.


    # Return the full list of chunk dictionaries.
    # chunks ==> [ 
    #   {"text": "Python Programming...", "source": "python.txt", "chunk_id": 0}, 
    #   {"text": "...", "source": "python.txt", "chunk_id": 1}, ... 
    # ]
    
    return chunks

# full list of chunk dictionaries
# [
    # {
        # source:   python.txt,
        # chunk_id: 1
        # text:     Python Programming Language Introduction to Python Python is a high-level, general-purpose programming language known for its simple syntax and readability. It was designed to make programming easier to learn and easier to maintain. Python programs are usually shorter and more readable than equivalent programs written in many other programming languages. Python is widely used in software development, automation, data analysis, artificial intelligence, machine learning, scientific computing, web development, testing, and education. Its large ecosystem of libraries and frameworks makes it useful for both beginners and professional software developers. Python was created by Guido van Rossum. The first public release of Python appeared in 1991. Python was designed with an emphasis on code readability and developer productivity. Over the years, Python has evolved into one of the most widely used programming languages in the world. Python is an interpreted language. In a typical Python program, the Python interpreter reads and executes the program. Python uses indentation to define blocks of code rather than relying on braces to define blocks. This makes the visual structure of Python programs particularly clear. Features of Python Python has several important features that make it popular. First, Python has a simple and readable syntax. A programmer
    # },
    # {
        # source:   python.txt,
        # chunk_id: 2
        # text:     the program. Python uses indentation to define blocks of code rather than relying on braces to define blocks. This makes the visual structure of Python programs particularly clear. Features of Python Python has several important features that make it popular. First, Python has a simple and readable syntax. A programmer can often express an idea with relatively few lines of code. Second, Python supports multiple programming paradigms. It supports procedural programming, object-oriented programming, and functional programming. Third, Python has a large standard library. The standard library provides modules for tasks such as file handling, mathematics, dates and times, operating system operations, networking, and data processing. Fourth, Python has a very large ecosystem of third-party packages. Developers can install additional packages using tools such as pip. Fifth, Python is cross-platform. Python programs can generally be developed and executed on operating systems such as Windows, Linux, and macOS. Sixth, Python is widely used in artificial intelligence and machine learning. Many popular AI libraries and frameworks provide Python interfaces. Python Variables and Data Types A variable in Python is a name that refers to a value. Python does not require the programmer to explicitly declare the type of a variable before assigning a
    # },
    # {}.
    # {},
    # {}
# ]