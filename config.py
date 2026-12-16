
from datetime import time


# ============================================================
# Levels and default courses
# ============================================================

CONCEPTS = [
    "Image Processing",
    "Intro to Databases",
    "Machine Learning"
]

MASTERY_LEVELS = ["Low", "Medium", "High"]
DIFFICULTY_LEVELS = ["Easy", "Medium", "Hard"]
STRESS_LEVELS = ["Low", "Medium", "High"]
URGENCY_LEVELS = ["Low", "Medium", "High"]


# ============================================================
# Study options and costs
# ============================================================

ACTIONS = {
    "intense": {"duration": 4},
    "moderate": {"duration": 2},
    "light": {"duration": 1},
    "rest": {"duration": 0}
}

ACTION_TIME_COST = {
    "intense": -4,
    "moderate": -1.5,
    "light": -0.25,
    "rest": 0
}


# ============================================================
# bayes net utility weights
# ============================================================

# Utility assigned to predicted exam outcomes
EXAM_UTILITY = {
    "Low": 0,
    "Medium": 5,
    "High": 10
}

# Utility penalty assigned to predicted stress outcomes
STRESS_UTILITY = {
    "Low": 0,
    "Medium": -3,
    "High": -8
}

# Relative utility weights
EXAM_SUCCESS_WEIGHT = 2.0
STRESS_PENALTY_WEIGHT = 0.6


# ============================================================
# Scheduling priorities
# ============================================================

# Exam urgency thresholds (days remaining)
URGENCY_THRESHOLDS = {
    "High": 2,
    "Medium": 7,
    "Low": 14
}

# Priority based on current mastery
MASTERY_PRIORITY = {
    "Low": 4,
    "Medium": 2,
    "High": 1
}

# Priority based on exam urgency
URGENCY_PRIORITY = {
    "Soon": 5,
    "Moderate": 3,
    "Plenty": 1
}

URGENCY_WEIGHT = 2.5
MASTERY_WEIGHT = 2.5


# ============================================================
# Scheduling behaviors
# ============================================================

DEFAULT_AVAILABLE_HOURS = 3

FOCUS_BONUS = 2.0
DAILY_STUDY_PENALTY = 0.4

MAX_DAILY_STUDY_HOURS = 5


# ============================================================
# Google calendar seettings
# ============================================================

# Daily availability window
STUDY_DAY_START = 8   # 8 AM
STUDY_DAY_END = 22    # 10 PM

# Preferred time for study sessions
PREFERRED_STUDY_START = time(10, 0)  # 10:00 AM
