# Purpose: Checks whether an expected chunk ID is present in a list of retrieved results.


def evaluate_retrieval(  # Define a helper function to check if the target chunk was retrieved.
    results,  # List of retrieved result dictionaries (each expected to have "chunk_id").
    expected_chunk_id,  # The chunk_id known or expected to contain the answer.
):

    retrieved_ids = [  # Build a list of chunk IDs from the retrieved results.
        result["chunk_id"]  # Extract 'chunk_id' from each result dictionary.
        for result in results  # Loop over every item in 'results'.
    ]

    return (  # Return True if 'expected_chunk_id' is in 'retrieved_ids', otherwise False.
        expected_chunk_id  # Target chunk ID to look for.
        in retrieved_ids  # Membership check against retrieved IDs.
    )