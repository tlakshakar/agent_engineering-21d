# This is a temporary file just to test memory.py

from memory import (
    create_database,
    save_memory,
    search_semantic_memories
)


create_database()

save_memory(
    "My name is Tanuj.",            # user_message
    "Nice to meet you, Tanuj."      # assistant_message
)

save_memory(
    "I am learning Python.",                    # user_message
    "Python is useful for AI development."      # assistant_message    
)

save_memory(
    "I am learning about MCP.",                     # user_message
    "MCP allows AI applications to use tools."      # assistant_message
)


results = search_semantic_memories(
    "MCP allows?"
)

print("\nRelevant Memories")
print("-----------------")

for result in results:
    print("\nScore:", result["score"])
    print("User:", result["user_message"])
    print("Assistant:", result["assistant_message"])