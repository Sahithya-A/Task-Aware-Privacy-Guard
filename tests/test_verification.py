
from verification import verify_protected_text


def mock_detector_no_pii(text):
    return []


def mock_detector_with_pii(text):
    entity = "9876543210"
    start = text.find(entity)

    if start == -1:
        return []

    return [{
        "entity": entity,
        "type": "PHONE_NUMBER",
        "start": start,
        "end": start + len(entity)
    }]


def test_no_residual_pii():
    text = "My phone number is [PHONE_NUMBER]."

    result = verify_protected_text(text, mock_detector_no_pii)

    assert result["verification_status"] == (
        "NO_DETECTABLE_RESIDUAL_PII"
    )
    assert result["residual_count"] == 0


def test_residual_pii_detected():
    text = "My phone number is 9876543210."

    result = verify_protected_text(text, mock_detector_with_pii)

    assert result["verification_status"] == "RESIDUAL_PII_DETECTED"
    assert result["residual_count"] == 1
    assert result["residual_entities"][0]["type"] == "PHONE_NUMBER"


def test_detector_validation():
    text = "Hello"

    result = verify_protected_text(text, mock_detector_no_pii)

    assert isinstance(result, dict)
    assert "residual_entities" in result


if __name__ == "__main__":
    test_no_residual_pii()
    test_residual_pii_detected()
    test_detector_validation()
    print("All verification tests passed!")
