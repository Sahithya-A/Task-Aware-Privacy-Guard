from presidio_analyzer import Pattern, PatternRecognizer

# Phone Number
phone_pattern = Pattern(
    name="phone_pattern",
    regex=r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)",
    score=0.85
)
phone_recognizer = PatternRecognizer(
    supported_entity="PHONE_NUMBER",
    patterns=[phone_pattern]
)

# Email Address
email_pattern = Pattern(
    name="email_pattern",
    regex=r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    score=0.90
)
email_recognizer = PatternRecognizer(
    supported_entity="EMAIL_ADDRESS",
    patterns=[email_pattern]
)

# Aadhaar Number
aadhaar_pattern = Pattern(
    name="aadhaar_pattern",
    regex=r"(?<!\d)(?:\d{4}[\s-]?){2}\d{4}(?!\d)",
    score=0.85
)
aadhaar_recognizer = PatternRecognizer(
    supported_entity="IN_AADHAAR",
    patterns=[aadhaar_pattern]
)

# PAN Number
pan_pattern = Pattern(
    name="pan_pattern",
    regex=r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
    score=0.90
)
pan_recognizer = PatternRecognizer(
    supported_entity="IN_PAN",
    patterns=[pan_pattern]
)

# Residential Address
address_pattern = Pattern(
    name="address_pattern",
    regex=r"\b\d{1,5},?\s+[A-Za-z0-9\s,.-]+(?:Road|Rd|Street|St|Layout|Nagar|Colony|Cross|Main|Avenue|Lane)\b",
    score=0.75
)

address_recognizer = PatternRecognizer(
    supported_entity="RESIDENTIAL_ADDRESS",
    patterns=[address_pattern]
)

def get_custom_recognizers():
    return [
        phone_recognizer,
        email_recognizer,
        aadhaar_recognizer,
        pan_recognizer,
        address_recognizer
    ]