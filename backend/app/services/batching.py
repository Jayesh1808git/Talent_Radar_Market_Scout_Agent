def split_into_batches(
    jobs: list[dict],
    batch_size: int = 50,
) -> list[list[dict]]:
    """
    Split job postings into smaller batches.

    Example:
    230 jobs with batch_size=50 produces 5 batches.
    """

    if batch_size <= 0:
        raise ValueError("Batch size must be greater than zero.")

    batches = []

    for start in range(0, len(jobs), batch_size):
        batch = jobs[start:start + batch_size]
        batches.append(batch)

    return batches