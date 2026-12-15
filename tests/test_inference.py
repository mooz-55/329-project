import numpy as np
from inference import evaluate_actions


def test_action_inference_returns_valid_probabilities():
    results = evaluate_actions("Medium", "Medium", "Moderate")

    assert set(results) == {"intense", "moderate", "light", "rest"}

    for action_results in results.values():
        for outcome in ("success", "cram_stress"):
            probabilities = action_results[outcome]

            assert np.all(probabilities >= 0)
            assert np.isclose(probabilities.sum(), 1.0)