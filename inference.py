from pgmpy.inference import VariableElimination
from bayes_network import model


def query_network(evidence, query_variable):
    inference = VariableElimination(model)

    return inference.query(
        variables=[query_variable],
        evidence=evidence
    )


def evaluate_actions(mastery, stress, days_remaining):
    results = {}

    for action in ["intense", "moderate", "light", "rest"]:
        evidence = {
            "Mastery": mastery,
            "Stress": stress,
            "DaysRemaining": days_remaining,
            "StudyAction": action
        }

        success = query_network(evidence, "ExamSuccess")
        cram_stress = query_network(evidence, "CramStress")

        results[action] = {
            "success": success.values,
            "cram_stress": cram_stress.values
        }

    return results