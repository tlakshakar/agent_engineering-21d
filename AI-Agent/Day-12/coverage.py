"""Is each point of the user story tested by some test case?"""
from pathlib import Path

from common import load_test_cases, ask_model
from retriever import hybrid_search

# Press Enter to accept the value shown in [brackets].
story_file = input("User story file [Requirements/USER_STORY.txt]: ") or "Requirements/USER_STORY.txt"
test_folder = input("Test case folder [Documents]: ") or "Documents"

story = Path(story_file).read_text(encoding="utf-8")
test_cases = load_test_cases(test_folder)

# Step 1: pick the requirement points out of the user story
requirements = []
section = ""

for line in story.splitlines():
    if line.startswith("#"):
        section = line.strip("# ")                 # remember the current heading

    if section.startswith("AC-") and line.startswith("- "):
        requirements.append(section + " - " + line[2:])

    if line.startswith("| BR-"):
        requirements.append(line.strip("| "))

print("Requirement points found:", len(requirements))

# Step 2: check the points one by one
for requirement in requirements:
    matches = hybrid_search(requirement, test_cases, top_k=5)

    test_text = ""
    for match in matches:
        test_text = test_text + match["text"] + "\n\n"

    answer = ask_model(
        "Requirement: " + requirement + "\n\nTest cases:\n" + test_text +
        "Which test cases check this requirement? "
        "Reply with their TC IDs and say FULL or PARTIAL, or reply NONE. "
        "Similar words about a different feature do not count."
    )

    print("\n" + requirement)
    print("  ->", answer)
