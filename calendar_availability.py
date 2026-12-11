
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from calendar_connector import get_events

from config import STUDY_DAY_START, STUDY_DAY_END

TIMEZONE = ZoneInfo("America/Vancouver")

STUDY_START = time(STUDY_DAY_START, 0)
STUDY_END = time(STUDY_DAY_END, 0)


def get_free_slots(events, target_date):
    day_start = datetime.combine(
        target_date, STUDY_START, TIMEZONE
    )
    day_end = datetime.combine(
        target_date, STUDY_END, TIMEZONE
    )

    busy_periods = []

    for event in events:
        start_data = event.get("start", {})
        end_data = event.get("end", {})

        if "dateTime" in start_data:
            event_start = datetime.fromisoformat(
                start_data["dateTime"]
            ).astimezone(TIMEZONE)
            event_end = datetime.fromisoformat(
                end_data["dateTime"]
            ).astimezone(TIMEZONE)
        else:
            event_start = datetime.combine(
                date.fromisoformat(start_data["date"]),
                time.min,
                TIMEZONE
            )
            event_end = datetime.combine(
                date.fromisoformat(end_data["date"]),
                time.min,
                TIMEZONE
            )

        overlap_start = max(day_start, event_start)
        overlap_end = min(day_end, event_end)

        if overlap_start < overlap_end:
            busy_periods.append((overlap_start, overlap_end))

    busy_periods.sort()

    merged = []

    for start, end in busy_periods:
        if merged and start <= merged[-1][1]:
            merged[-1] = (
                merged[-1][0],
                max(merged[-1][1], end)
            )
        else:
            merged.append((start, end))

    free_slots = []
    current = day_start

    for start, end in merged:
        if current < start:
            free_slots.append((current, start))
        current = max(current, end)

    if current < day_end:
        free_slots.append((current, day_end))

    return free_slots


def get_calendar_availability(exams):
    today = datetime.now(TIMEZONE).date()

    future_exams = [
        exam_date
        for exam_date in exams.values()
        if exam_date > today
    ]

    if not future_exams:
        return {}, {}

    end_date = max(future_exams) + timedelta(days=1)

    events = get_events(today, end_date)

    available_hours = {}
    daily_slots = {}

    current_date = today

    while current_date < end_date:
        slots = get_free_slots(events, current_date)

        daily_slots[current_date] = slots

        available_hours[current_date] = sum(
            (end - start).total_seconds() / 3600
            for start, end in slots
        )

        current_date += timedelta(days=1)

    return available_hours, daily_slots


def print_availability(available_hours, daily_slots):
    print("\nCalendar Availability")
    print("-------------------")

    for day, slots in daily_slots.items():
        print(f"\n{day} | {available_hours[day]:.2f} free hours")

        for start, end in slots:
            print(
                f"  {start.strftime('%I:%M %p')} - "
                f"{end.strftime('%I:%M %p')}"
            )


if __name__ == "__main__":
    from scenarios import EXAM_DATES

    available_hours, daily_slots = get_calendar_availability(
        EXAM_DATES
    )

    print_availability(available_hours, daily_slots)
