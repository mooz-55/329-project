
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from calendar_connector import get_calendar_service

TIMEZONE = ZoneInfo("America/Vancouver")

MARKER = "[BAYESIAN_STUDY_PLANNER]"
TEST_MARKER = "[BAYESIAN_STUDY_PLANNER_TEST]"

COURSE_COLORS = [
    "1", "2", "3", "4", "5",
    "6", "7", "9", "10", "11"
]


def get_course_colors(timed_schedule):
    courses = sorted({
        session["course"]
        for session in timed_schedule
    })

    return {
        course: COURSE_COLORS[i % len(COURSE_COLORS)]
        for i, course in enumerate(courses)
    }

def preview_events(timed_schedule):
    print("\nGoogle Calendar Event Preview")
    print("============================")

    for i, session in enumerate(timed_schedule, 1):
        print(
            f"{i}. {session['date']} | "
            f"{session['start_time'].strftime('%I:%M %p')} - "
            f"{session['end_time'].strftime('%I:%M %p')} | "
            f"{session['course']} | {session['action']}"
        )


def create_study_events(timed_schedule, test_mode=True):
    service = get_calendar_service()
    course_colors = get_course_colors(timed_schedule)
    
    marker = TEST_MARKER if test_mode else MARKER

    created_events = []

    for session in timed_schedule:
        start_time = session["start_time"].astimezone(TIMEZONE)
        end_time = session["end_time"].astimezone(TIMEZONE)

        event = {
            "summary": (
                f"Study: {session['course']} "
                f"({session['action']})"
            ),
            "description": (
                f"{MARKER}\n"
                f"{TEST_MARKER if test_mode else ''}\n"
                f"Course: {session['course']}\n"
                f"Study action: {session['action']}\n"
                f"Duration: {session['duration']} hours\n"
                f"Planner-generated study session."
            ),
            "start": {
                "dateTime": start_time.isoformat(),
                "timeZone": "America/Vancouver"
            },
            "end": {
                "dateTime": end_time.isoformat(),
                "timeZone": "America/Vancouver"
            },
            "colorId": (
                "8" if test_mode
                else course_colors[session["course"]]
            ),
            "extendedProperties": {
                "private": {
                    "planner_source": "bayesian_study_planner",
                    "planner_type": "test" if test_mode else "study"
                }
            }
        }

        result = service.events().insert(
            calendarId="primary",
            body=event
        ).execute()

        created_events.append(result)

        print(f"Created: {event['summary']}")

    print(
        f"\nCreated {len(created_events)} events "
        f"({'TEST' if test_mode else 'LIVE'} mode)."
    )

    return created_events


def find_planner_events(test_only=False, month=None, year=None):
    service = get_calendar_service()

    now = datetime.now(TIMEZONE) - timedelta(days=1)
    end = now + timedelta(days=365)

    events = []
    page_token = None

    while True:
        response = service.events().list(
            calendarId="primary",
            timeMin=now.isoformat(),
            timeMax=end.isoformat(),
            singleEvents=True,
            orderBy="startTime",
            pageToken=page_token
        ).execute()

        for event in response.get("items", []):
            description = event.get("description", "")

            if test_only:
                if TEST_MARKER in description:
                    events.append(event)
            else:
                if MARKER in description:
                    events.append(event)

        page_token = response.get("nextPageToken")

        if not page_token:
            break

    return events


def delete_planner_events(test_only=True):
    service = get_calendar_service()

    events = find_planner_events(test_only=test_only)

    if not events:
        print("No matching planner events found.")
        return

    label = "TEST" if test_only else "ALL PLANNER"

    print(f"\nFound {len(events)} {label} events:")

    for event in events:
        print(
            f"  - {event.get('summary', 'Untitled')} | "
            f"{event.get('start', {}).get('dateTime', event.get('start', {}).get('date'))}"
        )

    confirmation = input(
        f"\nDelete these {len(events)} events? Type DELETE to confirm: "
    )

    if confirmation != "DELETE":
        print("Deletion cancelled.")
        return

    deleted = 0

    for event in events:
        service.events().delete(
            calendarId="primary",
            eventId=event["id"]
        ).execute()

        deleted += 1

    print(f"Deleted {deleted} events.")

def delete_planner_events_for_month():
    print("\nDelete Planner Events by Month")
    print("------------------------------")

    while True:
        try:
            year = int(input("Enter year (e.g. 2026): "))
            month = int(input("Enter month (1-12): "))

            if 1 <= month <= 12:
                break

            print("Month must be between 1 and 12.")

        except ValueError:
            print("Please enter valid numbers.")

    events = find_planner_events(
        test_only=False,
        month=month,
        year=year
    )

    if not events:
        print(f"No planner events found for {year}-{month:02d}.")
        return

    print(f"\nFound {len(events)} planner events:")

    for event in events:
        print(
            f"- {event.get('summary', 'Untitled event')} "
            f"| {event.get('start', {}).get('dateTime', 'Unknown date')}"
        )

    confirmation = input(
        f"\nDelete ALL planner events for {year}-{month:02d}? "
        "Type DELETE to confirm: "
    )

    if confirmation == "DELETE":
        service = get_calendar_service()

        for event in events:
            service.events().delete(
                calendarId="primary",
                eventId=event["id"]
            ).execute()

        print(f"Deleted {len(events)} planner events.")
    else:
        print("Deletion cancelled.")