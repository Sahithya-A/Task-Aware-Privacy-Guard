import streamlit as st
from interface import render_interface, SAMPLE_TEXT, SAMPLE_TASK

st.set_page_config(
    page_title="Task-Aware Privacy Guard",
    page_icon="???",
    layout="wide"
)

def demo_analysis():

    entities = [
        {
            "entity": "Priya Sharma",
            "type": "PERSON",
            "start": SAMPLE_TEXT.index("Priya Sharma"),
            "end": SAMPLE_TEXT.index("Priya Sharma") + len("Priya Sharma")
        },
        {
            "entity": "priya@example.com",
            "type": "EMAIL_ADDRESS",
            "start": SAMPLE_TEXT.index("priya@example.com"),
            "end": SAMPLE_TEXT.index("priya@example.com") + len("priya@example.com")
        },
        {
            "entity": "9876543210",
            "type": "PHONE_NUMBER",
            "start": SAMPLE_TEXT.index("9876543210"),
            "end": SAMPLE_TEXT.index("9876543210") + len("9876543210")
        }
    ]

    decisions = [
        {
            **entities[0],
            "decision": "Retained",
            "reason": "Name is required for the task."
        },
        {
            **entities[1],
            "decision": "Protected",
            "reason": "Email is not required for the task."
        },
        {
            **entities[2],
            "decision": "Protected",
            "reason": "Phone number is not required for the task."
        }
    ]

    protected_text = (
        "My name is Priya Sharma. "
        "My email is [EMAIL] and "
        "my phone number is [PHONE]."
    )

    verification = {
        "status": "Passed",
        "residual_entities": [],
        "message": "No unintended sensitive entities in the sample."
    }

    return entities, decisions, protected_text, verification



def analyse_text(text, task):

    # Temporary demonstration pipeline
    return demo_analysis()


render_interface(analyse_text)
