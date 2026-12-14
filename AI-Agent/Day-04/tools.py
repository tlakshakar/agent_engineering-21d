from datetime import datetime
import secrets # python provide a way to generate a random values and this 'secrets' is used for security related purpose like password, APIs, etc.,
import string
import random # python provide a way to generate a random values

# Each function defined here performs individual task and it can be tested independently.
# Each function can be reused in future projects

# Here, on Day-04, Python code will decide when to call individual function based on user's request.
# Later we'll replace manual decision-making with true AI tools selection, where LLM itself chooses the appropriate tool.

def get_current_time():
    """Return the current date and time"""
    # datetime.now() - Value comes from computer's system clock
    return datetime.now().strftime("%d-%m-%Y %H:%M:%S %p")

def roll_dice():
    """Return a random number between 1 to 6"""
    return random.randint(1,6)

def generate_password(length=12):
    """Generate a password"""
    characters: str = string.ascii_letters + string.digits + string.punctuation # builds a single string containing all standard ASCII letters (uppercase and lowercase), digits (0–9), and punctuation symbols
    password=""
    for _ in range(1, length+1):
        password = password + secrets.choice(characters) # secrets.choice(): picks one random character from the `characters` string using a cryptographically secure random number generator
    return password

# if __name__ == "__main__":
#     print(get_current_time())
#     print(roll_dice())
#     print(generate_password())