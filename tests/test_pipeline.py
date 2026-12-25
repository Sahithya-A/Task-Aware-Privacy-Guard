
from pipeline import analyse_text


def test_pipeline_returns_all_stages():

    text = (
        "My name is Rahul. "
        "My phone number is 9876543210. "
        "My email is rahul@example.com."
    )

    task = "Summarise this message"

    result = analyse_text(text, task)

    # Check all pipeline outputs are returned.
    assert "original_text" in result
    assert "entities" in result
    assert "decisions" in result
    assert "protected_text" in result
    assert "verification" in result

    # Check original text is preserved.
    assert result["original_text"] == text

    # Check output types.
    assert isinstance(result["entities"], list)
    assert isinstance(result["decisions"], list)
    assert isinstance(result["protected_text"], str)
    assert isinstance(result["verification"], dict)


def test_pipeline_masks_unnecessary_sensitive_information():

    text = "My phone number is 9876543210."

    task = "Summarise this message"

    result = analyse_text(text, task)

    # If the detector identifies the phone number,
    # the task relevance module should classify it for masking.
    phone_decisions = [
        item for item in result["decisions"]
        if item["type"] == "PHONE_NUMBER"
    ]

    for item in phone_decisions:
        assert item["action"] == "MASK"

    # If a phone number was detected, it should not remain
    # in the protected output.
    if phone_decisions:
        assert "9876543210" not in result["protected_text"]


def test_pipeline_preserves_original_input():

    text = "My Aadhaar number is 123456789012."

    result = analyse_text(text, "Summarise this message")

    assert result["original_text"] == text
