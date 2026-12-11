from itertools import product

from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.factors.discrete import TabularCPD

from config import MASTERY_LEVELS, STRESS_LEVELS, ACTIONS

DAYS_LEVELS = ["Soon", "Moderate", "Plenty"]
ACTION_LEVELS = list(ACTIONS)
OUTCOME_LEVELS = ["Low", "Medium", "High"]

STATE_NAMES = {
    "Mastery": MASTERY_LEVELS,
    "Stress": STRESS_LEVELS,
    "DaysRemaining": DAYS_LEVELS,
    "StudyAction": ACTION_LEVELS,
    "ExamSuccess": OUTCOME_LEVELS,
    "CramStress": OUTCOME_LEVELS
}

model = DiscreteBayesianNetwork([
    ("Mastery", "ExamSuccess"),
    ("Stress", "ExamSuccess"),
    ("DaysRemaining", "ExamSuccess"),
    ("StudyAction", "ExamSuccess"),
    ("Stress", "CramStress"),
    ("DaysRemaining", "CramStress"),
    ("StudyAction", "CramStress")
])


def probabilities_from_score(score):
    probability_table = {
        -3: [0.85, 0.14, 0.01],
        -2: [0.75, 0.22, 0.03],
        -1: [0.65, 0.28, 0.07],
         0: [0.55, 0.35, 0.10],
         1: [0.45, 0.38, 0.17],
         2: [0.35, 0.40, 0.25],
         3: [0.25, 0.40, 0.35],
         4: [0.15, 0.35, 0.50],
         5: [0.08, 0.27, 0.65],
         6: [0.03, 0.17, 0.80]
    }

    score = max(-3, min(6, score))
    return probability_table[score]


# ExamSuccess CPT
success_rows = []

for mastery, stress, days, action in product(
    MASTERY_LEVELS, STRESS_LEVELS, DAYS_LEVELS, ACTION_LEVELS
):
    score = (
        MASTERY_LEVELS.index(mastery)
        - STRESS_LEVELS.index(stress)
        + DAYS_LEVELS.index(days)
        + {"intense": 2, "moderate": 1, "light": 0, "rest": -1}[action]
    )

    success_rows.append(probabilities_from_score(score))

success_values = [
    [row[state] for row in success_rows]
    for state in range(3)
]

cpd_success = TabularCPD(
    "ExamSuccess", 3, success_values,
    evidence=["Mastery", "Stress", "DaysRemaining", "StudyAction"],
    evidence_card=[3, 3, 3, 4],
    state_names=STATE_NAMES
)


# CramStress CPT
cram_rows = []

for stress, days, action in product(
    STRESS_LEVELS, DAYS_LEVELS, ACTION_LEVELS
):
    score = (
        STRESS_LEVELS.index(stress)
        + (2 - DAYS_LEVELS.index(days))
        + {"intense": 2, "moderate": 1, "light": 0, "rest": -1}[action]
    )

    cram_rows.append(probabilities_from_score(score))

cram_values = [
    [row[state] for row in cram_rows]
    for state in range(3)
]

cpd_cram = TabularCPD(
    "CramStress", 3, cram_values,
    evidence=["Stress", "DaysRemaining", "StudyAction"],
    evidence_card=[3, 3, 4],
    state_names=STATE_NAMES
)


# Root CPDs
cpd_mastery = TabularCPD(
    "Mastery", 3, [[1/3], [1/3], [1/3]],
    state_names=STATE_NAMES
)

cpd_stress = TabularCPD(
    "Stress", 3, [[1/3], [1/3], [1/3]],
    state_names=STATE_NAMES
)

cpd_days = TabularCPD(
    "DaysRemaining", 3, [[1/3], [1/3], [1/3]],
    state_names=STATE_NAMES
)

cpd_action = TabularCPD(
    "StudyAction", 4, [[1/4], [1/4], [1/4], [1/4]],
    state_names=STATE_NAMES
)

model.add_cpds(
    cpd_success, cpd_cram,
    cpd_mastery, cpd_stress, cpd_days, cpd_action
)

assert model.check_model()