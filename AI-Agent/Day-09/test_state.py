# This is just a test file to test whether state.py works or fail

from agent.state import *

state = create_state("Generate a password and tell me the current time.")

print("Initial State")
print(state)

add_action(
    state,
    "generate_password"
)

record_observation(
    state,
    "generate_password",
    "Password : X#8Lm@4P"
)

next_step(state)

print("\nState After One Iteration")
print(state)

finish(
    state,
    "Password : X#8Lm@4P\nCurrent Time : 10:35 AM"
)

print("\nFinal State")
print(state)

# Output:
# =======
# Initial State
# {'user_request': 'Generate a password and tell me the current time.', 'current_step': 0, 'max_steps': 5, 'actions': [], 'observations': [], 'finished': False, 'final_answer': ''}

# State After One Iteration
# {'user_request': 'Generate a password and tell me the current time.', 'current_step': 1, 'max_steps': 5, 'actions': ['generate_password'], 'observations': [{'step': 0, 'action': 'generate_password', 'observation': 'Password : X#8Lm@4P'}], 'finished': False, 'final_answer': ''}

# Final State
# {'user_request': 'Generate a password and tell me the current time.', 'current_step': 1, 'max_steps': 5, 'actions': ['generate_password'], 'observations': [{'step': 0, 'action': 'generate_password', 'observation': 'Password : X#8Lm@4P'}], 'finished': True, 'final_answer': 'Password : X#8Lm@4P\nCurrent Time : 10:35 AM'}