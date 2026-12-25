
from difflib import SequenceMatcher


def verify_protected_text(
    protected_text,
    detector_function,
    relevance_results=None
):
    """
    Rescans protected text and distinguishes intentionally retained PII
    from detectable residual PII.

    Uses fuzzy matching for PERSON entities to account for minor OCR errors.
    Other entity types require exact matching.
    """

    if not isinstance(protected_text, str):
        raise TypeError("protected_text must be a string")

    if not callable(detector_function):
        raise TypeError("detector_function must be callable")

    if relevance_results is not None and not isinstance(relevance_results, list):
        raise ValueError("relevance_results must be a list")

    detected_entities = detector_function(protected_text)

    if not isinstance(detected_entities, list):
        raise ValueError("Detector must return a list")

    validated_entities = []

    for item in detected_entities:
        if not isinstance(item, dict):
            raise ValueError("Each detected entity must be a dictionary")

        required_fields = {"entity", "type", "start", "end"}

        if not required_fields.issubset(item):
            raise ValueError("Detector output is missing required fields")

        start = item["start"]
        end = item["end"]

        if (
            not isinstance(start, int)
            or isinstance(start, bool)
            or not isinstance(end, int)
            or isinstance(end, bool)
            or start < 0
            or end <= start
            or end > len(protected_text)
        ):
            raise ValueError("Invalid residual entity positions")

        if protected_text[start:end] != item["entity"]:
            raise ValueError("Residual entity position mismatch")

        validated_entities.append(item.copy())

    retained_entities = []

    if relevance_results is not None:
        retained_entities = [
            item for item in relevance_results
            if item.get("action") == "RETAIN"
        ]

    intentionally_retained = []
    residual_entities = []

    for detected in validated_entities:
        matched = False

        for retained in retained_entities:
            if detected["type"] != retained["type"]:
                continue

            if detected["entity"].casefold() == retained["entity"].casefold():
                matched = True
                break

            # Allow minor OCR spelling differences for names only.
            if detected["type"] == "PERSON":
                similarity = SequenceMatcher(
                    None,
                    detected["entity"].casefold(),
                    retained["entity"].casefold()
                ).ratio()

                if similarity >= 0.80:
                    matched = True
                    break

        if matched:
            intentionally_retained.append(detected)
        else:
            residual_entities.append(detected)

    return {
        "verification_status": (
            "RESIDUAL_PII_DETECTED"
            if residual_entities
            else "NO_DETECTABLE_RESIDUAL_PII"
        ),
        "residual_count": len(residual_entities),
        "residual_entities": residual_entities,
        "intentionally_retained_count": len(intentionally_retained),
        "intentionally_retained_entities": intentionally_retained
    }
