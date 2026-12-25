
from relevance import analyze_relevance


sample_entities = [
    {
        "entity": "9876543210",
        "type": "PHONE_NUMBER",
        "start": 27,
        "end": 37,
    },
    {
        "entity": "anu@gmail.com",
        "type": "EMAIL_ADDRESS",
        "start": 48,
        "end": 61,
    },
    {
        "entity": "Anu",
        "type": "PERSON",
        "start": 13,
        "end": 16,
    },
]


def test_summarization():
    results = analyze_relevance(
        "Summarise this message.",
        sample_entities
    )

    assert all(item["action"] == "MASK" for item in results)


def test_contact_extraction():
    results = analyze_relevance(
        "Extract contact details from this message.",
        sample_entities
    )

    assert results[0]["action"] == "RETAIN"
    assert results[1]["action"] == "RETAIN"
    assert results[2]["action"] == "MASK"


def test_explicit_phone_request():
    results = analyze_relevance(
        "Summarise this message and include the phone number.",
        sample_entities
    )

    assert results[0]["action"] == "RETAIN"


if __name__ == "__main__":
    test_summarization()
    test_contact_extraction()
    test_explicit_phone_request()

    print("All relevance tests passed!")
