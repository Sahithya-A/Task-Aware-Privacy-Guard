import re

from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider
from patterns import get_custom_recognizers

configuration = {
    "nlp_engine_name": "spacy",
    "models": [
        {
            "lang_code": "en",
            "model_name": "en_core_web_sm"
        }
    ]
}

provider = NlpEngineProvider(nlp_configuration=configuration)
nlp_engine = provider.create_engine()

analyzer = AnalyzerEngine(
    nlp_engine=nlp_engine,
    supported_languages=["en"]
)

for recognizer in get_custom_recognizers():
    analyzer.registry.add_recognizer(recognizer)


def analyze_pii(text):
    return analyzer.analyze(
        text=text,
        language="en"
    )


def _detect_pii_base(text):
    results = analyze_pii(text)
    detected_entities = []

    allowed_types = {
        "PERSON", "LOCATION", "PHONE_NUMBER",
        "EMAIL_ADDRESS", "IN_AADHAAR", "IN_PAN",
        "RESIDENTIAL_ADDRESS"
    }

    for result in results:
        if result.entity_type not in allowed_types:
            continue

        entity = text[result.start:result.end]

        if result.entity_type == "LOCATION" and any(
            r.entity_type == "RESIDENTIAL_ADDRESS"
            and r.start <= result.start and r.end >= result.end
            for r in results
        ):
            continue

        if result.entity_type == "PERSON":
            words = entity.split()

            if "\n" in entity or len(words) < 2 or len(words) > 3:
                continue

            if not all(
                word and (word.istitle() or word.isupper())
                for word in words
            ):
                continue

        detected_entities.append({
            "entity": entity,
            "type": result.entity_type,
            "start": result.start,
            "end": result.end
        })

    # Detect names appearing on their own line
        # Detect names appearing on their own line
    for match in re.finditer(
        r"(?m)^[ \t]*([A-Z][a-z]+(?:[ \t]+[A-Z][a-z]+){1,2})[ \t]*$", text
    ):
        name = match.group(1)

        if name.lower() in {"original data"}:
            continue

        start, end = match.span(1)

        if not any(
            e["type"] == "PERSON"
            and e["start"] == start
            and e["end"] == end
            for e in detected_entities
        ):
            detected_entities.append({
                "entity": name,
                "type": "PERSON",
                "start": start,
                "end": end
            })

    return sorted(detected_entities, key=lambda x: x["start"])


def _detect_pii_before_fields(text):

    base = _detect_pii_base(text)
    entities = []

    def add_entity(start, end, entity_type):

        if any(
            start < e["end"] and end > e["start"]
            for e in entities
        ):
            return

        entities.append({
            "entity": text[start:end],
            "type": entity_type,
            "start": start,
            "end": end
        })

    # Preserve existing structured identifier detections.
    for e in base:
        if e["type"] not in {"PERSON", "LOCATION"}:
            add_entity(e["start"], e["end"], e["type"])

    # Detect numeric dates and dates of birth.
    date_pattern = r"(?<!\d)\d{1,2}[/-]\d{1,2}[/-]\d{4}(?!\d)"

    for match in re.finditer(date_pattern, text):

        prefix = text[max(0, match.start()-120):match.start()]

        is_dob = re.search(
            r"(?:date\s+of\s+birth|dob|birth\s*date)\b\s*[:.-]?\s*$",
            prefix,
            re.IGNORECASE
        )

        entity_type = "DATE_OF_BIRTH" if is_dob else "DATE_TIME"

        add_entity(match.start(), match.end(), entity_type)

    # Detect names explicitly identified by document labels.
    name_pattern = (
        r"(?im)\bname\b[ \t]*(?:[:\-][ \t]*|\n[ \t]*)"
        r"([A-Z][A-Za-z'-]+(?:[ \t]+[A-Z][A-Za-z'-]+){1,3})"
        r"[ \t]*$"
    )

    for match in re.finditer(name_pattern, text):
        start, end = match.span(1)
        add_entity(start, end, "PERSON")

    # Exclude common document headings from name fallback.
    excluded = {
        "INCOME", "TAX", "DEPARTMENT", "GOVERNMENT",
        "INDIA", "GOVT", "ACCOUNT", "PERMANENT",
        "NUMBER", "CARD", "NAME", "DATE", "BIRTH",
        "AADHAAR", "FATHER", "FEMALE", "MALE",
        "ORIGINAL", "DATA", "ADDRESS", "BANK"
    }

    # Normalize uppercase words without changing character positions.
    normalized = re.sub(
        r"\b[A-Z]{2,}\b",
        lambda m: m.group().title(),
        text
    )

    if normalized != text:

        for result in analyze_pii(normalized):

            if result.entity_type != "PERSON":
                continue

            value = text[result.start:result.end]
            words = value.split()

            if (
                value.isupper()
                and "\n" not in value
                and 2 <= len(words) <= 4
                and not any(w.upper() in excluded for w in words)
            ):
                add_entity(result.start, result.end, "PERSON")

    # Detect uppercase names appearing on document lines.
    for match in re.finditer(
        r"(?m)^[ \t]*([A-Z]{2,}(?:[ \t]+[A-Z]{2,}){1,3})[ \t]*$",
        text
    ):

        name = match.group(1)

        if any(word in excluded for word in name.split()):
            continue

        prefix = text[max(0, match.start()-350):match.start()]

        if re.search(r"\bname\b", prefix, re.IGNORECASE) or text.strip() == name:
            start, end = match.span(1)
            add_entity(start, end, "PERSON")

    # Preserve remaining original detections.
    for e in base:
        add_entity(e["start"], e["end"], e["type"])

    return sorted(entities, key=lambda e: e["start"])


