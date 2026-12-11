from config import (
    EXAM_UTILITY,
    STRESS_UTILITY,
    EXAM_SUCCESS_WEIGHT,
    STRESS_PENALTY_WEIGHT,
    ACTION_TIME_COST
)


def calculate_expected_utility(success_probs, stress_probs, action):
    success_eu = sum(
        probability * EXAM_UTILITY[state]
        for state, probability in zip(
            ["Low", "Medium", "High"], success_probs
        )
    )

    stress_eu = sum(
        probability * STRESS_UTILITY[state]
        for state, probability in zip(
            ["Low", "Medium", "High"], stress_probs
        )
    )

    total = (
        EXAM_SUCCESS_WEIGHT * success_eu
        + STRESS_PENALTY_WEIGHT * stress_eu
        + ACTION_TIME_COST[action]
    )

    return total


def choose_action(results):
    utilities = {}

    for action, values in results.items():
        utilities[action] = calculate_expected_utility(
            values["success"],
            values["cram_stress"],
            action
        )

    best_action = max(utilities, key=utilities.get)

    return best_action, utilities