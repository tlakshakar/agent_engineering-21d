# This is a temporary file just to test memory.py

from memory import (
    create_database,
    save_memory,
    search_semantic_memories
)


create_database()

# save_memory(
#     "My name is Tanuj.",            # user_message
#     "Nice to meet you, Tanuj."      # assistant_message
# )

# save_memory(
#     "I am learning Python.",                    # user_message
#     "Python is useful for AI development."      # assistant_message    
# )

# save_memory(
#     "I am learning about MCP.",                     # user_message
#     "MCP allows AI applications to use tools."      # assistant_message
# )

# save_memory(
#     user_message="What database should I use for a small local Python app?",
#     assistant_message="SQLite is great for small local Python apps because it requires no separate server."
# )
# save_memory(
#     user_message="How do I bake sourdough bread at home?",
#     assistant_message="Start with an active sourdough starter, mix flour, water, and salt, and bake in a preheated Dutch oven."
# )


results = search_semantic_memories(
    "Any recommendations for local storage in Python?"
)

print("\nRelevant Memories")
print("-----------------")

for result in results:
    print(f"Score: {result['score']:.4f} | Saved at: {result['created_at']}")
    print("\nScore:", result["score"])
    print("User:", result["user_message"])
    print("Assistant:", result["assistant_message"])