
import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


SCOPES = ["https://www.googleapis.com/auth/calendar.events"]


def get_calendar_service():
    # Import Google libraries only when the calendar feature is used.
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    creds = None
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file(
            "token.json", SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("credentials.json"):
                raise FileNotFoundError(
                    "Google Calendar credentials.json was not found. "
                    "Use manual availability or configure Google Calendar."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


def get_events(start_date, end_date):
    service = get_calendar_service()

    timezone = ZoneInfo("America/Vancouver")

    start_datetime = datetime.combine(
        start_date, datetime.min.time(), timezone
    )
    end_datetime = datetime.combine(
        end_date, datetime.min.time(), timezone
    )

    events_result = service.events().list(
        calendarId="primary",
        timeMin=start_datetime.isoformat(),
        timeMax=end_datetime.isoformat(),
        singleEvents=True,
        orderBy="startTime"
    ).execute()

    return events_result.get("items", [])



def print_calendars(service):
    calendars = service.calendarList().list().execute()

    print("\nAvailable Google Calendars")
    print("-------------------------")

    for calendar in calendars.get("items", []):
        print(
            f"{calendar.get('summary')} | "
            f"ID: {calendar.get('id')} | "
            f"Primary: {calendar.get('primary', False)}"
        )


def print_events(events):
    print("\nGoogle Calendar Events")
    print("--------------------")

    if not events:
        print("No events found.")
        return

    for event in events:
        start = event.get("start", {})
        end = event.get("end", {})

        start_time = start.get("dateTime", start.get("date"))
        end_time = end.get("dateTime", end.get("date"))

        summary = event.get("summary", "Untitled event")

        print(f"{start_time} - {end_time} | {summary}")


if __name__ == "__main__":
    today = datetime.now(
        ZoneInfo("America/Vancouver")
    ).date()

    service = get_calendar_service()

    print_calendars(service)

    events = get_events(
        today,
        today + timedelta(days=14)
    )

    print_events(events)
