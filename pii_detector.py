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
    results = analyzer.analyze(
        text=text,
        language="en"
    )
    return results


def detect_pii(text):
    results = analyze_pii(text)
    detected_entities = []

    allowed_types = {
        "PERSON",
        "LOCATION",
        "PHONE_NUMBER",
        "EMAIL_ADDRESS",
        "IN_AADHAAR",
        "IN_PAN",
        "RESIDENTIAL_ADDRESS"
    }

    false_names = {"email", "phone", "aadhaar", "pan", "name"}

    for result in results:
        if result.entity_type == "LOCATION" and any(
            r.entity_type == "RESIDENTIAL_ADDRESS"
            and r.start <= result.start
            and r.end >= result.end
            for r in results
        ):
            continue
        if result.entity_type not in allowed_types:
            continue

        entity = text[result.start:result.end]

        if result.entity_type == "PERSON" and entity.lower() in false_names:
            continue

        detected_entities.append({
            "entity": entity,
            "type": result.entity_type,
            "start": result.start,
            "end": result.end
        })

    return detected_entities