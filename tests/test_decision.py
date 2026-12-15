from decision import choose_action


def test_choose_action_returns_highest_expected_utility():
    results = {
        "intense": {
            "success": [0.05, 0.15, 0.80],
            "cram_stress": [0.80, 0.15, 0.05]
        },
        "light": {
            "success": [0.60, 0.30, 0.10],
            "cram_stress": [0.10, 0.30, 0.60]
        }
    }

    action, utilities = choose_action(results)

    assert action in utilities
    assert utilities[action] == max(utilities.values())