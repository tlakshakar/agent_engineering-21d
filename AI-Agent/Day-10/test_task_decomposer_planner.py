from agent.task_decomposition_planner import decompose_task


user_request = (
    "Send an email to priya with current time"
    # "Get the current time, generate a secure password, and explain Python."
    # "Read shopping_list.txt, calculate 10 plus 20, tell me the current date and time, check whether 10 is even or odd, roll a dice, and generate a 16-character password."
)


tasks = decompose_task(user_request)


print("\nTask Plan")
print("---------")

for task in tasks:
    print("-", task)


# OUTPUT:
# -------
# Task Plan
# ---------
# - Retrieve current time using datetime module
# - Generate secure password with secrets module
# - Explain basics of Python
# 
# 
# 
# Task Plan
# ---------
# - Read shopping_list.txt
# - Calculate 10 plus 20
# - Get current date and time
# - Check if 10 is even or odd
# - Roll a dice
# - Generate a 16-character password