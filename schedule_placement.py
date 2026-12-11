
from datetime import datetime, timedelta

from config import PREFERRED_STUDY_START


def place_study_sessions(schedule, daily_slots):
    timed_schedule = []

    schedule_by_day = {}

    for session in schedule:
        schedule_by_day.setdefault(session["date"], []).append(session)

    for day, sessions in schedule_by_day.items():
        free_slots = sorted(
            daily_slots.get(day, []),
            key=lambda slot: slot[0]
        )

        sessions = sorted(
            sessions,
            key=lambda session: (
                session["urgency"] != "Soon",
                -session["duration"]
            )
        )

        for session in sessions:
            duration = timedelta(hours=session["duration"])

            preferred_datetime = datetime.combine(
                day,
                PREFERRED_STUDY_START,
                tzinfo=free_slots[0][0].tzinfo if free_slots else None
            )

            best_slot_index = None
            best_start = None
            best_distance = float("inf")

            for i, (slot_start, slot_end) in enumerate(free_slots):
                candidate_start = max(
                    slot_start,
                    preferred_datetime
                )

                candidate_end = candidate_start + duration

                if candidate_end > slot_end:
                    continue

                distance = abs(
                    (candidate_start - preferred_datetime).total_seconds()
                )

                if distance < best_distance:
                    best_distance = distance
                    best_slot_index = i
                    best_start = candidate_start

            if best_slot_index is None:
                print(
                    f"Could not place: {session['course']} "
                    f"({session['duration']}h) on {day}"
                )
                continue

            slot_start, slot_end = free_slots.pop(best_slot_index)

            end_time = best_start + duration

            if slot_start < best_start:
                free_slots.append((slot_start, best_start))

            if end_time < slot_end:
                free_slots.append((end_time, slot_end))

            free_slots.sort(key=lambda slot: slot[0])

            timed_schedule.append({
                **session,
                "start_time": best_start,
                "end_time": end_time
            })

    timed_schedule.sort(
        key=lambda session: session["start_time"]
    )

    return timed_schedule


def print_timed_schedule(timed_schedule):
    print("\nTimed Study Schedule")
    print("===================")

    if not timed_schedule:
        print("No sessions placed.")
        return

    for session in timed_schedule:
        print(
            f"{session['date']} | "
            f"{session['start_time'].strftime('%I:%M %p')} - "
            f"{session['end_time'].strftime('%I:%M %p')} | "
            f"{session['course']} | "
            f"{session['action']} | "
            f"{session['duration']} hours"
        )