def detect_pii(text):

    from difflib import SequenceMatcher

    base = _detect_pii_before_fields(text)

    aliases = {
        "FATHER_NAME": ["fathername", "fathersname"],
        "MOTHER_NAME": ["mothername", "mothersname"],
        "PERSON": ["name", "studentname", "pupilname"],
        "DATE_OF_BIRTH": ["dob", "dateofbirth", "birthdate"],
        "PHONE_NUMBER": [
            "phoneno", "phonenumber", "phone",
            "contactno", "contactnumber",
            "mobileno", "mobilenumber"
        ],
        "RESIDENTIAL_ADDRESS": [
            "add", "addr", "address",
            "residentialaddress"
        ]
    }

    def normalize(value):
        return re.sub(r"[^a-z]", "", value.lower())

    def identify_label(value):

        # Handle mixed-language labels separated by a slash.
        if "/" in value:
            value = value.rsplit("/", 1)[-1].strip()

        key = normalize(value)

        for entity_type, names in aliases.items():
            if key in names:
                return entity_type

        # Handle OCR spelling errors in longer field labels.
        for entity_type in [
            "FATHER_NAME", "MOTHER_NAME", "PHONE_NUMBER"
        ]:

            if len(key) < 7:
                continue

            threshold = 0.66 if entity_type == "PHONE_NUMBER" else 0.78

            for name in aliases[entity_type]:

                if len(name) < 7:
                    continue

                if SequenceMatcher(None, key, name).ratio() >= threshold:
                    return entity_type

        return None

    lines = []

    for match in re.finditer(r"(?m)^[^\n]+", text):

        value = match.group().strip()

        if not value:
            continue

        start = match.start() + len(match.group()) - len(match.group().lstrip())

        lines.append({
            "text": value,
            "start": start,
            "end": start + len(value)
        })

    fields = {}

    for i, line in enumerate(lines):

        label, separator, value = line["text"].partition(":")
        entity_type = identify_label(label)

        if entity_type:
            fields[i] = {
                "type": entity_type,
                "label": label,
                "inline_value": value.strip() if separator else ""
            }

    kinds = {item["type"] for item in fields.values()}

    # Apply these extra rules only to document-like text.
    if len(kinds) < 2 or not kinds.intersection({
        "DATE_OF_BIRTH", "FATHER_NAME", "MOTHER_NAME"
    }):
        return base

    entities = []

    def add(start, end, entity_type):

        if start >= end:
            return

        if any(
            start < e["end"] and end > e["start"]
            for e in entities
        ):
            return

        entities.append({
            "entity": text[start:end],
            "type": entity_type,
            "start": start,
            "end": end
        })

    headers = {
        "schoolname", "principalsign",
        "principalsignature", "class",
        "governmentofindia", "govtofindia"
    }

    label_spans = []

    for i, field in fields.items():

        line = lines[i]
        entity_type = field["type"]

        label_spans.append((
            line["start"],
            line["start"] + len(field["label"])
        ))

        if field["inline_value"]:

            value = field["inline_value"]
            start = line["start"] + line["text"].index(":") + 1

            while text[start].isspace():
                start += 1

            end = start + len(value)

        elif i + 1 < len(lines) and i + 1 not in fields:

            # Search within the current field, not across the next label.
            boundary = min(
                [j for j in fields if j > i] + [len(lines)]
            )

            boundary = min(boundary, i + 16)

            candidates = lines[i + 1:boundary]
            next_line = lines[i + 1]

            if entity_type in {
                "PERSON", "FATHER_NAME", "MOTHER_NAME"
            }:

                # Prefer clean uppercase names on identity cards.
                for candidate in candidates:

                    if (
                        re.fullmatch(
                            r"[A-Z]{2,}(?:[ \t]+[A-Z]{2,}){1,3}",
                            candidate["text"]
                        )
                        and normalize(candidate["text"]) not in headers
                    ):
                        next_line = candidate
                        break

            elif entity_type == "DATE_OF_BIRTH":

                for candidate in candidates:

                    if re.fullmatch(
                        r"\d{1,2}[./-]\d{1,2}[./-](?:\d{4}|\d{2})",
                        candidate["text"]
                    ):
                        next_line = candidate
                        break

            value = next_line["text"]
            start = next_line["start"]
            end = next_line["end"]

            if normalize(value) in headers:
                continue

        else:
            continue

        # Support two-digit and four-digit birth years.
        if entity_type == "DATE_OF_BIRTH":

            match = re.fullmatch(
                r"\d{1,2}[./-]\d{1,2}[./-](?:\d{4}|\d{2})",
                value
            )

            if not match:
                entity_type = "UNREADABLE_DOB"

        # Protect unreadable contact information without guessing digits.
        if entity_type == "PHONE_NUMBER":

            compact = re.sub(r"[\s()-]", "", value)

            if not re.fullmatch(r"(?:\+?91)?[6-9]\d{9}", compact):
                entity_type = "UNREADABLE_CONTACT"

        # Do not retain a structured identifier as a person's name.
        if entity_type in {"PERSON", "FATHER_NAME", "MOTHER_NAME"}:
            if any(
                e["type"] in {"PHONE_NUMBER", "EMAIL_ADDRESS", "IN_PAN", "IN_AADHAAR"}
                and start < e["end"] and end > e["start"]
                for e in base
            ):
                entity_type = "UNREADABLE_NAME"

        add(start, end, entity_type)

    # Detect the student's name immediately before a parent field.
    parent_rows = [
        i for i, field in fields.items()
        if field["type"] in {"FATHER_NAME", "MOTHER_NAME"}
    ]

    if parent_rows and not any(
        f["type"] == "PERSON" for f in fields.values()
    ):

        i = min(parent_rows)

        if i > 0 and i - 1 not in fields:

            line = lines[i - 1]
            value = line["text"]

            if (
                re.fullmatch(
                    r"[A-Z][A-Za-z'-]+(?:\s+[A-Z][A-Za-z'-]+){0,3}",
                    value
                )
                and normalize(value) not in headers
            ):
                add(line["start"], line["end"], "PERSON")

    # Preserve remaining valid detections.
    for e in base:

        if normalize(e["entity"]) in headers:
            continue

        if any(
            line["start"] <= e["start"]
            and e["end"] <= line["end"]
            and normalize(line["text"]) in headers
            for line in lines
        ):
            continue

        if any(
            e["start"] < end and e["end"] > start
            for start, end in label_spans
        ):
            continue

        add(e["start"], e["end"], e["type"])

    return sorted(entities, key=lambda e: e["start"])
