from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from schedule_placement import place_study_sessions


def test_sessions_are_placed_without_overlapping():
    tomorrow = date.today() + timedelta(days=1)
    timezone = ZoneInfo("America/Vancouver")

    start = datetime.combine(
        tomorrow, datetime.min.time(), timezone
    ).replace(hour=10)

    schedule = [
        {
            "date": tomorrow,
            "course": "Math",
            "action": "light",
            "duration": 1,
            "urgency": "Soon"
        },
        {
            "date": tomorrow,
            "course": "Science",
            "action": "moderate",
            "duration": 3,
            "urgency": "Soon"
        }
    ]

    slots = {
        tomorrow: [(start, start + timedelta(hours=4))]
    }

    placed = place_study_sessions(schedule, slots)

    assert len(placed) == 2

    ordered = sorted(placed, key=lambda item: item["start_time"])

    assert ordered[0]["end_time"] <= ordered[1]["start_time"]

    assert all(item["start_time"] >= start for item in placed)

    assert all(
        item["end_time"] <= start + timedelta(hours=4)
        for item in placed
    )