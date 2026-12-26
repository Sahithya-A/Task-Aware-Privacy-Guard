import streamlit as st
from interface import render_interface
from pipeline import analyse_text as backend_analyse_text


st.set_page_config(
    page_title="Task-Aware Privacy Guard",
    page_icon="\U0001F6E1",
    layout="wide"
)


def analyse_text(text, task):

    result = backend_analyse_text(text, task)

    entities = result["entities"]

    decisions = [
        {
            **item,
            "decision": (
                "Retained"
                if item["action"] == "RETAIN"
                else "Protected"
            )
        }
        for item in result["decisions"]
    ]

    report = result["verification"]

    passed = (
        report["verification_status"]
        == "NO_DETECTABLE_RESIDUAL_PII"
        and report["residual_count"] == 0
    )

    verification = {
        "status": "Passed" if passed else "Review required",
        "residual_entities": report["residual_entities"],
        "message": (
            "No unintended PII detected by verification."
            if passed else
            "Verification requires further review."
        ),
        "intentionally_retained_count":
            report["intentionally_retained_count"],
        "verification_status":
            report["verification_status"]
    }

    return (
        entities,
        decisions,
        result["protected_text"],
        verification
    )


render_interface(analyse_text)
