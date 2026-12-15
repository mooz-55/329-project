from datetime import date, timedelta
from availability import get_manual_availability


def test_manual_availability_builds_time_slots(monkeypatch):
    answers = iter(["2", "", "", ""])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))

    exams = {"Biology": date.today() + timedelta(days=3)}

    hours, slots = get_manual_availability(exams)

    assert hours
    assert all(value == 2 for value in hours.values())
    assert all(len(day_slots) == 1 for day_slots in slots.values())

    for day_slots in slots.values():
        start, end = day_slots[0]
        assert (end - start).total_seconds() == 2 * 3600