
from datetime import datetime

from scenarios import SCENARIOS
from bayes_network import model
from scheduler import generate_study_plan
from calendar_availability import (get_calendar_availability, print_availability)
from schedule_placement import (place_study_sessions, print_timed_schedule)
from calendar_events import (preview_events, create_study_events, delete_planner_events, delete_planner_events_for_month)
from availability import get_manual_availability

DEBUG_MODE = False


def get_custom_scenario(class_count):
    print("\nCreate a Custom Scenario")
    print("------------------------")

    exams = {}
    mastery = {}

    for i in range(1, class_count + 1):
        print(f"\nClass {i}")

        while True:
            course = input("Class name: ").strip()

            if not course:
                print("Class name cannot be empty.")
            elif course in exams:
                print("You already entered that class.")
            else:
                break

        while True:
            confidence = input(
                "Confidence (Low / Medium / High): "
            ).strip().capitalize()

            if confidence in ["Low", "Medium", "High"]:
                break

            print("Please enter Low, Medium, or High.")

        while True:
            exam_input = input(
                "Exam date (YYYY-MM-DD): "
            ).strip()

            try:
                exam_date = datetime.strptime(
                    exam_input, "%Y-%m-%d"
                ).date()

                if exam_date < datetime.now().date():
                    print("Exam date cannot be in the past.")
                    continue

                break

            except ValueError:
                print("Invalid date. Use YYYY-MM-DD.")

        exams[course] = exam_date
        mastery[course] = confidence

    while True:
        stress = input(
            "\nCurrent stress level (Low / Medium / High): "
        ).strip().capitalize()

        if stress in ["Low", "Medium", "High"]:
            break

        print("Please enter Low, Medium, or High.")

    return {
        "exams": exams,
        "mastery": mastery,
        "stress": stress
    }


def get_class_count():
    print("\nHow many classes would you like to schedule?")
    print("1. One class")
    print("2. Two classes")
    print("3. Three classes")

    while True:
        choice = input("Select an option: ").strip()

        if choice in ["1", "2", "3"]:
            return int(choice)

        print("Please select 1, 2, or 3.")


