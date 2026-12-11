from datetime import date, timedelta


def get_available_hours(exams):
    today = date.today()

    future_exams = [
        exam_date
        for exam_date in exams.values()
        if exam_date > today
    ]

    if not future_exams:
        return {}

    end_date = max(future_exams)

    print("\nStudy availability setup")
    print("-----------------------")

    default_hours = float(
        input("Default available study hours per day: ")
    )

    available_hours = {}

    current_date = today

    while current_date < end_date:
        hours = input(
            f"{current_date} available hours "
            f"(Enter = {default_hours}): "
        )

        if hours.strip() == "":
            hours = default_hours
        else:
            hours = float(hours)

        available_hours[current_date] = hours

        current_date += timedelta(days=1)

    return available_hours