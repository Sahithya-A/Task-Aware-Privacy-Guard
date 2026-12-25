
from evaluation import (
    calculate_decision_metrics,
    evaluate_baselines
)


def test_perfect_decisions():

    expected = ["MASK", "RETAIN", "MASK", "RETAIN"]
    predicted = ["MASK", "RETAIN", "MASK", "RETAIN"]

    results = calculate_decision_metrics(expected, predicted)

    assert results["accuracy"] == 1.0
    assert results["precision"] == 1.0
    assert results["recall"] == 1.0
    assert results["f1_score"] == 1.0


def test_all_entities_retained():

    expected = ["MASK", "RETAIN", "MASK"]

    predicted = ["RETAIN", "RETAIN", "RETAIN"]

    results = calculate_decision_metrics(expected, predicted)

    assert results["recall"] == 0.0


def test_baseline_comparison():

    expected = ["MASK", "RETAIN", "MASK", "RETAIN"]

    results = evaluate_baselines(expected)

    assert "no_protection" in results
    assert "blanket_masking" in results


if __name__ == "__main__":

    test_perfect_decisions()
    test_all_entities_retained()
    test_baseline_comparison()

    print("All evaluation tests passed!")
