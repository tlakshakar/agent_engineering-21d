from datetime import datetime  # Import datetime class to fetch and format the current date and time.
from fastmcp import FastMCP    # Import FastMCP class used to build an MCP server and register tools.
import random                  # Import random module for non-cryptographic pseudo-random numbers (dice roll).
import secrets                 # Import secrets module for cryptographically secure random selection (passwords).
import string                  # Import string module for prebuilt character sets (letters, digits, punctuation).
import os, re

mcp = FastMCP("Server")  # Create a FastMCP server instance named "Server".

@mcp.tool()
def read_File(filename: str):
    """
    Read the contents of a text file from the data folder.
    Args:
        filename: Name of the file to read, including its extension.
    """

    BASE_DIR=os.path.dirname(os.path.abspath(__file__)) # __file__ is a special Python variable holding the path of the current script
    file_path = os.path.join(BASE_DIR,"data",filename)
    
    if not os.path.isfile(file_path):
        return f"Error: {filename} not exist."
    
    with open(file_path,"r",encoding="utf-8") as file:
        return file.read()

@mcp.tool()  # Register calculate below as an MCP tool
def calculate(a, b, operation: str):
    """
    Calculate the result of adding, subtracting, multiplying, or dividing two numbers
    Args:
        a: The first number.
        b: The second number.
        operation: One of 'add', 'subtract', 'multiply', or 'divide' (or symbols '+', '-', '*', '/').

    Returns:
        The calculation result as a string, or an error message if invalid or dividing by zero.
    """
    
    match operation:
        case "add" | "+" | "plus":
            return a + b  # Return sum of a and b.
        case "minus" | "-" | "subtract":
            return a - b  # Return difference (a minus b).
        case "divide" | "/" | "division" | "div":
            if b == 0:
                return "Error: Division by zero is not allowed."
            return a / b  # Return quotient (a divided by b).
        case "multiply" | "*" | "product" | "x" | "times":
            return a * b  # Return product of a and b.
        case _:
            return f"Error: Unsupported operation '{operation}'."

        
@mcp.tool()
def current_time():
    """Return the current date and time."""

    return datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"  # Format pattern: day-month-year hours:minutes:seconds (24-hour clock).
    ) 


@mcp.tool()
def check_even_number(number:int):
    """
    Check whether a given number is even or odd.
    
    Args:
        number: The integer to check
    Return:
        A message indicating whether the number is even or odd.
    """
    
    if number % 2 == 0:
        return f"{number} is an even number."
    else:
        return f"{number} is an odd number."


@mcp.tool()  # Register roll_dice below as an MCP tool.
def roll_dice():

    """Roll a six-sided dice."""

    return random.randint(1,6)  # Return a random integer between 1 and 6 inclusive.



@mcp.tool()  # Register generate_password below as an MCP tool with default length 12.
def generate_password(length: int = 12):

    """
    Generate a secure password.
    """

    alphabet = (  # Combine character sets into a single string of allowed password characters.
        string.ascii_letters  # Add lowercase (a-z) and uppercase (A-Z) ASCII letters.
        + string.digits  # Add numeric digits (0-9).
        + string.punctuation  # Add punctuation/special symbols.
    )

    return "".join(
        secrets.choice(alphabet)  # Pick one cryptographically secure random character from alphabet.
        for _ in range(length)  # Repeat character selection `length` times using a generator expression.
    )

if __name__ == "__main__":
    print("Starting MCP server..")
    mcp.run()  # Start the MCP server event loop and listen for client requests.