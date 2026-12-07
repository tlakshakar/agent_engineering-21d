from tools import generate_password, get_current_time, roll_dice
# This file a tool_manager whose job is to select right tool as per user request

# Define keywords for each functionality
actions:dict[str, list[str]] = {
    "time": ["time", "clock", "date", "today", "current time"],
    "dice": ["dice", "die", "roll", "random number"],
    "password": ["password", "passcode", "pass code", "secret code"]
}

def execute_tool(user_input):
    text = user_input.strip().lower()
    
    if any(text in user_input for text in actions["time"]):
        return get_current_time()
    elif "passcode" in text or "password" in text:
        return generate_password()
    elif "dice" in text or "die" in text:
        return f"You rolled {roll_dice()}"
    
    return None

# To test if tool_manager.py works
# if __name__ == "__main__":
#     print(execute_tool("What time is it?"))
#     print(execute_tool("Roll a dice"))
#     print(execute_tool("Generate a password"))
#     print(execute_tool("Explain Python"))