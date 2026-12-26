# Purpose: Checks whether an expected chunk ID is present in a list of retrieved results.


def evaluate_retrieval(results, expected_chunk_id, expected_source=None):
    """Test check: is the expected chunk among the retrieved results?

    Pass expected_source when indexing several files.
    """
    return any(
        r["chunk_id"] == expected_chunk_id
        and (expected_source is None or r["source"] == expected_source)
        for r in results
    )