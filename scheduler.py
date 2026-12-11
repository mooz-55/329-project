from datetime import date, timedelta
from itertools import product

from config import (
    ACTIONS,
    MASTERY_LEVELS,
    MASTERY_PRIORITY,
    URGENCY_PRIORITY,
    URGENCY_WEIGHT,
    MASTERY_WEIGHT,
    MAX_DAILY_STUDY_HOURS,
    DAILY_STUDY_PENALTY,
    FOCUS_BONUS
)

from inference import evaluate_actions
from decision import choose_action



def get_days_remaining(exam_date):
    return (exam_date - date.today()).days


def get_urgency(days_remaining):
    if days_remaining <= 2:
        return "Soon"
    elif days_remaining <= 7:
        return "Moderate"
    else:
        return "Plenty"


def get_updated_mastery(mastery, accumulated_hours):
    mastery_index = MASTERY_LEVELS.index(mastery)

    if accumulated_hours >= 5:
        mastery_index = min(2, mastery_index + 1)

    return MASTERY_LEVELS[mastery_index]


def normalize_availability(available_hours):
    normalized = {}

    for day, hours in available_hours.items():
        if isinstance(day, str):
            day = date.fromisoformat(day)

        normalized[day] = max(
            0,
            min(hours, MAX_DAILY_STUDY_HOURS)
        )

    return normalized


def print_candidate_debug(
    course,
    mastery,
    stress,
    days_remaining,
    urgency,
    results,
    utilities,
    priority_bonus
):
    print(
        f"\n{course} | Mastery: {mastery} | "
        f"Days: {days_remaining} | Urgency: {urgency}"
    )

    for action, utility in utilities.items():
        duration = ACTIONS[action]["duration"]

        print(
            f"  {action:<10} | {duration}h | "
            f"EU: {utility:>7.2f} | "
            f"Priority: {priority_bonus:>6.2f} | "
            f"Combined: {utility + priority_bonus:>7.2f}"
        )


def generate_study_plan(
    exams,
    mastery_by_course,
    available_hours,
    stress,
    debug=False
):
    available_hours = normalize_availability(available_hours)

    if not exams or not available_hours:
        return []

    today = date.today()

    future_exams = {
        course: exam_date
        for course, exam_date in exams.items()
        if exam_date > today
    }

    if not future_exams:
        return []

    end_date = max(future_exams.values())

    accumulated_hours = {
        course: 0
        for course in future_exams
    }

    schedule = []

    current_date = today

    while current_date < end_date:
        remaining_hours = available_hours.get(current_date, 0)
        remaining_hours = min(
            remaining_hours,
            MAX_DAILY_STUDY_HOURS
        )

        studied_today = set()

        if debug and remaining_hours > 0:
            print("\n" + "=" * 70)
            print(f"DEBUG: {current_date}")
            print(f"Available hours: {remaining_hours}")
            print("=" * 70)

        if remaining_hours > 0:
            choices_by_course = []

            for course, exam_date in future_exams.items():
                if exam_date <= current_date:
                    continue

                days_remaining = (exam_date - current_date).days
                urgency = get_urgency(days_remaining)

                mastery = get_updated_mastery(
                    mastery_by_course[course],
                    accumulated_hours[course]
                )

                results = evaluate_actions(
                    mastery,
                    stress,
                    urgency
                )
                _, utilities = choose_action(results)

                priority_bonus = (
                    MASTERY_WEIGHT * MASTERY_PRIORITY[mastery]
                    + URGENCY_WEIGHT * URGENCY_PRIORITY[urgency]
                )

                if debug and current_date == today:
                    print_candidate_debug(
                        course=course,
                        mastery=mastery,
                        stress=stress,
                        days_remaining=days_remaining,
                        urgency=urgency,
                        results=results,
                        utilities=utilities,
                        priority_bonus=priority_bonus
                    )

                action_options = []

                for action, utility in utilities.items():
                    duration = ACTIONS[action]["duration"]

                    if duration <= 0:
                        continue

                    action_options.append({
                        "course": course,
                        "action": action,
                        "duration": duration,
                        "score": utility,
                        "utility": utility,
                        "priority_bonus": priority_bonus,
                        "mastery": mastery,
                        "urgency": urgency,
                        "days_remaining": days_remaining
                    })

                course_choices = [[]]

                for item in action_options:
                    if item["duration"] <= remaining_hours:
                        course_choices.append([item])

                light = next(
                    (item for item in action_options
                    if item["action"] == "light"),
                    None
                )

                moderate = next(
                    (item for item in action_options
                    if item["action"] == "moderate"),
                    None
                )

                if (
                    light is not None
                    and moderate is not None
                    and light["duration"] + moderate["duration"]
                    <= remaining_hours
                ):
                    course_choices.append([moderate, light])

                choices_by_course.append(course_choices)

            best_combination = None
            best_score = 0
            best_hours = 0

            for combination in product(*choices_by_course):
                selected = [
                    item
                    for course_option in combination
                    for item in course_option
                ]

                total_hours = sum(
                    item["duration"] for item in selected
                )

                if total_hours > MAX_DAILY_STUDY_HOURS:
                    continue

                if total_hours > remaining_hours:
                    continue

                total_score = sum(
                    item["utility"] for item in selected
                )

                course_hours = {}

                for item in selected:
                    course = item["course"]

                    course_hours[course] = (
                        course_hours.get(course, 0)
                        + item["duration"]
                    )

                priority_score = sum(
                    next(
                        item["priority_bonus"]
                        for item in selected
                        if item["course"] == course
                    )
                    for course in course_hours
                )

                cram_score = sum(
                    10 * course_hours[course]
                    for course in course_hours
                    if next(
                        item["urgency"]
                        for item in selected
                        if item["course"] == course
                    ) == "Soon"
                )

                focus_score = sum(
                    FOCUS_BONUS * (hours - 1)
                    for hours in course_hours.values()
                    if hours > 1
                )

                daily_penalty = (
                    DAILY_STUDY_PENALTY * (total_hours ** 2)
                )

                adjusted_score = (
                    total_score
                    + priority_score
                    + focus_score
                    + cram_score
                    - daily_penalty
                )

                if adjusted_score > best_score:
                    best_combination = selected
                    best_score = adjusted_score
                    best_hours = total_hours

                total_score = sum(
                    item["score"] for item in selected
                )

                daily_penalty = DAILY_STUDY_PENALTY * (total_hours ** 2)

                adjusted_score = total_score - daily_penalty

                if adjusted_score > best_score:
                    best_combination = selected
                    best_score = adjusted_score
                    best_hours = total_hours

            if best_combination:
                if debug:
                    print("\n" + "*" * 60)
                    print("SELECTED DAILY COMBINATION")
                    print("*" * 60)

                for item in best_combination:
                    schedule.append({
                        "date": current_date,
                        "course": item["course"],
                        "action": item["action"],
                        "duration": item["duration"],
                        "mastery": item["mastery"],
                        "urgency": item["urgency"]
                    })

                    accumulated_hours[item["course"]] += (
                        item["duration"]
                    )

                    if debug:
                        print(
                            f"{item['course']} | "
                            f"{item['action']} | "
                            f"{item['duration']} hours | "
                            f"Score: {item['score']:.3f}"
                        )

                remaining_hours -= best_hours

                if debug:
                    print(
                        f"Total hours scheduled today: "
                        f"{best_hours}"
                    )
                    print("*" * 60)

        current_date += timedelta(days=1)

    return schedule