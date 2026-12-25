
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from relevance import analyze_entity_relevance


def calculate_decision_metrics(expected, predicted):

    if len(expected) != len(predicted):
        raise ValueError("Expected and predicted lengths must match.")

    if not expected:
        raise ValueError("Evaluation data cannot be empty.")

    valid_labels = {"MASK", "RETAIN"}

    if not set(expected).issubset(valid_labels):
        raise ValueError("Invalid expected labels.")

    if not set(predicted).issubset(valid_labels):
        raise ValueError("Invalid predicted labels.")

    return {
        "accuracy": accuracy_score(expected, predicted),

        "precision": precision_score(
            expected, predicted,
            pos_label="MASK",
            zero_division=0
        ),

        "recall": recall_score(
            expected, predicted,
            pos_label="MASK",
            zero_division=0
        ),

        "f1_score": f1_score(
            expected, predicted,
            pos_label="MASK",
            zero_division=0
        ),

        "confusion_matrix": confusion_matrix(
            expected,
            predicted,
            labels=["RETAIN", "MASK"]
        ).tolist()
    }


def evaluate_baselines(expected):

    no_protection = ["RETAIN"] * len(expected)
    blanket_masking = ["MASK"] * len(expected)

    return {
        "no_protection": calculate_decision_metrics(
            expected, no_protection
        ),

        "blanket_masking": calculate_decision_metrics(
            expected, blanket_masking
        )
    }


def evaluate_dataset(csv_path):

    dataset = pd.read_csv(csv_path)

    required_columns = {
        "sample_id",
        "input_text",
        "task_description",
        "entity",
        "entity_type",
        "expected_decision"
    }

    if not required_columns.issubset(dataset.columns):
        raise ValueError("Dataset is missing required columns.")

    if dataset.empty:
        raise ValueError("Dataset is empty.")

    expected = dataset["expected_decision"].str.upper().tolist()

    # Run task relevance rules on every entity.
    predicted = []

    for _, row in dataset.iterrows():

        result = analyze_entity_relevance(
            row["task_description"],
            row["entity_type"]
        )

        predicted.append(result["action"])

    # Calculate baseline and task-aware metrics.
    baseline_results = evaluate_baselines(expected)

    task_aware_results = calculate_decision_metrics(
        expected,
        predicted
    )

    # Identify incorrectly classified records.
    results_df = dataset.copy()

    results_df["predicted_decision"] = predicted
    results_df["expected_decision"] = expected

    misclassified = results_df[
        results_df["predicted_decision"]
        != results_df["expected_decision"]
    ]

    print("\nMISCLASSIFIED RECORDS")
    print("---------------------")

    if misclassified.empty:
        print("No misclassified records.")

    else:
        print(
            misclassified[
                [
                    "sample_id",
                    "task_description",
                    "entity",
                    "entity_type",
                    "expected_decision",
                    "predicted_decision"
                ]
            ].to_string(index=False)
        )

    return {
        "total_samples": len(dataset),

        "no_protection": baseline_results["no_protection"],

        "blanket_masking": baseline_results["blanket_masking"],

        "task_aware": task_aware_results,

        "expected_decisions": expected,

        "predicted_decisions": predicted
    }


if __name__ == "__main__":

    results = evaluate_dataset(
        "dataset/evaluation_dataset.csv"
    )

    print("\nTASK-AWARE PRIVACY GUARD EVALUATION")
    print("-----------------------------------")

    print("Total entity-level records:", results["total_samples"])

    for approach in [
        "no_protection",
        "blanket_masking",
        "task_aware"
    ]:

        print(f"\n{approach.upper()}")

        for metric, value in results[approach].items():

            if metric == "confusion_matrix":
                print(f"{metric}: {value}")

            else:
                print(f"{metric}: {value:.4f}")
