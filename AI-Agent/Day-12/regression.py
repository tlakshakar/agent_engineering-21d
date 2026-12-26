"""Which existing tests should QA re-run for a new user story?"""
from pathlib import Path

from common import load_test_cases, ask_model
from retriever import hybrid_search

# Press Enter to accept the value shown in [brackets].
story_file = input("User story file [Requirements/USER_STORY.txt]: ") or "Requirements/USER_STORY.txt"
test_folder = input("Test case folder [Documents]: ") or "Documents"

# Step 1: read the user story and the test cases
story = Path(story_file).read_text(encoding="utf-8")
test_cases = load_test_cases(test_folder),
print(test_cases)

# Step 2: ask the model which existing features this story could break
answer = ask_model(
    "User story:\n" + story +
    "\n\nList the EXISTING features this change could break. "
    "Do not list the new feature. One feature per line, no other text."
)
features = answer.splitlines()

# Step 3: for each feature, search for related tests
regression_list = []

for feature in features:
    if feature.strip() == "":
        continue                                   # skip empty lines

    matches = hybrid_search(query=feature, chunks=test_cases, top_k=15)

    test_text = ""
    for match in matches:
        test_text = test_text + match["text"] + "\n\n"

    # Step 4: ask the model which of those tests really belong to the feature
    answer = ask_model(
        "Feature: " + feature + "\n\nTest cases:\n" + test_text +
        "Reply with only the TC IDs that test this feature, separated by commas, or NONE."
    )
    words = answer.replace(",", " ").split()

    print("\n" + feature)
    found = False
    for match in matches:
        tc_id = match["text"].split()[2]           # "TC ID: CART-001 ..." -> CART-001
        if tc_id in words:                         # ignores IDs the model made up
            print("  ", tc_id)
            found = True
            if tc_id not in regression_list:
                regression_list.append(tc_id)

    if not found:
        print("   No existing test found")

# Step 5: show the final list
print("\nTests to re-run:", len(regression_list))
print(", ".join(regression_list))
