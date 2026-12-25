
from privacy_protection import protect_text


def test_mask_phone_number():
    text = "Contact me at 9876543210 tomorrow."

    entities = [
        {
            "entity": "9876543210",
            "type": "PHONE_NUMBER",
            "start": 14,
            "end": 24,
            "action": "MASK",
            "reason": "Not required for summarisation"
        }
    ]

    result = protect_text(text, entities)

    assert result == "Contact me at [PHONE_NUMBER] tomorrow."


def test_retain_relevant_entity():
    text = "Email me at anu@gmail.com."

    entities = [
        {
            "entity": "anu@gmail.com",
            "type": "EMAIL_ADDRESS",
            "start": 12,
            "end": 25,
            "action": "RETAIN",
            "reason": "Email requested"
        }
    ]

    result = protect_text(text, entities)

    assert result == text


def test_mask_multiple_entities():
    text = "Anu's phone is 9876543210."

    entities = [
        {
            "entity": "Anu",
            "type": "PERSON",
            "start": 0,
            "end": 3,
            "action": "MASK",
            "reason": "Not required"
        },
        {
            "entity": "9876543210",
            "type": "PHONE_NUMBER",
            "start": 15,
            "end": 25,
            "action": "MASK",
            "reason": "Not required"
        }
    ]

    result = protect_text(text, entities)

    assert result == "[PERSON]'s phone is [PHONE_NUMBER]."


if __name__ == "__main__":
    test_mask_phone_number()
    test_retain_relevant_entity()
    test_mask_multiple_entities()
    print("All privacy protection tests passed!")
