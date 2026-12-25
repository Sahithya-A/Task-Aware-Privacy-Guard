
def protect_text(original_text, relevance_results):
    """
    Masks sensitive entities classified as MASK.

    Args:
        original_text (str): Original user input.
        relevance_results (list): Entities with start, end,
                                  action and reason.

    Returns:
        str: Privacy-protected text.
    """

    if not isinstance(original_text, str):
        raise TypeError("original_text must be a string")

    if not isinstance(relevance_results, list):
        raise TypeError("relevance_results must be a list")

    spans_to_mask = []

    for item in relevance_results:

        required_fields = {"entity", "type", "start", "end", "action"}

        if not required_fields.issubset(item):
            raise ValueError("An entity is missing required fields")

        start = item["start"]
        end = item["end"]
        entity = item["entity"]
        entity_type = item["type"]
        action = item["action"]

        if not isinstance(start, int) or isinstance(start, bool):
            raise ValueError("Entity start must be an integer")

        if not isinstance(end, int) or isinstance(end, bool):
            raise ValueError("Entity end must be an integer")

        if start < 0 or end <= start or end > len(original_text):
            raise ValueError(f"Invalid entity position: {start}, {end}")

        # Confirm that the span actually points to the detected entity.
        if original_text[start:end] != entity:
            raise ValueError(
                f"Entity position mismatch for {entity!r}"
            )

        if action not in {"MASK", "RETAIN"}:
            raise ValueError(f"Unknown action: {action}")

        if action == "MASK":
            spans_to_mask.append(
                (start, end, f"[{entity_type}]")
            )

    # Sort from right to left to preserve earlier character positions.
    spans_to_mask.sort(key=lambda span: span[0], reverse=True)

    protected_text = original_text

    previous_start = len(original_text)

    for start, end, replacement in spans_to_mask:

        # Reject overlapping entity spans.
        if end > previous_start:
            raise ValueError("Overlapping entity spans detected")

        protected_text = (
            protected_text[:start]
            + replacement
            + protected_text[end:]
        )

        previous_start = start

    return protected_text
