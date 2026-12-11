from datetime import datetime
import random
import secrets
import string
import re
import os

# ##################################################################

def get_current_time():
    """Return the current date and time."""

    return datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")

# ##################################################################


def roll_dice():
    """Return a random number between 1 and 6."""

    return random.randint(1, 6)

# ##################################################################


def generate_password(length=12):
    """Generate a secure random password."""

    characters = (
        string.ascii_letters +
        string.digits +
        string.punctuation
    )

    password = ""

    for _ in range(length):
        password += secrets.choice(characters)

    return password

# ##################################################################

def extract_filename(user_input):
    match = re.search(r"\b[\w\-]+\.(?:txt|md|csv|json|log|pdf)\b", user_input)

    if match:
        return match.group(0) # pulls out the exact full text that matched the pattern (for example, "file_content.txt").
    else:
        return None
    

def read_text_file(user_input):
    """Read file"""
    filename=extract_filename(user_input)
    BASE_DIR=os.path.dirname(os.path.abspath(__file__)) # __file__ is a special Python variable holding the path of the current script
    if filename:
        file_path = os.path.join(BASE_DIR,"data",filename)
    else:
        return None
    
    try:        
        with open(file_path,"r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return f"Error: File {filename} not found at {file_path} location!"
    
# ##################################################################

def calculator(a: float, b: float, operation: str):
    """Calculate the result of adding, subtracting, multiplying, or dividing two numbers.

    Args:
        a: The first number.
        b: The second number.
        operation: One of 'add', 'subtract', 'multiply', or 'divide' (or symbols '+', '-', '*', '/').

    Returns:
        The calculation result as a string, or an error message if invalid or dividing by zero.
    """
    op = operation.strip().lower()

    if op in ("add", "+", "plus"):
        return a + b
    elif op in ("subtract", "sub", "-", "minus"):
        return a - b
    elif op in ("multiply", "mul", "*", "x", "times"):
        return a * b
    elif op in ("divide", "div", "/", "over"):
        if b == 0:
            return "Error: Cannot divide by zero."
        return a / b
    else:
        return f"Error: Unsupported operation '{operation}'."
    
    
# print(calculator(10, 5, "+"))         # 15
# print(calculator(10, 5, "subtract"))  # 5
# print(calculator(10, 5, "*"))         # 50
# print(calculator(10, 0, "/"))         # Error: Cannot divide by zero.

# ##################################################################
