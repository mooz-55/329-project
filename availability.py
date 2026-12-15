
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from config import (
    MAX_DAILY_STUDY_HOURS,
    PREFERRED_STUDY_START,
    STUDY_DAY_END
)

TIMEZONE = ZoneInfo("America/Vancouver")


def get_manual_availability(exams):
    """Collect daily study hours and convert them into placeable time slots."""
    today = datetime.now(TIMEZONE).date()

    future_exams = [
        exam_date for exam_date in exams.values()
        if exam_date > today
    ]

    if not future_exams:
        print("There are no future exams to schedule.")
        return {}, {}

    end_date = max(future_exams)
    available_hours = {}
    daily_slots = {}

    print("\nManual study availability")
    print("-------------------------")

    while True:
        try:
            default_hours = float(input(
                f"Default available hours per day (0-{MAX_DAILY_STUDY_HOURS}): "
            ))
            if 0 <= default_hours <= MAX_DAILY_STUDY_HOURS:
                break
            print(f"Enter a value between 0 and {MAX_DAILY_STUDY_HOURS}.")
        except ValueError:
            print("Enter a valid number.")

    current_date = today

    while current_date < end_date:
        while True:
            raw_hours = input(
                f"{current_date} available hours (Enter = {default_hours}): "
            ).strip()

            try:
                hours = default_hours if not raw_hours else float(raw_hours)

                if 0 <= hours <= MAX_DAILY_STUDY_HOURS:
                    break

                print(f"Enter a value between 0 and {MAX_DAILY_STUDY_HOURS}.")

            except ValueError:
                print("Enter a valid number.")

        start = datetime.combine(
            current_date, PREFERRED_STUDY_START, TIMEZONE
        )

        latest_end = datetime.combine(
            current_date, time(STUDY_DAY_END, 0), TIMEZONE
        )

        end = min(start + timedelta(hours=hours), latest_end)
        actual_hours = max(0, (end - start).total_seconds() / 3600)

        available_hours[current_date] = actual_hours
        daily_slots[current_date] = (
            [(start, end)] if actual_hours > 0 else []
        )

        current_date += timedelta(days=1)

    return available_hours, daily_slots


# Backwards-compatible helper for code that only needs daily hour totals.
def get_available_hours(exams):
    available_hours, _ = get_manual_availability(exams)
    return available_hours
