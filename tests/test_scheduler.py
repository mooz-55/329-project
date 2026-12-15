from datetime import date, timedelta
import scheduler


def test_scheduler_creates_sessions_within_available_days(monkeypatch):

    def fake_evaluate_actions(mastery, stress, urgency):
        return {}

    def fake_choose_action(_results):
        return "light", {
            "intense": 1.0,
            "moderate": 4.0,
            "light": 3.0,
            "rest": 0.0
        }

    monkeypatch.setattr(
        scheduler, "evaluate_actions", fake_evaluate_actions
    )
    monkeypatch.setattr(
        scheduler, "choose_action", fake_choose_action
    )

    today = date.today()
    exams = {"Biology": today + timedelta(days=3)}

    available = {
        today: 3,
        today + timedelta(days=1): 3,
        today + timedelta(days=2): 3
    }

    result = scheduler.generate_study_plan(
        exams=exams,
        mastery_by_course={"Biology": "Medium"},
        available_hours=available,
        stress="Medium"
    )

    assert result
    assert all(item["course"] == "Biology" for item in result)
    assert all(item["date"] in available for item in result)
    assert all(
        item["duration"] <= available[item["date"]]
        for item in result
    )