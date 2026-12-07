from tools import generate_password, get_current_time, roll_dice, read_file
import re       # Regular Expression

# This file is a tool_manager whose job is to select right tool as per user request

# Define keywords for each functionality
actions:dict[str, list[str]] = {
    "time": ["time", "clock", "date", "today", "current time"],
    "dice": ["dice", "die", "roll", "random number"],
    "password": ["password", "passcode", "pass code", "secret code"]
}

def extract_filename(text: str) -> str | None:
    match = re.search(
        r"\b[\w\-]+\.(?:txt|md|csv|json|log|pdf)\b", text
    )
    return match.group(0) if match else None # pulls out the exact full text that matched the pattern (for example, "file_content.txt").


def execute_tool(user_input:str, filename:str | None = None):
    text = user_input.strip().lower()
    
    if any(text in user_input for text in actions["time"]):
        return get_current_time()
    
    elif "passcode" in text or "password" in text or "pass code" in text or "secret code" in text:
        return generate_password()
    
    elif "dice" in text or "die" in text or "roll" in text or "random number" in text:
        return f"You rolled {roll_dice()}"
    
    elif text.startswith(("summarize", "explain", "overview", "main point")) and filename is not None:
        return read_file(filename)
    
    return None

# To test if tool_manager.py works
# if __name__ == "__main__":
    # print(execute_tool("What time is it?"))
    # print(execute_tool("Roll a dice"))
    # print(execute_tool("Generate a password"))
    # print(execute_tool("summarize"))