def main():
    print("Bayesian Study Planner")
    print("--------------------")
    print("Network valid:", model.check_model())

    while True:
        print("\nMain Menu")
        print("---------")
        print("1. Generate Study Schedule")
        print("2. Delete TEST events")
        print("3. Delete ALL planner events")
        print("4. Delete planner events for a month")
        print("5. Exit")

        choice = input("\nSelect an option: ").strip()

        if choice == "2":
            try:
                delete_planner_events(test_only=True)
            except (FileNotFoundError, ModuleNotFoundError) as error:
                print(error)
            continue

        elif choice == "3":
            try:
                delete_planner_events(test_only=False)
            except (FileNotFoundError, ModuleNotFoundError) as error:
                print(error)
            continue

        elif choice == "4":
            try:
                delete_planner_events_for_month()
            except (FileNotFoundError, ModuleNotFoundError) as error:
                print(error)
            continue

        elif choice == "5":
            print("Exiting Bayesian Study Planner.")
            break

        elif choice != "1":
            print("Invalid selection.")
            continue

        # Select number of classes
        class_count = get_class_count()

        # Scenario selection
        print("\nSelect a study scenario:")
        print("1. Struggling")
        print("2. Average")
        print("3. Advanced")
        print("4. Custom")

        scenario_options = {
            "1": "struggling",
            "2": "average",
            "3": "advanced"
        }

        scenario_choice = input("Select a scenario: ").strip()

        if scenario_choice == "4":
            scenario_name = "custom"
            scenario = get_custom_scenario(class_count)

        elif scenario_choice in scenario_options:
            scenario_name = scenario_options[scenario_choice]

            scenario = {
                "exams": SCENARIOS[scenario_name]["exams"].copy(),
                "mastery": SCENARIOS[scenario_name]["mastery"].copy(),
                "stress": SCENARIOS[scenario_name]["stress"]
            }

            # Keep only the requested number of classes
            selected_courses = list(scenario["exams"].keys())[:class_count]

            scenario["exams"] = {
                course: scenario["exams"][course]
                for course in selected_courses
            }

            scenario["mastery"] = {
                course: scenario["mastery"][course]
                for course in selected_courses
            }

            scenario = get_preset_exam_dates(scenario)

        else:
            print("Invalid selection.")
            continue

        print(f"\nSelected scenario: {scenario_name}")

        # Get calendar availability
        print("\nSelect availability source:")
        print("1. Google Calendar")
        print("2. Manual availability")

        availability_choice = input("Select an option: ").strip()

        calendar_mode = availability_choice == "1"

        if calendar_mode:
            try:
                available_hours, daily_slots = get_calendar_availability(
                    scenario["exams"]
                )
                print_availability(available_hours, daily_slots)

            except (FileNotFoundError, ModuleNotFoundError) as error:
                print(error)
                print("Switching to manual availability.")
                calendar_mode = False

                available_hours, daily_slots = get_manual_availability(
                    scenario["exams"]
                )

        elif availability_choice == "2":
            available_hours, daily_slots = get_manual_availability(
                scenario["exams"]
            )

        else:
            print("Invalid selection.")
            continue

        print_availability(available_hours, daily_slots)

        # Generate schedule
        schedule = generate_study_plan(
            exams=scenario["exams"],
            mastery_by_course=scenario["mastery"],
            available_hours=available_hours,
            stress=scenario["stress"],
            debug=DEBUG_MODE
        )

        timed_schedule = place_study_sessions(
            schedule,
            daily_slots
        )

        # Calendar actions
        if timed_schedule and calendar_mode:
            preview_events(timed_schedule)

            print("\nCalendar Actions")
            print("---------------")
            print("1. Create TEST events")
            print("2. Create LIVE events")
            print("3. Skip")

            calendar_choice = input("Select an option: ").strip()

            if calendar_choice == "1":
                create_study_events(
                    timed_schedule,
                    test_mode=True
                )

            elif calendar_choice == "2":
                confirmation = input(
                    "Create LIVE calendar events? Type CREATE to confirm: "
                )

                if confirmation.strip().upper() == "CREATE":
                    create_study_events(
                        timed_schedule,
                        test_mode=False
                    )
                else:
                    print("Creation cancelled.")

            elif calendar_choice == "3":
                print("Calendar changes skipped.")

            else:
                print("Invalid selection.")

        elif timed_schedule:
            print("\nManual mode selected: calendar events were not created.")

        # Display schedule
        print_timed_schedule(timed_schedule)

        if not schedule:
            print("No study sessions scheduled.")
            continue

        total_hours = 0
        hours_by_course = {}

        print("\nUnified study schedule:")

        for item in schedule:
            course = item["course"]
            duration = item["duration"]

            total_hours += duration

            hours_by_course[course] = (
                hours_by_course.get(course, 0) + duration
            )

            print(
                f"{item['date']} | {course} | "
                f"{item['action']} | {duration} hours | "
                f"Mastery: {item['mastery']} | "
                f"Urgency: {item['urgency']}"
            )

        print(f"\nTotal scheduled hours: {total_hours}")

        print("\nHours by course:")

        for course, hours in hours_by_course.items():
            print(f"{course}: {hours} hours")

        print("\nReturning to main menu...")



def get_preset_exam_dates(scenario):

    print("\nEnter Exam Dates")
    print("----------------")

    for course in scenario["exams"]:
        while True:
            exam_input = input(
                f"{course} exam date (YYYY-MM-DD): "
            ).strip()

            try:
                exam_date = datetime.strptime(
                    exam_input, "%Y-%m-%d"
                ).date()

                if exam_date < datetime.now().date():
                    print("Exam date cannot be in the past.")
                    continue

                scenario["exams"][course] = exam_date
                break

            except ValueError:
                print("Invalid date. Use YYYY-MM-DD.")

    return scenario


if __name__ == "__main__":
    main()


