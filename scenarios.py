from datetime import date

EXAM_DATES = {
    "Image Processing": date(2027, 12, 20),
    "Intro to Databases": date(2027, 12, 25),
    "Machine Learning": date(2027, 12, 29)
}

SCENARIOS = {
    "struggling": {
        "mastery": {
            "Image Processing": "Low",
            "Intro to Databases": "Low",
            "Machine Learning": "Low"
        },
        "stress": "High",
        "exams": EXAM_DATES.copy()
    },

    "average": {
        "mastery": {
            "Image Processing": "Medium",
            "Intro to Databases": "Medium",
            "Machine Learning": "Medium"
        },
        "stress": "Medium",
        "exams": EXAM_DATES.copy()
    },

    "advanced": {
        "mastery": {
            "Image Processing": "High",
            "Intro to Databases": "High",
            "Machine Learning": "High"
        },
        "stress": "Low",
        "exams": EXAM_DATES.copy()
    }
}