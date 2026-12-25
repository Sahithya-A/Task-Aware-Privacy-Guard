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


def detect_pii(text):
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
                word and word[0].isupper() and word[1:].islower()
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
